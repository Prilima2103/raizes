import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from app.application.auditoria import registrar
from app.application.promocoes import melhor_promocao_de_preco
from app.application.servico_estoque import baixar_quantidade, devolver_quantidade
from app.application.servico_fidelidade import (
    debitar_pontos,
    estornar_acumulo,
    estornar_resgate,
    obter_ou_criar_conta,
    possui_consentimento,
)
from app.core.tempo import agora
from app.domain.excecoes import (
    ClienteNaoEncontrado,
    DadosInvalidos,
    DescontoAcimaDoLimite,
    EstoqueInsuficiente,
    PedidoNaoEncontrado,
    ProdutoForaDeTemporada,
    ProdutoIndisponivelNaUnidade,
    ProdutoNaoEncontrado,
    SemPermissao,
    TransicaoInvalida,
    UnidadeNaoEncontrada,
)
from app.domain.regras import (
    PAPEIS_POR_STATUS,
    calcular_desconto_pontos,
    fora_de_temporada,
    limite_desconto_manual,
    pode_transicionar,
)
from app.infrastructure.models import CardapioUnidade, Estoque, ItemPedido, Pedido, Produto, Unidade, Usuario


def garantir_acesso(pedido: Pedido, usuario: Usuario) -> None:
    if usuario.perfil == "ADMIN":
        return
    if usuario.perfil == "CLIENTE":
        if pedido.cliente_id != usuario.id:
            raise PedidoNaoEncontrado()
        return
    if usuario.unidade_id != pedido.unidade_id:
        raise SemPermissao("Pedido fora da unidade do colaborador.")


def _restringir_unidade(usuario: Usuario, unidade_id: int) -> None:
    if usuario.perfil in {"GERENTE", "ATENDENTE", "COZINHA"} and usuario.unidade_id != unidade_id:
        raise SemPermissao("Operação restrita à unidade do colaborador.")


def estornar_estoque(db, pedido: Pedido, usuario_id: int | None, motivo: str) -> None:
    if not pedido.estoque_baixado:
        return
    for item in pedido.itens:
        devolver_quantidade(
            db,
            pedido.unidade_id,
            item.produto_id,
            item.quantidade,
            motivo,
            usuario_id,
            pedido.id,
        )
    pedido.estoque_baixado = False


def reservar_itens_existentes(db, pedido: Pedido, usuario_id: int | None) -> None:
    if pedido.estoque_baixado:
        return
    faltas = []
    for indice, item in enumerate(pedido.itens):
        estoque = db.scalar(
            select(Estoque).where(
                Estoque.unidade_id == pedido.unidade_id,
                Estoque.produto_id == item.produto_id,
            )
        )
        disponivel = 0 if estoque is None else estoque.quantidade
        if disponivel < item.quantidade:
            faltas.append({"field": f"itens[{indice}].quantidade", "issue": f"Disponível: {disponivel}"})
    if faltas:
        raise EstoqueInsuficiente(faltas)
    for item in pedido.itens:
        baixar_quantidade(
            db,
            pedido.unidade_id,
            item.produto_id,
            item.quantidade,
            f"Nova reserva do pedido {pedido.numero}.",
            usuario_id,
            pedido.id,
        )
    pedido.estoque_baixado = True


