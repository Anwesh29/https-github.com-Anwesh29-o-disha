# Job-Student Matching System Architecture

## Overview

The Job-Student Matching System provides intelligent, bidirectional matching between students and job opportunities using a hybrid algorithm with 5 weighted components. The system is designed for high performance through background processing, aggressive caching, and optimized database queries.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Student      │  │ Employer     │  │ Match        │         │
│  │ Dashboard    │  │ Candidates   │  │ Explanation  │         │
│  │              │  │ Pipeline     │  │ Dialog       │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────┬────────────────────────────────────────┘
                         │ REST API Calls
┌────────────────────────▼────────────────────────────────────────┐
│                    FastAPI Backend                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Matching Router                              │  │
│  │  /student-jobs | /job-candidates | /explain              │  │
│  └───────┬──────────────────────┬───────────────────────────┘  │
│          │                       │                               │
│  ┌───────▼──────────┐   ┌───────▼──────────┐                   │
│  │ Redis Cache      │   │ MatchingService  │                   │
│  │ (1hr TTL)        │   │ (Hybrid Algo)    │                   │
│  └──────────────────┘   └───────┬──────────┘                   │
└────────────────────────────────┼─────────────────────────────────┘
                                  │
┌────────────────────────────────▼─────────────────────────────────┐
│                    Celery Background Tasks                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  calculate_job_matches_task                              │  │
│  │  calculate_student_matches_task                          │  │
│  │  update_application_match_scores_task                    │  │
│  └───────┬──────────────────────────────────────────────────┘  │
└──────────┼──────────────────────────────────────────────────────┘
           │
┌──────────▼──────────────────────────────────────────────────────┐
│                    PostgreSQL Database                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ students     │  │ jobs         │  │ applications │         │
│  │ + skills     │  │ + skills     │  │ + match_score│         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Hybrid Matching Algorithm

### Algorithm Overview

The matching system uses a **weighted ensemble approach** combining 5 distinct components:

| Component | Weight | Max Score | Description |
|-----------|--------|-----------|-------------|
| Skill Matching | 40% | 40 | TF-IDF + cosine similarity for semantic skill matching |
| Experience | 20% | 20 | Projects, internships, certifications vs requirements |
| Cultural Fit | 15% | 15 | Location, team experience, remote readiness |
| Growth Potential | 15% | 15 | CRS, learning velocity, skill diversity |
| Practical Factors | 10% | 10 | Year alignment, CGPA, availability |

**Final Score:** Weighted sum normalized to 0-100 integer.

---

### Component 1: Skill Matching (40%)

**Approach:** TF-IDF vectorization + cosine similarity + exact matching

**Algorithm:**
```python
1. Build student skill text:
   - Repeat each skill by proficiency level (1-5 times)
   - Example: "Python Python Python Python" for proficiency 4

2. Build job skill text:
   - Repeat required skills 3x
   - Repeat preferred skills 1x
   - Example: "Python Python Python React React React SQL SQL"

3. TF-IDF Vectorization:
   - Fit TfidfVectorizer on combined corpus (max_features=500, ngram_range=(1,2))
   - Transform student and job texts to vectors

4. Calculate cosine similarity:
   - cosine_sim = cosine_similarity(student_vector, job_vector)

5. Exact skill matching:
   - required_match_pct = (matching_required / total_required)
   - preferred_match_pct = (matching_preferred / total_preferred)

6. Combine:
   - base_score = (required_match_pct * 0.7 + preferred_match_pct * 0.3) * 40
   - final_score = (base_score * 0.6) + (cosine_sim * 40 * 0.4)
```

**Why TF-IDF?**
- Handles semantic similarity (e.g., "JavaScript" and "JS")
- Weights important skills higher
- Captures skill relationships through n-grams

---

### Component 2: Experience Matching (20%)

**Calculation:**
```python
student_experience_months = (project_count * 2) + (cert_count * 1)
required_experience_months = job.experience_required

if student_experience >= required:
    score = 20  # 100%
elif student_experience >= required * 0.7:
    score = 16  # 80%
elif student_experience >= required * 0.5:
    score = 12  # 60%
else:
    score = (student_experience / required) * 20  # Proportional
```

