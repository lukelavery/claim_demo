"""add_bundle_fields_to_documents

Revision ID: a1b2c3d4e5f6
Revises: 58d2d01ff8e9
Create Date: 2025-10-21 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '58d2d01ff8e9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add bundle-related fields for court bundle generation
    op.add_column('documents', sa.Column('bundle_section', sa.String(length=10), nullable=True, comment='Bundle section (e.g., A, B, C)'))
    op.add_column('documents', sa.Column('bundle_order', sa.Integer(), nullable=True, comment='Order within bundle section'))
    op.add_column('documents', sa.Column('bundle_date', sa.String(length=100), nullable=True, comment='Document date for bundle (YYYY.MM.DD format)'))
    op.add_column('documents', sa.Column('bundle_name', sa.String(length=255), nullable=True, comment='Document name for bundle display'))


def downgrade() -> None:
    # Remove bundle-related fields
    op.drop_column('documents', 'bundle_name')
    op.drop_column('documents', 'bundle_date')
    op.drop_column('documents', 'bundle_order')
    op.drop_column('documents', 'bundle_section')
