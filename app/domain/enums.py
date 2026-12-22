from enum import Enum


class Perfil(str, Enum):
    ADMIN = "ADMIN"
    GERENTE = "GERENTE"
    ATENDENTE = "ATENDENTE"
    COZINHA = "COZINHA"
    CLIENTE = "CLIENTE"


class CanalPedido(str, Enum):
    APP = "APP"
    TOTEM = "TOTEM"
    BALCAO = "BALCAO"
    PICKUP = "PICKUP"
    WEB = "WEB"


class StatusPedido(str, Enum):
    AGUARDANDO_PAGAMENTO = "AGUARDANDO_PAGAMENTO"
    PAGAMENTO_RECUSADO = "PAGAMENTO_RECUSADO"
    RECEBIDO = "RECEBIDO"
    EM_PREPARO = "EM_PREPARO"
    PRONTO = "PRONTO"
    ENTREGUE = "ENTREGUE"
    CANCELADO = "CANCELADO"


class FormaPagamento(str, Enum):
    PIX = "PIX"
    CREDITO = "CREDITO"
    DEBITO = "DEBITO"
    VOUCHER = "VOUCHER"
    DINHEIRO = "DINHEIRO"


class TipoUnidade(str, Enum):
    COMPLETA = "COMPLETA"
    REDUZIDA = "REDUZIDA"


class TipoMovimentoEstoque(str, Enum):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    AJUSTE = "AJUSTE"


class TipoPromocao(str, Enum):
    PERCENTUAL = "PERCENTUAL"
    VALOR_FIXO = "VALOR_FIXO"
    PONTOS_EXTRA = "PONTOS_EXTRA"


PERFIS_COLABORADOR = {Perfil.GERENTE.value, Perfil.ATENDENTE.value, Perfil.COZINHA.value}
STATUS_FATURADOS = {
    StatusPedido.RECEBIDO.value,
    StatusPedido.EM_PREPARO.value,
    StatusPedido.PRONTO.value,
    StatusPedido.ENTREGUE.value,
}
