"""Initial schema with auth models

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-10-18 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create subscription_tier_enum type
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'subscription_tier_enum') THEN
                CREATE TYPE subscription_tier_enum AS ENUM ('basic', 'professional', 'enterprise');
            END IF;
        END$$;
    """)
    subscription_tier_enum = postgresql.ENUM('basic', 'professional', 'enterprise', name='subscription_tier_enum', create_type=False)
    
    # Create colleges table
    op.create_table('colleges',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('bput_code', sa.String(length=50), nullable=True),
    sa.Column('city', sa.String(length=100), nullable=True),
    sa.Column('district', sa.String(length=100), nullable=True),
    sa.Column('subscription_tier', subscription_tier_enum, nullable=False),
    sa.Column('subscription_valid_until', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('bput_code')
    )
    op.create_index('idx_college_city', 'colleges', ['city'], unique=False)
    
    # Create students table
    op.create_table('students',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('first_name', sa.String(length=100), nullable=False),
    sa.Column('last_name', sa.String(length=100), nullable=False),
    sa.Column('college_id', sa.String(), nullable=False),
    sa.Column('branch', sa.String(length=100), nullable=False),
    sa.Column('year', sa.Integer(), nullable=False),
    sa.Column('cgpa', sa.Float(), nullable=True),
    sa.Column('phone', sa.String(length=20), nullable=True),
    sa.Column('github_url', sa.String(length=255), nullable=True),
    sa.Column('linkedin_url', sa.String(length=255), nullable=True),
    sa.Column('career_readiness_score', sa.Integer(), nullable=True),
    sa.Column('profile_completeness', sa.Integer(), nullable=False),
    sa.Column('is_active', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email')
    )
    op.create_index('idx_student_college_branch_year', 'students', ['college_id', 'branch', 'year'], unique=False)
    op.create_index(op.f('ix_students_college_id'), 'students', ['college_id'], unique=False)
    op.create_index(op.f('ix_students_email'), 'students', ['email'], unique=False)
    
    # Create employers table
    op.create_table('employers',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('company_name', sa.String(length=255), nullable=False),
    sa.Column('industry', sa.String(length=100), nullable=True),
    sa.Column('company_size', sa.String(length=50), nullable=True),
    sa.Column('website', sa.String(length=255), nullable=True),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('logo_url', sa.String(length=500), nullable=True),
    sa.Column('contact_person_name', sa.String(length=200), nullable=True),
    sa.Column('contact_person_designation', sa.String(length=100), nullable=True),
    sa.Column('verified', sa.Boolean(), nullable=False),
    sa.Column('is_active', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email')
    )
    op.create_index('idx_employer_company_name', 'employers', ['company_name'], unique=False)
    op.create_index(op.f('ix_employers_email'), 'employers', ['email'], unique=False)
    
    # Create refresh_tokens table
    op.create_table('refresh_tokens',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('jti', sa.String(length=36), nullable=False),
    sa.Column('token_hash', sa.String(length=64), nullable=False),
    sa.Column('user_type', sa.String(length=20), nullable=False),
    sa.Column('student_id', sa.String(), nullable=True),
    sa.Column('employer_id', sa.String(), nullable=True),
    sa.Column('parent_jti', sa.String(length=36), nullable=True),
    sa.Column('issued_at', sa.DateTime(), nullable=False),
    sa.Column('expires_at', sa.DateTime(), nullable=False),
    sa.Column('last_used_at', sa.DateTime(), nullable=True),
    sa.Column('used', sa.Boolean(), nullable=False),
    sa.Column('family_invalidated', sa.Boolean(), nullable=False),
    sa.Column('user_agent', sa.Text(), nullable=True),
    sa.Column('ip_address', sa.String(length=45), nullable=True),
    sa.ForeignKeyConstraint(['employer_id'], ['employers.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('jti')
    )
    op.create_index('idx_refresh_token_employer', 'refresh_tokens', ['user_type', 'employer_id'], unique=False)
    op.create_index('idx_refresh_token_student', 'refresh_tokens', ['user_type', 'student_id'], unique=False)
    op.create_index(op.f('ix_refresh_tokens_employer_id'), 'refresh_tokens', ['employer_id'], unique=False)
    op.create_index(op.f('ix_refresh_tokens_jti'), 'refresh_tokens', ['jti'], unique=False)
    op.create_index(op.f('ix_refresh_tokens_student_id'), 'refresh_tokens', ['student_id'], unique=False)
    op.create_index(op.f('ix_refresh_tokens_token_hash'), 'refresh_tokens', ['token_hash'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index(op.f('ix_refresh_tokens_token_hash'), table_name='refresh_tokens')
    op.drop_index(op.f('ix_refresh_tokens_student_id'), table_name='refresh_tokens')
    op.drop_index(op.f('ix_refresh_tokens_jti'), table_name='refresh_tokens')
    op.drop_index(op.f('ix_refresh_tokens_employer_id'), table_name='refresh_tokens')
    op.drop_index('idx_refresh_token_student', table_name='refresh_tokens')
    op.drop_index('idx_refresh_token_employer', table_name='refresh_tokens')
    op.drop_table('refresh_tokens')
    
    op.drop_index(op.f('ix_employers_email'), table_name='employers')
    op.drop_index('idx_employer_company_name', table_name='employers')
    op.drop_table('employers')
    
    op.drop_index(op.f('ix_students_email'), table_name='students')
    op.drop_index(op.f('ix_students_college_id'), table_name='students')
    op.drop_index('idx_student_college_branch_year', table_name='students')
    op.drop_table('students')
    
    op.drop_index('idx_college_city', table_name='colleges')
    op.drop_table('colleges')
    
    # Drop enum type
    subscription_tier_enum = postgresql.ENUM('basic', 'professional', 'enterprise', name='subscription_tier_enum')
    subscription_tier_enum.drop(op.get_bind())

