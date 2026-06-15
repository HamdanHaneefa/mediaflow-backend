"""Add agency address and tax id

Revision ID: 6e3d3eb10e4c
Revises: 9d9c8c306af3
Create Date: 2026-06-15 12:10:15.206504

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6e3d3eb10e4c'
down_revision: Union[str, None] = '9d9c8c306af3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('system_settings', sa.Column('agency_address', sa.Text(), nullable=True))
    op.add_column('system_settings', sa.Column('tax_id', sa.String(length=100), nullable=True))

def downgrade() -> None:
    op.drop_column('system_settings', 'tax_id')
    op.drop_column('system_settings', 'agency_address')
