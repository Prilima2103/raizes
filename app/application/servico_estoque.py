from sqlalchemy import func, select

from app.application.auditoria import registrar
from app.core.tempo import agora
from app.domain.excecoes import (
    DadosInvalidos,
    EstoqueInsuficiente,
    EstoqueNaoEncontrado,
    ProdutoNaoEncontrado,
    SemPermissao,
    UnidadeNaoEncontrada,
)
from app.infrastructure.models import Estoque, MovimentacaoEstoque, Produto, Unidade


def _buscar_estoque(db, unidade_id: int, produto_id: int) -> Estoque | None:
    return db.scalar(
        select(Estoque).where(Estoque.unidade_id == unidade_id, Estoque.produto_id == produto_id)
    )


def baixar_quantidade(db, unidade_id: int, produto_id: int, quantidade: int, motivo: str, usuario_id: int | None, pedido_id: int | None) -> None:
    estoque = _buscar_estoque(db, unidade_id, produto_id)
    if estoque is None or estoque.quantidade < quantidade:
        disponivel = 0 if estoque is None else estoque.quantidade
        raise EstoqueInsuficiente([{"field": "quantidade", "issue": f"Disponível: {disponivel}"}])
    estoque.quantidade -= quantidade
    db.add(
        MovimentacaoEstoque(
            estoque_id=estoque.id,
            unidade_id=unidade_id,
            produto_id=produto_id,
            tipo="SAIDA",
            quantidade=quantidade,
            saldo_resultante=estoque.quantidade,
            motivo=motivo,
            usuario_id=usuario_id,
            pedido_id=pedido_id,
            created_at=agora(),
        )
    )


def devolver_quantidade(db, unidade_id: int, produto_id: int, quantidade: int, motivo: str, usuario_id: int | None, pedido_id: int | None) -> None:
    estoque = _buscar_estoque(db, unidade_id, produto_id)
    if estoque is None:
        estoque = Estoque(unidade_id=unidade_id, produto_id=produto_id, quantidade=0, quantidade_minima=5)
        db.add(estoque)
        db.flush()
    estoque.quantidade += quantidade
    db.add(
        MovimentacaoEstoque(
            estoque_id=estoque.id,
            unidade_id=unidade_id,
            produto_id=produto_id,
            tipo="ENTRADA",
            quantidade=quantidade,
            saldo_resultante=estoque.quantidade,
            motivo=motivo,
            usuario_id=usuario_id,
            pedido_id=pedido_id,
            created_at=agora(),
        )
    )


def listar(db, usuario, unidade_id: int | None, page: int, limit: int):
    if usuario.perfil == "CLIENTE":
        raise SemPermissao("Cliente consulta o cardápio, não o estoque interno.")
    if usuario.perfil != "ADMIN":
        if unidade_id and unidade_id != usuario.unidade_id:
            raise SemPermissao("Estoque restrito à unidade do colaborador.")
        unidade_id = usuario.unidade_id
    page = max(1, page)
    limit = min(100, max(1, limit))
    criterios = []
    if unidade_id is not None:
        criterios.append(Estoque.unidade_id == unidade_id)
    consulta = select(Estoque).order_by(Estoque.id)
    contagem = select(func.count()).select_from(Estoque)
    if criterios:
        consulta = consulta.where(*criterios)
        contagem = contagem.where(*criterios)
    total = db.scalar(contagem) or 0
    itens = db.scalars(consulta.offset((page - 1) * limit).limit(limit)).unique().all()
    return itens, page, limit, total


def movimentar(db, dados, usuario, ip: str | None):
    if usuario.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao("Somente gerência movimenta o estoque.")
    unidade = db.get(Unidade, dados.unidadeId)
    if unidade is None or not unidade.ativa:
        raise UnidadeNaoEncontrada()
    if usuario.perfil == "GERENTE" and usuario.unidade_id != unidade.id:
        raise SemPermissao("Gerência restrita à própria unidade.")
    produto = db.get(Produto, dados.produtoId)
    if produto is None:
        raise ProdutoNaoEncontrado(dados.produtoId)
    tipo = dados.tipo.value
    if tipo in {"ENTRADA", "SAIDA"} and dados.quantidade < 1:
        raise DadosInvalidos(
            "Informe uma quantidade positiva.",
            [{"field": "quantidade", "issue": "Deve ser maior que zero."}],
        )
    estoque = _buscar_estoque(db, unidade.id, produto.id)
    if estoque is None:
        if tipo == "SAIDA":
            raise EstoqueNaoEncontrado()
        estoque = Estoque(unidade_id=unidade.id, produto_id=produto.id, quantidade=0, quantidade_minima=5)
        db.add(estoque)
        db.flush()
    if tipo == "ENTRADA":
        estoque.quantidade += dados.quantidade
    elif tipo == "SAIDA":
        if estoque.quantidade < dados.quantidade:
            raise EstoqueInsuficiente(
                [{"field": "quantidade", "issue": f"Disponível: {estoque.quantidade}"}]
            )
        estoque.quantidade -= dados.quantidade
    else:
        estoque.quantidade = dados.quantidade
    db.add(
        MovimentacaoEstoque(
            estoque_id=estoque.id,
            unidade_id=unidade.id,
            produto_id=produto.id,
            tipo=tipo,
            quantidade=dados.quantidade,
            saldo_resultante=estoque.quantidade,
            motivo=dados.motivo,
            usuario_id=usuario.id,
            created_at=agora(),
        )
    )
    registrar(
        db,
        acao="MOVIMENTAR_ESTOQUE",
        recurso="estoque",
        recurso_id=estoque.id,
        usuario_id=usuario.id,
        unidade_id=unidade.id,
        detalhes={"tipo": tipo, "produtoId": produto.id, "quantidade": dados.quantidade, "motivo": dados.motivo},
        ip=ip,
    )
    return estoque
