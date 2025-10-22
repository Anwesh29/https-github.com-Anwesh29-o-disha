# Career Readiness Score API Documentation

## Overview

The Career Readiness Score (CRS) system provides an AI-powered scoring mechanism (0-100) that evaluates a student's career readiness across five weighted components. The system uses async task processing, smart caching, and historical tracking to deliver comprehensive career readiness insights.

**Base URL:** `http://localhost:8000/api/students`

**Authentication:** All endpoints require Bearer token authentication.

## CRS Components

The Career Readiness Score is calculated using five weighted components:

| Component | Weight | Description |
|-----------|--------|-------------|
| **Technical Skills** | 35% | Skill count, proficiency levels, verification, documented experience |
| **Academic** | 20% | CGPA and branch relevance (high-demand branches get bonus points) |
| **Soft Skills** | 15% | Certifications (especially soft skill certs) and team project participation |
| **Industry Alignment** | 15% | Project count, GitHub/LinkedIn presence, recent/ongoing projects |
| **Profile Quality** | 15% | Profile completeness percentage, resume upload, profile freshness |

## Endpoints

### GET `/me/career-readiness-score`

Get the current Career Readiness Score for the authenticated student with detailed component breakdown.

**Authentication:** Required (Bearer token)

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `force_recalculate` | boolean | No | false | Force fresh calculation bypassing cache |

**Response:** `200 OK`

```json
{
  "overall_score": 78,
  "technical_skills": {
    "score": 28.5,
    "max_score": 35,
    "percentage": 81.43,
    "metrics": {
      "skill_count": 15,
      "avg_proficiency": 3.8,
      "verified_count": 10,
      "experience_count": 8
    },
    "explanation": "You have 15 skills with an average proficiency of 3.8/5. 10 skills are verified and 8 have documented experience.",
    "suggestions": [
      "Consider adding more verified skills",
      "Document your practical experience with each skill"
    ]
  },
  "academic": {
    "score": 17.2,
    "max_score": 20,
    "percentage": 86.0,
    "metrics": {
      "cgpa": 8.6,
      "branch": "CSE",
      "cgpa_percentage": 86.0,
      "is_high_demand_branch": true
    },
    "explanation": "Your CGPA is 8.60/10 (86%). Your branch is CSE.",
    "suggestions": [
      "Excellent academic performance!"
    ]
  },
  "soft_skills": {
    "score": 11.5,
    "max_score": 15,
    "percentage": 76.67,
    "metrics": {
      "certification_count": 5,
      "soft_skill_certs": 2,
      "team_projects": 3
    },
    "explanation": "You have 5 certifications, including 2 focused on soft skills. You have worked on 3 team projects.",
    "suggestions": [
      "Strong soft skills profile!"
    ]
  },
  "industry_alignment": {
    "score": 12.8,
    "max_score": 15,
    "percentage": 85.33,
    "metrics": {
      "project_count": 6,
      "has_github": true,
      "has_linkedin": true,
      "recent_projects": 4
    },
    "explanation": "You have 6 projects, with 4 being recent or ongoing. GitHub profile: Yes. LinkedIn profile: Yes.",
    "suggestions": []
  },
  "profile_quality": {
    "score": 13.2,
    "max_score": 15,
    "percentage": 88.0,
    "metrics": {
      "profile_completeness": 88,
      "has_resume": true,
      "recently_updated": true
    },
    "explanation": "Your profile is 88% complete. Resume uploaded: Yes. Recently updated: Yes.",
    "suggestions": [
      "Complete your profile by filling all sections"
    ]
  },
  "calculated_at": "2025-10-18T16:30:00.000Z",
  "cached": true
}
```

**Caching:**
- Results are cached in Redis with 1-hour TTL
- Use `force_recalculate=true` to bypass cache
- Cache is automatically invalidated when profile data changes

**Error Responses:**

| Status Code | Description |
|-------------|-------------|
| 401 | Unauthorized - Missing or invalid token |
| 500 | Internal Server Error - Calculation failed |

