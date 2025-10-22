"""Add resume_versions table

Revision ID: 009_add_resume_versions
Revises: 008_add_placement_outcomes
Create Date: 2025-10-20

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '009_add_resume_versions'
down_revision = '008_add_placement_outcomes'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create resume_versions table and indexes"""
    # Create resume_versions table
    op.create_table(
        'resume_versions',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('student_id', sa.String(), nullable=False),
        sa.Column('version_name', sa.String(length=100), nullable=False),
        sa.Column('version_type', sa.String(length=50), nullable=False),
        sa.Column('resume_url', sa.String(length=500), nullable=False),
        sa.Column('resume_filename', sa.String(length=255), nullable=False),
        sa.Column('file_format', sa.String(length=20), nullable=False),
        sa.Column('is_primary', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('ats_score', sa.Integer(), nullable=True),
        sa.Column('quality_score', sa.Integer(), nullable=True),
        sa.Column('parsed_data', postgresql.JSON(), nullable=True),
        sa.Column('applications_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('response_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('interview_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('success_rate', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for efficient queries
    op.create_index('ix_resume_versions_student', 'resume_versions', ['student_id'])
    op.create_index('ix_resume_versions_primary', 'resume_versions', ['is_primary'])
    op.create_index('ix_resume_versions_student_type', 'resume_versions', ['student_id', 'version_type'])


def downgrade() -> None:
    """Drop resume_versions table and indexes"""
    # Drop indexes
    op.drop_index('ix_resume_versions_student_type', table_name='resume_versions')
    op.drop_index('ix_resume_versions_primary', table_name='resume_versions')
    op.drop_index('ix_resume_versions_student', table_name='resume_versions')
    
    # Drop table
    op.drop_table('resume_versions')

