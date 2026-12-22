from sqlalchemy import select

from app.application.auditoria import registrar
from app.core.tempo import agora
from app.domain.excecoes import SaldoPontosInsuficiente
from app.domain.regras import pontos_da_compra
from app.infrastructure.models import Consentimento, ContaFidelidade, MovimentacaoPontos

TERMO_FIDELIDADE = (
    "Autorizo a Raízes do Nordeste a tratar meu nome, e-mail, telefone e data de nascimento "
    "para calcular pontos, aplicar benefícios e registrar campanhas da rede. Posso revogar "
    "este consentimento a qualquer momento, sem prejuízo da preparação do pedido."
)


def possui_consentimento(db, cliente_id: int, finalidade: str = "FIDELIDADE") -> bool:
    consentimento = db.scalar(
        select(Consentimento)
        .where(
            Consentimento.usuario_id == cliente_id,
            Consentimento.finalidade == finalidade,
            Consentimento.concedido.is_(True),
            Consentimento.revogado_em.is_(None),
        )
        .order_by(Consentimento.id.desc())
        .limit(1)
    )
    return consentimento is not None


def obter_ou_criar_conta(db, cliente_id: int) -> ContaFidelidade:
    conta = db.scalar(select(ContaFidelidade).where(ContaFidelidade.cliente_id == cliente_id))
    if conta is None:
        conta = ContaFidelidade(cliente_id=cliente_id, saldo_pontos=0)
        db.add(conta)
        db.flush()
    return conta


def debitar_pontos(db, cliente_id: int, pontos: int, pedido_id: int, descricao: str) -> None:
    conta = obter_ou_criar_conta(db, cliente_id)
    if conta.saldo_pontos < pontos:
        raise SaldoPontosInsuficiente(conta.saldo_pontos)
    conta.saldo_pontos -= pontos
    db.add(
        MovimentacaoPontos(
            conta_id=conta.id,
            pedido_id=pedido_id,
            tipo="RESGATE",
            pontos=-pontos,
            descricao=descricao,
            created_at=agora(),
        )
    )


def estornar_resgate(db, pedido) -> None:
    if not pedido.pontos_debitados or pedido.pontos_resgatados <= 0:
        return
    conta = obter_ou_criar_conta(db, pedido.cliente_id)
    conta.saldo_pontos += pedido.pontos_resgatados
    db.add(
        MovimentacaoPontos(
            conta_id=conta.id,
            pedido_id=pedido.id,
            tipo="ESTORNO_RESGATE",
            pontos=pedido.pontos_resgatados,
            descricao=f"Estorno do resgate do pedido {pedido.numero}.",
            created_at=agora(),
        )
    )
    pedido.pontos_debitados = False


def creditar_compra(db, pedido, hoje) -> None:
    from app.application.promocoes import multiplicador_pontos

    consentimento = possui_consentimento(db, pedido.cliente_id)
    multiplicador = multiplicador_pontos(db, pedido.canal_pedido, pedido.unidade_id, hoje, consentimento)
    pontos = pontos_da_compra(pedido.total, consentimento, multiplicador)
    pedido.pontos_acumulados = pontos
    if pontos <= 0:
        return
    conta = obter_ou_criar_conta(db, pedido.cliente_id)
    conta.saldo_pontos += pontos
    db.add(
        MovimentacaoPontos(
            conta_id=conta.id,
            pedido_id=pedido.id,
            tipo="ACUMULO",
            pontos=pontos,
            descricao=f"Pontos da compra {pedido.numero}.",
            created_at=agora(),
        )
    )


def estornar_acumulo(db, pedido) -> None:
    if pedido.pontos_acumulados <= 0:
        return
    conta = obter_ou_criar_conta(db, pedido.cliente_id)
    retirar = min(conta.saldo_pontos, pedido.pontos_acumulados)
    conta.saldo_pontos -= retirar
    db.add(
        MovimentacaoPontos(
            conta_id=conta.id,
            pedido_id=pedido.id,
            tipo="ESTORNO_ACUMULO",
            pontos=-retirar,
            descricao=f"Estorno dos pontos do pedido {pedido.numero}.",
            created_at=agora(),
        )
    )
    pedido.pontos_acumulados = 0