**Example Request:**

```bash
curl -X GET \
  'http://localhost:8000/api/students/me/career-readiness-score' \
  -H 'Authorization: Bearer <access_token>'
```

```javascript
// Using axios
const response = await axios.get('/api/students/me/career-readiness-score', {
  headers: {
    'Authorization': `Bearer ${accessToken}`
  }
});
```

---

### GET `/me/career-readiness-score/trend`

Get historical CRS trend analysis showing score changes over time.

**Authentication:** Required (Bearer token)

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | No | 10 | Number of historical records to return (max 50) |

**Response:** `200 OK`

```json
{
  "current_score": 78,
  "history": [
    {
      "overall_score": 78,
      "technical_skills_score": 28.5,
      "academic_score": 17.2,
      "soft_skills_score": 11.5,
      "industry_alignment_score": 12.8,
      "profile_quality_score": 13.2,
      "calculated_at": "2025-10-18T16:30:00.000Z"
    },
    {
      "overall_score": 75,
      "technical_skills_score": 26.0,
      "academic_score": 17.2,
      "soft_skills_score": 10.5,
      "industry_alignment_score": 11.8,
      "profile_quality_score": 12.5,
      "calculated_at": "2025-10-15T10:20:00.000Z"
    }
  ],
  "trend": "improving",
  "change_from_previous": 3
}
```

**Trend Values:**
- `"improving"` - Score increased by more than 2 points
- `"declining"` - Score decreased by more than 2 points
- `"stable"` - Score changed by 2 or fewer points

**Error Responses:**

| Status Code | Description |
|-------------|-------------|
| 401 | Unauthorized - Missing or invalid token |

**Example Request:**

```bash
curl -X GET \
  'http://localhost:8000/api/students/me/career-readiness-score/trend?limit=5' \
  -H 'Authorization: Bearer <access_token>'
```

---

### POST `/me/career-readiness-score/recalculate`

Manually trigger CRS recalculation. Useful after bulk profile updates or when you want to force a fresh calculation.

**Authentication:** Required (Bearer token)

**Request Body:** None

**Response:** `200 OK`

```json
{
  "message": "CRS recalculation triggered successfully",
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "processing"
}
```

**Notes:**
- Calculation happens asynchronously via Celery
- Cache is invalidated immediately
- Use the returned `task_id` for tracking (if needed)
- Wait 5-10 seconds before fetching the updated score via GET endpoint

**Error Responses:**

| Status Code | Description |
|-------------|-------------|
| 401 | Unauthorized - Missing or invalid token |
| 500 | Internal Server Error - Failed to enqueue task |

**Example Request:**

```bash
curl -X POST \
  'http://localhost:8000/api/students/me/career-readiness-score/recalculate' \
  -H 'Authorization: Bearer <access_token>'
```

```javascript
// Using axios with retry logic
const triggerRecalculation = async () => {
  // Trigger recalculation
  await axios.post('/api/students/me/career-readiness-score/recalculate', {}, {
    headers: { 'Authorization': `Bearer ${accessToken}` }
  });
  
  // Wait for processing
  await new Promise(resolve => setTimeout(resolve, 5000));
  
  // Fetch updated score
  const response = await axios.get('/api/students/me/career-readiness-score', {
    headers: { 'Authorization': `Bearer ${accessToken}` }
  });
  
  return response.data;
};
```

---

### GET `/{student_id}/career-readiness-score`

Get CRS for a specific student by ID. Students can only access their own CRS.

**Authentication:** Required (Bearer token)

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `student_id` | string (UUID) | Yes | Student UUID |

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `force_recalculate` | boolean | No | false | Force fresh calculation bypassing cache |

**Response:** `200 OK` - Same structure as `/me/career-readiness-score`

**Error Responses:**

| Status Code | Description |
|-------------|-------------|
| 401 | Unauthorized - Missing or invalid token |
| 403 | Forbidden - Attempting to access another student's CRS |
| 404 | Not Found - Student not found |

