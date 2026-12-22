import re
from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.enums import (
    CanalPedido,
    FormaPagamento,
    Perfil,
    StatusPedido,
    TipoMovimentoEstoque,
    TipoPromocao,
    TipoUnidade,
)


class FinalidadeConsentimento(str, Enum):
    FIDELIDADE = "FIDELIDADE"
    MARKETING = "MARKETING"


def _email(valor: str) -> str:
    valor = valor.strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", valor):
        raise ValueError("E-mail inválido.")
    return valor


def _senha(valor: str) -> str:
    if len(valor) < 8 or not any(caractere.isalpha() for caractere in valor) or not any(caractere.isdigit() for caractere in valor):
        raise ValueError("A senha precisa de 8 caracteres, com letra e número.")
    return valor


class LoginIn(BaseModel):
    email: str
    senha: str

    model_config = ConfigDict(
        json_schema_extra={"example": {"email": "maria.cliente@email.com", "senha": "Cliente@123"}}
    )

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:
        return _email(valor)


class RefreshIn(BaseModel):
    refreshToken: str


class LogoutIn(BaseModel):
    refreshToken: str | None = None


class UsuarioIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    email: str
    senha: str
    telefone: str | None = Field(default=None, max_length=20)
    dataNascimento: date | None = None
    perfil: Perfil | None = None
    unidadeId: int | None = None
    consentimentoFidelidade: bool = False

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:
        return _email(valor)

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, valor: str) -> str:
        return _senha(valor)


class UsuarioPatch(BaseModel):
    nome: str | None = Field(default=None, min_length=3, max_length=120)
    telefone: str | None = Field(default=None, max_length=20)
    ativo: bool | None = None


class ConsentimentoIn(BaseModel):
    finalidade: FinalidadeConsentimento
    concedido: bool


class ItemPedidoIn(BaseModel):
    produtoId: int
    quantidade: int = Field(ge=1, le=50)


class PedidoIn(BaseModel):
    canalPedido: CanalPedido
    unidadeId: int
    clienteId: int | None = None
    itens: list[ItemPedidoIn] = Field(min_length=1)
    formaPagamento: FormaPagamento
    pontosResgate: int = Field(default=0, ge=0)
    descontoManual: Decimal = Field(default=Decimal("0"), ge=0)
    observacao: str | None = Field(default=None, max_length=240)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "canalPedido": "TOTEM",
                "unidadeId": 1,
                "clienteId": 5,
                "itens": [{"produtoId": 1, "quantidade": 2}],
                "formaPagamento": "PIX",
            }
        }
    )


class StatusIn(BaseModel):
    status: StatusPedido


class CancelamentoIn(BaseModel):
    motivo: str = Field(min_length=5, max_length=180)


class PagamentoIn(BaseModel):
    pedidoId: int
    formaPagamento: FormaPagamento | None = None
    simularRecusa: bool = False
    simularFalhaGateway: bool = False
    chaveIdempotencia: str | None = Field(default=None, max_length=80)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"pedidoId": 1, "formaPagamento": "PIX", "simularRecusa": False, "chaveIdempotencia": "pagamento-pedido-1"}
        }
    )


class MovimentoEstoqueIn(BaseModel):
    unidadeId: int
    produtoId: int
    tipo: TipoMovimentoEstoque
    quantidade: int = Field(ge=0, le=10000)
    motivo: str = Field(min_length=3, max_length=180)


class UnidadeIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    cidade: str = Field(min_length=2, max_length=80)
    estado: str = Field(min_length=2, max_length=2)
    regiao: str = Field(min_length=2, max_length=40)
    tipo: TipoUnidade
    endereco: str = Field(min_length=5, max_length=180)


class UnidadePatch(BaseModel):
    endereco: str | None = Field(default=None, min_length=5, max_length=180)
    ativa: bool | None = None


class ProdutoIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    descricao: str = Field(min_length=3, max_length=255)
    categoria: str = Field(min_length=2, max_length=40)
    precoBase: Decimal = Field(gt=0)
    sazonal: bool = False
    temporada: str | None = None
    disponivelDe: date | None = None
    disponivelAte: date | None = None


class PromocaoIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    descricao: str = Field(min_length=3, max_length=255)
    tipo: TipoPromocao
    valor: Decimal = Field(gt=0)
    canal: CanalPedido | None = None
    unidadeId: int | None = None
    segmento: str | None = Field(default=None, max_length=40)
    dataInicio: date | None = None
    dataFim: date | None = None


