import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select

from app.application.auditoria import registrar
from app.application.servico_fidelidade import TERMO_FIDELIDADE, possui_consentimento, registrar_consentimento
from app.core.config import settings
from app.core.security import criar_token, decodificar_token, hash_senha, verificar_senha
from app.core.tempo import agora, iso
from app.domain.excecoes import (
    CredenciaisInvalidas,
    DadosInvalidos,
    EmailJaCadastrado,
    NaoAutenticado,
    SemPermissao,
    TokenInvalido,
    UnidadeNaoEncontrada,
    UsuarioNaoEncontrado,
)
from app.infrastructure.models import Consentimento, ContaFidelidade, TokenRevogado, Unidade, Usuario


def mascarar_email(email: str) -> str:
    local, _, dominio = email.partition("@")
    if not local or not dominio:
        return "***"
    return f"{local[:1]}***@{dominio}"


def _revogado(db, jti: str | None) -> bool:
    if not jti:
        return False
    return db.scalar(select(TokenRevogado.id).where(TokenRevogado.jti == jti)) is not None


def _revogar(db, payload: dict) -> None:
    jti = payload.get("jti")
    if not jti or _revogado(db, jti):
        return
    expira = payload.get("exp")
    if isinstance(expira, (int, float)):
        expira_em = datetime.fromtimestamp(expira, timezone.utc).replace(tzinfo=None)
    else:
        expira_em = agora()
    db.add(TokenRevogado(jti=jti, expira_em=expira_em, revogado_em=agora()))
    db.flush()


def apresentar(db, usuario: Usuario, solicitante: Usuario) -> dict:
    proprio = solicitante.id == usuario.id
    ver_contato = proprio or solicitante.perfil in {"ADMIN", "GERENTE"}
    ver_nascimento = proprio or solicitante.perfil == "ADMIN"
    return {
        "id": usuario.id,
        "nome": usuario.nome,
        "email": usuario.email if ver_contato else mascarar_email(usuario.email),
        "perfil": usuario.perfil,
        "unidadeId": usuario.unidade_id,
        "ativo": usuario.ativo,
        "telefone": usuario.telefone if ver_contato else None,
        "dataNascimento": usuario.data_nascimento.isoformat() if ver_nascimento and usuario.data_nascimento else None,
        "consentimentoFidelidade": possui_consentimento(db, usuario.id),
        "createdAt": iso(usuario.created_at),
    }


def resumo_login(db, usuario: Usuario) -> dict:
    return {
        "id": usuario.id,
        "nome": usuario.nome,
        "perfil": usuario.perfil,
        "consentimentoFidelidade": possui_consentimento(db, usuario.id),
    }


def autenticar(db, email: str, senha: str, ip: str | None) -> dict:
    usuario = db.scalar(select(Usuario).where(Usuario.email == email.lower()))
    if usuario is None or not usuario.ativo or not verificar_senha(senha, usuario.senha_hash):
        registrar(
            db,
            acao="FALHA_LOGIN",
            recurso="auth",
            usuario_id=None if usuario is None else usuario.id,
            detalhes={"email": email.lower()},
            ip=ip,
        )
        db.commit()
        raise CredenciaisInvalidas()
    acesso, _, _ = criar_token(usuario.id, usuario.perfil, "access", settings.jwt_expire_minutes)
    refresh, _, _ = criar_token(usuario.id, usuario.perfil, "refresh", settings.jwt_refresh_expire_minutes)
    registrar(db, acao="LOGIN", recurso="auth", recurso_id=usuario.id, usuario_id=usuario.id, unidade_id=usuario.unidade_id, ip=ip)
    return {
        "accessToken": acesso,
        "refreshToken": refresh,
        "tokenType": "Bearer",
        "expiresIn": settings.jwt_expire_minutes * 60,
        "user": resumo_login(db, usuario),
    }


