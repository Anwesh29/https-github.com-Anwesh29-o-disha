"""Add interview_sessions and interview_questions tables

Revision ID: 010_add_interview_models
Revises: 009_add_resume_versions
Create Date: 2025-10-20

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '010_add_interview_models'
down_revision = '009_add_resume_versions'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create interview_questions and interview_sessions tables with indexes"""
    
    # Create interview_questions table
    op.create_table(
        'interview_questions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('question_type', sa.String(length=50), nullable=False),
        sa.Column('difficulty', sa.String(length=20), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('target_roles', postgresql.JSONB(), nullable=True),
        sa.Column('skills_tested', postgresql.JSONB(), nullable=True),
        sa.Column('sample_answer', sa.Text(), nullable=True),
        sa.Column('evaluation_criteria', postgresql.JSONB(), nullable=True),
        sa.Column('follow_up_questions', postgresql.JSONB(), nullable=True),
        sa.Column('usage_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('avg_score', sa.Float(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for interview_questions
    op.create_index('ix_interview_questions_type', 'interview_questions', ['question_type'])
    op.create_index('ix_interview_questions_difficulty', 'interview_questions', ['difficulty'])
    op.create_index('ix_interview_questions_category', 'interview_questions', ['category'])
    op.create_index('ix_interview_questions_roles', 'interview_questions', ['target_roles'], postgresql_using='gin')
    op.create_index('ix_interview_questions_skills', 'interview_questions', ['skills_tested'], postgresql_using='gin')
    
    # Create interview_sessions table
    op.create_table(
        'interview_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('student_id', sa.String(length=50), nullable=False),
        sa.Column('interview_type', sa.String(length=50), nullable=False),
        sa.Column('difficulty', sa.String(length=20), nullable=False),
        sa.Column('target_role', sa.String(length=255), nullable=True),
        sa.Column('questions_asked', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('questions_answered', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('overall_score', sa.Integer(), nullable=True),
        sa.Column('technical_score', sa.Float(), nullable=True),
        sa.Column('communication_score', sa.Float(), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='in_progress'),
        sa.Column('duration_minutes', sa.Integer(), nullable=True),
        sa.Column('transcript_id', sa.String(length=100), nullable=True),
        sa.Column('feedback_summary', sa.Text(), nullable=True),
        sa.Column('improvement_areas', postgresql.JSON(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for interview_sessions
    op.create_index('ix_interview_sessions_student', 'interview_sessions', ['student_id'])
    op.create_index('ix_interview_sessions_type', 'interview_sessions', ['interview_type'])
    op.create_index('ix_interview_sessions_completed', 'interview_sessions', [sa.text('completed_at DESC')])
    op.create_index('ix_interview_sessions_student_completed', 'interview_sessions', ['student_id', sa.text('completed_at DESC')])


def downgrade() -> None:
    """Drop interview_sessions and interview_questions tables with indexes"""
    
    # Drop interview_sessions indexes
    op.drop_index('ix_interview_sessions_student_completed', table_name='interview_sessions')
    op.drop_index('ix_interview_sessions_completed', table_name='interview_sessions')
    op.drop_index('ix_interview_sessions_type', table_name='interview_sessions')
    op.drop_index('ix_interview_sessions_student', table_name='interview_sessions')
    
    # Drop interview_sessions table
    op.drop_table('interview_sessions')
    
    # Drop interview_questions indexes
    op.drop_index('ix_interview_questions_skills', table_name='interview_questions')
    op.drop_index('ix_interview_questions_roles', table_name='interview_questions')
    op.drop_index('ix_interview_questions_category', table_name='interview_questions')
    op.drop_index('ix_interview_questions_difficulty', table_name='interview_questions')
    op.drop_index('ix_interview_questions_type', table_name='interview_questions')
    
    # Drop interview_questions table
    op.drop_table('interview_questions')

