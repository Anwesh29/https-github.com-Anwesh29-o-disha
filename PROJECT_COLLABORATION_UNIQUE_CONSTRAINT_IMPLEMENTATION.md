# Project Collaboration Unique Constraint Implementation Summary

## Overview
This document summarizes the implementation of the database-level unique constraint on `(project_id, student_id)` for the `ProjectCollaboration` model to prevent duplicate collaboration requests and handle race conditions.

## Implementation Details

### 1. Database Migration ✅

**File:** `backend/alembic/versions/014_add_unique_constraint_project_collaboration.py`

**Changes:**
- **Data-fix step:** Removes duplicate rows before adding constraint, keeping the **most recent** row (ORDER BY created_at DESC) for each (project_id, student_id) pair
- **Drops redundant index:** Removes `ix_project_collaborations_project_student` composite index (redundant since unique constraint creates its own index)
- **Creates unique constraint:** `uq_proj_collab_project_student` on (project_id, student_id)
- **Downgrade support:** Properly reverses all changes (drops constraint, recreates index)

**SQL Logic:**
```sql
-- Data-fix: Remove duplicates, keep most recent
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
)

-- Drop redundant index
DROP INDEX ix_project_collaborations_project_student;

-- Create unique constraint (automatically creates unique index)
ALTER TABLE project_collaborations 
ADD CONSTRAINT uq_proj_collab_project_student 
UNIQUE (project_id, student_id);
```

### 2. Model Update ✅

**File:** `backend/models/project_collaboration.py`

**Changes:**
- Removed redundant `Index('ix_project_collaborations_project_student', 'project_id', 'student_id')` from `__table_args__`
- Added comment explaining why it was removed
- Kept `UniqueConstraint('project_id', 'student_id', name='uq_proj_collab_project_student')`

**Remaining Indexes:**
- `ix_project_collaborations_project` - Single column index on project_id
- `ix_project_collaborations_student` - Single column index on student_id
- `ix_project_collaborations_status` - Single column index on status
- `ix_project_collaborations_student_status_created` - Composite index for collaboration history queries

### 3. Application Logic ✅

**File:** `backend/routers/projects.py`

**Existing implementation (no changes needed):**

**Pre-insert check (lines 426-440):**
```python
# Check for existing pending/active requests to prevent duplicates
existing_query = select(ProjectCollaboration).where(
    and_(
        ProjectCollaboration.project_id == project_id,
        ProjectCollaboration.student_id == request.target_student_id,
        ProjectCollaboration.status.in_(['pending', 'accepted', 'active'])
    )
)
existing_result = await db.execute(existing_query)
existing_collaboration = existing_result.scalar_one_or_none()

if existing_collaboration:
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"A {existing_collaboration.status} collaboration request already exists for this student"
    )
```

**IntegrityError handling (lines 453-462):**
```python
try:
    await db.commit()
    await db.refresh(collaboration)
except IntegrityError:
    await db.rollback()
    # Database unique constraint violation - duplicate request
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Collaboration request already exists"
    )
```

**Benefits:**
- Pre-insert check provides fast-path rejection with friendly error messages
- IntegrityError handling catches race conditions where concurrent requests bypass the check
- Two-layer defense: application-level (performance) + database-level (correctness)

### 4. Tests ✅

**File:** `backend/tests/test_project_endpoints.py`

**Existing tests (no changes needed):**

**Test 1: `test_duplicate_collaboration_request_prevention` (lines 148-247)**
- Creates a project and target student
- Sends first collaboration request → expects 200 OK
- Sends second collaboration request with **different collaboration_type** → expects 409 Conflict
- Verifies only **one** collaboration record exists in database
- Validates that uniqueness is enforced on (project_id, student_id) only, not including other fields

**Test 2: `test_database_constraint_prevents_duplicates` (lines 250-352)**
- Directly inserts into database, bypassing application-level checks
- First insert succeeds
- Second insert with same (project_id, student_id) but different type/status → expects IntegrityError
- Verifies error message contains "uq_proj_collab_project_student" or "unique constraint" or "duplicate key"
- Confirms only one record exists after failed insert

### 5. Documentation ✅

**File:** `docs/architecture/project-collaboration-system.md`

**Updated sections:**

