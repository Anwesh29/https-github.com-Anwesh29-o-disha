# Caching Strategy

## Overview

O-Disha implements a multi-tier caching strategy using Redis to dramatically reduce database load (>90%), improve API response times (<100ms for cached data), and enable better scalability. The caching strategy uses intelligent TTL selection based on data volatility and invalidation patterns to balance freshness with performance.

### Benefits

- **Reduced database load:** >90% reduction in query volume for frequently accessed data
- **Faster API responses:** <100ms response time for cached endpoints vs <500ms uncached
- **Better scalability:** Handles 100+ concurrent users without performance degradation
- **Cost reduction:** Lower database CPU and I/O costs from reduced query load

## Caching Patterns by Feature

### 1. Career Readiness Score (CRS)

- **Cache key:** `crs:{student_id}`
- **TTL:** 1 hour (3600 seconds)
- **Rationale:** CRS changes when profile updates (skills, projects, certifications). 1 hour balances freshness and performance.
- **Invalidation:** On profile updates via `_trigger_profile_update_tasks` in `routers/students.py`
- **Hit rate target:** >80%

**Implementation:**
```python
# Cache CRS calculation result
cache_key = f"crs:{student_id}"
cached_crs = await redis_client.get(cache_key)
if cached_crs:
    return cached_crs

# Calculate and cache
crs_data = await crs_service.calculate_crs(student_id, db)
await redis_client.set(cache_key, crs_data, ttl=3600)
```

### 2. Career Recommendations

- **Cache key:** `recommendations:{student_id}:{top_k}`
- **TTL:** 24 hours (86400 seconds)
- **Rationale:** Recommendations change slowly (based on skills and career paths). 24 hours is acceptable for stability.
- **Invalidation:** On skill/project/certification updates
- **Hit rate target:** >85%

**Cached data:**
- Top career path recommendations
- Matching scores and reasoning
- Learning resource suggestions

### 3. Job Listings

- **Cache key:** `jobs:list:{page}:{page_size}:{filters...}`
- **TTL:** 5 minutes (300 seconds)
- **Rationale:** Job listings change frequently (new jobs posted, applications received). Short TTL ensures freshness.
- **Invalidation:** On job create/update/delete
- **Hit rate target:** >60% (lower due to many filter combinations)

**Filter combinations cached:**
- Status (active, closed, draft)
- Employment type (full-time, part-time, internship, contract)
- Remote options (remote, hybrid, on-site)
- Salary range filters

### 4. Job Matches

- **Cache key:** 
  - Student view: `matches:student:{student_id}:jobs:{top_k}`
  - Employer view: `matches:job:{job_id}:candidates:{top_k}`
- **TTL:** 1 hour (3600 seconds)
- **Rationale:** Matches change when profiles or jobs update. 1 hour balances accuracy and performance.
- **Invalidation:** On profile updates, job updates, new applications
- **Hit rate target:** >75%

**Matching algorithm caches:**
- Skill similarity scores
- Semantic similarity (using Weaviate embeddings)
- Geographic compatibility
- Salary alignment
- Combined match scores

### 5. Predictions (Salary, Placement)

- **Cache keys:**
  - Salary: `prediction:salary:{student_id}`
  - Placement: `prediction:placement:{student_id}`
- **TTL:** 1 hour (3600 seconds)
- **Rationale:** Predictions change when profile updates. 1 hour is acceptable for ML inference cost savings.
- **Invalidation:** On skill/certification/project updates
- **Hit rate target:** >80%

**Cached predictions:**
- Salary range (min, max, mean, median)
- Confidence intervals
- Placement probability
- Risk factors and recommendations

### 6. Learning Roadmaps

- **Cache key:** `roadmap:{student_id}:{career_path_id}:{weekly_hours}`
- **TTL:** 24 hours (86400 seconds)
- **Rationale:** Roadmaps are personalized but stable. 24 hours avoids excessive recalculation.
- **Invalidation:** On skill updates (profile skill changes)
- **Hit rate target:** >70%

**Roadmap components cached:**
- Weekly learning plan
- Resource recommendations
- Skill milestones
- Progress tracking checkpoints

### 7. Skill Gap Analysis

