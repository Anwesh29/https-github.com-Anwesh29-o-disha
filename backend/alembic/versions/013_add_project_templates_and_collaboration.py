"""add project templates and collaboration

Revision ID: 013_add_project_templates_and_collaboration
Revises: 012_add_content_models
Create Date: 2025-10-20 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '013_add_project_templates_and_collaboration'
down_revision = '012_add_content_models'
branch_labels = None
depends_on = None


def upgrade():
    """Create project_templates and project_collaborations tables, add collaboration fields to projects."""
    
    # Create project_templates table
    op.create_table(
        'project_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('domain', sa.String(length=100), nullable=False),
        sa.Column('difficulty', sa.String(length=20), nullable=False),
        sa.Column('skills_required', postgresql.JSONB, nullable=False),
        sa.Column('skills_learned', postgresql.JSONB, nullable=False),
        sa.Column('estimated_hours', sa.Integer(), nullable=False),
        sa.Column('learning_outcomes', postgresql.JSONB, nullable=False),
        sa.Column('example_features', postgresql.JSONB, nullable=False),
        sa.Column('tech_stack', postgresql.JSONB, nullable=False),
        sa.Column('prerequisites', postgresql.JSONB, nullable=True),
        sa.Column('difficulty_level', sa.Integer(), nullable=False),
        sa.Column('resource_links', postgresql.JSONB, nullable=True),
        sa.Column('github_examples', postgresql.JSONB, nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('usage_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('avg_completion_rate', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for project_templates
    op.create_index('ix_project_templates_domain', 'project_templates', ['domain'])
    op.create_index('ix_project_templates_difficulty', 'project_templates', ['difficulty'])
    op.create_index('ix_project_templates_domain_difficulty', 'project_templates', ['domain', 'difficulty'])
    op.create_index(
        'ix_project_templates_skills_required',
        'project_templates',
        ['skills_required'],
        postgresql_using='gin'
    )
    op.create_index(
        'ix_project_templates_skills_learned',
        'project_templates',
        ['skills_learned'],
        postgresql_using='gin'
    )
    
    # Add collaboration fields to projects table
    op.add_column('projects', sa.Column('collaboration_enabled', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('projects', sa.Column('team_members', postgresql.JSONB, nullable=True))
    op.add_column('projects', sa.Column('collaboration_status', sa.String(length=50), nullable=False, server_default='solo'))
    op.add_column('projects', sa.Column('github_repo_stats', postgresql.JSONB, nullable=True))
    op.add_column('projects', sa.Column('github_last_synced', sa.DateTime(), nullable=True))
    
    # Create project_collaborations table
    op.create_table(
        'project_collaborations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('project_id', sa.String(length=36), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('collaboration_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='pending'),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create unique constraint on (project_id, student_id)
    op.create_unique_constraint('uq_proj_collab_project_student', 'project_collaborations', ['project_id', 'student_id'])
    
    # Create indexes for project_collaborations
    op.create_index('ix_project_collaborations_project', 'project_collaborations', ['project_id'])
    op.create_index('ix_project_collaborations_student', 'project_collaborations', ['student_id'])
    op.create_index('ix_project_collaborations_status', 'project_collaborations', ['status'])
    # Note: ix_project_collaborations_project_student removed - redundant with unique constraint which creates its own index
    op.create_index('ix_project_collaborations_student_status_created', 'project_collaborations', ['student_id', 'status', 'created_at'])


def downgrade():
    """Drop project_collaborations and project_templates tables, remove collaboration fields from projects."""
    
    # Drop indexes for project_collaborations
    op.drop_index('ix_project_collaborations_student_status_created', table_name='project_collaborations')
    op.drop_index('ix_project_collaborations_status', table_name='project_collaborations')
    op.drop_index('ix_project_collaborations_student', table_name='project_collaborations')
    op.drop_index('ix_project_collaborations_project', table_name='project_collaborations')
    
    # Drop unique constraint before dropping table
    op.drop_constraint('uq_proj_collab_project_student', 'project_collaborations', type_='unique')
    
    # Drop project_collaborations table
    op.drop_table('project_collaborations')
    
    # Remove collaboration fields from projects table
    op.drop_column('projects', 'github_last_synced')
    op.drop_column('projects', 'github_repo_stats')
    op.drop_column('projects', 'collaboration_status')
    op.drop_column('projects', 'team_members')
    op.drop_column('projects', 'collaboration_enabled')
    
    # Drop indexes for project_templates
    op.drop_index('ix_project_templates_skills_learned', table_name='project_templates')
    op.drop_index('ix_project_templates_skills_required', table_name='project_templates')
    op.drop_index('ix_project_templates_domain_difficulty', table_name='project_templates')
    op.drop_index('ix_project_templates_difficulty', table_name='project_templates')
    op.drop_index('ix_project_templates_domain', table_name='project_templates')
    
    # Drop project_templates table
    op.drop_table('project_templates')

