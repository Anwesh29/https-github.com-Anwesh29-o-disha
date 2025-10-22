"""merge_014_branches

Revision ID: 4cf449b6d92e
Revises: 014_add_password_history, 014_add_unique_constraint_project_collaboration
Create Date: 2025-10-22 01:21:53.373302

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4cf449b6d92e'
down_revision = ('014_add_password_history', '014_add_unique_constraint_project_collaboration')
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Upgrade database schema."""
    pass


def downgrade() -> None:
    """Downgrade database schema."""
    pass

