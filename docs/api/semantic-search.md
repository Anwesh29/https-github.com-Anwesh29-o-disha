# Semantic Search API Documentation

## Overview

The Semantic Search API provides AI-powered natural language search capabilities using BERT embeddings (768-dimensional) and Weaviate vector database. This enables intelligent candidate discovery beyond simple keyword matching.

**Base URL**: `http://localhost:8000/api/search`

**Authentication**: Required for all endpoints (Bearer token)

## How It Works

1. **Embedding Generation**: Student profiles and job descriptions are converted into 768-dimensional vectors using the `all-mpnet-base-v2` sentence-transformers model
2. **Vector Storage**: Embeddings are stored in Weaviate vector database for fast similarity search
3. **Semantic Matching**: Natural language queries are embedded and compared with stored vectors using cosine similarity
4. **Hybrid Scoring**: Results can optionally include full hybrid match scores combining semantic similarity with exact matching and TF-IDF

## Endpoints

### POST /api/search/semantic

Search for students or jobs using natural language queries.

**Authentication**: Required (Employers search students, Students search jobs)

**Request Body**:
```json
{
  "query_text": "Find students who know React and have built e-commerce projects",
  "search_type": "students",
  "filters": {
    "branch": "Computer Science and Engineering",
    "year": 4
  },
  "top_k": 20,
  "include_match_scores": true
}
```

**Parameters**:
- `query_text` (string, required): Natural language search query (3-500 characters)
- `search_type` (string, required): `"students"` or `"jobs"`
- `filters` (object, optional): Filter criteria
  - For students: `branch`, `year`, `college_id`, `min_crs`
  - For jobs: `job_type`, `location`
- `top_k` (integer, optional): Number of results (1-100, default: 20)
- `include_match_scores` (boolean, optional): Calculate full hybrid scores (default: false). Note: For students search, match scores require a job context and will return `null` unless a specific job is provided. For jobs search by students, hybrid scores are calculated.

