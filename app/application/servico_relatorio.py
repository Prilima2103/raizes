from collections import defaultdict
from decimal import Decimal

from sqlalchemy import select

from app.domain.enums import STATUS_FATURADOS
from app.domain.excecoes import SemPermissao
from app.infrastructure.models import Pedido, Produto, Unidade


def _dinheiro(valor: Decimal) -> float:
    return float(Decimal(valor).quantize(Decimal("0.01")))


def relatorio_vendas(db, usuario) -> dict:
    if usuario.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao("Relatório consolidado é restrito à gerência e à matriz.")
    consulta = select(Pedido).where(Pedido.status.in_(STATUS_FATURADOS))
    if usuario.perfil == "GERENTE":
        consulta = consulta.where(Pedido.unidade_id == usuario.unidade_id)
    pedidos = db.scalars(consulta).all()
    por_unidade = defaultdict(lambda: {"pedidos": 0, "total": Decimal("0.00")})
    por_canal = defaultdict(lambda: {"pedidos": 0, "total": Decimal("0.00")})
    por_produto = defaultdict(lambda: {"quantidade": 0, "total": Decimal("0.00")})
    geral = Decimal("0.00")
    for pedido in pedidos:
        geral += Decimal(pedido.total)
        por_unidade[pedido.unidade_id]["pedidos"] += 1
        por_unidade[pedido.unidade_id]["total"] += Decimal(pedido.total)
        por_canal[pedido.canal_pedido]["pedidos"] += 1
        por_canal[pedido.canal_pedido]["total"] += Decimal(pedido.total)
        for item in pedido.itens:
            por_produto[item.produto_id]["quantidade"] += item.quantidade
            por_produto[item.produto_id]["total"] += Decimal(item.subtotal)
            por_produto[item.produto_id]["nome"] = item.nome_produto
    unidades = {unidade.id: unidade.nome for unidade in db.scalars(select(Unidade)).all()}
    return {
        "quantidadePedidos": len(pedidos),
        "totalGeral": _dinheiro(geral),
        "porUnidade": [
            {
                "unidadeId": unidade_id,
                "nome": unidades.get(unidade_id, ""),
                "pedidos": dados["pedidos"],
                "total": _dinheiro(dados["total"]),
            }
            for unidade_id, dados in sorted(por_unidade.items())
        ],
        "porCanal": [
            {"canalPedido": canal, "pedidos": dados["pedidos"], "total": _dinheiro(dados["total"])}
            for canal, dados in sorted(por_canal.items())
        ],
        "produtosMaisVendidos": [
            {
                "produtoId": produto_id,
                "nome": dados.get("nome") or "",
                "quantidade": dados["quantidade"],
                "total": _dinheiro(dados["total"]),
            }
            for produto_id, dados in sorted(por_produto.items(), key=lambda par: par[1]["quantidade"], reverse=True)
        ],
    }
