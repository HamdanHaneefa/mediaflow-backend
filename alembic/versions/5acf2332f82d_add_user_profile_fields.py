"""Add user profile fields

Revision ID: 5acf2332f82d
Revises: 6e3d3eb10e4c
Create Date: 2026-06-15 12:26:50.560406

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5acf2332f82d'
down_revision: Union[str, None] = '6e3d3eb10e4c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phone', sa.String(length=50), nullable=True))
    op.add_column('users', sa.Column('timezone', sa.String(length=100), server_default="UTC", nullable=False))
    op.add_column('users', sa.Column('avatar_url', sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column('users', 'avatar_url')
    op.drop_column('users', 'timezone')
    op.drop_column('users', 'phone')
