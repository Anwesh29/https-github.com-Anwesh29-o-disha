"""
Add jobs and applications tables

Revision ID: 006_add_jobs_and_applications
Revises: 005_add_learning_resources_and_roadmaps
Create Date: 2025-10-19 14:30:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '006_add_jobs_and_applications'
down_revision = '005_add_learning_resources_and_roadmaps'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create jobs, job_skills, and applications tables."""
    
    # Create jobs table
    op.create_table(
        'jobs',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('employer_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('job_type', sa.String(length=50), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('remote_allowed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('salary_min', sa.Integer(), nullable=True),
        sa.Column('salary_max', sa.Integer(), nullable=True),
        sa.Column('experience_required', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('openings', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('application_deadline', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='active'),
        sa.Column('views_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('applications_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['employer_id'], ['employers.id'], ondelete='CASCADE')
    )
    
    # Create indexes for jobs table
    op.create_index('ix_jobs_employer', 'jobs', ['employer_id'])
    op.create_index('ix_jobs_status', 'jobs', ['status'])
    op.create_index('ix_jobs_job_type', 'jobs', ['job_type'])
    op.create_index('ix_jobs_location', 'jobs', ['location'])
    op.create_index('ix_jobs_status_created', 'jobs', ['status', 'created_at'])
    
    # Create job_skills table
    op.create_table(
        'job_skills',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('job_id', sa.String(), nullable=False),
        sa.Column('skill_name', sa.String(length=100), nullable=False),
        sa.Column('importance', sa.String(length=20), nullable=False),
        sa.Column('min_proficiency', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.id'], ondelete='CASCADE')
    )
    
    # Create indexes for job_skills table
    op.create_index('ix_job_skills_job', 'job_skills', ['job_id'])
    op.create_index('ix_job_skills_skill', 'job_skills', ['skill_name'])
    op.create_index('ix_job_skills_composite', 'job_skills', ['job_id', 'importance'])
    
    # Create applications table
    op.create_table(
        'applications',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('job_id', sa.String(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='applied'),
        sa.Column('match_score', sa.Integer(), nullable=True),
        sa.Column('cover_letter', sa.Text(), nullable=True),
        sa.Column('resume_version', sa.String(length=100), nullable=True),
        sa.Column('applied_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('viewed_by_employer', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('viewed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('student_id', 'job_id', name='uq_student_job_application')
    )
    
    # Create indexes for applications table
    op.create_index('ix_applications_student', 'applications', ['student_id'])
    op.create_index('ix_applications_job', 'applications', ['job_id'])
    op.create_index('ix_applications_status', 'applications', ['status'])
    op.create_index('ix_applications_student_date', 'applications', ['student_id', 'applied_at'])
    op.create_index('ix_applications_job_ranking', 'applications', ['job_id', 'status', 'match_score'])


def downgrade() -> None:
    """Drop jobs, job_skills, and applications tables."""
    
    # Drop applications table and its indexes
    op.drop_index('ix_applications_job_ranking', table_name='applications')
    op.drop_index('ix_applications_student_date', table_name='applications')
    op.drop_index('ix_applications_status', table_name='applications')
    op.drop_index('ix_applications_job', table_name='applications')
    op.drop_index('ix_applications_student', table_name='applications')
    op.drop_table('applications')
    
    # Drop job_skills table and its indexes
    op.drop_index('ix_job_skills_composite', table_name='job_skills')
    op.drop_index('ix_job_skills_skill', table_name='job_skills')
    op.drop_index('ix_job_skills_job', table_name='job_skills')
    op.drop_table('job_skills')
    
    # Drop jobs table and its indexes
    op.drop_index('ix_jobs_status_created', table_name='jobs')
    op.drop_index('ix_jobs_location', table_name='jobs')
    op.drop_index('ix_jobs_job_type', table_name='jobs')
    op.drop_index('ix_jobs_status', table_name='jobs')
    op.drop_index('ix_jobs_employer', table_name='jobs')
    op.drop_table('jobs')