**Response** (200 OK):
```json
{
  "results": [
    {
      "id": "student-123",
      "semantic_similarity": 0.87,
      "match_score": 85,
      "result_type": "student",
      "rank": 1,
      "metadata": {
        "name": "John Doe",
        "branch": "Computer Science and Engineering",
        "year": 4,
        "cgpa": 8.5,
        "crs": 85,
        "college": "Test Engineering College",
        "top_skills": [
          {"skill_name": "React", "proficiency": 4},
          {"skill_name": "Node.js", "proficiency": 4}
        ]
      },
      "explanation": "Semantic match: 87%, Hybrid score: 85"
    }
  ],
  "query_text": "Find students who know React and have built e-commerce projects",
  "total_results": 15,
  "search_type": "students",
  "generated_at": "2024-01-15T10:30:00Z",
  "cached": false,
  "processing_time_ms": 250,
  "filters_applied": {
    "branch": "Computer Science and Engineering",
    "year": 4
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Invalid role for search type
- `422 Unprocessable Entity`: Invalid query (too short/long)
- `503 Service Unavailable`: Vector search service not available

**Caching**: Results cached for 1 hour, invalidated when profiles/jobs updated

**Performance**:
- Fast mode (`include_match_scores=false`): ~50-100ms
- Full mode (`include_match_scores=true`): ~150-300ms

---

### GET /api/search/index-status

Get vector database index statistics and health status.

**Authentication**: Required

**Response** (200 OK):
```json
{
  "students_indexed": 1000,
  "jobs_indexed": 200,
  "last_updated": "2024-01-15T10:00:00Z",
  "index_health": "healthy",
  "details": {
    "weaviate_available": true,
    "model_loaded": true
  }
}
```

**Fields**:
- `students_indexed`: Count of students in vector database
- `jobs_indexed`: Count of jobs in vector database
- `last_updated`: Last indexing timestamp
- `index_health`: `"healthy"`, `"degraded"`, or `"unavailable"`

---

### POST /api/search/reindex

Trigger full reindexing of students and/or jobs (admin operation).

**Authentication**: Required

**Request Body**:
```json
{
  "entity_type": "all",
  "force": false
}
```

**Parameters**:
- `entity_type` (string, optional): `"students"`, `"jobs"`, or `"all"` (default: "all")
- `force` (boolean, optional): Force reindex even if healthy (default: false)

**Response** (200 OK):
```json
{
  "message": "Reindexing started for all",
  "task_ids": ["task-123", "task-456"],
  "entities_to_reindex": {
    "students": 1000,
    "jobs": 200
  },
  "started_at": "2024-01-15T10:30:00Z"
}
```

**Use Cases**:
- Initial setup: Index all existing data
- Recovery: Rebuild corrupted index
- Model update: Regenerate embeddings with new model

---

## Query Examples

### Semantic Search Examples

**Find specific skills and experience**:
```
"Students with machine learning and Python experience"
```

**Understand project context**:
```
"React developers who have built e-commerce projects"
```

**Academic criteria**:
```
"Final year CSE students with high CRS scores"
```

**Domain expertise**:
```
"Students interested in data science with relevant certifications"
```

**Combination queries**:
```
"Full stack developers with good problem-solving skills and CGPA above 8.0"
```

### Semantic vs Keyword Search

| Search Type | Keyword | Semantic |
|-------------|---------|----------|
| **Query** | "React" | "Front-end developers" |
| **Matches** | Only students with "React" skill | Students with React, Angular, Vue |
| **Understanding** | Exact text match | Understands related concepts |
| **Example** | "E-commerce" | "Online shopping platform", "Marketplace app" |

**Benefits of Semantic Search**:
- ✅ Understands synonyms and related concepts
- ✅ Matches based on context, not just keywords
- ✅ Finds relevant results even with different terminology
- ✅ Better handles natural language queries

---

## Integration with Matching System

Semantic search can be used in two modes:

### 1. Fast Mode (Semantic Only)
- `include_match_scores=false`
- Returns only semantic similarity (0-1)
- ~50-100ms per query
- Best for quick exploration
- **Default mode for all searches**

### 2. Full Mode (Hybrid Matching)
- `include_match_scores=true`
- Returns semantic similarity + full 5-component match score (for jobs search only)
- **For students search**: Match scores require job context and will return `null`. To get match scores for students, use the matching API with a specific job ID.
- **For jobs search**: Combines semantic similarity with:
  - Skill matching (enhanced with 20% semantic weight)
  - Experience matching
  - Cultural fit
  - Growth potential
  - Practical factors
- ~150-300ms per query
- Best for comprehensive evaluation of job opportunities

---

## Best Practices

### Query Writing
1. **Be specific**: "React developers with 2+ years experience" vs "developers"
2. **Mention project types**: "Built RESTful APIs" vs "backend experience"
3. **Use natural language**: Full sentences work better than keywords
4. **Combine attributes**: "Final year students with good CGPA and ML skills"

### Performance Optimization
1. **Use filters**: Reduce search space with branch/year filters
2. **Limit top_k**: Request only needed results (default: 20)
3. **Fast mode**: Use `include_match_scores=false` for exploration
4. **Cache awareness**: Identical queries return instantly from cache

### Error Handling
```javascript
try {
  const response = await api.post('/api/search/semantic', searchRequest);
  const results = response.data.results;
} catch (error) {
  if (error.response?.status === 503) {
    // Semantic search unavailable, fall back to keyword search
    console.warn('Semantic search unavailable');
  } else {
    // Handle other errors
    console.error('Search failed:', error);
  }
}
```

---

## Usage Examples

### JavaScript/TypeScript (axios)

```typescript
import axios from 'axios';

// Semantic search for students
const searchCandidates = async (query: string) => {
  const response = await axios.post(
    '/api/search/semantic',
    {
      query_text: query,
      search_type: 'students',
      filters: {
        branch: 'Computer Science and Engineering',
        year: 4
      },
      top_k: 20,
      include_match_scores: true
    },
    {
      headers: {
        Authorization: `Bearer ${accessToken}`
      }
    }
  );
  
  return response.data.results;
};

// Check index status
const checkIndexHealth = async () => {
  const response = await axios.get('/api/search/index-status', {
    headers: { Authorization: `Bearer ${accessToken}` }
  });
  
  console.log(`Students indexed: ${response.data.students_indexed}`);
  console.log(`Index health: ${response.data.index_health}`);
};
```

### curl

```bash
# Search for candidates
curl -X POST http://localhost:8000/api/search/semantic \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "Python developers with machine learning experience",
    "search_type": "students",
    "top_k": 10,
    "include_match_scores": true
  }'

# Check index status
curl -X GET http://localhost:8000/api/search/index-status \
  -H "Authorization: Bearer YOUR_TOKEN"

# Trigger reindexing
curl -X POST http://localhost:8000/api/search/reindex \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"entity_type": "all"}'
```

---

## Rate Limits

Currently no rate limits are enforced. In production, consider:
- 100 searches per hour per user
- 10 reindex operations per day per organization

---

## Support

For issues or questions:
- Check index health: GET /api/search/index-status
- Review logs: Check backend logs for detailed error messages
- Contact support: Provide query, timestamp, and error message

