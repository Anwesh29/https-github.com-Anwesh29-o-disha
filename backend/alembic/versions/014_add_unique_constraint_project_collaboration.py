"""add unique constraint project collaboration

Revision ID: 014_add_unique_constraint_project_collaboration
Revises: 013_add_project_templates_and_collaboration
Create Date: 2025-10-21 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '014_add_unique_constraint_project_collaboration'
down_revision = '013_add_project_templates_and_collaboration'
branch_labels = None
depends_on = None


def upgrade():
    """Add unique constraint on (project_id, student_id) to prevent duplicate collaboration requests."""
    
    # Check if constraint already exists (created by migration 013)
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_constraint 
                WHERE conname = 'uq_proj_collab_project_student'
            ) THEN
                -- Data-fix step: Remove duplicate rows before adding constraint
                DELETE FROM project_collaborations
                WHERE id IN (
                    SELECT id
                    FROM (
                        SELECT id,
                               ROW_NUMBER() OVER (
                                   PARTITION BY project_id, student_id
                                   ORDER BY created_at DESC
                               ) AS rn
                        FROM project_collaborations
                    ) t
                    WHERE t.rn > 1
                );
                
                -- Drop the redundant composite index (if exists)
                DROP INDEX IF EXISTS ix_project_collaborations_project_student;
                
                -- Add the unique constraint
                ALTER TABLE project_collaborations 
                ADD CONSTRAINT uq_proj_collab_project_student 
                UNIQUE (project_id, student_id);
            END IF;
        END$$;
    """)


def downgrade():
    """Remove unique constraint from project_collaborations."""
    
    # Drop the unique constraint
    op.drop_constraint(
        'uq_proj_collab_project_student',
        'project_collaborations',
        type_='unique'
    )
    
    # Recreate the composite index that was dropped in upgrade
    op.create_index(
        'ix_project_collaborations_project_student',
        'project_collaborations',
        ['project_id', 'student_id']
    )

