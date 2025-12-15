"""add_chronology_events_table

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2025-11-24 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a7'
down_revision: Union[str, None] = '5b7a46f42d81'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create chronology_events table
    op.create_table(
        'chronology_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('case_id', sa.String(length=255), nullable=False, comment='Case identifier'),
        sa.Column('document_id', sa.Integer(), nullable=True, comment='Reference to source document'),
        sa.Column('event_date', sa.Date(), nullable=False, comment='Date when the event occurred'),
        sa.Column('event_type', sa.String(length=50), nullable=False, comment='Type of event (incident, meeting, dismissal, etc.)'),
        sa.Column('title', sa.String(length=255), nullable=False, comment='Brief title of the event'),
        sa.Column('description', sa.Text(), nullable=True, comment='Detailed description of the event'),
        sa.Column('importance', sa.Integer(), nullable=False, comment='Importance score 1-5'),
        sa.Column('confidence', sa.Float(), nullable=True, comment='Extraction confidence score 0-1'),
        sa.Column('participants', postgresql.ARRAY(sa.String()), nullable=True, comment='List of participants'),
        sa.Column('location', sa.String(length=255), nullable=True, comment='Location where event occurred'),
        sa.Column('source_document', sa.String(length=255), nullable=True, comment='Source document filename'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ondelete='SET NULL'),
        sa.CheckConstraint('importance >= 1 AND importance <= 5', name='check_importance_range')
    )
    
    # Create indexes for common query patterns
    op.create_index('idx_chronology_events_case_id', 'chronology_events', ['case_id'])
    op.create_index('idx_chronology_events_event_date', 'chronology_events', ['event_date'])
    op.create_index('idx_chronology_events_importance', 'chronology_events', ['importance'])
    op.create_index('idx_chronology_events_event_type', 'chronology_events', ['event_type'])
    
    # Composite index for common query (case_id + date sorting)
    op.create_index('idx_chronology_events_case_date', 'chronology_events', ['case_id', 'event_date'])


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_chronology_events_case_date', table_name='chronology_events')
    op.drop_index('idx_chronology_events_event_type', table_name='chronology_events')
    op.drop_index('idx_chronology_events_importance', table_name='chronology_events')
    op.drop_index('idx_chronology_events_event_date', table_name='chronology_events')
    op.drop_index('idx_chronology_events_case_id', table_name='chronology_events')
    
    # Drop table
    op.drop_table('chronology_events')
