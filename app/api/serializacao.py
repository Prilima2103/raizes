import json
from decimal import Decimal

from app.core.tempo import iso


def dinheiro(valor) -> float:
    if valor is None:
        return 0.0
    return float(Decimal(str(valor)).quantize(Decimal("0.01")))


def pagina(items: list, page: int, limit: int, total: int) -> dict:
    return {"items": items, "page": page, "limit": limit, "total": total}


def _json(texto: str | None) -> dict:
    if not texto:
        return {}
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        return {}


def serializar_pedido(pedido) -> dict:
    ultimo = None
    if pedido.pagamentos:
        ultimo = max(pedido.pagamentos, key=lambda pagamento: pagamento.id).status
    return {
        "id": pedido.id,
        "numero": pedido.numero,
        "unidadeId": pedido.unidade_id,
        "clienteId": pedido.cliente_id,
        "criadoPorId": pedido.criado_por_id,
        "canalPedido": pedido.canal_pedido,
        "status": pedido.status,
        "formaPagamento": pedido.forma_pagamento,
        "itens": [
            {
                "produtoId": item.produto_id,
                "nome": item.nome_produto,
                "quantidade": item.quantidade,
                "precoUnitario": dinheiro(item.preco_unitario),
                "subtotal": dinheiro(item.subtotal),
            }
            for item in pedido.itens
        ],
        "subtotal": dinheiro(pedido.subtotal),
        "descontoPromocao": dinheiro(pedido.desconto_promocao),
        "promocaoId": pedido.promocao_id,
        "descontoPontos": dinheiro(pedido.desconto_pontos),
        "pontosResgatados": pedido.pontos_resgatados,
        "descontoManual": dinheiro(pedido.desconto_manual),
        "total": dinheiro(pedido.total),
        "ultimoPagamento": ultimo,
        "observacao": pedido.observacao,
        "motivoCancelamento": pedido.motivo_cancelamento,
        "createdAt": iso(pedido.created_at),
        "updatedAt": iso(pedido.updated_at),
    }


def serializar_pagamento(pagamento, pedido, idempotente: bool = False) -> dict:
    return {
        "id": pagamento.id,
        "pedidoId": pagamento.pedido_id,
        "statusPagamento": pagamento.status,
        "statusPedido": pedido.status,
        "provedor": pagamento.provedor,
        "valor": dinheiro(pagamento.valor),
        "formaPagamento": pagamento.forma_pagamento,
        "codigoRetorno": pagamento.codigo_retorno,
        "mensagem": pagamento.mensagem,
        "nsu": pagamento.nsu,
        "idempotente": idempotente,
        "payloadRetorno": _json(pagamento.payload_retorno),
        "createdAt": iso(pagamento.created_at),
    }


def serializar_estoque(estoque) -> dict:
    nome = estoque.produto.nome if estoque.produto is not None else ""
    return {
        "id": estoque.id,
        "unidadeId": estoque.unidade_id,
        "produtoId": estoque.produto_id,
        "produtoNome": nome,
        "quantidade": estoque.quantidade,
        "quantidadeMinima": estoque.quantidade_minima,
        "abaixoDoMinimo": estoque.quantidade <= estoque.quantidade_minima,
    }


def serializar_consentimento(consentimento) -> dict:
    return {
        "id": consentimento.id,
        "finalidade": consentimento.finalidade,
        "baseLegal": consentimento.base_legal,
        "concedido": consentimento.concedido,
        "concedidoEm": iso(consentimento.concedido_em),
        "revogadoEm": iso(consentimento.revogado_em),
    }


def serializar_extrato(movimento) -> dict:
    return {
        "id": movimento.id,
        "tipo": movimento.tipo,
        "pontos": movimento.pontos,
        "descricao": movimento.descricao,
        "pedidoId": movimento.pedido_id,
        "createdAt": iso(movimento.created_at),
    }