**Indexes (lines 216-219):**
```markdown
**Indexes:**
- project_id, student_id, status (B-tree indexes for filtering)
- (student_id, status, created_at) composite index for efficient query on collaboration history
- Note: Composite index on (project_id, student_id) is NOT created separately as the unique constraint automatically creates its own unique index
```

**Constraints (lines 221-226):**
```markdown
**Constraints:**
- Unique constraint `uq_proj_collab_project_student` on (project_id, student_id) to prevent duplicate collaboration requests
- This constraint is enforced at the database level to handle race conditions that could bypass application-level checks
- PostgreSQL automatically creates a unique index for this constraint, serving both uniqueness enforcement and query optimization
- Application layer performs pre-insert checks as a fast path to provide friendly error messages
- IntegrityError exceptions are caught and translated to HTTP 409 Conflict responses
```

## Verification Checklist

### Migration
- [x] Migration 014 exists and is properly structured
- [x] Data-fix step removes duplicates (keeping most recent)
- [x] Drops redundant composite index
- [x] Creates unique constraint `uq_proj_collab_project_student`
- [x] Downgrade function properly reverses all changes
- [x] Revision chain is correct (013 → 014)

### Model
- [x] UniqueConstraint declared with exact name `uq_proj_collab_project_student`
- [x] Redundant composite index removed
- [x] Comment explains why index was removed
- [x] Other necessary indexes remain

### Application Logic
- [x] Pre-insert existence check provides fast-path error
- [x] IntegrityError caught and handled
- [x] Returns HTTP 409 Conflict on duplicates
- [x] Friendly error messages for users

### Tests
- [x] Test for endpoint-level duplicate prevention exists
- [x] Test for database constraint enforcement exists
- [x] Tests verify exactly one row exists after duplicate attempt
- [x] Tests check for proper HTTP 409 response
- [x] Tests validate IntegrityError contains constraint name

### Documentation
- [x] Uses exact constraint name `uq_proj_collab_project_student`
- [x] Explains race condition handling
- [x] Documents index strategy (unique constraint creates index)
- [x] Describes two-layer defense (app + DB)
- [x] Mentions HTTP 409 response

## Race Condition Handling

### Scenario: Concurrent Duplicate Requests

**Without DB constraint:**
```
Time  Thread 1                          Thread 2
----  ---------------------------------  ---------------------------------
T1    Check for existing → None found
T2                                       Check for existing → None found
T3    Insert collaboration (success)
T4                                       Insert collaboration (success ❌)
      RESULT: Two duplicate rows exist
```

**With DB constraint:**
```
Time  Thread 1                          Thread 2
----  ---------------------------------  ---------------------------------
T1    Check for existing → None found
T2                                       Check for existing → None found
T3    Insert collaboration (success)
T4                                       Insert collaboration → IntegrityError ✅
      RESULT: Only one row exists, Thread 2 gets HTTP 409
```

## PostgreSQL Unique Index Behavior

When a unique constraint is created, PostgreSQL automatically creates a unique B-tree index to enforce it. This index serves dual purposes:
1. **Uniqueness enforcement:** Prevents duplicate (project_id, student_id) pairs
2. **Query optimization:** Speeds up lookups on these columns

Therefore, creating a separate composite index on (project_id, student_id) is redundant and wastes storage space.

**Index created by constraint:**
```sql
-- Automatically created by PostgreSQL
CREATE UNIQUE INDEX uq_proj_collab_project_student 
ON project_collaborations (project_id, student_id);
```

## Implementation Alignment

| Component | Constraint Name | Status |
|-----------|----------------|--------|
| Model | `uq_proj_collab_project_student` | ✅ Matches |
| Migration | `uq_proj_collab_project_student` | ✅ Matches |
| Documentation | `uq_proj_collab_project_student` | ✅ Matches |
| Tests | Checks for this constraint | ✅ Matches |

## Summary

All deliverables from the verification comment have been successfully implemented:

1. **Migration updated:** Migration 014 adds the unique constraint with safe data-fix and downgrade
2. **Application logic verified:** Pre-insert check and IntegrityError handling already in place
3. **Index reviewed:** Redundant composite index removed, unique constraint index handles both uniqueness and queries
4. **Tests verified:** Comprehensive tests exist for both endpoint-level and database-level duplicate prevention
5. **Docs verified:** Documentation uses exact constraint name and explains race condition handling

The implementation now guarantees `(project_id, student_id)` uniqueness at the database level, eliminating the race condition window and ensuring data integrity even under high concurrency.

