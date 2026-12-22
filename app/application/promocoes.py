"""Seleção de campanhas vigentes. A regra de desconto em si está no domínio."""

from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.domain.regras import desconto_de_promocao, escolher_melhor_desconto
from app.infrastructure.models import Promocao


def vigente(promocao: Promocao, hoje: date) -> bool:
    if promocao.data_inicio and hoje < promocao.data_inicio:
        return False
    if promocao.data_fim and hoje > promocao.data_fim:
        return False
    return True


def melhor_promocao_de_preco(db, canal: str, unidade_id: int, hoje: date, subtotal: Decimal):
    promocoes = db.scalars(select(Promocao).where(Promocao.ativa.is_(True))).all()
    candidatas = []
    for promocao in promocoes:
        if promocao.tipo not in {"PERCENTUAL", "VALOR_FIXO"}:
            continue
        if not vigente(promocao, hoje):
            continue
        if promocao.canal and promocao.canal != canal:
            continue
        if promocao.unidade_id and promocao.unidade_id != unidade_id:
            continue
        desconto = desconto_de_promocao(promocao.tipo, Decimal(promocao.valor), subtotal)
        candidatas.append((promocao, desconto))
    return escolher_melhor_desconto(candidatas)


def multiplicador_pontos(db, canal: str, unidade_id: int, hoje: date, consentimento: bool) -> int:
    promocoes = db.scalars(
        select(Promocao).where(Promocao.ativa.is_(True), Promocao.tipo == "PONTOS_EXTRA")
    ).all()
    multiplicador = 1
    for promocao in promocoes:
        if not vigente(promocao, hoje):
            continue
        if promocao.canal and promocao.canal != canal:
            continue
        if promocao.unidade_id and promocao.unidade_id != unidade_id:
            continue
        if promocao.segmento == "COM_CONSENTIMENTO" and not consentimento:
            continue
        multiplicador = max(multiplicador, int(Decimal(promocao.valor)))
    return multiplicador
