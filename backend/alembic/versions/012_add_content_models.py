"""add content models

Revision ID: 012_add_content_models
Revises: 011_add_university_admin
Create Date: 2025-10-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '012_add_content_models'
down_revision = '011_add_university_admin'
branch_labels = None
depends_on = None


def upgrade():
    """Create content_articles and content_engagements tables."""
    
    # Create content_articles table
    op.create_table(
        'content_articles',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('content_type', sa.String(length=50), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('tags', postgresql.JSONB, nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('content_body', sa.Text(), nullable=False),
        sa.Column('author', sa.String(length=255), nullable=True),
        sa.Column('source_url', sa.String(length=500), nullable=True),
        sa.Column('source_type', sa.String(length=50), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('published_at', sa.DateTime(), nullable=False),
        sa.Column('is_featured', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
        sa.Column('view_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('engagement_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for content_articles
    op.create_index('ix_content_articles_type', 'content_articles', ['content_type'])
    op.create_index('ix_content_articles_category', 'content_articles', ['category'])
    op.create_index(
        'ix_content_articles_published',
        'content_articles',
        ['published_at']
    )
    op.create_index(
        'ix_content_articles_active_published',
        'content_articles',
        ['is_active', 'published_at']
    )
    op.create_index(
        'ix_content_articles_tags',
        'content_articles',
        ['tags'],
        postgresql_using='gin'
    )
    
    # Create content_engagements table
    op.create_table(
        'content_engagements',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('content_id', sa.String(length=36), nullable=False),
        sa.Column('engagement_type', sa.String(length=50), nullable=False),
        sa.Column('engagement_score', sa.Integer(), nullable=True, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['content_id'], ['content_articles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for content_engagements
    op.create_index('ix_content_engagements_student', 'content_engagements', ['student_id'])
    op.create_index('ix_content_engagements_content', 'content_engagements', ['content_id'])
    op.create_index(
        'ix_content_engagements_student_content',
        'content_engagements',
        ['student_id', 'content_id']
    )
    op.create_index(
        'ix_content_engagements_student_type_created',
        'content_engagements',
        ['student_id', 'engagement_type', 'created_at']
    )


def downgrade():
    """Drop content_engagements and content_articles tables."""
    
    # Drop indexes for content_engagements
    op.drop_index('ix_content_engagements_student_type_created', table_name='content_engagements')
    op.drop_index('ix_content_engagements_student_content', table_name='content_engagements')
    op.drop_index('ix_content_engagements_content', table_name='content_engagements')
    op.drop_index('ix_content_engagements_student', table_name='content_engagements')
    
    # Drop content_engagements table
    op.drop_table('content_engagements')
    
    # Drop indexes for content_articles
    op.drop_index('ix_content_articles_tags', table_name='content_articles')
    op.drop_index('ix_content_articles_active_published', table_name='content_articles')
    op.drop_index('ix_content_articles_published', table_name='content_articles')
    op.drop_index('ix_content_articles_category', table_name='content_articles')
    op.drop_index('ix_content_articles_type', table_name='content_articles')
    
    # Drop content_articles table
    op.drop_table('content_articles')