def criar_pedido(db, dados, usuario: Usuario, ip: str | None) -> Pedido:
    if usuario.perfil == "COZINHA":
        raise SemPermissao("Cozinha não abre pedidos.")
    unidade = db.get(Unidade, dados.unidadeId)
    if unidade is None or not unidade.ativa:
        raise UnidadeNaoEncontrada()
    if usuario.perfil == "CLIENTE":
        cliente = usuario
    elif usuario.perfil in {"ADMIN", "GERENTE", "ATENDENTE"}:
        _restringir_unidade(usuario, unidade.id)
        if dados.clienteId is None:
            raise DadosInvalidos(
                "Informe o cliente do pedido.",
                [{"field": "clienteId", "issue": "Obrigatório para atendimento de colaborador."}],
            )
        cliente = db.get(Usuario, dados.clienteId)
        if cliente is None or cliente.perfil != "CLIENTE" or not cliente.ativo:
            raise ClienteNaoEncontrado()
    else:
        raise SemPermissao()

    hoje = date.today()
    canal = dados.canalPedido.value
    resolvidos = []
    faltas = []
    vistos: set[int] = set()
    for indice, item in enumerate(dados.itens):
        if item.produtoId in vistos:
            raise DadosInvalidos(
                "Há produto repetido na lista. Una as quantidades em um único item.",
                [{"field": f"itens[{indice}].produtoId", "issue": "Duplicado."}],
            )
        vistos.add(item.produtoId)
        produto = db.get(Produto, item.produtoId)
        if produto is None or not produto.ativo:
            raise ProdutoNaoEncontrado(item.produtoId)
        cardapio = db.scalar(
            select(CardapioUnidade).where(
                CardapioUnidade.unidade_id == unidade.id,
                CardapioUnidade.produto_id == produto.id,
            )
        )
        if cardapio is None or not cardapio.disponivel:
            raise ProdutoIndisponivelNaUnidade(produto.id, unidade.id)
        if fora_de_temporada(produto.sazonal, produto.disponivel_de, produto.disponivel_ate, hoje):
            raise ProdutoForaDeTemporada(produto.nome)
        estoque = db.scalar(
            select(Estoque).where(Estoque.unidade_id == unidade.id, Estoque.produto_id == produto.id)
        )
        disponivel = 0 if estoque is None else estoque.quantidade
        if disponivel < item.quantidade:
            faltas.append({"field": f"itens[{indice}].quantidade", "issue": f"Disponível: {disponivel}"})
            continue
        resolvidos.append((produto, cardapio, item.quantidade))
    if faltas:
        raise EstoqueInsuficiente(faltas)

    subtotal = sum(
        (Decimal(cardapio.preco) * quantidade for _, cardapio, quantidade in resolvidos),
        Decimal("0.00"),
    ).quantize(Decimal("0.01"))
    promocao, desconto_promo = melhor_promocao_de_preco(db, canal, unidade.id, hoje, subtotal)
    desconto_manual = Decimal(dados.descontoManual).quantize(Decimal("0.01"))
    if desconto_manual > 0:
        if usuario.perfil not in {"ADMIN", "GERENTE"}:
            raise SemPermissao("Desconto manual exige perfil de gerência e fica registrado na auditoria.")
        limite = limite_desconto_manual(subtotal)
        if desconto_manual > limite:
            raise DescontoAcimaDoLimite(f"Desconto manual máximo nesta compra é R$ {limite}.")
    base = (subtotal - desconto_promo - desconto_manual).quantize(Decimal("0.01"))
    if base < 0:
        base = Decimal("0.00")
    consentimento = possui_consentimento(db, cliente.id)
    conta = obter_ou_criar_conta(db, cliente.id)
    desconto_pontos = calcular_desconto_pontos(
        dados.pontosResgate,
        subtotal,
        conta.saldo_pontos,
        consentimento,
        base,
    )
    total = (base - desconto_pontos).quantize(Decimal("0.01"))

    pedido = Pedido(
        numero=f"TMP-{uuid.uuid4().hex[:12]}",
        unidade_id=unidade.id,
        cliente_id=cliente.id,
        criado_por_id=usuario.id,
        canal_pedido=canal,
        status="AGUARDANDO_PAGAMENTO",
        forma_pagamento=dados.formaPagamento.value,
        subtotal=subtotal,
        desconto_promocao=desconto_promo,
        promocao_id=None if promocao is None else promocao.id,
        desconto_pontos=desconto_pontos,
        pontos_resgatados=dados.pontosResgate,
        pontos_debitados=False,
        pontos_acumulados=0,
        desconto_manual=desconto_manual,
        total=total,
        estoque_baixado=False,
        observacao=dados.observacao,
        created_at=agora(),
        updated_at=agora(),
    )
    db.add(pedido)
    db.flush()
    pedido.numero = f"PED-{pedido.created_at.year}-{pedido.id:06d}"

    for produto, cardapio, quantidade in resolvidos:
        preco = Decimal(cardapio.preco).quantize(Decimal("0.01"))
        pedido.itens.append(
            ItemPedido(
                produto_id=produto.id,
                nome_produto=produto.nome,
                quantidade=quantidade,
                preco_unitario=preco,
                subtotal=(preco * quantidade).quantize(Decimal("0.01")),
            )
        )
        baixar_quantidade(
            db,
            unidade.id,
            produto.id,
            quantidade,
            f"Reserva do pedido {pedido.numero}.",
            usuario.id,
            pedido.id,
        )
    pedido.estoque_baixado = True
    if dados.pontosResgate:
        debitar_pontos(
            db,
            cliente.id,
            dados.pontosResgate,
            pedido.id,
            f"Resgate no pedido {pedido.numero}.",
        )
        pedido.pontos_debitados = True
    registrar(
        db,
        acao="CRIAR_PEDIDO",
        recurso="pedido",
        recurso_id=pedido.id,
        usuario_id=usuario.id,
        unidade_id=unidade.id,
        detalhes={
            "numero": pedido.numero,
            "canalPedido": canal,
            "clienteId": cliente.id,
            "total": str(total),
            "descontoManual": str(desconto_manual),
            "pontosResgatados": dados.pontosResgate,
        },
        ip=ip,
    )
    if desconto_manual > 0:
        registrar(
            db,
            acao="DESCONTO_MANUAL",
            recurso="pedido",
            recurso_id=pedido.id,
            usuario_id=usuario.id,
            unidade_id=unidade.id,
            detalhes={"valor": str(desconto_manual), "numero": pedido.numero},
            ip=ip,
        )
    db.flush()
    return pedido