- **Cache key:** `skill_gaps:{student_id}:{career_path_id}`
- **TTL:** 24 hours (86400 seconds)
- **Rationale:** Skill gaps change slowly as students add skills. 24 hours reduces analysis overhead.
- **Invalidation:** On skill updates
- **Hit rate target:** >80%

**Analysis results cached:**
- Missing required skills
- Skill proficiency gaps
- Priority skill recommendations
- Learning time estimates

### 8. University Analytics

- **Cache keys:**
  - Overview: `university:analytics:overview:{college_id}`
  - Department: `university:analytics:dept:{college_id}:{dept}`
- **TTL:** 24 hours (86400 seconds)
- **Rationale:** Analytics are expensive aggregations across all students. 24 hours is acceptable for dashboard use.
- **Invalidation:** Manual refresh or when new placement data added
- **Hit rate target:** >90% (accessed frequently by placement officers, changes rarely)

**Cached analytics:**
- Placement rates by department/year
- Average/median/highest CTC
- At-risk student counts (critical, high, medium)
- CRS distribution histograms
- Year-over-year trend data

### 9. Semantic Search

- **Cache key:** `search:semantic:{query_hash}:{search_type}:{top_k}`
- **TTL:** 1 hour (3600 seconds)
- **Rationale:** Search results change when profiles/jobs update. 1 hour balances freshness with Weaviate query cost.
- **Invalidation:** On profile/job updates (background task)
- **Hit rate target:** >50% (many unique queries, lower hit rate expected)

**Search types cached:**
- Student profile search
- Job posting search
- Skill-based search
- Project search

### 10. Content Feed

- **Cache key:** `content:feed:{student_id}:{category}:{cursor}:{limit}`
- **TTL:** 1 hour (3600 seconds)
- **Rationale:** Content updates frequently (new articles scraped). 1 hour ensures reasonable freshness.
- **Invalidation:** On new content published, user engagement
- **Hit rate target:** >70%

**Feed components cached:**
- Personalized article recommendations
- Engagement metadata (views, likes, bookmarks)
- Author information
- Related content suggestions

## Cache Invalidation Strategy

### Pattern-Based Deletion

Use `delete_pattern()` to invalidate related caches when data changes:

```python
# Invalidate all recommendation caches for a student
await redis_client.delete_pattern(f"recommendations:{student_id}:*")

# Invalidate all job listing caches
await redis_client.delete_pattern("jobs:list:*")
```

### Immediate Invalidation

On profile updates, invalidate all dependent caches immediately:

```python
# From routers/students.py - _trigger_profile_update_tasks()
await redis_client.delete(f"crs:{student_id}")
await redis_client.delete_pattern(f"recommendations:{student_id}:*")
await redis_client.delete_pattern(f"skill_gaps:{student_id}:*")
await redis_client.delete_pattern(f"roadmap:{student_id}:*")
await redis_client.delete_pattern(f"matches:student:{student_id}:*")
await redis_client.delete(f"prediction:salary:{student_id}")
await redis_client.delete(f"prediction:placement:{student_id}")
await redis_client.delete_pattern(f"search:semantic:*:{student_id}")
```

### Background Tasks

Enqueue Celery tasks for expensive recalculations after cache invalidation:

```python
# Trigger async recalculations
calculate_crs_task.delay(student_id)
calculate_job_matches_task.delay(student_id)
generate_student_embedding_task.delay(student_id)
```

### Graceful Degradation

If Redis is unavailable, fall back to database queries:

```python
cached_data = await redis_client.get(cache_key)
if cached_data:
    return cached_data

# Redis miss or unavailable - query database
data = await expensive_query(db)

# Try to cache for next request (fails silently if Redis down)
await redis_client.set(cache_key, data, ttl=ttl)
return data
```

## Cache Warming

Pre-populate caches during off-peak hours (2-4 AM) to ensure first request of the day is fast:

### Student Caches (2 AM daily)

```python
# tasks/cache_warming_tasks.py - warm_student_caches_task
# Pre-compute CRS, recommendations, and matches for active students
for student in active_students:
    await crs_service.calculate_crs(student.id, db)
    await recommendation_service.get_recommendations(student.id, db)
    await matching_service.find_matching_jobs(student.id, db)
```

### University Analytics (3 AM daily)

```python
# Pre-compute analytics for all colleges
for college in colleges:
    await analytics_service.get_overview_analytics(college.id, db)
```

