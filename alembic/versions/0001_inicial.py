"""Esquema inicial da rede Raízes do Nordeste.

Revision ID: 0001_inicial
Revises:
Create Date: 2026-11-11
"""

from alembic import op

from app.infrastructure.database import Base
from app.infrastructure import models  # noqa: F401

revision = "0001_inicial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    Base.metadata.create_all(bind=op.get_bind())


def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())
