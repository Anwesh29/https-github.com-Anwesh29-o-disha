"""Add placement_outcomes table

Revision ID: 008_add_placement_outcomes
Revises: 007_add_analytics_events
Create Date: 2025-10-20

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '008_add_placement_outcomes'
down_revision = '007_add_analytics_events'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create placement_outcomes table and indexes"""
    # Create placement_outcomes table
    op.create_table(
        'placement_outcomes',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('company_name', sa.String(length=255), nullable=False),
        sa.Column('job_title', sa.String(length=255), nullable=False),
        sa.Column('salary_lpa', sa.Float(), nullable=False),
        sa.Column('placement_type', sa.String(length=50), nullable=False),
        sa.Column('placed', sa.Boolean(), nullable=False),
        sa.Column('placement_year', sa.Integer(), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('is_core_branch', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for efficient queries
    op.create_index('ix_placement_outcomes_student', 'placement_outcomes', ['student_id'])
    op.create_index('ix_placement_outcomes_year', 'placement_outcomes', ['placement_year'])
    op.create_index('ix_placement_outcomes_placed', 'placement_outcomes', ['placed'])
    op.create_index('ix_placement_outcomes_year_placed', 'placement_outcomes', ['placement_year', 'placed'])


def downgrade() -> None:
    """Drop placement_outcomes table and indexes"""
    # Drop indexes
    op.drop_index('ix_placement_outcomes_year_placed', table_name='placement_outcomes')
    op.drop_index('ix_placement_outcomes_placed', table_name='placement_outcomes')
    op.drop_index('ix_placement_outcomes_year', table_name='placement_outcomes')
    op.drop_index('ix_placement_outcomes_student', table_name='placement_outcomes')
    
    # Drop table
    op.drop_table('placement_outcomes')

