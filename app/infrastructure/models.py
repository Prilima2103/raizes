"""Tabelas da rede. Os nomes acompanham o DER entregue no relatório."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.tempo import agora
from app.infrastructure.database import Base


class Unidade(Base):
    __tablename__ = "unidades"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    cidade: Mapped[str] = mapped_column(String(80))
    estado: Mapped[str] = mapped_column(String(2))
    regiao: Mapped[str] = mapped_column(String(40))
    tipo: Mapped[str] = mapped_column(String(20))
    endereco: Mapped[str] = mapped_column(String(180))
    ativa: Mapped[bool] = mapped_column(Boolean, default=True)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[str] = mapped_column(String(20), index=True)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    data_nascimento: Mapped[date | None] = mapped_column(Date, nullable=True)
    unidade_id: Mapped[int | None] = mapped_column(ForeignKey("unidades.id"), nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)


class Consentimento(Base):
    __tablename__ = "consentimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    finalidade: Mapped[str] = mapped_column(String(40))
    base_legal: Mapped[str] = mapped_column(String(40))
    concedido: Mapped[bool] = mapped_column(Boolean, default=False)
    texto_termo: Mapped[str] = mapped_column(Text)
    concedido_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    revogado_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Produto(Base):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), unique=True)
    descricao: Mapped[str] = mapped_column(String(255))
    categoria: Mapped[str] = mapped_column(String(40))
    preco_base: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    sazonal: Mapped[bool] = mapped_column(Boolean, default=False)
    temporada: Mapped[str | None] = mapped_column(String(20), nullable=True)
    disponivel_de: Mapped[date | None] = mapped_column(Date, nullable=True)
    disponivel_ate: Mapped[date | None] = mapped_column(Date, nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)


class CardapioUnidade(Base):
    __tablename__ = "cardapio_unidade"
    __table_args__ = (UniqueConstraint("unidade_id", "produto_id", name="uq_cardapio_unidade_produto"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"), index=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"), index=True)
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    disponivel: Mapped[bool] = mapped_column(Boolean, default=True)


class Estoque(Base):
    __tablename__ = "estoques"
    __table_args__ = (UniqueConstraint("unidade_id", "produto_id", name="uq_estoque_unidade_produto"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"), index=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"), index=True)
    quantidade: Mapped[int] = mapped_column(Integer, default=0)
    quantidade_minima: Mapped[int] = mapped_column(Integer, default=0)
    produto: Mapped[Produto] = relationship(lazy="joined")


class MovimentacaoEstoque(Base):
    __tablename__ = "movimentacoes_estoque"

    id: Mapped[int] = mapped_column(primary_key=True)
    estoque_id: Mapped[int] = mapped_column(ForeignKey("estoques.id"), index=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"))
    tipo: Mapped[str] = mapped_column(String(20))
    quantidade: Mapped[int] = mapped_column(Integer)
    saldo_resultante: Mapped[int] = mapped_column(Integer)
    motivo: Mapped[str] = mapped_column(String(180))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    pedido_id: Mapped[int | None] = mapped_column(ForeignKey("pedidos.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)


class Promocao(Base):
    __tablename__ = "promocoes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    descricao: Mapped[str] = mapped_column(String(255))
    tipo: Mapped[str] = mapped_column(String(20))
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    canal: Mapped[str | None] = mapped_column(String(20), nullable=True)
    unidade_id: Mapped[int | None] = mapped_column(ForeignKey("unidades.id"), nullable=True)
    segmento: Mapped[str | None] = mapped_column(String(40), nullable=True)
    ativa: Mapped[bool] = mapped_column(Boolean, default=True)
    data_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    data_fim: Mapped[date | None] = mapped_column(Date, nullable=True)


class Pedido(Base):
    __tablename__ = "pedidos"
    __table_args__ = (Index("ix_pedidos_canal_status", "canal_pedido", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(20), unique=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidades.id"), index=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    criado_por_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    canal_pedido: Mapped[str] = mapped_column(String(20), index=True)
    status: Mapped[str] = mapped_column(String(30), index=True)
    forma_pagamento: Mapped[str] = mapped_column(String(20))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    desconto_promocao: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    promocao_id: Mapped[int | None] = mapped_column(ForeignKey("promocoes.id"), nullable=True)
    desconto_pontos: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    pontos_resgatados: Mapped[int] = mapped_column(Integer, default=0)
    pontos_debitados: Mapped[bool] = mapped_column(Boolean, default=False)
    pontos_acumulados: Mapped[int] = mapped_column(Integer, default=0)
    desconto_manual: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    estoque_baixado: Mapped[bool] = mapped_column(Boolean, default=False)
    observacao: Mapped[str | None] = mapped_column(String(240), nullable=True)
    motivo_cancelamento: Mapped[str | None] = mapped_column(String(180), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=agora)

    itens: Mapped[list["ItemPedido"]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    pagamentos: Mapped[list["Pagamento"]] = relationship(back_populates="pedido", lazy="selectin")


class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"), index=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"))
    nome_produto: Mapped[str] = mapped_column(String(120))
    quantidade: Mapped[int] = mapped_column(Integer)
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    pedido: Mapped[Pedido] = relationship(back_populates="itens")


class Pagamento(Base):
    __tablename__ = "pagamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), index=True)
    provedor: Mapped[str] = mapped_column(String(40), default="MOCK_GATEWAY")
    status: Mapped[str] = mapped_column(String(30))
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    forma_pagamento: Mapped[str] = mapped_column(String(20))
    codigo_retorno: Mapped[str] = mapped_column(String(20))
    mensagem: Mapped[str] = mapped_column(String(180))
    nsu: Mapped[str | None] = mapped_column(String(40), nullable=True)
    chave_idempotencia: Mapped[str] = mapped_column(String(80), unique=True)
    payload_envio: Mapped[str] = mapped_column(Text)
    payload_retorno: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)
    pedido: Mapped[Pedido] = relationship(back_populates="pagamentos")


class ContaFidelidade(Base):
    __tablename__ = "contas_fidelidade"

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), unique=True)
    saldo_pontos: Mapped[int] = mapped_column(Integer, default=0)


class MovimentacaoPontos(Base):
    __tablename__ = "movimentacoes_pontos"

    id: Mapped[int] = mapped_column(primary_key=True)
    conta_id: Mapped[int] = mapped_column(ForeignKey("contas_fidelidade.id"), index=True)
    pedido_id: Mapped[int | None] = mapped_column(ForeignKey("pedidos.id"), nullable=True)
    tipo: Mapped[str] = mapped_column(String(30))
    pontos: Mapped[int] = mapped_column(Integer)
    descricao: Mapped[str] = mapped_column(String(180))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)


class Auditoria(Base):
    __tablename__ = "auditorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    unidade_id: Mapped[int | None] = mapped_column(ForeignKey("unidades.id"), nullable=True)
    acao: Mapped[str] = mapped_column(String(40), index=True)
    recurso: Mapped[str] = mapped_column(String(40))
    recurso_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    detalhes: Mapped[str] = mapped_column(Text, default="{}")
    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=agora)


class TokenRevogado(Base):
    __tablename__ = "tokens_revogados"

    id: Mapped[int] = mapped_column(primary_key=True)
    jti: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime)
    revogado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
