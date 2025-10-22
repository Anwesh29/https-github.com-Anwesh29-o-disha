"""Add CRS history table

Revision ID: 003_crs_history
Revises: 002_student_profile
Create Date: 2025-10-18 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_crs_history'
down_revision = '002_student_profile'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create CRS history table and indexes"""
    # Create crs_history table
    op.create_table(
        'crs_history',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('overall_score', sa.Integer(), nullable=False),
        sa.Column('technical_skills_score', sa.Float(), nullable=False),
        sa.Column('academic_score', sa.Float(), nullable=False),
        sa.Column('soft_skills_score', sa.Float(), nullable=False),
        sa.Column('industry_alignment_score', sa.Float(), nullable=False),
        sa.Column('profile_quality_score', sa.Float(), nullable=False),
        sa.Column('breakdown', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('calculated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for efficient querying
    op.create_index('ix_crs_history_student_id', 'crs_history', ['student_id'])
    op.create_index('ix_crs_history_calculated_at', 'crs_history', ['calculated_at'])
    op.create_index('ix_crs_history_student_date', 'crs_history', ['student_id', 'calculated_at'], unique=False)


def downgrade() -> None:
    """Drop CRS history table and indexes"""
    # Drop indexes
    op.drop_index('ix_crs_history_student_date', table_name='crs_history')
    op.drop_index('ix_crs_history_calculated_at', table_name='crs_history')
    op.drop_index('ix_crs_history_student_id', table_name='crs_history')
    
    # Drop table
    op.drop_table('crs_history')