def renovar(db, refresh_token: str) -> dict:
    payload = decodificar_token(refresh_token)
    if payload.get("type") != "refresh":
        raise TokenInvalido("Informe o refresh token.")
    if _revogado(db, payload.get("jti")):
        raise TokenInvalido("Refresh token revogado.")
    usuario = db.get(Usuario, int(payload["sub"]))
    if usuario is None or not usuario.ativo:
        raise NaoAutenticado("Usuário inativo ou inexistente.")
    _revogar(db, payload)
    acesso, _, _ = criar_token(usuario.id, usuario.perfil, "access", settings.jwt_expire_minutes)
    refresh, _, _ = criar_token(usuario.id, usuario.perfil, "refresh", settings.jwt_refresh_expire_minutes)
    return {
        "accessToken": acesso,
        "refreshToken": refresh,
        "tokenType": "Bearer",
        "expiresIn": settings.jwt_expire_minutes * 60,
        "user": resumo_login(db, usuario),
    }


def encerrar(db, access_payload: dict, refresh_token: str | None, usuario: Usuario, ip: str | None) -> None:
    _revogar(db, access_payload)
    if refresh_token:
        try:
            payload = decodificar_token(refresh_token)
        except (TokenInvalido, Exception):
            payload = None
        if payload and payload.get("type") == "refresh":
            _revogar(db, payload)
    registrar(db, acao="LOGOUT", recurso="auth", recurso_id=usuario.id, usuario_id=usuario.id, ip=ip)


def criar_usuario(db, dados, solicitante: Usuario | None, ip: str | None) -> Usuario:
    if solicitante is None:
        perfil = "CLIENTE"
    elif solicitante.perfil == "ADMIN":
        perfil = dados.perfil.value if dados.perfil else "CLIENTE"
    else:
        raise SemPermissao("Apenas a administração cadastra colaboradores.")
    email = dados.email.lower()
    if db.scalar(select(Usuario.id).where(Usuario.email == email)):
        raise EmailJaCadastrado()
    unidade_id = dados.unidadeId
    if perfil in {"GERENTE", "ATENDENTE", "COZINHA"}:
        if unidade_id is None:
            raise DadosInvalidos(
                "Informe a unidade do colaborador.",
                [{"field": "unidadeId", "issue": "Obrigatório para este perfil."}],
            )
        if db.get(Unidade, unidade_id) is None:
            raise UnidadeNaoEncontrada()
    else:
        unidade_id = None
    usuario = Usuario(
        nome=dados.nome.strip(),
        email=email,
        senha_hash=hash_senha(dados.senha),
        perfil=perfil,
        telefone=dados.telefone,
        data_nascimento=dados.dataNascimento,
        unidade_id=unidade_id,
        ativo=True,
        created_at=agora(),
    )
    db.add(usuario)
    db.flush()
    if perfil == "CLIENTE":
        db.add(ContaFidelidade(cliente_id=usuario.id, saldo_pontos=0))
        if dados.consentimentoFidelidade:
            db.add(
                Consentimento(
                    usuario_id=usuario.id,
                    finalidade="FIDELIDADE",
                    base_legal="CONSENTIMENTO",
                    concedido=True,
                    texto_termo=TERMO_FIDELIDADE,
                    concedido_em=agora(),
                )
            )
    registrar(
        db,
        acao="CRIAR_USUARIO",
        recurso="usuario",
        recurso_id=usuario.id,
        usuario_id=None if solicitante is None else solicitante.id,
        unidade_id=unidade_id,
        detalhes={"perfil": perfil, "consentimentoFidelidade": bool(dados.consentimentoFidelidade)},
        ip=ip,
    )
    return usuario


def listar_usuarios(db, solicitante: Usuario, perfil: str | None, page: int, limit: int):
    if solicitante.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao()
    criterios = []
    if solicitante.perfil == "GERENTE":
        criterios.append(Usuario.unidade_id == solicitante.unidade_id)
    if perfil:
        if solicitante.perfil != "ADMIN":
            raise SemPermissao("A listagem de clientes é restrita à administração.")
        criterios.append(Usuario.perfil == perfil)
    page = max(1, page)
    limit = min(100, max(1, limit))
    consulta = select(Usuario)
    contagem = select(func.count()).select_from(Usuario)
    if criterios:
        consulta = consulta.where(*criterios)
        contagem = contagem.where(*criterios)
    total = db.scalar(contagem) or 0
    itens = db.scalars(consulta.order_by(Usuario.id).offset((page - 1) * limit).limit(limit)).all()
    return itens, page, limit, total


