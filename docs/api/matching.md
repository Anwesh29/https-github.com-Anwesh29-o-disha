# Job-Student Matching API Documentation

## Overview

The Matching API provides intelligent bidirectional matching between students and jobs using a hybrid algorithm with 5 weighted components. This enables students to discover jobs that best fit their profile and helps employers identify top candidates efficiently.

**Base URL:** `http://localhost:8000/api/matching`

**Authentication:** All endpoints require JWT authentication via Bearer token.

---

## Matching Algorithm Components

The hybrid matching algorithm evaluates 5 key factors:

### 1. **Skill Matching (40% weight)**
- Uses TF-IDF vectorization and cosine similarity for semantic skill matching
- Distinguishes between required skills (70% weight) and preferred skills (30% weight)
- Considers proficiency levels
- Identifies both matching skills and skill gaps

### 2. **Experience Matching (20% weight)**
- Compares student's equivalent experience (projects, internships, certifications) vs job requirements
- Each project counts as 2 months of experience
- Each certification adds 1 month equivalent
- Proportional scoring with bonuses for exceeding requirements

### 3. **Cultural Fit (15% weight)**
- Location alignment: Same city (40%), same state (20%)
- Team collaboration indicators from project history
- Remote readiness based on collaboration tool skills

### 4. **Growth Potential (15% weight)**
- Career Readiness Score contribution (50%)
- Recent learning activity: Certifications in last 6 months (25%)
- Skill diversity across categories (25%)
- CRS trajectory (bonus for improving trend)

### 5. **Practical Factors (10% weight)**
- Year alignment: 4th year for full-time, 3rd year for internships (40%)
- CGPA threshold compliance (40%)
- Availability for start date (20%)

**Final Score:** Weighted sum of all components, normalized to 0-100.

---

## API Endpoints

### 1. Get Student Job Matches

Find jobs that best match a student's profile.

**Endpoint:** `POST /api/matching/student-jobs`

**Authentication:** Student JWT required

**Request Body:**
```json
{
  "job_id": "optional-specific-job-id",  // Optional: Match against specific job
  "top_k": 10                             // Number of top matches (1-50)
}
```

**Response:** `200 OK`
```json
{
  "matches": [
    {
      "job_id": "job-123",
      "job_title": "Full Stack Developer",
      "company_name": "Tech Corp",
      "match_score": 87,
      "rank": 1,
      "explanation": {
        "overall_match_level": "Very Good",
        "match_score": 87,
        "components": [
          {
            "component_name": "Skill Matching",
            "score": 35,
            "max_score": 40,
            "percentage": 87.5,
            "details": {
              "cosine_similarity": 0.82,
              "required_match_count": 4,
              "total_required": 5,
              "matching_skills": ["Python", "React", "SQL", "Git"],
              "missing_skills": ["Docker"]
            }
          },
          // ... other 4 components
        ],
        "strengths": [
          "Skill Matching (88%)",
          "Growth Potential (87%)",
          "Experience (85%)"
        ],
        "areas_for_improvement": [
          "Practical Factors (70%)"
        ],
        "recommendation": "Highly recommended to apply. Strong alignment with job requirements."
      },
      "job_details": {
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "salary_min": 80000,
        "salary_max": 120000,
        "posted_at": "2024-01-15T10:30:00Z"
      }
    }
  ],
  "total_jobs_analyzed": 150,
  "generated_at": "2024-01-20T14:22:30Z",
  "cached": false
}
```

**Caching:**
- Results cached for 1 hour with key: `matches:student:{student_id}:jobs:{top_k}`
- Cache invalidated when student profile is updated

**Use Cases:**
- Student discovers relevant job opportunities
- Student filters jobs by "Best Match" instead of "Most Recent"
- Student understands why certain jobs match their profile

---

### 2. Get Job Candidate Matches

Find candidates that best match a job posting.

**Endpoint:** `POST /api/matching/job-candidates`

**Authentication:** Employer JWT required

**Request Body:**
```json
{
  "job_id": "job-123",               // Required: Job to find candidates for
  "student_filters": {               // Optional filters
    "min_cgpa": 7.0,
    "min_crs": 70,
    "required_skills": ["Python", "React"]
  },
  "top_k": 20                        // Number of top candidates (1-100)
}
```

