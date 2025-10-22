# Skill Gap Analysis & Learning Roadmap API

## Overview

The Learning Roadmap system analyzes skill gaps between a student's current profile and target career requirements, then generates personalized week-by-week learning plans with curated resources from platforms like YouTube, Coursera, NPTEL, Udemy, and FreeCodeCamp.

**Base URL:** `http://localhost:8000/api/recommendations`

**Authentication:** Required (Bearer token)

---

## Endpoints

### 1. Analyze Skill Gaps

**POST** `/api/recommendations/skill-gaps`

Analyzes skill gaps between student profile and target career path, returning prioritized gaps with learning estimates.

#### Request Body
```json
{
  "career_path_id": "uuid-string"
}
```

#### Response (200 OK)
```json
{
  "career_path_name": "Full Stack Developer",
  "total_required_skills": 10,
  "matching_skills_count": 6,
  "missing_required_count": 3,
  "missing_preferred_count": 1,
  "match_percentage": 60.0,
  "overall_readiness": "needs_preparation",
  "skill_gaps": [
    {
      "skill_name": "Docker",
      "priority": "critical",
      "estimated_hours": 15,
      "difficulty": "intermediate",
      "has_prerequisites": true,
      "current_proficiency": 0,
      "target_proficiency": 3
    }
  ],
  "strengths": [
    {
      "skill_name": "React",
      "proficiency_level": 4,
      "verified": true
    }
  ],
  "estimated_total_hours": 120,
  "generated_at": "2025-10-19T14:30:00Z"
}
```

#### Skill Gap Priority Levels
- **critical**: Required skills for the role (must learn)
- **important**: Preferred skills (highly recommended)
- **optional**: Nice-to-have skills (learn if time permits)

#### Overall Readiness Levels
- **ready**: ≥90% match, 0 missing required skills
- **nearly_ready**: ≥70% match, ≤2 missing required skills
- **needs_preparation**: ≥50% match
- **significant_gaps**: <50% match

**Caching:** Results cached for 24 hours, invalidated on profile changes

---

### 2. Generate Learning Roadmap

**POST** `/api/recommendations/learning-roadmap`

Generates a personalized week-by-week learning plan to bridge skill gaps.

#### Request Body
```json
{
  "career_path_id": "uuid-string",
  "weekly_hours": 10
}
```

**Parameters:**
- `weekly_hours`: Hours student can dedicate per week (5-40, default: 10)

#### Response (200 OK)
```json
{
  "roadmap_id": "uuid-string",
  "career_path_name": "Full Stack Developer",
  "total_weeks": 12,
  "total_hours": 120,
  "estimated_completion_date": "2026-01-15T00:00:00Z",
  "weeks": [
    {
      "week_number": 1,
      "title": "Week 1: Docker Fundamentals",
      "skills_to_learn": ["Docker"],
      "resources": [
        {
          "id": "uuid",
          "title": "Docker for Beginners",
          "platform": "YouTube",
          "url": "https://...",
          "resource_type": "video",
          "difficulty_level": "beginner",
          "estimated_duration_hours": 4,
          "is_free": true,
          "rating": 4.8
        }
      ],
      "practice_tasks": [
        "Create a containerized application with Docker",
        "Write a Dockerfile for a simple Node.js app"
      ],
      "checkpoint": "You should be comfortable with Docker basics and able to containerize applications",
      "estimated_hours": 15
    }
  ],
  "milestones": [
    {
      "week": 4,
      "title": "Dockerized Microservices Application",
      "description": "Deploy a microservices architecture using Docker",
      "skills_demonstrated": ["Docker", "Node.js", "PostgreSQL"],
      "estimated_time_hours": 20,
      "difficulty": "intermediate"
    }
  ],
  "skill_gaps_addressed": ["Docker", "Kubernetes", "CI/CD"],
  "generated_at": "2025-10-19T14:35:00Z"
}
```

**Roadmap Structure:**
- **Weekly Plans**: Organized learning with resources, tasks, and checkpoints
- **Curated Resources**: 2-3 top-rated resources per skill (free prioritized)
- **Practice Tasks**: Hands-on exercises to reinforce learning
- **Checkpoints**: What student should achieve by end of week
- **Project Milestones**: Practical projects at 25%, 50%, 75%, 100% completion

**Resource Platforms:**
- Free: YouTube, FreeCodeCamp, NPTEL, official docs
- Paid: Coursera, Udemy (with pricing in INR)

**Caching:** Results cached for 24 hours per unique combination of student, career, and weekly hours

---

## Usage Flow

1. **View Career Recommendations** → Get top 3 career paths with match scores
2. **Analyze Skill Gaps** → See detailed breakdown of missing skills
3. **Generate Learning Roadmap** → Get personalized week-by-week plan
4. **Follow Roadmap** → Complete resources, practice tasks, and milestones

---

## Error Responses

**401 Unauthorized**
```json
{
  "detail": "Not authenticated"
}
```

**404 Not Found**
```json
{
  "detail": "Career path with ID xyz not found"
}
```

**500 Internal Server Error**
```json
{
  "detail": "An error occurred while generating learning roadmap"
}
```

---

## Example Usage

### cURL
```bash
# Analyze skill gaps
curl -X POST http://localhost:8000/api/recommendations/skill-gaps \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"career_path_id": "uuid-here"}'

# Generate roadmap
curl -X POST http://localhost:8000/api/recommendations/learning-roadmap \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"career_path_id": "uuid-here", "weekly_hours": 15}'
```

### JavaScript/TypeScript
```typescript
// Analyze skill gaps
const gapResponse = await api.post('/api/recommendations/skill-gaps', {
  career_path_id: careerPathId
})

// Generate roadmap
const roadmapResponse = await api.post('/api/recommendations/learning-roadmap', {
  career_path_id: careerPathId,
  weekly_hours: 10
})
```

---

## Integration with Frontend

The frontend provides:
- **Skill Gap Heatmap**: Visual representation of gaps with priority coloring
- **Roadmap Timeline**: Interactive week-by-week view with collapsible sections
- **Progress Tracking**: Mark tasks complete (future: sync with backend)
- **Resource Links**: Direct links to learning resources
- **Milestone Tracking**: Project milestones at key intervals

Navigation: Career Recommendations → Click "View Learning Path" → Skill Gap Analysis + Roadmap

---

## Notes

- Roadmaps are saved to database for future reference
- Profile changes (skills, certifications) invalidate all caches
- Resource database contains 100+ curated resources across all major skills
- Estimated learning times based on skill complexity and proficiency gaps
- Project templates automatically matched to skills learned

