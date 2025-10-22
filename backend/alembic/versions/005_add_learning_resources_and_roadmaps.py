"""Add learning resources and roadmaps models

Revision ID: 005_add_learning_resources_and_roadmaps
Revises: 004_career_recommendation
Create Date: 2025-10-19 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005_add_learning_resources_and_roadmaps'
down_revision = '004_career_recommendation'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create learning_resources and learning_roadmaps tables"""
    
    # Create learning_resources table
    op.create_table(
        'learning_resources',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('platform', sa.String(100), nullable=False),
        sa.Column('url', sa.String(500), nullable=False),
        sa.Column('resource_type', sa.String(50), nullable=False),
        sa.Column('skills_covered', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('difficulty_level', sa.String(20), nullable=False),
        sa.Column('estimated_duration_hours', sa.Integer(), nullable=True),
        sa.Column('is_free', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('price_inr', sa.Integer(), nullable=True),
        sa.Column('rating', sa.Float(), nullable=True),
        sa.Column('language', sa.String(50), nullable=False, server_default='English'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('prerequisites', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('learning_outcomes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for learning_resources
    op.create_index('ix_learning_resources_platform', 'learning_resources', ['platform'])
    op.create_index('ix_learning_resources_difficulty', 'learning_resources', ['difficulty_level'])
    # GIN index for JSON array queries (PostgreSQL specific)
    op.create_index('ix_learning_resources_skills', 'learning_resources', ['skills_covered'], postgresql_using='gin')
    
    # Create learning_roadmaps table
    op.create_table(
        'learning_roadmaps',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('career_path_id', sa.String(), nullable=False),
        sa.Column('target_role', sa.String(255), nullable=True),
        sa.Column('total_weeks', sa.Integer(), nullable=True),
        sa.Column('skill_gaps', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('roadmap_data', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('completion_percentage', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('status', sa.String(50), nullable=False, server_default='active'),
        sa.Column('generated_at', sa.DateTime(), nullable=False),
        sa.Column('last_accessed_at', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['career_path_id'], ['career_paths.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for learning_roadmaps
    op.create_index('ix_learning_roadmaps_student', 'learning_roadmaps', ['student_id'])
    op.create_index('ix_learning_roadmaps_career', 'learning_roadmaps', ['career_path_id'])
    op.create_index('ix_learning_roadmaps_composite', 'learning_roadmaps', ['student_id', 'career_path_id'])
    op.create_index('ix_learning_roadmaps_status', 'learning_roadmaps', ['status'])


def downgrade() -> None:
    """Drop learning resources and roadmaps tables and indexes"""
    
    # Drop learning_roadmaps table and indexes
    op.drop_index('ix_learning_roadmaps_status', table_name='learning_roadmaps')
    op.drop_index('ix_learning_roadmaps_composite', table_name='learning_roadmaps')
    op.drop_index('ix_learning_roadmaps_career', table_name='learning_roadmaps')
    op.drop_index('ix_learning_roadmaps_student', table_name='learning_roadmaps')
    op.drop_table('learning_roadmaps')
    
    # Drop learning_resources table and indexes
    op.drop_index('ix_learning_resources_skills', table_name='learning_resources')
    op.drop_index('ix_learning_resources_difficulty', table_name='learning_resources')
    op.drop_index('ix_learning_resources_platform', table_name='learning_resources')
    op.drop_table('learning_resources')