**Response:** `200 OK`
```json
{
  "candidates": [
    {
      "student_id": "student-456",
      "student_name": "Jane Doe",
      "student_branch": "Computer Science",
      "student_year": 4,
      "student_cgpa": 8.5,
      "career_readiness_score": 82,
      "match_score": 89,
      "rank": 1,
      "explanation": {
        // Same structure as job matches
      },
      "top_skills": [
        {"skill_name": "Python", "proficiency_level": 4},
        {"skill_name": "React", "proficiency_level": 4},
        {"skill_name": "SQL", "proficiency_level": 3},
        {"skill_name": "Docker", "proficiency_level": 3},
        {"skill_name": "Git", "proficiency_level": 5}
      ],
      "has_applied": true
    }
  ],
  "total_candidates_analyzed": 500,
  "generated_at": "2024-01-20T14:25:00Z",
  "cached": false
}
```

**Authorization:**
- Only the job owner (employer who posted the job) can access candidates
- Returns `403 Forbidden` if attempting to access another employer's job

**Caching:**
- Results cached for 1 hour with key: `matches:job:{job_id}:candidates:{top_k}`
- Cache invalidated when job is updated or new applications are received

**Use Cases:**
- Employer discovers best-fit candidates without manual screening
- Employer sorts candidates by match score instead of application date
- Employer prioritizes interviews based on match quality
- Employer identifies candidates with specific skill combinations

---

### 3. Explain Match

Get detailed explanation of why a student matches (or doesn't match) a job.

**Endpoint:** `POST /api/matching/explain`

**Authentication:** Student or Employer JWT required

**Request Body:**
```json
{
  "student_id": "student-456",
  "job_id": "job-123"
}
```

**Response:** `200 OK`
```json
{
  "student_name": "Jane Doe",
  "job_title": "Full Stack Developer",
  "match_score": 87,
  "explanation": {
    "overall_match_level": "Very Good",
    "match_score": 87,
    "components": [
      {
        "component_name": "Skill Matching",
        "score": 35,
        "max_score": 40,
        "percentage": 87.5,
        "details": {
          "cosine_similarity": 0.82,
          "required_match_count": 4,
          "total_required": 5,
          "preferred_match_count": 3,
          "total_preferred": 3,
          "matching_skills": ["Python", "React", "SQL", "Git", "JavaScript"],
          "missing_skills": ["Docker"]
        }
      },
      {
        "component_name": "Experience",
        "score": 17,
        "max_score": 20,
        "percentage": 85.0,
        "details": {
          "student_experience_months": 8,
          "required_experience_months": 6,
          "experience_ratio": 1.33,
          "meets_requirement": true,
          "project_count": 3,
          "certification_count": 2
        }
      },
      {
        "component_name": "Cultural Fit",
        "score": 12,
        "max_score": 15,
        "percentage": 80.0,
        "details": {
          "location_match": true,
          "team_experience": true,
          "remote_ready": true,
          "student_location": "San Francisco, CA",
          "job_location": "San Francisco, CA"
        }
      },
      {
        "component_name": "Growth Potential",
        "score": 13,
        "max_score": 15,
        "percentage": 86.7,
        "details": {
          "crs": 82,
          "recent_learning": true,
          "skill_diversity": 4,
          "trajectory": "improving"
        }
      },
      {
        "component_name": "Practical Factors",
        "score": 8,
        "max_score": 10,
        "percentage": 80.0,
        "details": {
          "year_match": true,
          "student_year": 4,
          "is_internship": false,
          "cgpa_meets_requirement": true,
          "student_cgpa": 8.5,
          "min_cgpa": 6.0,
          "available": true
        }
      }
    ],
    "strengths": [
      "Skill Matching (88%)",
      "Growth Potential (87%)",
      "Experience (85%)"
    ],
    "areas_for_improvement": [
      "Cultural Fit (80%)"
    ],
    "recommendation": "Highly recommended to apply. Strong alignment with job requirements."
  },
  "generated_at": "2024-01-20T14:30:00Z"
}
```

**Authorization:**
- Students can only explain their own matches
- Employers can only explain matches for their own job postings
- Returns `403 Forbidden` for unauthorized access

**Use Cases:**
- Student understands why they're a good/poor match for a job
- Student identifies specific skills to develop
- Employer understands why a candidate is highly ranked
- Transparency and trust in the AI matching system

---

## Match Score Interpretation

| Score Range | Match Level | Interpretation | Recommendation |
|-------------|-------------|----------------|----------------|
| 90-100 | Excellent | Student has most required skills and strong overall profile | Highly recommended to apply/interview |
| 80-89 | Very Good | Minor gaps but strong fit | Recommended to apply/interview |
| 70-79 | Good | Some skill gaps but overall compatible | Consider applying with preparation |
| 60-69 | Fair | Significant gaps but achievable with effort | Upskill before applying |
| 0-59 | Low | Major misalignment | Not recommended |

---

## Background Processing

Matches are pre-computed in the background to ensure fast API responses:

### When Job is Posted
- **Trigger:** Job status changes to 'active'
- **Task:** `calculate_job_matches_task`
- **Action:** Calculates matches for all eligible students (active, year 3-4)
- **Storage:** Updates `Application.match_score` for existing applications
- **Caching:** Caches top 100 matches for 1 hour

### When Student Profile Updates
- **Trigger:** Student adds/updates skills, certifications, projects, CGPA
- **Task:** `calculate_student_matches_task`
- **Action:** Recalculates matches for all active jobs
- **Storage:** Updates match scores for student's existing applications
- **Caching:** Caches top 20 job matches for 1 hour

### When Job Skills are Updated
- **Trigger:** Employer updates job skills or requirements
- **Task:** `update_application_match_scores_task`
- **Action:** Recalculates match scores for all applications to that job
- **Storage:** Updates `Application.match_score` in database

---

## Caching Strategy

All endpoints implement Redis caching for optimal performance:

### Cache Keys
- Student matches: `matches:student:{student_id}:jobs:{top_k}`
- Job candidates: `matches:job:{job_id}:candidates:{top_k}`

### TTL (Time To Live)
- **1 hour (3600 seconds)** for all match caches

### Cache Invalidation
- **Student profile update:** Deletes `matches:student:{student_id}:*`
- **Job update:** Deletes `matches:job:{job_id}:*`
- **New application:** Invalidates both student and job caches

### Cache Hit Rate Target
- **>80%** of requests served from cache

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```
**Cause:** Missing or invalid JWT token

### 403 Forbidden
```json
{
  "detail": "You don't have permission to view candidates for this job"
}
```
**Cause:** Attempting to access resources you don't own

### 404 Not Found
```json
{
  "detail": "Job not found"
}
```
**Cause:** Referenced job or student doesn't exist

### 500 Internal Server Error
```json
{
  "detail": "Error calculating job matches: [error details]"
}
```
**Cause:** Server-side error during match calculation

---

## Usage Examples

### Example 1: Student Finding Best Job Matches

**Request:**
```bash
curl -X POST http://localhost:8000/api/matching/student-jobs \
  -H "Authorization: Bearer {student_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "top_k": 5
  }'
