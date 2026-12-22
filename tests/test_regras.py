from datetime import date
from decimal import Decimal

from app.domain.regras import (
    calcular_desconto_pontos,
    desconto_de_promocao,
    fora_de_temporada,
    pode_transicionar,
    pontos_da_compra,
)
from app.domain.excecoes import ConsentimentoAusente, PontosInvalidos


def test_temporada_junina_fica_fechada_em_novembro():
    assert fora_de_temporada(True, date(2026, 6, 1), date(2026, 7, 31), date(2026, 11, 11)) is True
    assert fora_de_temporada(True, date(2026, 6, 1), date(2026, 7, 31), date(2026, 6, 15)) is False
    assert fora_de_temporada(False, None, None, date(2026, 11, 11)) is False


def test_transicao_de_status_segue_a_cozinha():
    assert pode_transicionar("RECEBIDO", "EM_PREPARO") is True
    assert pode_transicionar("AGUARDANDO_PAGAMENTO", "EM_PREPARO") is False
    assert pode_transicionar("ENTREGUE", "CANCELADO") is False


def test_desconto_percentual_e_resgate():
    assert desconto_de_promocao("PERCENTUAL", Decimal("10"), Decimal("36.00")) == Decimal("3.60")
    desconto = calcular_desconto_pontos(100, Decimal("36.00"), 200, True, Decimal("36.00"))
    assert desconto == Decimal("10.00")


def test_resgate_exige_consentimento_e_multiplo_de_dez():
    try:
        calcular_desconto_pontos(10, Decimal("36.00"), 200, False, Decimal("36.00"))
        raise AssertionError("deveria exigir consentimento")
    except ConsentimentoAusente:
        pass
    try:
        calcular_desconto_pontos(15, Decimal("36.00"), 200, True, Decimal("36.00"))
        raise AssertionError("deveria recusar ponto fora do múltiplo")
    except PontosInvalidos:
        pass


def test_pontos_dobram_somente_com_consentimento():
    assert pontos_da_compra(Decimal("32.40"), True, 2) == 64
    assert pontos_da_compra(Decimal("32.40"), False, 2) == 0
