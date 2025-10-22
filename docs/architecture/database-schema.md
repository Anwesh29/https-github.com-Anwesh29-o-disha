# Database Schema - Authentication & User Management

## Overview

This document describes the database schema for the authentication and user management system. The database uses PostgreSQL with async SQLAlchemy ORM.

## Entity Relationship Diagram

```mermaid
erDiagram
    COLLEGES ||--o{ STUDENTS : "affiliated_with"
    STUDENTS ||--o{ REFRESH_TOKENS : "owns"
    EMPLOYERS ||--o{ REFRESH_TOKENS : "owns"

    COLLEGES {
        string id PK "UUID"
        string name "College name"
        string bput_code UK "BPUT code"
        string city
        string district
        enum subscription_tier "basic/professional/enterprise"
        datetime subscription_valid_until
        datetime created_at
        datetime updated_at
    }

    STUDENTS {
        string id PK "UUID"
        string email UK "Unique email"
        string password_hash "Bcrypt hash"
        string first_name
        string last_name
        string college_id FK
        string branch "Engineering branch"
        int year "1-4"
        float cgpa "0-10 scale"
        string phone
        string github_url
        string linkedin_url
        int career_readiness_score "0-100"
        int profile_completeness "0-100"
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    EMPLOYERS {
        string id PK "UUID"
        string email UK "Unique email"
        string password_hash "Bcrypt hash"
        string company_name
        string industry
        string company_size
        string website
        text description
        string logo_url
        string contact_person_name
        string contact_person_designation
        boolean verified
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    REFRESH_TOKENS {
        string id PK "UUID"
        string jti UK "JWT ID"
        string token_hash "SHA256 hash"
        string user_type "student/employer"
        string student_id FK
        string employer_id FK
        string parent_jti "Token family tracking"
        datetime issued_at
        datetime expires_at
        datetime last_used_at
        boolean used
        boolean family_invalidated
        text user_agent
        string ip_address
    }
```

## Table Definitions

### colleges

Stores BPUT affiliated educational institutions.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | VARCHAR(36) | PRIMARY KEY | UUID as string |
| name | VARCHAR(255) | NOT NULL | College name |
| bput_code | VARCHAR(50) | UNIQUE | BPUT affiliation code |
| city | VARCHAR(100) | | City location |
| district | VARCHAR(100) | | District |
| subscription_tier | ENUM | DEFAULT 'basic' | Subscription level (basic/professional/enterprise) |
| subscription_valid_until | TIMESTAMP | | Subscription expiry date |
| created_at | TIMESTAMP | NOT NULL | Record creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Indexes:**
- `idx_college_city` on `city` - For location-based queries

**Relationships:**
- One-to-many with `students` (a college has many students)

---

### students

Stores student user accounts with authentication and profile data.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | VARCHAR(36) | PRIMARY KEY | UUID as string |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Unique email for authentication |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password (NEVER store plain text) |
| first_name | VARCHAR(100) | NOT NULL | Student first name |
| last_name | VARCHAR(100) | NOT NULL | Student last name |
| college_id | VARCHAR(36) | FOREIGN KEY, NOT NULL | References colleges.id |
| branch | VARCHAR(100) | NOT NULL | Engineering branch (CSE, ECE, MECH, etc.) |
| year | INTEGER | NOT NULL | Current year (1-4) |
| cgpa | FLOAT | | CGPA on 0-10 scale |
| phone | VARCHAR(20) | | Contact phone number |
| github_url | VARCHAR(255) | | GitHub profile URL |
| linkedin_url | VARCHAR(255) | | LinkedIn profile URL |
| career_readiness_score | INTEGER | | Career readiness score 0-100 (calculated in future phase) |
| profile_completeness | INTEGER | DEFAULT 0 | Profile completion percentage |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |
| created_at | TIMESTAMP | NOT NULL | Account creation time |
| updated_at | TIMESTAMP | NOT NULL | Last profile update time |

**Indexes:**
- `ix_students_email` on `email` - For login queries
- `ix_students_college_id` on `college_id` - For college student queries
- `idx_student_college_branch_year` on `(college_id, branch, year)` - Composite index for common queries

**Relationships:**
- Many-to-one with `colleges` (student belongs to one college)
- One-to-many with `refresh_tokens` (CASCADE DELETE)