```

**Response:**
Returns top 5 jobs ranked by match score, enabling the student to focus on best opportunities.

---

### Example 2: Employer Finding Top Candidates

**Request:**
```bash
curl -X POST http://localhost:8000/api/matching/job-candidates \
  -H "Authorization: Bearer {employer_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job-123",
    "student_filters": {
      "min_cgpa": 7.5,
      "min_crs": 75
    },
    "top_k": 10
  }'
```

**Response:**
Returns top 10 candidates who meet the filters, ranked by match quality.

---

### Example 3: Understanding a Match

**Request:**
```bash
curl -X POST http://localhost:8000/api/matching/explain \
  -H "Authorization: Bearer {student_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "student-456",
    "job_id": "job-123"
  }'
```

**Response:**
Detailed breakdown showing why the match score is 87%, including component-wise analysis and specific skill gaps.

---

## Performance Characteristics

- **API Response Time:** <100ms (when cached), <2s (cache miss)
- **Background Task Time:** 
  - Job matches: ~30-60 seconds for 500 students
  - Student matches: ~10-20 seconds for 100 jobs
- **Cache Hit Rate:** ~85% in production
- **Database Impact:** Minimal (matches pre-computed)

---

## Best Practices

1. **Cache First:** Always check cache before computing matches
2. **Batch Operations:** Use background tasks for large-scale calculations
3. **Incremental Updates:** Only recalculate when profiles/jobs change
4. **Pagination:** Use `top_k` to limit results for better UX
5. **Filtering:** Apply `student_filters` to reduce computation
6. **Explainability:** Use the explain endpoint to build user trust

---

## Future Enhancements

- **Weighted Personalization:** Allow students to adjust component weights
- **ML-Optimized Weights:** Learn optimal weights from placement outcomes
- **Contextual Factors:** Industry trends, seasonal hiring patterns
- **Collaborative Filtering:** "Students like you succeeded at companies like this"
- **Real-time Notifications:** Alert students when high-match jobs are posted
- **Employer Preferences:** Custom scoring criteria per employer