def listar_pedidos(db, usuario: Usuario, canal: str | None, status: str | None, unidade_id: int | None, page: int, limit: int):
    criterios = []
    if usuario.perfil == "CLIENTE":
        criterios.append(Pedido.cliente_id == usuario.id)
    elif usuario.perfil != "ADMIN":
        criterios.append(Pedido.unidade_id == usuario.unidade_id)
    if canal:
        criterios.append(Pedido.canal_pedido == canal)
    if status:
        criterios.append(Pedido.status == status)
    if unidade_id is not None:
        if usuario.perfil not in {"ADMIN", "CLIENTE"} and unidade_id != usuario.unidade_id:
            raise SemPermissao("Consulta restrita à unidade do colaborador.")
        criterios.append(Pedido.unidade_id == unidade_id)
    page = max(1, page)
    limit = min(100, max(1, limit))
    base = select(Pedido)
    contagem = select(func.count()).select_from(Pedido)
    if criterios:
        base = base.where(*criterios)
        contagem = contagem.where(*criterios)
    total = db.scalar(contagem) or 0
    itens = db.scalars(base.order_by(Pedido.id.desc()).offset((page - 1) * limit).limit(limit)).all()
    return itens, page, limit, total


def obter_pedido(db, pedido_id: int, usuario: Usuario) -> Pedido:
    pedido = db.get(Pedido, pedido_id)
    if pedido is None:
        raise PedidoNaoEncontrado()
    garantir_acesso(pedido, usuario)
    return pedido


def atualizar_status(db, pedido_id: int, status_novo: str, usuario: Usuario, ip: str | None) -> Pedido:
    pedido = obter_pedido(db, pedido_id, usuario)
    if usuario.perfil == "CLIENTE":
        raise SemPermissao("Cliente acompanha o pedido, mas não altera o status de produção.")
    if not pode_transicionar(pedido.status, status_novo):
        raise TransicaoInvalida(f"Não é possível ir de {pedido.status} para {status_novo}.")
    if usuario.perfil not in PAPEIS_POR_STATUS[status_novo]:
        raise SemPermissao("Seu perfil não pode aplicar este status.")
    anterior = pedido.status
    pedido.status = status_novo
    pedido.updated_at = agora()
    registrar(
        db,
        acao="ATUALIZAR_STATUS",
        recurso="pedido",
        recurso_id=pedido.id,
        usuario_id=usuario.id,
        unidade_id=pedido.unidade_id,
        detalhes={"de": anterior, "para": status_novo, "numero": pedido.numero},
        ip=ip,
    )
    return pedido


def cancelar_pedido(db, pedido_id: int, motivo: str, usuario: Usuario, ip: str | None) -> Pedido:
    pedido = obter_pedido(db, pedido_id, usuario)
    if pedido.status in {"ENTREGUE", "CANCELADO"}:
        raise TransicaoInvalida("Pedido entregue ou já cancelado não pode ser cancelado.")
    if usuario.perfil == "COZINHA":
        raise SemPermissao("Cozinha não cancela pedidos.")
    if usuario.perfil == "CLIENTE" and pedido.status not in {"AGUARDANDO_PAGAMENTO", "PAGAMENTO_RECUSADO"}:
        raise SemPermissao("Cliente só cancela pedido que ainda não foi confirmado pela loja.")
    estornar_estoque(db, pedido, usuario.id, f"Cancelamento do pedido {pedido.numero}.")
    estornar_resgate(db, pedido)
    estornar_acumulo(db, pedido)
    pedido.status = "CANCELADO"
    pedido.motivo_cancelamento = motivo
    pedido.updated_at = agora()
    registrar(
        db,
        acao="CANCELAR_PEDIDO",
        recurso="pedido",
        recurso_id=pedido.id,
        usuario_id=usuario.id,
        unidade_id=pedido.unidade_id,
        detalhes={"numero": pedido.numero, "motivo": motivo},
        ip=ip,
    )
    return pedido