**Security Note:** The `password_hash` column stores bcrypt hashed passwords. Never store or return plain text passwords.

---

### employers

Stores employer/recruiter user accounts.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | VARCHAR(36) | PRIMARY KEY | UUID as string |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Unique email for authentication |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| company_name | VARCHAR(255) | NOT NULL | Company/organization name |
| industry | VARCHAR(100) | | Industry sector |
| company_size | VARCHAR(50) | | Company size (startup, small, medium, large, enterprise) |
| website | VARCHAR(255) | | Company website URL |
| description | TEXT | | Company description |
| logo_url | VARCHAR(500) | | Company logo URL (S3) |
| contact_person_name | VARCHAR(200) | | HR contact person name |
| contact_person_designation | VARCHAR(100) | | HR contact designation |
| verified | BOOLEAN | DEFAULT FALSE | Email/company verification status |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |
| created_at | TIMESTAMP | NOT NULL | Account creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Indexes:**
- `ix_employers_email` on `email` - For login queries
- `idx_employer_company_name` on `company_name` - For search queries

**Relationships:**
- One-to-many with `refresh_tokens` (CASCADE DELETE)

---

### refresh_tokens

Stores refresh tokens with rotation and reuse detection for secure authentication.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | VARCHAR(36) | PRIMARY KEY | UUID as string |
| jti | VARCHAR(36) | UNIQUE, NOT NULL | JWT ID - unique token identifier |
| token_hash | VARCHAR(64) | NOT NULL | SHA256 hash of token string |
| user_type | VARCHAR(20) | NOT NULL | 'student' or 'employer' |
| student_id | VARCHAR(36) | FOREIGN KEY | References students.id (if user_type=student) |
| employer_id | VARCHAR(36) | FOREIGN KEY | References employers.id (if user_type=employer) |
| parent_jti | VARCHAR(36) | | JTI of parent token (for token family tracking) |
| issued_at | TIMESTAMP | NOT NULL | Token creation time |
| expires_at | TIMESTAMP | NOT NULL | Absolute expiration time |
| last_used_at | TIMESTAMP | | Last time token was used for refresh |
| used | BOOLEAN | DEFAULT FALSE | True if token was already used (one-time use) |
| family_invalidated | BOOLEAN | DEFAULT FALSE | True if reuse detected - invalidates entire family |
| user_agent | TEXT | | Browser/device user agent string |
| ip_address | VARCHAR(45) | | IP address (IPv4 or IPv6) |

**Indexes:**
- `ix_refresh_tokens_jti` on `jti` - For token lookup
- `ix_refresh_tokens_token_hash` on `token_hash` - For token verification
- `idx_refresh_token_student` on `(user_type, student_id)` - Composite index
- `idx_refresh_token_employer` on `(user_type, employer_id)` - Composite index

**Relationships:**
- Many-to-one with `students` (CASCADE DELETE on student deletion)
- Many-to-one with `employers` (CASCADE DELETE on employer deletion)

**Security Features:**
- **Token Rotation:** Each refresh generates a new token and marks the old one as used
- **Reuse Detection:** If a used token is presented again, the entire token family is invalidated (potential security breach)
- **Token Families:** Tokens track their parent via `parent_jti` for family-based invalidation
- **Server-side Storage:** Tokens stored server-side enable revocation and reuse detection

---

## Design Decisions

### Separate Student and Employer Tables

Students and employers have different attributes and workflows, justifying separate tables:
- Students have college affiliations, branches, CGPA, career readiness scores
- Employers have company info, industry, verification status
- Different authorization and access patterns

### UUIDs as Primary Keys

Using UUIDs (stored as strings) instead of auto-incrementing integers:
- ✅ Distributed system friendly (no coordination needed)
- ✅ Security: Non-sequential IDs prevent enumeration attacks
- ✅ Scalability: Easy to merge databases or partition data
- ✅ Frontend friendly: Can generate IDs client-side if needed

### Refresh Token Security Model

The refresh token system implements OAuth 2.0 best practices:

1. **Server-side Storage:** Tokens stored in database (not just JWT) enables:
   - Revocation on logout or password change
   - Reuse detection for security breach identification
   - Tracking active sessions per user

2. **Token Rotation:** Each refresh returns new access + refresh tokens:
   - Old refresh token marked as `used=true`
   - New token references old via `parent_jti`
   - Limits exposure window if token is stolen

