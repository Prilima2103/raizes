<p align="center">
  <img src="docs/marca-readme.svg" alt="Raízes do Nordeste. Priscila Pereira Lima Costa, RU 5327111, versão 1.9." width="100%">
</p>

<p align="center">
  Pedido em vários canais · estoque por unidade · pagamento simulado · fidelidade com consentimento
</p>

<p align="center">
  <a href="http://127.0.0.1:8000/docs"><strong>Swagger</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="http://127.0.0.1:8000/openapi.json"><strong>OpenAPI</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="http://127.0.0.1:8000/health"><strong>Saúde</strong></a>
</p>

Trilha de **Back-end** da rede de lanchonetes **Raízes do Nordeste**. O mesmo contrato atende aplicativo, site, totem, balcão e retirada.

| Aluna | RU | Versão |
| --- | --- | --- |
| Priscila Pereira Lima Costa | 5327111 | 1.9 |


## Como executar

Python 3.12. A subida também cria as tabelas e a carga inicial, se o banco estiver vazio.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m alembic upgrade head
python -m app.infrastructure.seed
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

A migration versionada está em `alembic/versions/0001_inicial.py`. A máquina de desenvolvimento tinha Python 3.12 e não tinha JDK, Node.js nem .NET. O FastAPI publica o contrato em `/docs`, o SQLAlchemy guarda o modelo e o SQLite sobe sem um servidor de banco. Em produção, a mesma API troca a URL para PostgreSQL.

## Como experimentar

1. Entre com a Maria em `POST /auth/login`.

```json
{
  "email": "maria.cliente@email.com",
  "senha": "Cliente@123"
}
```

2. Copie o `accessToken` e clique em **Authorize**.
3. `GET /unidades/1/cardapio` mostra preço e disponibilidade em Recife.
4. `POST /pedidos` com `canalPedido` igual a `TOTEM`, unidade `1` e duas tapiocas (`produtoId` 1). O pedido nasce em `AGUARDANDO_PAGAMENTO`.
5. `POST /pagamentos/mock` com o `pedidoId`. Sem `simularRecusa`, o status vai para `RECEBIDO`.
6. Entre com a cozinha e envie `PATCH /pedidos/{id}/status` para `EM_PREPARO` e depois `PRONTO`.
7. Entre com o atendente e conclua em `ENTREGUE`.
8. Repita o pagamento com `"simularRecusa": true` para ver `PAGAMENTO_RECUSADO` e a devolução do estoque.

A coleção pronta está em `postman/Raizes_do_Nordeste.postman_collection.json`. Importe no Postman e rode de cima para baixo. A variável `baseUrl` já aponta para `http://127.0.0.1:8000`.

## Usuários de laboratório

| E-mail | Senha | Perfil |
| --- | --- | --- |
| admin@raizesdonordeste.com.br | Admin@123 | Administração da rede |
| gerente.recife@raizesdonordeste.com.br | Gerente@123 | Gerência da unidade Recife |
| atendente.recife@raizesdonordeste.com.br | Atendente@123 | Atendimento |
| cozinha.recife@raizesdonordeste.com.br | Cozinha@123 | Cozinha |
| maria.cliente@email.com | Cliente@123 | Cliente com consentimento e 200 pontos |
| joao.cliente@email.com | Cliente@123 | Cliente sem consentimento |

São senhas de laboratório. O arquivo `.env` não entra no repositório. Troque `JWT_SECRET` antes de qualquer publicação.

## Testes

```powershell
python -m pytest
```

Os testes cobrem regra de negócio e o fluxo da API: autenticação, 401, 403, 422, 404, 409, pagamento aprovado, pagamento recusado, falha do gateway, idempotência, status e auditoria.

## Camadas

| Pasta | Papel |
| --- | --- |
| `app/domain` | Regras, enums e erros de negócio |
| `app/application` | Casos de uso |
| `app/infrastructure` | Banco, carga inicial e gateway simulado |
| `app/api` | Rotas, contratos e tratamento de erro |
| `alembic` | Migration inicial |
| `postman` | Coleção da correção |
| `tests` | Pytest |

## Repositório

https://github.com/Prilima2103/raizes