**Rationale:**
- Each project assumed to be 2 months of equivalent experience
- Certifications show learning commitment
- Proportional scoring prevents harsh penalties

---

### Component 3: Cultural Fit (15%)

**Factors:**
```python
score = 0

# Location alignment (40% of component)
if same_city:
    score += 6.0  # 40% of 15
elif same_state:
    score += 3.0  # 20% of 15

# Team collaboration (30% of component)
if student has 2+ projects:
    score += 4.5  # Indicates team experience

# Remote readiness (30% of component)
if job is remote and student has collaboration tools:
    score += 4.5
else:
    score += 2.25  # Neutral for non-remote
```

**Rationale:**
- Location is critical for on-site roles
- Project count proxies for team experience
- Remote-specific skills matter for distributed work

---

### Component 4: Growth Potential (15%)

**Calculation:**
```python
score = 0

# CRS contribution (50%)
score += (student.crs / 100) * 7.5

# Recent learning (25%)
if certifications in last 6 months:
    score += 3.75

# Skill diversity (25%)
if unique_skill_categories >= 3:
    score += 3.75

# CRS trajectory (bonus)
if crs is improving:
    score += 0.5
```

**Rationale:**
- High CRS indicates career readiness
- Recent learning shows continuous improvement
- Diverse skills show adaptability

---

### Component 5: Practical Factors (10%)

**Calculation:**
```python
score = 0

# Year alignment (40%)
if (4th year and full-time) or (3rd year and internship):
    score += 4.0

# CGPA requirement (40%)
if student.cgpa >= min_cgpa:
    score += 4.0
else:
    score += (student.cgpa / min_cgpa) * 4.0

# Availability (20%)
score += 2.0  # Assume available
```

**Rationale:**
- Year determines immediate availability
- CGPA is often a hard filter for employers
- Practical constraints matter for hiring

---

## Background Processing Architecture

### Job Posted → Match Calculation

**Trigger:** Job status changes to 'active'

**Task:** `calculate_job_matches_task.delay(job_id)`

**Flow:**
```
1. Celery Worker picks up task
2. Load job with skills (eager loading)
3. Query eligible students:
   - WHERE is_active=True AND year IN (3,4)
   - Load with relationships (skills, projects, certs, college)
4. MatchingService.batch_calculate_matches(job, students)
   - Vectorized operations for speed
   - Calculate all 5 components per student
5. For each result:
   - If student has applied: Update Application.match_score
   - Else: Cache for future application
6. Cache top 100 matches in Redis (TTL=1h)
   - Key: matches:job:{job_id}:candidates:100
7. Return status
```

**Performance:**
- **Time:** ~30-60 seconds for 500 students
- **Database:** 2 queries (1 job + 1 batch students)
- **Optimization:** Vectorized TF-IDF for all students at once

---

### Student Profile Update → Match Recalculation

**Trigger:** Student adds/updates skills, projects, certifications, CGPA

**Task:** `calculate_student_matches_task.delay(student_id)`

**Flow:**
```
1. Invalidate student match caches:
   - DELETE matches:student:{student_id}:*
2. Load student with relationships
3. Query all active jobs (status='active')
4. For each job:
   - Calculate match score
5. Update Application.match_score for student's applications
6. Cache top 20 job matches (TTL=1h)
7. Return status
```

**Performance:**
- **Time:** ~10-20 seconds for 100 jobs
- **Database:** 2 queries (1 student + 1 batch jobs)

---

### Job Skills Updated → Application Recalculation

**Trigger:** Employer updates job skills or requirements

**Task:** `update_application_match_scores_task.delay(job_id=job_id)`

**Flow:**
```
1. Load all applications for the job
   - With student and job relationships
2. For each application:
   - Recalculate match score
   - Update Application.match_score
3. Invalidate caches:
   - DELETE matches:job:{job_id}:*
4. Commit updates
5. Return count of updated applications
```

