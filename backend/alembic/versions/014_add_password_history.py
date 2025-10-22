"""Add password_history table

Revision ID: 014_add_password_history
Revises: 013_add_project_templates_and_collaboration
Create Date: 2025-10-21 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '014_add_password_history'
down_revision = '013_add_project_templates_and_collaboration'
branch_labels = None
depends_on = None


def upgrade():
    """Create password_history table and indexes."""
    # Create password_history table
    op.create_table(
        'password_history',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('user_type', sa.String(length=50), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes
    op.create_index(
        'ix_password_history_user_id',
        'password_history',
        ['user_id'],
        unique=False
    )
    
    op.create_index(
        'ix_password_history_user',
        'password_history',
        ['user_id', 'user_type', 'created_at'],
        unique=False,
        postgresql_ops={'created_at': 'DESC'}
    )
    
    op.create_index(
        'ix_password_history_created',
        'password_history',
        ['created_at'],
        unique=False
    )


def downgrade():
    """Drop password_history table and indexes."""
    # Drop indexes
    op.drop_index('ix_password_history_created', table_name='password_history')
    op.drop_index('ix_password_history_user', table_name='password_history')
    op.drop_index('ix_password_history_user_id', table_name='password_history')
    
    # Drop table
    op.drop_table('password_history')

