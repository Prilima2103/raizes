from tests.conftest import auth, bearer


def erro(resposta, status, codigo):
    assert resposta.status_code == status, resposta.text
    corpo = resposta.json()
    assert corpo["error"] == codigo
    for campo in ("message", "details", "timestamp", "path", "requestId"):
        assert campo in corpo
    return corpo


def catalogo(client):
    unidades = client.get("/unidades", params={"limit": 20}).json()["items"]
    produtos = client.get("/produtos", params={"limit": 20}).json()["items"]
    return (
        {item["cidade"]: item["id"] for item in unidades},
        {item["nome"]: item["id"] for item in produtos},
    )


def pedido(client, token, cidade, produto, quantidade=2, canal="TOTEM", **extra):
    cidades, produtos = catalogo(client)
    corpo = {
        "canalPedido": canal,
        "unidadeId": cidades[cidade],
        "itens": [{"produtoId": produtos[produto], "quantidade": quantidade}],
        "formaPagamento": "PIX",
    }
    corpo.update(extra)
    return client.post("/pedidos", json=corpo, headers=bearer(token))


def test_t01_login_valido(client):
    resposta = client.post("/auth/login", json={"email": "maria.cliente@email.com", "senha": "Cliente@123"})
    corpo = resposta.json()
    assert resposta.status_code == 200
    assert corpo["tokenType"] == "Bearer"
    assert corpo["user"]["perfil"] == "CLIENTE"
    assert corpo["user"]["consentimentoFidelidade"] is True
    assert "senha" not in resposta.text.lower()


def test_t02_sem_token(client):
    erro(client.get("/pedidos"), 401, "NAO_AUTENTICADO")


