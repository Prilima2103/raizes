"""Gateway simulado. Não recebe dados de cartão: só valor, pedido e forma."""

import json
from decimal import Decimal

from app.domain.gateway import ResultadoGateway


class GatewayMock:
    provedor = "MOCK_GATEWAY"

    def processar(
        self,
        pedido_id: int,
        valor: Decimal,
        forma: str,
        simular_recusa: bool,
    ) -> ResultadoGateway:
        envio = {
            "pedidoId": pedido_id,
            "valor": float(Decimal(valor).quantize(Decimal("0.01"))),
            "formaPagamento": forma,
            "provedor": self.provedor,
        }
        if simular_recusa:
            retorno = {"codigo": "51", "status": "RECUSADO", "mensagem": "Recusado pelo emissor."}
            return ResultadoGateway(
                "RECUSADO",
                "51",
                "Pagamento recusado pelo gateway simulado.",
                None,
                envio,
                retorno,
            )
        if Decimal(valor) <= 0:
            retorno = {"codigo": "13", "status": "RECUSADO", "mensagem": "Valor inválido."}
            return ResultadoGateway(
                "RECUSADO",
                "13",
                "Valor inválido para pagamento.",
                None,
                envio,
                retorno,
            )
        nsu = f"MOCK{pedido_id:06d}"
        retorno = {"codigo": "00", "status": "APROVADO", "nsu": nsu}
        return ResultadoGateway(
            "APROVADO",
            "00",
            "Pagamento aprovado pelo gateway simulado.",
            nsu,
            envio,
            retorno,
        )


def para_json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)