**Performance:**
- **Time:** ~5-10 seconds for 50 applications
- **Database:** 1 query + bulk update

---

## Caching Strategy

### Cache Architecture

**Technology:** Redis

**TTL:** 1 hour (3600 seconds) for all match caches

**Cache Keys:**
- Student job matches: `matches:student:{student_id}:jobs:{top_k}`
- Job candidate matches: `matches:job:{job_id}:candidates:{top_k}`

### Cache Workflow

```
API Request
    │
    ▼
Check Redis Cache
    │
    ├─ Hit ──▶ Return cached data (cached=true)
    │
    └─ Miss
        │
        ▼
    Calculate matches
        │
        ▼
    Store in Redis (TTL=1h)
        │
        ▼
    Return data (cached=false)
```

### Cache Invalidation

| Trigger | Invalidation Pattern | Reason |
|---------|---------------------|--------|
| Student profile update | `matches:student:{id}:*` | Skills/profile changed |
| Job update | `matches:job:{id}:*` | Requirements changed |
| New application | Both student and job caches | Affects rankings |
| Scheduled (weekly) | All caches | Prevent stale data |

### Cache Performance

**Target Metrics:**
- **Hit Rate:** >80%
- **Miss Penalty:** <2s (time to calculate)
- **Memory Usage:** ~10MB per 1000 cached matches
- **Eviction Policy:** LRU (Least Recently Used)

---

## Database Schema

### Application Model Enhancement

```python
class Application:
    id: UUID
    student_id: UUID
    job_id: UUID
    cover_letter: Text
    status: Enum  # applied, screening, interview, offered, rejected
    match_score: Integer  # NEW: 0-100 match score
    applied_at: DateTime
    updated_at: DateTime
```

**Key Change:** Added `match_score` field (nullable Integer)

**Usage:**
- Populated when application is created
- Updated by background tasks when profiles/jobs change
- Used for sorting in employer's candidate pipeline

---

## API Integration

### Matching Router

**File:** `backend/routers/matching.py`

**Endpoints:**
1. `POST /api/matching/student-jobs` - Student discovers matching jobs
2. `POST /api/matching/job-candidates` - Employer finds matching candidates
3. `POST /api/matching/explain` - Explainability for transparency

**Dependencies:**
- `MatchingService` - Core algorithm
- `RedisClient` - Caching
- `get_current_student` / `get_current_employer` - Authentication

---

## Performance Optimizations

### 1. Batch Processing
- Calculate matches for multiple students/jobs in one operation
- Use numpy/pandas for vectorized operations
- Reduces database round-trips

### 2. Lazy Loading
- Only calculate matches when requested
- Cache results aggressively
- Background tasks pre-compute for common cases

### 3. Database Optimization
- Eager loading with `selectinload` to avoid N+1 queries
- Index on `Application.match_score` for sorting
- Index on `Job.status` for active job filtering

### 4. TF-IDF Optimization
- Fit vectorizer once, reuse for all matches
- Limit `max_features=500` to reduce dimensionality
- Use `ngram_range=(1,2)` for semantic richness without explosion

### 5. Asynchronous Processing
- Non-blocking API responses
- Celery tasks handle heavy computation
- RabbitMQ queue for task distribution

---

## Scalability Considerations

### Current Capacity
- **Students:** 10,000+
- **Jobs:** 1,000+
- **Matches/second:** ~100 (cached), ~5 (uncached)
- **Background tasks:** 10 concurrent workers

### Scaling Strategies

**Horizontal Scaling:**
- Add more Celery workers for background processing
- Redis clustering for cache distribution
- Database read replicas for query load

**Vertical Scaling:**
- Increase worker memory for larger batch sizes
- Faster Redis instance for cache performance
- More database connections for concurrency

**Optimization:**
- Pre-compute matches nightly for all active pairs
- Store top-K matches in database for instant access
- Use approximate nearest neighbors (ANN) for large-scale matching

---

