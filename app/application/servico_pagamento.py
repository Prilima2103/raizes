import uuid
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select

from app.application.auditoria import registrar
from app.application.servico_fidelidade import creditar_compra, estornar_resgate
from app.application.servico_pedido import estornar_estoque, garantir_acesso, reservar_itens_existentes
from app.core.tempo import agora
from app.domain.regras import STATUS_QUE_ACEITAM_PAGAMENTO
from app.domain.excecoes import (
    DadosInvalidos,
    PagamentoNaoEncontrado,
    PagamentoNaoPermitido,
    PedidoNaoEncontrado,
    SemPermissao,
)
from app.infrastructure.gateway_mock import GatewayMock, para_json
from app.infrastructure.models import Pagamento, Pedido


@dataclass
class ResultadoPagamento:
    status_http: int
    pagamento: Pagamento
    pedido: Pedido
    idempotente: bool


def _status_http(pagamento: Pagamento) -> int:
    if pagamento.status == "FALHA_COMUNICACAO":
        return 503
    return 200


def _gravar(db, pedido: Pedido, forma: str, status: str, codigo: str, mensagem: str, nsu: str | None, chave: str, envio: dict, retorno: dict) -> Pagamento:
    pagamento = Pagamento(
        pedido_id=pedido.id,
        provedor="MOCK_GATEWAY",
        status=status,
        valor=pedido.total,
        forma_pagamento=forma,
        codigo_retorno=codigo,
        mensagem=mensagem,
        nsu=nsu,
        chave_idempotencia=chave,
        payload_envio=para_json(envio),
        payload_retorno=para_json(retorno),
        created_at=agora(),
    )
    db.add(pagamento)
    db.flush()
    return pagamento


def processar_pagamento(db, dados, usuario, ip: str | None) -> ResultadoPagamento:
    if dados.simularRecusa and dados.simularFalhaGateway:
        raise DadosInvalidos(
            "Escolha apenas uma simulação de pagamento.",
            [{"field": "simularRecusa", "issue": "Não combine com simularFalhaGateway."}],
        )
    chave = (dados.chaveIdempotencia or "").strip() or str(uuid.uuid4())
    existente = db.scalar(select(Pagamento).where(Pagamento.chave_idempotencia == chave))
    if existente is not None:
        return ResultadoPagamento(_status_http(existente), existente, existente.pedido, True)

    pedido = db.get(Pedido, dados.pedidoId)
    if pedido is None:
        raise PedidoNaoEncontrado()
    garantir_acesso(pedido, usuario)
    if usuario.perfil == "COZINHA":
        raise SemPermissao("Cozinha não registra pagamento.")
    if pedido.status not in STATUS_QUE_ACEITAM_PAGAMENTO:
        raise PagamentoNaoPermitido()
    if pedido.status == "PAGAMENTO_RECUSADO":
        reservar_itens_existentes(db, pedido, usuario.id)

    forma = dados.formaPagamento.value if dados.formaPagamento else pedido.forma_pagamento
    if dados.simularFalhaGateway:
        pagamento = _gravar(
            db,
            pedido,
            forma,
            "FALHA_COMUNICACAO",
            "96",
            "Sem resposta do gateway simulado. O pedido continua aguardando pagamento.",
            None,
            chave,
            {"pedidoId": pedido.id, "valor": str(pedido.total), "formaPagamento": forma},
            {"codigo": "96", "status": "FALHA_COMUNICACAO"},
        )
        registrar(
            db,
            acao="FALHA_GATEWAY",
            recurso="pagamento",
            recurso_id=pagamento.id,
            usuario_id=usuario.id,
            unidade_id=pedido.unidade_id,
            detalhes={"pedidoId": pedido.id, "numero": pedido.numero},
            ip=ip,
        )
        return ResultadoPagamento(503, pagamento, pedido, False)

    resultado = GatewayMock().processar(pedido.id, pedido.total, forma, dados.simularRecusa)
    pagamento = _gravar(
        db,
        pedido,
        forma,
        resultado.status,
        resultado.codigo,
        resultado.mensagem,
        resultado.nsu,
        chave,
        resultado.payload_envio,
        resultado.payload_retorno,
    )
    if resultado.status == "APROVADO":
        pedido.status = "RECEBIDO"
        creditar_compra(db, pedido, date.today())
        acao = "PAGAMENTO_APROVADO"
    else:
        estornar_estoque(db, pedido, usuario.id, f"Estorno por pagamento recusado do pedido {pedido.numero}.")
        estornar_resgate(db, pedido)
        pedido.status = "PAGAMENTO_RECUSADO"
        acao = "PAGAMENTO_RECUSADO"
    pedido.forma_pagamento = forma
    pedido.updated_at = agora()
    registrar(
        db,
        acao=acao,
        recurso="pagamento",
        recurso_id=pagamento.id,
        usuario_id=usuario.id,
        unidade_id=pedido.unidade_id,
        detalhes={
            "pedidoId": pedido.id,
            "numero": pedido.numero,
            "status": resultado.status,
            "codigo": resultado.codigo,
            "nsu": resultado.nsu,
        },
        ip=ip,
    )
    db.flush()
    return ResultadoPagamento(200, pagamento, pedido, False)


def obter_pagamento(db, pagamento_id: int, usuario):
    pagamento = db.get(Pagamento, pagamento_id)
    if pagamento is None:
        raise PagamentoNaoEncontrado()
    garantir_acesso(pagamento.pedido, usuario)
    if usuario.perfil == "COZINHA":
        raise SemPermissao("Cozinha não consulta o pagamento.")
    return pagamento


def listar_do_pedido(db, pedido_id: int, usuario):
    from app.application.servico_pedido import obter_pedido

    pedido = obter_pedido(db, pedido_id, usuario)
    if usuario.perfil == "COZINHA":
        raise SemPermissao("Cozinha não consulta o pagamento.")
    return sorted(pedido.pagamentos, key=lambda item: item.id)