3. **Reuse Detection:** If used token is presented again:
   - Indicates token theft/replay attack
   - System invalidates entire token family (`family_invalidated=true`)
   - Forces user to re-authenticate

4. **Token Hashing:** Store SHA256 hash, not plain token:
   - Database breach doesn't expose usable tokens
   - Similar to password hashing best practice

### Timestamps and Soft Deletes

All tables have `created_at` and `updated_at` for audit trail. The `is_active` flag enables soft deletes:
- Preserve data for analytics and compliance
- Can reactivate accounts if needed
- Prevents orphaned foreign key issues

---

## Placement Outcomes

### placement_outcomes

Stores historical placement data for ML training and analytics. This table has a critical data integrity guarantee.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | VARCHAR(36) | PRIMARY KEY | UUID as string |
| student_id | VARCHAR(36) | FOREIGN KEY, NOT NULL | References students.id (CASCADE DELETE) |
| company_name | VARCHAR(255) | NOT NULL | Company where placed |
| job_title | VARCHAR(255) | NOT NULL | Job title/role |
| salary_lpa | FLOAT | NOT NULL | Annual salary in lakhs (e.g., 4.5 for ₹4.5 LPA) |
| placement_type | VARCHAR(50) | NOT NULL | Type: campus_placement, off_campus, internship_conversion, higher_studies |
| placed | BOOLEAN | NOT NULL | True if actually placed, False if unplaced |
| placement_year | INTEGER | NOT NULL | Year of placement (e.g., 2024) |
| location | VARCHAR(255) | | Job location |
| is_core_branch | BOOLEAN | DEFAULT FALSE | Whether placement is in core engineering field |
| created_at | TIMESTAMP | NOT NULL | Record creation time |

**Indexes:**
- `ix_placement_outcomes_student` on `student_id` - For student placement history
- `ix_placement_outcomes_year` on `placement_year` - For yearly analytics
- `ix_placement_outcomes_placed` on `placed` - For filtering placed/unplaced
- `ix_placement_outcomes_year_placed` on `(placement_year, placed)` - Composite for yearly reports

**Unique Constraint:**
- `uq_placement_outcomes_student_year` on `(student_id, placement_year)` - **Critical for data integrity**

**Data Integrity Guarantee:**

This table enforces a critical invariant: **each student can have at most ONE placement outcome per placement year**. This is enforced by the unique constraint `(student_id, placement_year)`.

**Required Data Model:**
1. Every final-year student MUST have a `PlacementOutcome` record for their graduation year
2. The record is created with `placed=False` by default (when the academic year starts)
3. When a student gets placed, the record is updated to `placed=True` with placement details
4. This ensures unplaced students are included in cohort calculations

**Why This Matters:**
- **Accurate Analytics:** Cohort size = COUNT(DISTINCT student_id) for a year includes ALL students
- **Correct Placement Rate:** (placed students / cohort size) * 100 is accurate, not overestimated
- **YoY Trends:** Year-over-year comparisons use consistent denominators
- **No Missing Data:** Unplaced students without records no longer skew statistics

**Usage in Analytics:**
```sql
-- Correct placement rate calculation
SELECT 
  placement_year,
  COUNT(*) as cohort_size,
  SUM(CASE WHEN placed THEN 1 ELSE 0 END) as placed_count,
  (SUM(CASE WHEN placed THEN 1 ELSE 0 END)::float / COUNT(*) * 100) as placement_rate
FROM placement_outcomes
WHERE student_id IN (SELECT id FROM students WHERE college_id = :college_id)
GROUP BY placement_year;
```

**Migration:** Added in migration `012_add_placement_outcomes_unique_constraint`

---

## Future Extensions

Subsequent phases will add tables for:

- **student_skills** - Student skill proficiency
- **certifications** - Student certifications
- **projects** - Student project portfolio
- **experiences** - Work/internship experience
- **jobs** - Job postings by employers
- **applications** - Student job applications
- **assessments** - Skill assessments
- **recommendations** - AI career recommendations
- **notifications** - User notifications

These will reference the `students` and `employers` tables established in this phase.

---

## Migration History

| Version | Date | Description |
|---------|------|-------------|
| Initial | 2024 | Initial schema with authentication and user management |

For migration commands, see [backend/README.md](../../backend/README.md#database-migrations).

