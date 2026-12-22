from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


@dataclass
class ResultadoGateway:
    status: str
    codigo: str
    mensagem: str
    nsu: str | None
    payload_envio: dict
    payload_retorno: dict


class PortaPagamento(Protocol):
    """Contrato do serviço externo. O domínio não sabe qual provedor responde."""

    def processar(
        self,
        pedido_id: int,
        valor: Decimal,
        forma: str,
        simular_recusa: bool,
    ) -> ResultadoGateway: ...
