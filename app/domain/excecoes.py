class ErroRegra(Exception):
    """Erro de negócio ou de acesso. O status HTTP fica na camada de API."""

    codigo = "REGRA_NEGOCIO"

    def __init__(self, mensagem: str, detalhes: list | None = None):
        self.mensagem = mensagem
        self.detalhes = detalhes or []
        super().__init__(mensagem)


class NaoAutenticado(ErroRegra):
    codigo = "NAO_AUTENTICADO"

    def __init__(self, mensagem: str = "Token de acesso ausente."):
        super().__init__(mensagem)


class TokenInvalido(ErroRegra):
    codigo = "TOKEN_INVALIDO"

    def __init__(self, mensagem: str = "Token inválido."):
        super().__init__(mensagem)


class TokenExpirado(ErroRegra):
    codigo = "TOKEN_EXPIRADO"

    def __init__(self, mensagem: str = "Token expirado."):
        super().__init__(mensagem)


class CredenciaisInvalidas(ErroRegra):
    codigo = "CREDENCIAIS_INVALIDAS"

    def __init__(self):
        super().__init__("E-mail ou senha inválidos.")


class SemPermissao(ErroRegra):
    codigo = "SEM_PERMISSAO"

    def __init__(self, mensagem: str = "Perfil sem permissão para esta operação."):
        super().__init__(mensagem)


class DadosInvalidos(ErroRegra):
    codigo = "DADOS_INVALIDOS"

    def __init__(self, mensagem: str, detalhes: list | None = None):
        super().__init__(mensagem, detalhes)


class NaoEncontrado(ErroRegra):
    codigo = "NAO_ENCONTRADO"


class UnidadeNaoEncontrada(NaoEncontrado):
    codigo = "UNIDADE_NAO_ENCONTRADA"

    def __init__(self):
        super().__init__("Unidade não encontrada.")


class ProdutoNaoEncontrado(NaoEncontrado):
    codigo = "PRODUTO_NAO_ENCONTRADO"

    def __init__(self, produto_id: int):
        super().__init__(
            "Produto não encontrado.",
            [{"field": "produtoId", "issue": f"Não existe produto {produto_id}."}],
        )


class ProdutoIndisponivelNaUnidade(NaoEncontrado):
    codigo = "PRODUTO_INDISPONIVEL_NA_UNIDADE"

    def __init__(self, produto_id: int, unidade_id: int):
        super().__init__(
            "Produto não faz parte do cardápio desta unidade.",
            [{"field": "produtoId", "issue": f"Produto {produto_id} ausente na unidade {unidade_id}."}],
        )


class PedidoNaoEncontrado(NaoEncontrado):
    codigo = "PEDIDO_NAO_ENCONTRADO"

    def __init__(self):
        super().__init__("Pedido não encontrado.")


class PagamentoNaoEncontrado(NaoEncontrado):
    codigo = "PAGAMENTO_NAO_ENCONTRADO"

    def __init__(self):
        super().__init__("Pagamento não encontrado.")


class UsuarioNaoEncontrado(NaoEncontrado):
    codigo = "USUARIO_NAO_ENCONTRADO"

    def __init__(self):
        super().__init__("Usuário não encontrado.")


class ClienteNaoEncontrado(NaoEncontrado):
    codigo = "CLIENTE_NAO_ENCONTRADO"

    def __init__(self):
        super().__init__("Cliente não encontrado.")


class EstoqueInsuficiente(ErroRegra):
    codigo = "ESTOQUE_INSUFICIENTE"

    def __init__(self, detalhes: list):
        super().__init__("Não há quantidade suficiente para um ou mais itens.", detalhes)


class ProdutoForaDeTemporada(ErroRegra):
    codigo = "PRODUTO_FORA_DE_TEMPORADA"

    def __init__(self, nome: str):
        super().__init__(
            "Produto disponível apenas na temporada cadastrada.",
            [{"field": "produtoId", "issue": f"{nome} está fora da temporada."}],
        )


class TransicaoInvalida(ErroRegra):
    codigo = "TRANSICAO_INVALIDA"

    def __init__(self, mensagem: str):
        super().__init__(mensagem)


class ConsentimentoAusente(ErroRegra):
    codigo = "CONSENTIMENTO_AUSENTE"

    def __init__(self):
        super().__init__("O cliente não autorizou o tratamento de dados para fidelidade.")


class SaldoPontosInsuficiente(ErroRegra):
    codigo = "SALDO_PONTOS_INSUFICIENTE"

    def __init__(self, saldo: int):
        super().__init__(
            "Saldo de pontos insuficiente.",
            [{"field": "pontosResgate", "issue": f"Saldo disponível: {saldo}."}],
        )


class PontosInvalidos(ErroRegra):
    codigo = "PONTOS_INVALIDOS"

    def __init__(self):
        super().__init__(
            "O resgate precisa ser um múltiplo de 10 pontos.",
            [{"field": "pontosResgate", "issue": "Use múltiplos de 10. Cada 10 pontos valem R$ 1,00."}],
        )


class DescontoAcimaDoLimite(ErroRegra):
    codigo = "DESCONTO_ACIMA_DO_LIMITE"

    def __init__(self, mensagem: str):
        super().__init__(mensagem)


class PagamentoNaoPermitido(ErroRegra):
    codigo = "PAGAMENTO_NAO_PERMITIDO"

    def __init__(self, mensagem: str = "Este pedido não aceita novo pagamento."):
        super().__init__(mensagem)


class EmailJaCadastrado(ErroRegra):
    codigo = "EMAIL_JA_CADASTRADO"

    def __init__(self):
        super().__init__("Já existe um usuário com este e-mail.")


class EstoqueNaoEncontrado(NaoEncontrado):
    codigo = "ESTOQUE_NAO_ENCONTRADO"

    def __init__(self):
        super().__init__("Não há saldo de estoque para este produto na unidade.")