**Example Request:**

```bash
curl -X GET \
  'http://localhost:8000/api/students/{student_id}/career-readiness-score' \
  -H 'Authorization: Bearer <access_token>'
```

---

## Automatic Recalculation

CRS is automatically recalculated in the background when profile data changes:

**Triggers:**
- Profile update (PUT `/api/students/me/profile`)
- Skills added/updated/deleted
- Certifications added/updated/deleted
- Projects added/updated/deleted
- Resume uploaded

**Process:**
1. Profile change is saved to database
2. Redis cache is invalidated
3. Celery task is enqueued for background calculation
4. Task processes asynchronously (typically completes within 1-2 seconds)
5. New score is saved to database
6. CRSHistory record is created for trend tracking
7. Result is cached in Redis with 1-hour TTL

---

## Calculation Logic

### Technical Skills (35 points)

```
Base score from skill count: min(count / 20 * 40, 40%)
Proficiency bonus: (avg_proficiency / 5) * 30%
Verification bonus: (verified_count / total) * 20%
Experience bonus: (experience_count / total) * 10%
Final score: Sum normalized to 0-35 range
```

### Academic (20 points)

```
CGPA score: (cgpa / 10) * 70%
Branch bonus: 30% for high-demand (CSE, IT, ECE), 15% for others
Final score: Sum normalized to 0-20 range
```

### Soft Skills (15 points)

```
Certification score: min(cert_count / 5 * 50, 50%)
Soft skill certs: min(soft_certs * 10, 30%)
Team projects: 20% if team_projects > 0
Final score: Sum normalized to 0-15 range
```

### Industry Alignment (15 points)

```
Project score: min(project_count / 5 * 40, 40%)
GitHub: 20% if present
LinkedIn: 10% if present
Recent projects: min(recent_count * 10, 30%)
Final score: Sum normalized to 0-15 range
```

### Profile Quality (15 points)

```
Completeness: profile_completeness * 0.6
Resume: 20% if uploaded
Freshness: 20% if updated within 30 days
Final score: Sum normalized to 0-15 range
```

---

## Best Practices

1. **Caching:** Don't call the API excessively. Results are cached for 1 hour. Use `cached` field in response to know if data came from cache.

2. **Manual Recalculation:** Only trigger manual recalculation when necessary (e.g., after completing multiple profile updates). Automatic recalculation happens on every profile change.

3. **Trend Analysis:** Use the trend endpoint to show progress visualization to users. Limit parameter can be adjusted based on UI needs.

4. **Error Handling:** Implement proper error handling for 401, 403, and 500 errors. Retry failed requests with exponential backoff.

5. **Real-time Updates:** After triggering manual recalculation, wait 5-10 seconds before fetching the updated score to allow background processing to complete.

---

## Rate Limiting

Currently, there are no rate limits on CRS endpoints. However, it's recommended to:
- Cache results on the frontend to minimize API calls
- Avoid calling recalculate endpoint more than once per minute
- Use the automatic recalculation feature instead of manual triggers when possible

---

## Monitoring

Monitor CRS system health through:
- **RabbitMQ Management UI:** http://localhost:15672 - View task queues and message statistics
- **Flower (optional):** Install with `pip install flower` and run `celery -A worker flower` - Real-time task monitoring at http://localhost:5555
- **Redis CLI:** Use `redis-cli` to inspect cached keys (`keys crs:*`)

---

## Troubleshooting

**CRS not updating after profile changes:**
- Check if Celery worker is running
- Verify Redis and RabbitMQ are accessible
- Check backend logs for task execution errors

**Stale cached data:**
- Use `force_recalculate=true` query parameter
- Or trigger manual recalculation via POST endpoint

**Low CRS score:**
- Review component breakdowns for specific improvement areas
- Follow suggestions provided in each component
- Ensure profile completeness is high

---

## Support

For issues or questions about the CRS API:
- Check backend logs: `docker logs odisha-backend`
- Review Celery worker logs
- Consult the main API documentation at `/api/docs`

