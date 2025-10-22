"""Add career recommendation models

Revision ID: 004_career_recommendation
Revises: 003_crs_history
Create Date: 2025-10-19 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004_career_recommendation'
down_revision = '003_crs_history'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create career_paths and student_career_interests tables"""
    
    # Create career_paths table
    op.create_table(
        'career_paths',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('category', sa.String(100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('required_skills', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('preferred_skills', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('min_cgpa', sa.Integer(), nullable=True),
        sa.Column('relevant_branches', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('avg_salary_min', sa.Integer(), nullable=True),
        sa.Column('avg_salary_max', sa.Integer(), nullable=True),
        sa.Column('job_count_estimate', sa.Integer(), nullable=True),
        sa.Column('growth_rate', sa.String(50), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for career_paths
    op.create_index('ix_career_paths_name', 'career_paths', ['name'])
    op.create_index('ix_career_paths_category', 'career_paths', ['category'])
    
    # Add unique constraint on name
    op.create_unique_constraint('uq_career_paths_name', 'career_paths', ['name'])
    
    # Create student_career_interests table
    op.create_table(
        'student_career_interests',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('career_path_id', sa.String(), nullable=False),
        sa.Column('interest_level', sa.Integer(), nullable=False),
        sa.Column('source', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['career_path_id'], ['career_paths.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for student_career_interests
    op.create_index('ix_student_career_interests_student', 'student_career_interests', ['student_id'])
    op.create_index('ix_student_career_interests_career', 'student_career_interests', ['career_path_id'])
    op.create_index('ix_student_career_composite', 'student_career_interests', ['student_id', 'career_path_id'], unique=True)


def downgrade() -> None:
    """Drop career recommendation tables and indexes"""
    
    # Drop student_career_interests table and indexes
    op.drop_index('ix_student_career_composite', table_name='student_career_interests')
    op.drop_index('ix_student_career_interests_career', table_name='student_career_interests')
    op.drop_index('ix_student_career_interests_student', table_name='student_career_interests')
    op.drop_table('student_career_interests')
    
    # Drop career_paths table and indexes
    op.drop_constraint('uq_career_paths_name', 'career_paths', type_='unique')
    op.drop_index('ix_career_paths_category', table_name='career_paths')
    op.drop_index('ix_career_paths_name', table_name='career_paths')
    op.drop_table('career_paths')

