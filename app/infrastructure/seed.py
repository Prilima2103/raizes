"""Carga inicial para a correção conseguir testar a API sem cadastros manuais."""

from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_senha
from app.core.tempo import agora
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import (
    CardapioUnidade,
    Consentimento,
    ContaFidelidade,
    Estoque,
    MovimentacaoEstoque,
    MovimentacaoPontos,
    Produto,
    Promocao,
    Unidade,
    Usuario,
)

TERMO_FIDELIDADE = (
    "Autorizo a Raízes do Nordeste a tratar meu nome, e-mail, telefone e data de nascimento "
    "para calcular pontos, aplicar benefícios e registrar campanhas da rede. Posso revogar "
    "este consentimento a qualquer momento, sem prejuízo da preparação do pedido."
)

SENHAS = {
    "admin": "Admin@123",
    "gerente": "Gerente@123",
    "atendente": "Atendente@123",
    "cozinha": "Cozinha@123",
    "cliente": "Cliente@123",
}


def popular_se_vazio() -> None:
    db = SessionLocal()
    try:
        existe = db.scalar(select(Usuario.id).limit(1))
        if existe:
            return
        popular(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def popular(db) -> None:
    unidades = [
        Unidade(
            nome="Raízes Recife — Casa Amarela",
            cidade="Recife",
            estado="PE",
            regiao="NORDESTE",
            tipo="COMPLETA",
            endereco="Rua da Tradição, 120, Casa Amarela",
        ),
        Unidade(
            nome="Raízes Olinda — Sítio Histórico",
            cidade="Olinda",
            estado="PE",
            regiao="NORDESTE",
            tipo="REDUZIDA",
            endereco="Rua do Amparo, 45",
        ),
        Unidade(
            nome="Raízes João Pessoa — Tambaú",
            cidade="João Pessoa",
            estado="PB",
            regiao="NORDESTE",
            tipo="COMPLETA",
            endereco="Avenida Epitácio Pessoa, 800",
        ),
        Unidade(
            nome="Raízes Caruaru — Centro",
            cidade="Caruaru",
            estado="PE",
            regiao="NORDESTE",
            tipo="REDUZIDA",
            endereco="Rua Vigário Freire, 210",
        ),
    ]
    db.add_all(unidades)
    db.flush()
    recife, olinda, joao_pessoa, caruaru = unidades

    produtos = [
        Produto(
            nome="Tapioca de queijo coalho",
            descricao="Tapioca crocante com queijo coalho grelhado.",
            categoria="Tapioca",
            preco_base=Decimal("18.00"),
        ),
        Produto(
            nome="Cuscuz recheado",
            descricao="Cuscuz de milho com carne de sol desfiada e queijo.",
            categoria="Cuscuz",
            preco_base=Decimal("22.00"),
        ),
        Produto(
            nome="Bolo de macaxeira",
            descricao="Bolo de mandioca no ponto úmido, receita da casa.",
            categoria="Bolos",
            preco_base=Decimal("12.00"),
        ),
        Produto(
            nome="Suco de cajá",
            descricao="Suco natural de cajá, sem conservantes.",
            categoria="Bebidas",
            preco_base=Decimal("10.00"),
        ),
        Produto(
            nome="Café com manteiga de garrafa",
            descricao="Café coado na hora, servido com manteiga de garrafa.",
            categoria="Cafés",
            preco_base=Decimal("8.00"),
        ),
        Produto(
            nome="Canjica",
            descricao="Canjica cremosa com coco, servida na temporada junina.",
            categoria="Sazonal",
            preco_base=Decimal("14.00"),
            sazonal=True,
            temporada="JUNINO",
            disponivel_de=date(2026, 6, 1),
            disponivel_ate=date(2026, 7, 31),
        ),
        Produto(
            nome="Pamonha",
            descricao="Pamonha de milho verde, receita de festa junina.",
            categoria="Sazonal",
            preco_base=Decimal("9.00"),
            sazonal=True,
            temporada="JUNINO",
            disponivel_de=date(2026, 6, 1),
            disponivel_ate=date(2026, 7, 31),
        ),
    ]
    db.add_all(produtos)
    db.flush()
    por_nome = {produto.nome: produto for produto in produtos}

    usuarios = [
        Usuario(nome="Administração da rede", email="admin@raizesdonordeste.com.br", senha_hash=hash_senha(SENHAS["admin"]), perfil="ADMIN"),
        Usuario(
            nome="Helena Gerente",
            email="gerente.recife@raizesdonordeste.com.br",
            senha_hash=hash_senha(SENHAS["gerente"]),
            perfil="GERENTE",
            unidade_id=recife.id,
            telefone="81999990001",
        ),
        Usuario(
            nome="Caio Atendente",
            email="atendente.recife@raizesdonordeste.com.br",
            senha_hash=hash_senha(SENHAS["atendente"]),
            perfil="ATENDENTE",
            unidade_id=recife.id,
        ),
        Usuario(
            nome="Luzia Cozinha",
            email="cozinha.recife@raizesdonordeste.com.br",
            senha_hash=hash_senha(SENHAS["cozinha"]),
            perfil="COZINHA",
            unidade_id=recife.id,
        ),
        Usuario(
            nome="Maria dos Santos",
            email="maria.cliente@email.com",
            senha_hash=hash_senha(SENHAS["cliente"]),
            perfil="CLIENTE",
            telefone="81988880002",
            data_nascimento=date(1998, 4, 12),
        ),
        Usuario(
            nome="João Sem Consentimento",
            email="joao.cliente@email.com",
            senha_hash=hash_senha(SENHAS["cliente"]),
            perfil="CLIENTE",
        ),
    ]
    db.add_all(usuarios)
    db.flush()
    admin = usuarios[0]
    maria = usuarios[4]

    db.add(
        Consentimento(
            usuario_id=maria.id,
            finalidade="FIDELIDADE",
            base_legal="CONSENTIMENTO",
            concedido=True,
            texto_termo=TERMO_FIDELIDADE,
            concedido_em=agora(),
        )
    )
    conta = ContaFidelidade(cliente_id=maria.id, saldo_pontos=200)
    db.add(conta)
    db.flush()
    db.add(
        MovimentacaoPontos(
            conta_id=conta.id,
            tipo="BONUS",
            pontos=200,
            descricao="Bonificação de boas-vindas da rede.",
        )
    )
    db.add(ContaFidelidade(cliente_id=usuarios[5].id, saldo_pontos=0))

    oferta = {
        recife.id: {
            "Tapioca de queijo coalho": (Decimal("18.00"), 40),
            "Cuscuz recheado": (Decimal("22.00"), 40),
            "Bolo de macaxeira": (Decimal("12.00"), 40),
            "Suco de cajá": (Decimal("10.00"), 40),
            "Café com manteiga de garrafa": (Decimal("8.00"), 40),
            "Canjica": (Decimal("14.00"), 20),
            "Pamonha": (Decimal("9.00"), 20),
        },
        olinda.id: {
            "Tapioca de queijo coalho": (Decimal("18.00"), 20),
            "Cuscuz recheado": (Decimal("22.00"), 15),
            "Bolo de macaxeira": (Decimal("12.00"), 1),
            "Suco de cajá": (Decimal("10.00"), 18),
            "Café com manteiga de garrafa": (Decimal("8.00"), 18),
        },
        joao_pessoa.id: {
            "Tapioca de queijo coalho": (Decimal("19.00"), 30),
            "Cuscuz recheado": (Decimal("23.00"), 30),
            "Bolo de macaxeira": (Decimal("12.00"), 30),
            "Suco de cajá": (Decimal("10.00"), 30),
            "Café com manteiga de garrafa": (Decimal("8.00"), 30),
            "Canjica": (Decimal("14.00"), 10),
            "Pamonha": (Decimal("9.00"), 10),
        },
        caruaru.id: {
            "Tapioca de queijo coalho": (Decimal("18.00"), 16),
            "Suco de cajá": (Decimal("10.00"), 14),
            "Café com manteiga de garrafa": (Decimal("8.00"), 14),
        },
    }
    for unidade_id, itens in oferta.items():
        for nome, (preco, quantidade) in itens.items():
            produto = por_nome[nome]
            db.add(CardapioUnidade(unidade_id=unidade_id, produto_id=produto.id, preco=preco, disponivel=True))
            estoque = Estoque(
                unidade_id=unidade_id,
                produto_id=produto.id,
                quantidade=quantidade,
                quantidade_minima=5,
            )
            db.add(estoque)
            db.flush()
            db.add(
                MovimentacaoEstoque(
                    estoque_id=estoque.id,
                    unidade_id=unidade_id,
                    produto_id=produto.id,
                    tipo="ENTRADA",
                    quantidade=quantidade,
                    saldo_resultante=quantidade,
                    motivo="Saldo inicial da unidade.",
                    usuario_id=admin.id,
                )
            )

    db.add_all(
        [
            Promocao(
                nome="App 10% — pedido antecipado",
                descricao="Desconto para pedidos feitos no aplicativo oficial, em qualquer unidade.",
                tipo="PERCENTUAL",
                valor=Decimal("10.00"),
                canal="APP",
                ativa=True,
                data_inicio=date(2026, 1, 1),
            ),
            Promocao(
                nome="Festival junino",
                descricao="Campanha sazonal da rede, válida em junho e julho de 2026.",
                tipo="PERCENTUAL",
                valor=Decimal("15.00"),
                ativa=True,
                data_inicio=date(2026, 6, 1),
                data_fim=date(2026, 7, 31),
            ),
            Promocao(
                nome="Pontos em dobro para quem consentiu",
                descricao="Clientes com consentimento de fidelidade acumulam o dobro de pontos.",
                tipo="PONTOS_EXTRA",
                valor=Decimal("2.00"),
                segmento="COM_CONSENTIMENTO",
                ativa=True,
            ),
        ]
    )


if __name__ == "__main__":
    from app.infrastructure.database import inicializar_banco

    inicializar_banco()
    print("Banco pronto e carga inicial aplicada, se ainda estava vazio.")
