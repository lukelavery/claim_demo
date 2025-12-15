"""add_tribunal_fields_to_claims

Revision ID: 5b7a46f42d81
Revises: a1b2c3d4e5f6
Create Date: 2025-10-23 17:36:15.954785

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b7a46f42d81'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add tribunal information fields to claims table
    op.add_column('claims', sa.Column('tribunal_office', sa.String(length=255), nullable=True, comment='Employment Tribunal office handling the case'))
    op.add_column('claims', sa.Column('case_number', sa.String(length=100), nullable=True, comment='Official tribunal case number'))
    op.add_column('claims', sa.Column('date_received', sa.String(length=50), nullable=True, comment='Date the claim was received by the tribunal'))


def downgrade() -> None:
    # Remove tribunal information fields from claims table
    op.drop_column('claims', 'date_received')
    op.drop_column('claims', 'case_number')
    op.drop_column('claims', 'tribunal_office')