def registrar_consentimento(db, usuario, finalidade: str, concedido: bool, solicitante, ip: str | None):
    if solicitante.id != usuario.id and solicitante.perfil != "ADMIN":
        from app.domain.excecoes import SemPermissao

        raise SemPermissao("O consentimento só pode ser alterado pelo titular ou pela administração.")
    ativo = db.scalar(
        select(Consentimento)
        .where(
            Consentimento.usuario_id == usuario.id,
            Consentimento.finalidade == finalidade,
            Consentimento.revogado_em.is_(None),
        )
        .order_by(Consentimento.id.desc())
        .limit(1)
    )
    if ativo and ativo.concedido == concedido:
        return ativo
    if ativo:
        ativo.revogado_em = agora()
    novo = Consentimento(
        usuario_id=usuario.id,
        finalidade=finalidade,
        base_legal="CONSENTIMENTO",
        concedido=concedido,
        texto_termo=TERMO_FIDELIDADE,
        concedido_em=agora(),
        revogado_em=None if concedido else agora(),
    )
    db.add(novo)
    registrar(
        db,
        acao="REGISTRAR_CONSENTIMENTO" if concedido else "REVOGAR_CONSENTIMENTO",
        recurso="consentimento",
        recurso_id=usuario.id,
        usuario_id=solicitante.id,
        detalhes={"finalidade": finalidade, "concedido": concedido, "titularId": usuario.id},
        ip=ip,
    )
    db.flush()
    return novo


def _autorizar_consulta(solicitante, cliente_id: int) -> int:
    from app.domain.excecoes import DadosInvalidos, SemPermissao

    if solicitante.perfil == "CLIENTE":
        return solicitante.id
    if solicitante.perfil not in {"ADMIN", "GERENTE", "ATENDENTE"}:
        raise SemPermissao()
    if cliente_id is None:
        raise DadosInvalidos("Informe o cliente.", [{"field": "clienteId", "issue": "Obrigatório."}])
    return cliente_id


def consultar_saldo(db, solicitante, cliente_id: int | None) -> dict:
    from app.domain.excecoes import ClienteNaoEncontrado
    from app.infrastructure.models import Usuario

    cliente_id = _autorizar_consulta(solicitante, cliente_id)
    cliente = db.get(Usuario, cliente_id)
    if cliente is None or cliente.perfil != "CLIENTE":
        raise ClienteNaoEncontrado()
    conta = obter_ou_criar_conta(db, cliente_id)
    return {
        "clienteId": cliente_id,
        "saldoPontos": conta.saldo_pontos,
        "consentimentoFidelidade": possui_consentimento(db, cliente_id),
    }


def listar_extrato(db, solicitante, cliente_id: int):
    from app.domain.excecoes import ClienteNaoEncontrado
    from app.infrastructure.models import Usuario

    cliente_id = _autorizar_consulta(solicitante, cliente_id)
    cliente = db.get(Usuario, cliente_id)
    if cliente is None or cliente.perfil != "CLIENTE":
        raise ClienteNaoEncontrado()
    conta = obter_ou_criar_conta(db, cliente_id)
    return db.scalars(
        select(MovimentacaoPontos)
        .where(MovimentacaoPontos.conta_id == conta.id)
        .order_by(MovimentacaoPontos.id.desc())
    ).all()


def simular_resgate(db, solicitante, pontos: int, subtotal, cliente_id: int | None) -> dict:
    from decimal import Decimal

    from app.domain.regras import calcular_desconto_pontos

    cliente_id = _autorizar_consulta(solicitante, cliente_id)
    conta = obter_ou_criar_conta(db, cliente_id)
    base = Decimal(subtotal).quantize(Decimal("0.01"))
    desconto = calcular_desconto_pontos(pontos, base, conta.saldo_pontos, possui_consentimento(db, cliente_id), base)
    return {
        "clienteId": cliente_id,
        "pontos": pontos,
        "desconto": float(desconto),
        "saldoAtual": conta.saldo_pontos,
        "saldoApos": conta.saldo_pontos - pontos,
    }
