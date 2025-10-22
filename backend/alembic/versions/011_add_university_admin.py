"""Add university_admins table for placement officer authentication

Revision ID: 011_add_university_admin
Revises: 010_add_interview_models
Create Date: 2025-10-20

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '011_add_university_admin'
down_revision = '010_add_interview_models'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create university_admins table with indexes"""
    
    # Create university_admins table
    op.create_table(
        'university_admins',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('designation', sa.String(length=100), nullable=False),
        sa.Column('college_id', sa.String(), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='placement_officer'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    # Create indexes for university_admins
    op.create_index('ix_university_admins_email', 'university_admins', ['email'], unique=True)
    op.create_index('ix_university_admins_college', 'university_admins', ['college_id'])
    op.create_index('ix_university_admins_college_role', 'university_admins', ['college_id', 'role'])
    
    # Add university_admin_id column to refresh_tokens table
    op.add_column('refresh_tokens', 
        sa.Column('university_admin_id', sa.String(), nullable=True)
    )
    
    # Add foreign key constraint for university_admin_id
    op.create_foreign_key(
        'fk_refresh_tokens_university_admin',
        'refresh_tokens', 'university_admins',
        ['university_admin_id'], ['id'],
        ondelete='CASCADE'
    )
    
    # Create index for refresh_tokens university_admin lookups
    op.create_index(
        'idx_refresh_token_university_admin',
        'refresh_tokens',
        ['user_type', 'university_admin_id']
    )


def downgrade() -> None:
    """Drop university_admins table and related columns"""
    
    # Drop refresh_tokens indexes and constraints for university_admin
    op.drop_index('idx_refresh_token_university_admin', table_name='refresh_tokens')
    op.drop_constraint('fk_refresh_tokens_university_admin', 'refresh_tokens', type_='foreignkey')
    op.drop_column('refresh_tokens', 'university_admin_id')
    
    # Drop university_admins indexes
    op.drop_index('ix_university_admins_college_role', table_name='university_admins')
    op.drop_index('ix_university_admins_college', table_name='university_admins')
    op.drop_index('ix_university_admins_email', table_name='university_admins')
    
    # Drop university_admins table
    op.drop_table('university_admins')