## Integration with Other Systems

### Career Readiness Score (CRS)
- CRS feeds into Growth Potential component (50% weight)
- Higher CRS = better growth potential = higher match score

### Recommendations
- Match scores complement career path recommendations
- Students see both "Best Career Paths" and "Best Matching Jobs"

### Skill Gap Analysis
- Missing skills identified in match explanation
- Feeds into learning roadmap generation

### Application Pipeline
- Match scores used for ranking in employer's candidate view
- Applications sorted by `match_score DESC` by default

---

## Future Enhancements

### 1. Machine Learning Optimization
- Learn optimal component weights from placement outcomes
- Predict success probability based on historical data
- Personalize scoring per student/employer

### 2. Contextual Factors
- Industry trends: Adjust scores for in-demand skills
- Seasonal patterns: Internship vs full-time hiring cycles
- Company culture: Match personality traits

### 3. Collaborative Filtering
- "Students with similar profiles succeeded at companies like this"
- Leverage placement history for implicit feedback

### 4. Real-time Updates
- WebSocket notifications when high-match jobs are posted
- Live match score updates as student profile improves

### 5. Explainable AI
- More granular explanations for each component
- Actionable recommendations: "Learn Docker to increase match by 5%"

---

## Monitoring & Observability

### Key Metrics

**Performance:**
- Match calculation time (p50, p95, p99)
- Cache hit rate
- Background task completion time

**Business:**
- Average match score for applications
- Correlation between match score and placement success
- Student/employer engagement with matching features

**System Health:**
- Celery task queue length
- Redis memory usage
- Database query performance

### Logging

**Log Levels:**
- INFO: Match calculation started/completed
- WARNING: Cache miss, slow calculation
- ERROR: Task failure, invalid data

**Structured Logs:**
```json
{
  "timestamp": "2024-01-20T14:30:00Z",
  "level": "INFO",
  "service": "matching",
  "event": "match_calculated",
  "student_id": "student-123",
  "job_id": "job-456",
  "match_score": 87,
  "duration_ms": 45,
  "cached": false
}
```

---

## Security & Privacy

### Data Protection
- Match scores are private to student and job owner
- Students can only see their own matches
- Employers can only see matches for their own jobs

### Authorization
- JWT authentication required for all endpoints
- Student vs Employer role enforcement
- Ownership verification before returning matches

### Rate Limiting
- 100 requests/minute per user for match endpoints
- Prevents abuse and ensures fair resource allocation

---

## Testing Strategy

### Unit Tests
- Test each component calculation independently
- Verify score ranges and edge cases
- Mock database dependencies

### Integration Tests
- Test API endpoints with authentication
- Verify caching behavior
- Test background task execution

### Performance Tests
- Benchmark match calculation time
- Load test with 10,000 students
- Stress test Celery task queue

### End-to-End Tests
- Student discovers matches → applies → employer sees ranked candidate
- Profile update → cache invalidation → fresh matches

---

## Deployment Checklist

- [ ] Database migration: Add `match_score` to Application
- [ ] Redis instance configured with 1GB memory
- [ ] Celery workers deployed (10 workers recommended)
- [ ] RabbitMQ broker configured
- [ ] Environment variables set (Redis URL, Celery broker)
- [ ] Monitoring dashboards configured
- [ ] API documentation published
- [ ] User training materials prepared
- [ ] A/B test plan for match score feature

---

## Summary

The Job-Student Matching System provides intelligent, bidirectional matching using a hybrid algorithm with 5 weighted components. Key architectural decisions include:

1. **Background Processing:** Pre-compute matches for fast API responses
2. **Aggressive Caching:** 1-hour TTL with intelligent invalidation
3. **Hybrid Algorithm:** Combines TF-IDF semantic matching with domain-specific heuristics
4. **Bidirectional:** Benefits both students (find jobs) and employers (find candidates)
5. **Explainable:** Transparency builds trust in AI recommendations

The system is designed for high performance, scalability, and extensibility, with clear paths for future ML-based enhancements.