def obter_usuario(db, usuario_id: int, solicitante: Usuario, ip: str | None) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise UsuarioNaoEncontrado()
    if solicitante.id != usuario.id and solicitante.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao()
    if solicitante.perfil == "GERENTE" and usuario.unidade_id != solicitante.unidade_id and solicitante.id != usuario.id:
        raise SemPermissao("Gerência consulta apenas a equipe da própria unidade.")
    if solicitante.id != usuario.id:
        registrar(
            db,
            acao="ACESSO_DADOS_PESSOAIS",
            recurso="usuario",
            recurso_id=usuario.id,
            usuario_id=solicitante.id,
            unidade_id=usuario.unidade_id,
            detalhes={"titularId": usuario.id},
            ip=ip,
        )
    return usuario


def atualizar_usuario(db, usuario_id: int, dados, solicitante: Usuario, ip: str | None) -> Usuario:
    usuario = obter_usuario(db, usuario_id, solicitante, ip=None)
    if solicitante.id != usuario.id and solicitante.perfil != "ADMIN":
        raise SemPermissao()
    if dados.nome:
        usuario.nome = dados.nome.strip()
    if dados.telefone is not None and (solicitante.id == usuario.id or solicitante.perfil == "ADMIN"):
        usuario.telefone = dados.telefone
    if dados.ativo is not None:
        if solicitante.perfil != "ADMIN":
            raise SemPermissao("Somente a administração ativa ou desativa contas.")
        usuario.ativo = dados.ativo
    return usuario


def consentir(db, usuario_id: int, dados, solicitante: Usuario, ip: str | None):
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise UsuarioNaoEncontrado()
    if usuario.perfil != "CLIENTE":
        raise DadosInvalidos("Fidelidade e marketing aplicam-se apenas a clientes.")
    return registrar_consentimento(db, usuario, dados.finalidade.value, dados.concedido, solicitante, ip)


def listar_consentimentos(db, usuario_id: int, solicitante: Usuario):
    if solicitante.id != usuario_id and solicitante.perfil != "ADMIN":
        raise SemPermissao()
    if db.get(Usuario, usuario_id) is None:
        raise UsuarioNaoEncontrado()
    return db.scalars(
        select(Consentimento).where(Consentimento.usuario_id == usuario_id).order_by(Consentimento.id.desc())
    ).all()


def anonimizar(db, usuario_id: int, solicitante: Usuario, ip: str | None) -> Usuario:
    if solicitante.perfil != "ADMIN":
        raise SemPermissao("Somente a administração anonimiza um titular.")
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise UsuarioNaoEncontrado()
    if usuario.perfil == "ADMIN":
        raise DadosInvalidos("A conta de administração não entra nesta rotina.")
    usuario.nome = "Titular anonimizado"
    usuario.email = f"anonimizado-{usuario.id}@dados-removidos.local"
    usuario.telefone = None
    usuario.data_nascimento = None
    usuario.ativo = False
    usuario.senha_hash = hash_senha(uuid.uuid4().hex)
    for consentimento in db.scalars(
        select(Consentimento).where(Consentimento.usuario_id == usuario.id, Consentimento.revogado_em.is_(None))
    ).all():
        consentimento.concedido = False
        consentimento.revogado_em = agora()
    registrar(
        db,
        acao="ANONIMIZACAO",
        recurso="usuario",
        recurso_id=usuario.id,
        usuario_id=solicitante.id,
        detalhes={"motivo": "Pedido de eliminação de identificadores. Pedidos permanecem por obrigação legal."},
        ip=ip,
    )
    return usuario