class SimulacaoIn(BaseModel):
    pontos: int = Field(ge=0)
    subtotal: Decimal = Field(gt=0)
    clienteId: int | None = None


class DetalheErro(BaseModel):
    field: str
    issue: str


class ErroOut(BaseModel):
    error: str
    message: str
    details: list[DetalheErro]
    timestamp: str
    path: str
    requestId: str | None = None


class TokenOut(BaseModel):
    accessToken: str
    refreshToken: str
    tokenType: str
    expiresIn: int
    user: dict


class ItemPedidoOut(BaseModel):
    produtoId: int
    nome: str
    quantidade: int
    precoUnitario: float
    subtotal: float


class PedidoOut(BaseModel):
    id: int
    numero: str
    unidadeId: int
    clienteId: int
    criadoPorId: int
    canalPedido: CanalPedido
    status: StatusPedido
    formaPagamento: FormaPagamento
    itens: list[ItemPedidoOut]
    subtotal: float
    descontoPromocao: float
    promocaoId: int | None = None
    descontoPontos: float
    pontosResgatados: int
    descontoManual: float
    total: float
    ultimoPagamento: str | None = None
    observacao: str | None = None
    motivoCancelamento: str | None = None
    createdAt: str
    updatedAt: str


class PaginaPedidos(BaseModel):
    items: list[PedidoOut]
    page: int
    limit: int
    total: int


class PagamentoOut(BaseModel):
    id: int
    pedidoId: int
    statusPagamento: str
    statusPedido: str
    provedor: str
    valor: float
    formaPagamento: str
    codigoRetorno: str
    mensagem: str
    nsu: str | None = None
    idempotente: bool = False
    payloadRetorno: dict
    createdAt: str


class UsuarioOut(BaseModel):
    id: int
    nome: str
    email: str
    perfil: str
    unidadeId: int | None = None
    ativo: bool
    telefone: str | None = None
    dataNascimento: str | None = None
    consentimentoFidelidade: bool
    createdAt: str


class PaginaUsuarios(BaseModel):
    items: list[UsuarioOut]
    page: int
    limit: int
    total: int


class UnidadeOut(BaseModel):
    id: int
    nome: str
    cidade: str
    estado: str
    regiao: str
    tipo: str
    endereco: str
    ativa: bool


class PaginaUnidades(BaseModel):
    items: list[UnidadeOut]
    page: int
    limit: int
    total: int


class ProdutoOut(BaseModel):
    id: int
    nome: str
    descricao: str
    categoria: str
    precoBase: float
    sazonal: bool
    temporada: str | None = None
    disponivelDe: str | None = None
    disponivelAte: str | None = None
    ativo: bool


class PaginaProdutos(BaseModel):
    items: list[ProdutoOut]
    page: int
    limit: int
    total: int


class CardapioItemOut(BaseModel):
    produtoId: int
    nome: str
    descricao: str
    categoria: str
    preco: float
    sazonal: bool
    temporada: str | None = None
    disponivel: bool
    quantidadeEstoque: int
    motivoIndisponibilidade: str | None = None


class EstoqueOut(BaseModel):
    id: int
    unidadeId: int
    produtoId: int
    produtoNome: str
    quantidade: int
    quantidadeMinima: int
    abaixoDoMinimo: bool


class PaginaEstoque(BaseModel):
    items: list[EstoqueOut]
    page: int
    limit: int
    total: int


class PromocaoOut(BaseModel):
    id: int
    nome: str
    descricao: str
    tipo: str
    valor: float
    canal: str | None = None
    unidadeId: int | None = None
    segmento: str | None = None
    ativa: bool
    dataInicio: str | None = None
    dataFim: str | None = None


class ConsentimentoOut(BaseModel):
    id: int
    finalidade: str
    baseLegal: str
    concedido: bool
    concedidoEm: str
    revogadoEm: str | None = None


class FidelidadeOut(BaseModel):
    clienteId: int
    saldoPontos: int
    consentimentoFidelidade: bool


class ExtratoItemOut(BaseModel):
    id: int
    tipo: str
    pontos: int
    descricao: str
    pedidoId: int | None = None
    createdAt: str


class SimulacaoOut(BaseModel):
    clienteId: int
    pontos: int
    desconto: float
    saldoAtual: int
    saldoApos: int


ERROS = {
    400: {"model": ErroOut},
    401: {"model": ErroOut},
    403: {"model": ErroOut},
    404: {"model": ErroOut},
    409: {"model": ErroOut},
    422: {"model": ErroOut},
    503: {"model": ErroOut},
}
