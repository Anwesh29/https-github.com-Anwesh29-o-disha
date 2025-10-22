"""Add analytics_events table

Revision ID: 007_add_analytics_events
Revises: 006_add_jobs_and_applications
Create Date: 2025-10-19

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '007_add_analytics_events'
down_revision = '006_add_jobs_and_applications'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create analytics_events table and indexes"""
    # Create analytics_events table
    op.create_table(
        'analytics_events',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('user_type', sa.String(length=50), nullable=False),
        sa.Column('event_type', sa.String(length=100), nullable=False),
        sa.Column('event_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('session_id', sa.String(length=100), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for performance
    op.create_index('ix_analytics_events_user', 'analytics_events', ['user_id'])
    op.create_index('ix_analytics_events_type', 'analytics_events', ['event_type'])
    op.create_index('ix_analytics_events_created', 'analytics_events', ['created_at'])
    op.create_index('ix_analytics_events_user_type_created', 'analytics_events', ['user_id', 'event_type', 'created_at'])
    op.create_index('ix_analytics_events_session_created', 'analytics_events', ['session_id', 'created_at'])


def downgrade() -> None:
    """Drop analytics_events table and indexes"""
    # Drop indexes
    op.drop_index('ix_analytics_events_session_created', table_name='analytics_events')
    op.drop_index('ix_analytics_events_user_type_created', table_name='analytics_events')
    op.drop_index('ix_analytics_events_created', table_name='analytics_events')
    op.drop_index('ix_analytics_events_type', table_name='analytics_events')
    op.drop_index('ix_analytics_events_user', table_name='analytics_events')
    
    # Drop table
    op.drop_table('analytics_events')

