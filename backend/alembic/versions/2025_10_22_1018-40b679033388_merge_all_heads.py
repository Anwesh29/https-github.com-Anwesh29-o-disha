"""merge_all_heads

Revision ID: 40b679033388
Revises: 007_add_state_to_college, 012_add_placement_outcomes_unique_constraint, 4cf449b6d92e
Create Date: 2025-10-22 10:18:11.526782

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '40b679033388'
down_revision = ('007_add_state_to_college', '012_add_placement_outcomes_unique_constraint', '4cf449b6d92e')
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Upgrade database schema."""
    pass


def downgrade() -> None:
    """Downgrade database schema."""
    pass

