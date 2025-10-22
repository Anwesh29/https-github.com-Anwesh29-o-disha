"""
Add state column to colleges table

Revision ID: 007_add_state_to_college
Revises: 006_add_jobs_and_applications
Create Date: 2025-10-19 20:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '007_add_state_to_college'
down_revision = '006_add_jobs_and_applications'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add state column to colleges table."""
    
    op.add_column('colleges', sa.Column('state', sa.String(length=100), nullable=True))


def downgrade() -> None:
    """Remove state column from colleges table."""
    
    op.drop_column('colleges', 'state')

