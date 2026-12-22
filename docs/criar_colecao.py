"""Gera a coleção Postman do fluxo de correção."""

import json
from pathlib import Path

BASE = "{{baseUrl}}"


def pedido(nome, evento, metodo, caminho, corpo=None, token=None):
    cabecalhos = [{"key": "Content-Type", "value": "application/json"}]
    if token:
        cabecalhos.append({"key": "Authorization", "value": f"Bearer {{{{{token}}}}}"})
    item = {
        "name": nome,
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": evento}}],
        "request": {
            "method": metodo,
            "header": cabecalhos,
            "url": BASE + caminho,
        },
    }
    if corpo is not None:
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(corpo, ensure_ascii=False, indent=2)}
    return item


def status(codigo, extra=""):
    linhas = [f"pm.test('HTTP {codigo}', () => pm.response.to.have.status({codigo}));"]
    if extra:
        linhas.append(extra)
    return linhas


colecao = {
    "info": {
        "name": "Raízes do Nordeste API",
        "description": "Fluxo da trilha de Back-end. Rode a coleção de cima para baixo com a API em http://127.0.0.1:8000.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "variable": [
        {"key": "baseUrl", "value": "http://127.0.0.1:8000"},
        {"key": "tokenCliente", "value": ""},
        {"key": "tokenAdmin", "value": ""},
        {"key": "tokenGerente", "value": ""},
        {"key": "tokenCozinha", "value": ""},
        {"key": "tokenAtendente", "value": ""},
        {"key": "pedidoId", "value": ""},
        {"key": "pedidoRecusa", "value": ""},
        {"key": "pedidoFalha", "value": ""},
        {"key": "pagamentoId", "value": ""},
    ],
    "item": [
        {
            "name": "01 Auth",
            "item": [
                pedido(
                    "T01 Login cliente",
                    status(200, "pm.collectionVariables.set('tokenCliente', pm.response.json().accessToken);"),
                    "POST",
                    "/auth/login",
                    {"email": "maria.cliente@email.com", "senha": "Cliente@123"},
                ),
                pedido(
                    "Login admin",
                    status(200, "pm.collectionVariables.set('tokenAdmin', pm.response.json().accessToken);"),
                    "POST",
                    "/auth/login",
                    {"email": "admin@raizesdonordeste.com.br", "senha": "Admin@123"},
                ),
                pedido(
                    "Login gerente",
                    status(200, "pm.collectionVariables.set('tokenGerente', pm.response.json().accessToken);"),
                    "POST",
                    "/auth/login",
                    {"email": "gerente.recife@raizesdonordeste.com.br", "senha": "Gerente@123"},
                ),
                pedido(
                    "Login cozinha",
                    status(200, "pm.collectionVariables.set('tokenCozinha', pm.response.json().accessToken);"),
                    "POST",
                    "/auth/login",
                    {"email": "cozinha.recife@raizesdonordeste.com.br", "senha": "Cozinha@123"},
                ),
                pedido(
                    "Login atendente",
                    status(200, "pm.collectionVariables.set('tokenAtendente', pm.response.json().accessToken);"),
                    "POST",
                    "/auth/login",
                    {"email": "atendente.recife@raizesdonordeste.com.br", "senha": "Atendente@123"},
                ),
                pedido(
                    "T18 Login com senha inválida",
                    status(401, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('CREDENCIAIS_INVALIDAS'));"),
                    "POST",
                    "/auth/login",
                    {"email": "maria.cliente@email.com", "senha": "errada123"},
                ),
                pedido("Perfil autenticado", status(200), "GET", "/auth/me", token="tokenCliente"),
                pedido(
                    "T02 Listar pedidos sem token",
                    status(401, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('NAO_AUTENTICADO'));"),
                    "GET",
                    "/pedidos",
                ),
            ],
        },
        {
            "name": "02 Fluxo critico",
            "item": [
                pedido("Cardápio de Recife", status(200), "GET", "/unidades/1/cardapio"),
                pedido(
                    "T06 Criar pedido no totem",
                    status(
                        201,
                        "const json = pm.response.json();\npm.collectionVariables.set('pedidoId', json.id);\npm.test('canal', () => pm.expect(json.canalPedido).to.eql('TOTEM'));\npm.test('total', () => pm.expect(json.total).to.eql(36));",
                    ),
                    "POST",
                    "/pedidos",
                    {
                        "canalPedido": "TOTEM",
                        "unidadeId": 1,
                        "itens": [{"produtoId": 1, "quantidade": 2}],
                        "formaPagamento": "PIX",
                    },
                    token="tokenCliente",
                ),
                pedido(
                    "T11 Filtrar pedidos do totem",
                    status(200, "pm.test('somente totem', () => pm.response.json().items.forEach(item => pm.expect(item.canalPedido).to.eql('TOTEM')));"),
                    "GET",
                    "/pedidos?canalPedido=TOTEM&page=1&limit=10",
                    token="tokenCliente",
                ),
                pedido(
                    "T09 Pagamento mock aprovado",
                    status(
                        200,
                        "const json = pm.response.json();\npm.collectionVariables.set('pagamentoId', json.id);\npm.test('aprovado', () => pm.expect(json.statusPagamento).to.eql('APROVADO'));\npm.test('pedido', () => pm.expect(json.statusPedido).to.eql('RECEBIDO'));",
                    ),
                    "POST",
                    "/pagamentos/mock",
                    {"pedidoId": "{{pedidoId}}", "chaveIdempotencia": "postman-aprovado-{{pedidoId}}"},
                    token="tokenCliente",
                ),
                pedido(
                    "Idempotência do mesmo pagamento",
                    status(200, "pm.test('repete', () => pm.expect(pm.response.json().idempotente).to.eql(true));"),
                    "POST",
                    "/pagamentos/mock",
                    {"pedidoId": "{{pedidoId}}", "chaveIdempotencia": "postman-aprovado-{{pedidoId}}"},
                    token="tokenCliente",
                ),
                pedido(
                    "Cliente não muda status de produção",
                    status(403),
                    "PATCH",
                    "/pedidos/{{pedidoId}}/status",
                    {"status": "EM_PREPARO"},
                    token="tokenCliente",
                ),
                pedido(
                    "T13 Cozinha inicia o preparo",
                    status(200, "pm.test('preparo', () => pm.expect(pm.response.json().status).to.eql('EM_PREPARO'));"),
                    "PATCH",
                    "/pedidos/{{pedidoId}}/status",
                    {"status": "EM_PREPARO"},
                    token="tokenCozinha",
                ),
                pedido(
                    "Cozinha marca como pronto",
                    status(200, "pm.test('pronto', () => pm.expect(pm.response.json().status).to.eql('PRONTO'));"),
                    "PATCH",
                    "/pedidos/{{pedidoId}}/status",
                    {"status": "PRONTO"},
                    token="tokenCozinha",
                ),
                pedido(
                    "Atendente entrega o pedido",
                    status(200, "pm.test('entregue', () => pm.expect(pm.response.json().status).to.eql('ENTREGUE'));"),
                    "PATCH",
                    "/pedidos/{{pedidoId}}/status",
                    {"status": "ENTREGUE"},
                    token="tokenAtendente",
                ),
            ],
        },
        {
            "name": "03 Erros e regras",
            "item": [
                pedido(
                    "T04 Canal ausente",
                    status(422, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('DADOS_INVALIDOS'));"),
                    "POST",
                    "/pedidos",
                    {"unidadeId": 1, "itens": [{"produtoId": 1, "quantidade": 1}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "T05 Quantidade inválida",
                    status(422),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "TOTEM", "unidadeId": 1, "itens": [{"produtoId": 1, "quantidade": 0}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "T07 Produto fora do cardápio da unidade",
                    status(404, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('PRODUTO_INDISPONIVEL_NA_UNIDADE'));"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "BALCAO", "unidadeId": 2, "itens": [{"produtoId": 6, "quantidade": 1}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "T08 Estoque insuficiente",
                    status(409, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('ESTOQUE_INSUFICIENTE'));"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "TOTEM", "unidadeId": 2, "itens": [{"produtoId": 3, "quantidade": 5}], "formaPagamento": "DINHEIRO"},
                    token="tokenCliente",
                ),
                pedido(
                    "T15 Canjica fora da temporada",
                    status(409, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('PRODUTO_FORA_DE_TEMPORADA'));"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "APP", "unidadeId": 1, "itens": [{"produtoId": 6, "quantidade": 1}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "T16 Promoção de 10% no aplicativo",
                    status(201, "pm.test('desconto', () => pm.expect(pm.response.json().descontoPromocao).to.eql(3.6));"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "APP", "unidadeId": 1, "itens": [{"produtoId": 1, "quantidade": 2}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "Criar pedido para recusa",
                    status(201, "pm.collectionVariables.set('pedidoRecusa', pm.response.json().id);"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "WEB", "unidadeId": 1, "itens": [{"produtoId": 5, "quantidade": 2}], "formaPagamento": "CREDITO"},
                    token="tokenCliente",
                ),
                pedido(
                    "T10 Pagamento mock recusado",
                    status(
                        200,
                        "const json = pm.response.json();\npm.test('recusado', () => pm.expect(json.statusPagamento).to.eql('RECUSADO'));\npm.test('pedido', () => pm.expect(json.statusPedido).to.eql('PAGAMENTO_RECUSADO'));",
                    ),
                    "POST",
                    "/pagamentos/mock",
                    {"pedidoId": "{{pedidoRecusa}}", "simularRecusa": True, "chaveIdempotencia": "postman-recusa-{{pedidoRecusa}}"},
                    token="tokenCliente",
                ),
                pedido(
                    "Criar pedido para falha do gateway",
                    status(201, "pm.collectionVariables.set('pedidoFalha', pm.response.json().id);"),
                    "POST",
                    "/pedidos",
                    {"canalPedido": "PICKUP", "unidadeId": 1, "itens": [{"produtoId": 2, "quantidade": 1}], "formaPagamento": "PIX"},
                    token="tokenCliente",
                ),
                pedido(
                    "T12 Gateway sem resposta",
                    status(503, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('FALHA_GATEWAY'));"),
                    "POST",
                    "/pagamentos/mock",
                    {"pedidoId": "{{pedidoFalha}}", "simularFalhaGateway": True, "chaveIdempotencia": "postman-falha-{{pedidoFalha}}"},
                    token="tokenCliente",
                ),
                pedido(
                    "T03 Cliente não lê auditoria",
                    status(403, "pm.test('codigo', () => pm.expect(pm.response.json().error).to.eql('SEM_PERMISSAO'));"),
                    "GET",
                    "/auditoria",
                    token="tokenCliente",
                ),
                pedido(
                    "Cliente não movimenta estoque",
                    status(403),
                    "POST",
                    "/estoque/movimentos",
                    {"unidadeId": 1, "produtoId": 4, "tipo": "ENTRADA", "quantidade": 2, "motivo": "Tentativa do cliente"},
                    token="tokenCliente",
                ),
                pedido(
                    "T17 Gerente dá entrada no estoque",
                    status(200),
                    "POST",
                    "/estoque/movimentos",
                    {"unidadeId": 1, "produtoId": 4, "tipo": "ENTRADA", "quantidade": 4, "motivo": "Reposicao da manha"},
                    token="tokenGerente",
                ),
                pedido(
                    "T14 Auditoria de criação de pedido",
                    status(200, "pm.test('ha registro', () => pm.expect(pm.response.json().total).to.be.above(0));"),
                    "GET",
                    "/auditoria?acao=CRIAR_PEDIDO&page=1&limit=10",
                    token="tokenAdmin",
                ),
                pedido(
                    "T19 Simular resgate da Maria",
                    status(200, "pm.test('desconto', () => pm.expect(pm.response.json().desconto).to.eql(10));"),
                    "POST",
                    "/fidelidade/simular",
                    {"pontos": 100, "subtotal": 36},
                    token="tokenCliente",
                ),
            ],
        },
    ],
}

destino = Path(__file__).resolve().parents[1] / "postman" / "Raizes_do_Nordeste.postman_collection.json"
destino.parent.mkdir(exist_ok=True)
destino.write_text(json.dumps(colecao, ensure_ascii=False, indent=2), encoding="utf-8")
print(destino)
