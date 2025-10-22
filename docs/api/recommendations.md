# Career Recommendations API Documentation

## Overview

The Career Recommendations API provides AI-powered career path recommendations personalized to each student's profile. The system uses a hybrid recommendation approach combining K-means clustering, collaborative filtering, and content-based matching to suggest the best career paths.

**Base URL:** `http://localhost:8000/api/recommendations`

**Authentication:** All endpoints require Bearer token authentication.

## How It Works

The recommendation system analyzes:
1. **Student Profile**: Skills, CGPA, projects, certifications, branch, college
2. **Career Requirements**: Required/preferred skills, CGPA thresholds, relevant branches
3. **Similar Students**: Career paths successful students with similar profiles pursued
4. **Historical Patterns**: Aggregated career interest data from all students

### Recommendation Strategies

1. **Content-Based (50% weight)**: Matches student skills with career requirements using Jaccard similarity
2. **Clustering (30% weight)**: Groups similar students and recommends careers popular in that cluster
3. **Collaborative Filtering (20% weight)**: "Students like you also succeeded in..." based on historical interaction data

## Endpoints

### POST /api/recommendations/career-paths

Get personalized career path recommendations for the authenticated student.

**Request Body:**
```json
{
  "top_k": 3,
  "filters": {}
}
```

**Parameters:**
- `top_k` (integer, optional): Number of recommendations to return (1-10, default: 3)
- `filters` (object, optional): Future use for filtering by category, salary, etc.

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/recommendations/career-paths" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"top_k": 3}'
```

**Response (200 OK):**
```json
{
  "recommendations": [
    {
      "career_path": {
        "id": "uuid",
        "name": "Full Stack Developer",
        "category": "Software Development",
        "description": "Design and develop complete web applications...",
        "avg_salary_range": "₹4-8 LPA",
        "job_count_estimate": 5000,
        "growth_rate": "high"
      },
      "match_score": 87,
      "rank": 1,
      "explanation": {
        "why_recommended": "Excellent match! You have 8 of the key skills required for this role.",
        "matching_skills": ["JavaScript", "React", "Node.js", "MongoDB"],
        "skill_gaps": ["Docker", "AWS"],
        "gap_severity": "low",
        "estimated_time_to_ready": "1-2 months",
        "cluster_insight": "Students like you often succeed in this path"
      }
    }
  ],
  "total_careers_analyzed": 25,
  "generated_at": "2025-10-19T12:30:00.000Z",
  "cached": false,
  "model_version": "v1.0"
}
```

### GET /api/recommendations/career-paths

Alternative GET endpoint using query parameters.

**Query Parameters:**
- `top_k` (integer, optional): Number of recommendations (default: 3)

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/recommendations/career-paths?top_k=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Understanding Match Scores

Match scores range from 0-100 and indicate how well a career path aligns with your profile:

- **90-100**: Excellent match - You have most required skills and a strong profile
- **80-89**: Very good match - Minor skill gaps, easily bridgeable
- **70-79**: Good match - Some skill gaps but aligned with your strengths
- **60-69**: Fair match - Significant skill gaps but achievable with effort
- **<60**: Low match - Major skill gaps or misalignment

## Skill Gap Severity

- **Low**: 1-2 missing skills, can be learned in 1-2 months
- **Medium**: 3-5 missing skills, requires 2-4 months
- **High**: 6+ missing skills, requires 4-6 months or more

## Caching

- Recommendations are cached for **24 hours** for performance
- Cache is automatically invalidated when:
  - You add/update/delete skills
  - You add certifications or projects
  - You update your profile (CGPA, branch, etc.)
  - You upload a new resume with new skills
- Check the `cached` field in the response to see if results are from cache

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```
**Cause**: Missing or invalid Bearer token

### 503 Service Unavailable
```json
{
  "detail": "Recommendation service temporarily unavailable. Please try again later."
}
```
**Cause**: ML model not loaded or career paths not available

### 500 Internal Server Error
```json
{
  "detail": "An error occurred while generating recommendations. Please try again later."
}
```
**Cause**: Unexpected error during recommendation generation

## Model Versioning

The `model_version` field in the response indicates which version of the ML model generated the recommendations. Models are:
- Retrained weekly with latest student data
- Tracked using MLflow
- Versioned automatically (v1.0, v1.1, etc.)

## Usage Examples

### JavaScript/TypeScript (axios)

```typescript
import axios from 'axios';

const getRecommendations = async (token: string, topK: number = 3) => {
  try {
    const response = await axios.post(
      'http://localhost:8000/api/recommendations/career-paths',
      { top_k: topK },
      {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      }
    );
    
    if (response.data.cached) {
      console.log('Returning cached recommendations');
    }
    
    return response.data.recommendations;
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    throw error;
  }
};
```

### Python (requests)

```python
import requests

def get_recommendations(token: str, top_k: int = 3):
    url = "http://localhost:8000/api/recommendations/career-paths"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {"top_k": top_k}
    
    response = requests.post(url, json=data, headers=headers)
    response.raise_for_status()
    
    result = response.json()
    
    if result["cached"]:
        print("Returning cached recommendations")
    
    return result["recommendations"]
```

## Best Practices

1. **Profile Completeness**: Ensure students have complete profiles (skills, projects, CGPA) for accurate recommendations
2. **Cache Awareness**: Use the `cached` field to inform users if recommendations are fresh or cached
3. **Error Handling**: Implement retry logic for 503 errors (model loading)
4. **User Feedback**: Consider implementing feedback mechanisms to improve recommendations over time
5. **Regular Updates**: Encourage students to keep their profiles updated for better recommendations

## Rate Limiting

Currently, there is no rate limiting on recommendation endpoints. However, be mindful of:
- Cached results reduce load on the ML model
- Batch processing is available via admin endpoints (contact administrators)

## Future Enhancements

- Context-aware recommendations (internship vs full-time)
- Location-based filtering
- Company-specific recommendations
- Learning path generation
- Real-time job market integration

