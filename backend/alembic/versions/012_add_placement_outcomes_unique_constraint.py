"""Add unique constraint on placement_outcomes (student_id, placement_year)

Revision ID: 012_add_placement_outcomes_unique_constraint
Revises: 011_add_university_admin
Create Date: 2025-10-20

This migration adds a unique constraint to ensure that each student can have
at most one placement outcome per placement year. This is essential for accurate
year-over-year placement rate calculations, as it guarantees that:

1. Every final-year student should have exactly one PlacementOutcome record per year
2. The `placed` field indicates whether the student was actually placed (True) or not (False)
3. Cohort sizes can be accurately computed using COUNT(DISTINCT student_id) for a given year

Data integrity approach:
- All students should have a PlacementOutcome record with placed=False by default
- When a student gets placed, the record is updated to placed=True with placement details
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '012_add_placement_outcomes_unique_constraint'
down_revision = '011_add_university_admin'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Add unique constraint on (student_id, placement_year).
    
    This ensures data integrity for year-over-year trend calculations by
    guaranteeing one placement record per student per year.
    
    Note: If there are duplicate records, they should be cleaned up before
    applying this migration. The constraint will fail if duplicates exist.
    """
    # Remove any potential duplicate records before adding constraint
    # This query keeps the first record (by created_at) for each (student_id, placement_year) pair
    # and deletes the rest. In production, you might want to handle this more carefully.
    
    # First, create a temporary table with the IDs to keep
    op.execute("""
        CREATE TEMP TABLE placement_outcomes_to_keep AS
        SELECT DISTINCT ON (student_id, placement_year) id
        FROM placement_outcomes
        ORDER BY student_id, placement_year, created_at ASC
    """)
    
    # Delete duplicates (keeping only the records in the temp table)
    op.execute("""
        DELETE FROM placement_outcomes
        WHERE id NOT IN (SELECT id FROM placement_outcomes_to_keep)
    """)
    
    # Now add the unique constraint
    op.create_unique_constraint(
        'uq_placement_outcomes_student_year',
        'placement_outcomes',
        ['student_id', 'placement_year']
    )


def downgrade() -> None:
    """Remove the unique constraint"""
    op.drop_constraint(
        'uq_placement_outcomes_student_year',
        'placement_outcomes',
        type_='unique'
    )