### Job Matches (4 AM daily)

```python
# Pre-compute matches for all active jobs
for job in active_jobs:
    await matching_service.find_matching_candidates(job.id, db)
```

## Performance Metrics

### Target Metrics

- **Average cache hit rate:** >75% across all features
- **Average response time (cached):** <100ms
- **Average response time (uncached):** <500ms
- **Cache memory usage:** ~500MB for 1000 students
- **Cache invalidation latency:** <50ms

### Monitoring

Track cache performance using Redis INFO command and custom counters:

```python
# Get overall cache statistics
stats = await redis_client.get_cache_stats()
# Returns: total_keys, memory_used_mb, hit_rate_percentage, evicted_keys

# Track hit/miss by feature
await redis_client.increment_hit_counter("crs")
await redis_client.increment_miss_counter("crs")

# Calculate hit rate for specific cache type
hit_rate = await redis_client.get_hit_rate("crs")
```

### Alerting

Set up monitoring alerts for:
- Low hit rates (<50% for any cache type)
- High memory usage (>80% of Redis limit)
- High eviction rates (indicates insufficient memory)
- Cache unavailability (Redis connection failures)

## Best Practices

### 1. Consistent Key Naming

Use hierarchical key naming with colons as separators:

```
{feature}:{entity_id}:{params}
```

Examples:
- `crs:123`
- `recommendations:123:5`
- `matches:student:123:jobs:10`
- `university:analytics:overview:456`

### 2. Always Set TTL

Never use infinite TTL. All cached data should eventually expire:

```python
# GOOD: Always specify TTL
await redis_client.set(key, value, ttl=3600)

# BAD: Infinite TTL leads to stale data
await redis_client.set(key, value)  # Don't do this!
```

### 3. Invalidate Proactively

Don't wait for TTL expiration. Invalidate immediately when data changes:

```python
# Update profile
await update_student_profile(student_id, updates, db)

# Immediately invalidate dependent caches
await redis_client.delete(f"crs:{student_id}")
await redis_client.delete_pattern(f"recommendations:{student_id}:*")
```

### 4. Handle Cache Failures Gracefully

Always have a fallback when cache is unavailable:

```python
try:
    cached = await redis_client.get(key)
    if cached:
        return cached
except Exception as e:
    logger.error(f"Cache error: {e}")
    # Continue to database query

# Fallback to database
return await query_database(db)
```

### 5. Monitor and Tune TTLs

Regularly review cache hit rates and adjust TTLs based on actual usage patterns:

- High hit rate + high memory usage → Reduce TTL
- Low hit rate + frequent queries → Increase TTL
- High eviction rate → Increase Redis memory or reduce TTLs

## Implementation Examples

### CRS Caching (routers/crs.py)

```python
@router.get("/me/career-readiness-score")
async def get_crs(
    current_user: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    # Check cache
    cache_key = f"crs:{current_user.id}"
    cached_crs = await redis_client.get(cache_key)
    
    if cached_crs:
        return cached_crs
    
    # Cache miss - calculate
    crs_service = CRSService()
    crs_data = await crs_service.calculate_crs(current_user.id, db)
    
    # Cache result (1 hour TTL)
    await redis_client.set(cache_key, crs_data, ttl=3600)
    
    return crs_data
```

### Recommendation Caching (services/recommendation_service.py)

```python
async def get_recommendations(
    self, 
    student_id: str, 
    top_k: int = 3,
    db: AsyncSession = None
) -> List[dict]:
    # Check cache
    cache_key = f"recommendations:{student_id}:{top_k}"
    cached = await self.redis_client.get(cache_key)
    
    if cached:
        await self.redis_client.increment_hit_counter("recommendations")
        return cached
    
    await self.redis_client.increment_miss_counter("recommendations")
    
    # Generate recommendations
    recommendations = await self._generate_recommendations(student_id, top_k, db)
    
    # Cache for 24 hours
    await self.redis_client.set(cache_key, recommendations, ttl=86400)
    
    return recommendations
```

## References

- Redis Best Practices: https://redis.io/docs/manual/patterns/
- Cache Invalidation Strategies: https://martinfowler.com/bliki/TwoHardThings.html
- TTL Selection Guidelines: Determined by data volatility and access patterns

