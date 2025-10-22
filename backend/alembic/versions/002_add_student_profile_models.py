"""Add student profile models

Revision ID: 002_student_profile
Revises: 001_initial_schema
Create Date: 2025-10-18 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '002_student_profile'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add resume columns to students table
    op.add_column('students', sa.Column('resume_url', sa.String(length=500), nullable=True))
    op.add_column('students', sa.Column('resume_filename', sa.String(length=255), nullable=True))
    op.add_column('students', sa.Column('resume_uploaded_at', sa.DateTime(), nullable=True))
    
    # Create student_skills table
    op.create_table('student_skills',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('skill_name', sa.String(length=100), nullable=False),
        sa.Column('proficiency_level', sa.Integer(), nullable=False),
        sa.Column('verified', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('source', sa.String(length=50), nullable=True),
        sa.Column('years_of_experience', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_student_skill_composite', 'student_skills', ['student_id', 'skill_name'], unique=True)
    op.create_index('ix_skill_name', 'student_skills', ['skill_name'], unique=False)
    op.create_index(op.f('ix_student_skills_student_id'), 'student_skills', ['student_id'], unique=False)
    
    # Create certifications table
    op.create_table('certifications',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('certification_name', sa.String(length=255), nullable=False),
        sa.Column('issuing_organization', sa.String(length=255), nullable=False),
        sa.Column('issue_date', sa.Date(), nullable=False),
        sa.Column('expiry_date', sa.Date(), nullable=True),
        sa.Column('credential_id', sa.String(length=255), nullable=True),
        sa.Column('credential_url', sa.String(length=500), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('verified', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_certification_student_id', 'certifications', ['student_id'], unique=False)
    op.create_index('ix_certification_issuing_org', 'certifications', ['issuing_organization'], unique=False)
    
    # Create projects table
    op.create_table('projects',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('tech_stack', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('role', sa.String(length=100), nullable=True),
        sa.Column('github_url', sa.String(length=500), nullable=True),
        sa.Column('demo_url', sa.String(length=500), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('is_featured', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('team_size', sa.Integer(), nullable=True),
        sa.Column('project_type', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_project_student_id', 'projects', ['student_id'], unique=False)
    op.create_index('ix_project_is_featured', 'projects', ['is_featured'], unique=False)


def downgrade() -> None:
    # Drop projects table
    op.drop_index('ix_project_is_featured', table_name='projects')
    op.drop_index('ix_project_student_id', table_name='projects')
    op.drop_table('projects')
    
    # Drop certifications table
    op.drop_index('ix_certification_issuing_org', table_name='certifications')
    op.drop_index('ix_certification_student_id', table_name='certifications')
    op.drop_table('certifications')
    
    # Drop student_skills table
    op.drop_index(op.f('ix_student_skills_student_id'), table_name='student_skills')
    op.drop_index('ix_skill_name', table_name='student_skills')
    op.drop_index('ix_student_skill_composite', table_name='student_skills')
    op.drop_table('student_skills')
    
    # Remove resume columns from students table
    op.drop_column('students', 'resume_uploaded_at')
    op.drop_column('students', 'resume_filename')
    op.drop_column('students', 'resume_url')