def test_t03_perfil_sem_permissao(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    erro(client.get("/auditoria", headers=bearer(token)), 403, "SEM_PERMISSAO")


def test_t04_canal_ausente(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    cidades, produtos = catalogo(client)
    resposta = client.post(
        "/pedidos",
        json={"unidadeId": cidades["Recife"], "itens": [{"produtoId": produtos["Tapioca de queijo coalho"], "quantidade": 1}], "formaPagamento": "PIX"},
        headers=bearer(token),
    )
    corpo = erro(resposta, 422, "DADOS_INVALIDOS")
    assert any(item["field"] == "canalPedido" for item in corpo["details"])


def test_t05_quantidade_invalida(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    cidades, produtos = catalogo(client)
    resposta = client.post(
        "/pedidos",
        json={
            "canalPedido": "TOTEM",
            "unidadeId": cidades["Recife"],
            "itens": [{"produtoId": produtos["Tapioca de queijo coalho"], "quantidade": 0}],
            "formaPagamento": "PIX",
        },
        headers=bearer(token),
    )
    erro(resposta, 422, "DADOS_INVALIDOS")


def test_t06_pedido_valido_e_filtro_de_canal(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    criado = pedido(client, token, "Recife", "Tapioca de queijo coalho", canal="TOTEM")
    assert criado.status_code == 201, criado.text
    corpo = criado.json()
    assert corpo["canalPedido"] == "TOTEM"
    assert corpo["status"] == "AGUARDANDO_PAGAMENTO"
    assert corpo["total"] == 36.0
    assert corpo["numero"].startswith("PED-")
    lista = client.get("/pedidos", params={"canalPedido": "TOTEM"}, headers=bearer(token))
    assert lista.status_code == 200
    ids = [item["id"] for item in lista.json()["items"]]
    assert corpo["id"] in ids
    assert all(item["canalPedido"] == "TOTEM" for item in lista.json()["items"])


def test_t07_produto_fora_da_unidade(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    resposta = pedido(client, token, "Olinda", "Canjica", quantidade=1)
    erro(resposta, 404, "PRODUTO_INDISPONIVEL_NA_UNIDADE")


def test_t08_estoque_insuficiente(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    resposta = pedido(client, token, "Olinda", "Bolo de macaxeira", quantidade=5)
    corpo = erro(resposta, 409, "ESTOQUE_INSUFICIENTE")
    assert "Disponível: 1" in corpo["details"][0]["issue"]


def test_t09_pagamento_aprovado_status_e_pontos(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    antes = client.get("/fidelidade/5", headers=bearer(token))
    # o id do cliente da Maria não é fixo se a ordem mudar; busca pelo saldo conhecido via /auth/me
    me = client.get("/auth/me", headers=bearer(token)).json()
    saldo_antes = client.get(f"/fidelidade/{me['id']}", headers=bearer(token)).json()["saldoPontos"]
    assert antes.status_code in {200, 404, 422}
    criado = pedido(client, token, "Recife", "Suco de cajá", quantidade=2, canal="BALCAO")
    assert criado.status_code == 201, criado.text
    pagamento = client.post(
        "/pagamentos/mock",
        json={"pedidoId": criado.json()["id"], "simularRecusa": False, "chaveIdempotencia": "t09-aprovado"},
        headers=bearer(token),
    )
    assert pagamento.status_code == 200, pagamento.text
    corpo = pagamento.json()
    assert corpo["statusPagamento"] == "APROVADO"
    assert corpo["statusPedido"] == "RECEBIDO"
    assert corpo["provedor"] == "MOCK_GATEWAY"
    saldo = client.get(f"/fidelidade/{me['id']}", headers=bearer(token)).json()["saldoPontos"]
    assert saldo == saldo_antes + int(criado.json()["total"]) * 2


def test_t10_pagamento_recusado_devolve_estoque(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    gerente = auth(client, "gerente.recife@raizesdonordeste.com.br", "Gerente@123")
    cidades, produtos = catalogo(client)
    saldo = client.get("/estoque", params={"unidadeId": cidades["Recife"], "limit": 50}, headers=bearer(gerente)).json()
    cafe = next(item for item in saldo["items"] if item["produtoId"] == produtos["Café com manteiga de garrafa"])
    antes = cafe["quantidade"]
    criado = pedido(client, token, "Recife", "Café com manteiga de garrafa", quantidade=2)
    assert criado.status_code == 201, criado.text
    recusa = client.post(
        "/pagamentos/mock",
        json={"pedidoId": criado.json()["id"], "simularRecusa": True, "chaveIdempotencia": "t10-recusa"},
        headers=bearer(token),
    )
    assert recusa.status_code == 200, recusa.text
    assert recusa.json()["statusPagamento"] == "RECUSADO"
    assert recusa.json()["statusPedido"] == "PAGAMENTO_RECUSADO"
    depois = client.get("/estoque", params={"unidadeId": cidades["Recife"], "limit": 50}, headers=bearer(gerente)).json()
    cafe = next(item for item in depois["items"] if item["produtoId"] == produtos["Café com manteiga de garrafa"])
    assert cafe["quantidade"] == antes


def test_t11_falha_de_gateway_nao_confirma_pedido(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    criado = pedido(client, token, "Recife", "Cuscuz recheado", quantidade=1)
    assert criado.status_code == 201, criado.text
    falha = client.post(
        "/pagamentos/mock",
        json={"pedidoId": criado.json()["id"], "simularFalhaGateway": True, "chaveIdempotencia": "t11-falha"},
        headers=bearer(token),
    )
    erro(falha, 503, "FALHA_GATEWAY")
    consulta = client.get(f"/pedidos/{criado.json()['id']}", headers=bearer(token))
    assert consulta.json()["status"] == "AGUARDANDO_PAGAMENTO"


def test_t12_idempotencia_do_pagamento(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    criado = pedido(client, token, "Recife", "Tapioca de queijo coalho", quantidade=1, canal="WEB")
    assert criado.status_code == 201, criado.text
    corpo = {"pedidoId": criado.json()["id"], "chaveIdempotencia": "t12-unica"}
    primeiro = client.post("/pagamentos", json=corpo, headers=bearer(token))
    segundo = client.post("/pagamentos", json=corpo, headers=bearer(token))
    assert primeiro.status_code == 200, primeiro.text
    assert segundo.status_code == 200, segundo.text
    assert segundo.json()["id"] == primeiro.json()["id"]
    assert segundo.json()["idempotente"] is True


def test_t13_cozinha_atualiza_status_e_cliente_nao(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    cozinha = auth(client, "cozinha.recife@raizesdonordeste.com.br", "Cozinha@123")
    atendente = auth(client, "atendente.recife@raizesdonordeste.com.br", "Atendente@123")
    criado = pedido(client, token, "Recife", "Tapioca de queijo coalho", quantidade=1, canal="PICKUP")
    assert criado.status_code == 201, criado.text
    pedido_id = criado.json()["id"]
    pago = client.post("/pagamentos/mock", json={"pedidoId": pedido_id, "chaveIdempotencia": "t13-pago"}, headers=bearer(token))
    assert pago.status_code == 200, pago.text
    negado = client.patch(f"/pedidos/{pedido_id}/status", json={"status": "EM_PREPARO"}, headers=bearer(token))
    erro(negado, 403, "SEM_PERMISSAO")
    preparo = client.patch(f"/pedidos/{pedido_id}/status", json={"status": "EM_PREPARO"}, headers=bearer(cozinha))
    assert preparo.status_code == 200, preparo.text
    assert preparo.json()["status"] == "EM_PREPARO"
    pronto = client.patch(f"/pedidos/{pedido_id}/status", json={"status": "PRONTO"}, headers=bearer(cozinha))
    assert pronto.json()["status"] == "PRONTO"
    entregue = client.patch(f"/pedidos/{pedido_id}/status", json={"status": "ENTREGUE"}, headers=bearer(atendente))
    assert entregue.status_code == 200, entregue.text
    assert entregue.json()["status"] == "ENTREGUE"


def test_t14_auditoria_registra_pedido(client):
    admin = auth(client, "admin@raizesdonordeste.com.br", "Admin@123")
    resposta = client.get("/auditoria", params={"acao": "CRIAR_PEDIDO", "limit": 20}, headers=bearer(admin))
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["total"] >= 1
    assert resposta.json()["items"][0]["acao"] == "CRIAR_PEDIDO"


def test_t15_produto_sazonal_bloqueado(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    resposta = pedido(client, token, "Recife", "Canjica", quantidade=1)
    erro(resposta, 409, "PRODUTO_FORA_DE_TEMPORADA")


def test_t16_promocao_do_aplicativo(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    criado = pedido(client, token, "Recife", "Tapioca de queijo coalho", quantidade=2, canal="APP")
    assert criado.status_code == 201, criado.text
    assert criado.json()["descontoPromocao"] == 3.6
    assert criado.json()["total"] == 32.4


def test_t17_entrada_de_estoque(client):
    gerente = auth(client, "gerente.recife@raizesdonordeste.com.br", "Gerente@123")
    cliente = auth(client, "maria.cliente@email.com", "Cliente@123")
    cidades, produtos = catalogo(client)
    bloqueado = client.post(
        "/estoque/movimentos",
        json={"unidadeId": cidades["Recife"], "produtoId": produtos["Suco de cajá"], "tipo": "ENTRADA", "quantidade": 3, "motivo": "Cliente não mexe no estoque"},
        headers=bearer(cliente),
    )
    erro(bloqueado, 403, "SEM_PERMISSAO")
    movimento = client.post(
        "/estoque/movimentos",
        json={"unidadeId": cidades["Recife"], "produtoId": produtos["Suco de cajá"], "tipo": "ENTRADA", "quantidade": 3, "motivo": "Reposicao da manha"},
        headers=bearer(gerente),
    )
    assert movimento.status_code == 200, movimento.text
    assert movimento.json()["quantidade"] >= 3


def test_t18_login_invalido_e_sem_consentimento(client):
    erro(client.post("/auth/login", json={"email": "maria.cliente@email.com", "senha": "errada123"}), 401, "CREDENCIAIS_INVALIDAS")
    token = auth(client, "joao.cliente@email.com", "Cliente@123")
    me = client.get("/auth/me", headers=bearer(token)).json()
    assert me["consentimentoFidelidade"] is False
    simulacao = client.post("/fidelidade/simular", json={"pontos": 10, "subtotal": 30}, headers=bearer(token))
    erro(simulacao, 409, "CONSENTIMENTO_AUSENTE")


def test_t19_simulacao_de_resgate_e_cardapio(client):
    token = auth(client, "maria.cliente@email.com", "Cliente@123")
    me = client.get("/auth/me", headers=bearer(token)).json()
    simulacao = client.post("/fidelidade/simular", json={"pontos": 100, "subtotal": 36}, headers=bearer(token))
    assert simulacao.status_code == 200, simulacao.text
    assert simulacao.json()["desconto"] == 10.0
    cidades, _ = catalogo(client)
    cardapio = client.get(f"/unidades/{cidades['Olinda']}/cardapio")
    nomes = [item["nome"] for item in cardapio.json()]
    assert "Canjica" not in nomes
    assert "Tapioca de queijo coalho" in nomes
    assert me["id"] > 0
