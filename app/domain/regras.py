"""Regras puras do domínio. Não conhecem banco, HTTP nem framework."""

from datetime import date
from decimal import Decimal

from app.domain.enums import StatusPedido
from app.domain.excecoes import (
    ConsentimentoAusente,
    DescontoAcimaDoLimite,
    PontosInvalidos,
    SaldoPontosInsuficiente,
)

TRANSICOES_MANUAIS = {
    StatusPedido.RECEBIDO.value: {StatusPedido.EM_PREPARO.value},
    StatusPedido.EM_PREPARO.value: {StatusPedido.PRONTO.value},
    StatusPedido.PRONTO.value: {StatusPedido.ENTREGUE.value},
}

PAPEIS_POR_STATUS = {
    StatusPedido.EM_PREPARO.value: {"COZINHA", "GERENTE", "ADMIN"},
    StatusPedido.PRONTO.value: {"COZINHA", "GERENTE", "ADMIN"},
    StatusPedido.ENTREGUE.value: {"ATENDENTE", "GERENTE", "ADMIN"},
}

STATUS_QUE_ACEITAM_PAGAMENTO = {
    StatusPedido.AGUARDANDO_PAGAMENTO.value,
    StatusPedido.PAGAMENTO_RECUSADO.value,
}


def fora_de_temporada(sazonal: bool, inicio: date | None, fim: date | None, hoje: date) -> bool:
    if not sazonal:
        return False
    if inicio is None or fim is None:
        return True
    return hoje < inicio or hoje > fim


def pode_transicionar(status_atual: str, status_novo: str) -> bool:
    return status_novo in TRANSICOES_MANUAIS.get(status_atual, set())


def desconto_de_promocao(tipo: str, valor: Decimal, subtotal: Decimal) -> Decimal:
    if subtotal <= 0:
        return Decimal("0.00")
    if tipo == "PERCENTUAL":
        return (subtotal * Decimal(valor) / Decimal("100")).quantize(Decimal("0.01"))
    if tipo == "VALOR_FIXO":
        desconto = Decimal(valor).quantize(Decimal("0.01"))
        return min(desconto, subtotal)
    return Decimal("0.00")


def escolher_melhor_desconto(candidatas: list[tuple[object, Decimal]]) -> tuple[object | None, Decimal]:
    melhor = None
    valor = Decimal("0.00")
    for promocao, desconto in candidatas:
        if desconto > valor:
            melhor = promocao
            valor = desconto
    return melhor, valor


def calcular_desconto_pontos(
    pontos: int,
    subtotal: Decimal,
    saldo: int,
    consentimento: bool,
    teto: Decimal,
) -> Decimal:
    if pontos == 0:
        return Decimal("0.00")
    if pontos < 0 or pontos % 10 != 0:
        raise PontosInvalidos()
    if not consentimento:
        raise ConsentimentoAusente()
    if pontos > saldo:
        raise SaldoPontosInsuficiente(saldo)
    desconto = (Decimal(pontos) / Decimal("10")).quantize(Decimal("0.01"))
    maximo = min((subtotal * Decimal("0.50")).quantize(Decimal("0.01")), teto)
    if desconto > maximo:
        raise DescontoAcimaDoLimite(
            f"O resgate não pode passar de R$ {maximo} nesta compra (teto de 50% do subtotal)."
        )
    return desconto


def pontos_da_compra(total: Decimal, consentimento: bool, multiplicador: int) -> int:
    if not consentimento or total <= 0:
        return 0
    return int(total) * max(multiplicador, 1)


def limite_desconto_manual(subtotal: Decimal) -> Decimal:
    return (subtotal * Decimal("0.20")).quantize(Decimal("0.01"))
