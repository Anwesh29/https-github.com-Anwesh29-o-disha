# Project Ideas & Collaboration API Documentation

## Overview

The Project Ideas & Collaboration API provides AI-powered project suggestions based on skill gap analysis, a catalog of 50+ curated project templates, and collaboration features for team formation and code review exchange.

**Base URL:** `http://localhost:8000/api/projects`

**Authentication:** Required for all endpoints (Bearer token)

## Features

1. **Project Suggestions:** AI-powered project ideas based on skill gaps and career goals
2. **Project Templates:** 50+ curated templates across web dev, ML, mobile, IoT, data science, DevOps
3. **Collaboration Matching:** Find peers with complementary skills for team projects
4. **Code Review Exchange:** Connect with students who have expertise in your tech stack
5. **GitHub Integration:** Auto-import projects from GitHub and track repository statistics

## API Endpoints

### POST /api/projects/suggestions

Get personalized project suggestions based on skill gaps and career goals.

**Request Body:**
```json
{
  "target_role": "Full Stack Developer",
  "skill_gaps": ["Docker", "Kubernetes", "AWS"],
  "domain": "web_development",
  "difficulty": "intermediate",
  "count": 5
}
```

**Response (200 OK):**
```json
{
  "suggestions": [
    {
      "template_id": "uuid",
      "title": "Dockerized Microservices",
      "description": "Break monolithic app into microservices...",
      "domain": "devops",
      "difficulty": "intermediate",
      "skills_required": ["Docker", "Docker Compose", "Microservices"],
      "skills_learned": ["Containerization", "Service Orchestration", "Networking"],
      "estimated_hours": 35,
      "personalized_hours": 28,
      "learning_outcomes": ["Create Dockerfiles", "Orchestrate services"],
      "example_features": ["Docker containers", "Docker Compose", "API gateway"],
      "tech_stack": ["Docker", "Docker Compose", "Nginx"],
      "resource_links": ["https://docs.docker.com/"],
      "github_examples": [],
      "why_recommended": "This project will help you learn Docker and Kubernetes (critical gaps for DevOps roles). You'll build a microservices architecture, gaining hands-on experience with containerization.",
      "skill_gaps_addressed": ["Docker", "Kubernetes"],
      "match_score": 92
    }
  ],
  "total_templates_analyzed": 50,
  "skill_gaps_identified": ["Docker", "Kubernetes", "AWS"],
  "generated_at": "2025-10-20T14:30:00Z"
}
```

**Caching:** Results cached for 24 hours

**Use Case:** Student discovers projects to build for skill development aligned with career goals

---

### GET /api/projects/templates

Browse project template catalog with optional filters.

**Query Parameters:**
- `domain` (optional): web_development, machine_learning, mobile_development, data_science, devops, iot, all
- `difficulty` (optional): beginner, intermediate, advanced, all
- `limit` (optional): Number of templates to return (default: 20)
- `offset` (optional): Pagination offset (default: 0)

**Response (200 OK):**
```json
[
  {
    "id": "uuid",
    "title": "E-commerce Store",
    "description": "Complete e-commerce platform with product catalog...",
    "domain": "web_development",
    "difficulty": "intermediate",
    "skills_required": ["React", "Node.js", "PostgreSQL", "Stripe"],
    "skills_learned": ["Payment Integration", "Cart Management", "Order Processing"],
    "estimated_hours": 60,
    "learning_outcomes": ["Integrate payment gateways", "Manage shopping cart state"],
    "example_features": ["Product listings", "Shopping cart", "Stripe checkout"],
    "tech_stack": ["Next.js", "Express", "PostgreSQL", "Stripe API"],
    "prerequisites": ["React", "Database basics"],
    "difficulty_level": 3,
    "resource_links": ["https://stripe.com/docs"],
    "github_examples": [],
    "is_active": true,
    "usage_count": 45,
    "avg_completion_rate": 0.72,
    "created_at": "2025-10-20T10:00:00Z",
    "updated_at": "2025-10-20T10:00:00Z"
  }
]
```

**Caching:** Results cached for 7 days

---

### GET /api/projects/templates/{template_id}

Get detailed information about a specific template.

**Response (200 OK):** Same structure as template in list above

---

### POST /api/projects/collaborate

Find collaboration partners for a project.

**Request Body:**
```json
{
  "project_id": "project-uuid",
  "collaboration_type": "team_member",
  "top_k": 5
}
```

**Collaboration Types:**
- `team_member`: Find partners for building together
- `code_review`: Find experts for code review
- `mentor`: Find experienced students for mentorship

**Response (200 OK):**
```json
{
  "matches": [
    {
      "student_id": "uuid",
      "student_name": "John Doe",
      "branch": "Computer Science",
      "year": 3,
      "match_score": 85,
      "complementary_skills": ["Docker", "AWS", "Kubernetes"],
      "common_skills": ["React", "Node.js"],
      "active_projects": 2,
      "collaboration_history": 3,
      "explanation": "Strong in Docker and AWS (skills you're learning). Has completed 5 similar projects. Active collaborator with 3 past team projects."
    }
  ],
  "project_title": "Microservices Platform",
  "tech_stack": ["React", "Node.js", "Docker"],
  "generated_at": "2025-10-20T14:30:00Z"
}
```

**Caching:** Results cached for 1 hour

---

### POST /api/projects/{project_id}/collaboration-request

Send collaboration request to another student.

**Request Body:**
```json
{
  "project_id": "project-uuid",
  "target_student_id": "student-uuid",
  "collaboration_type": "team_member",
  "message": "Hi! I'd love to collaborate on this project. I have experience with React and you're strong in backend. Let's build this together!"
}
```

**Response (200 OK):**
```json
{
  "id": "collaboration-request-uuid",
  "project_id": "project-uuid",
  "student_id": "target-student-uuid",
  "collaboration_type": "team_member",
  "status": "pending",
  "message": "Hi! I'd love to collaborate...",
  "created_at": "2025-10-20T14:30:00Z",
  "updated_at": "2025-10-20T14:30:00Z",
  "project_title": "Microservices Platform",
  "student_name": null
}
```

**Side Effect:** Notification sent to target student

---

### GET /api/projects/collaboration-requests

Get collaboration requests for current student (sent and received).

**Query Parameters:**
- `status` (optional): pending, accepted, declined, all

**Response (200 OK):** Array of CollaborationRequestResponse objects

---

### PUT /api/projects/collaboration-requests/{request_id}/status

Accept or decline collaboration request.

**Request Body:**
```json
{
  "status": "accepted"
}
```

**Status Values:** accepted, declined

**Response (200 OK):** Updated CollaborationRequestResponse

**Side Effect:** If accepted and collaboration_type is 'team_member', adds to project.team_members

---

### POST /api/students/me/github/sync

Sync GitHub repositories to student profile.

**Request Body:** (optional)
```json
{
  "github_url": "https://github.com/username/repo"
}
```

**Response (200 OK):**
```json
{
  "projects_synced": 5,
  "projects_created": 3,
  "projects_updated": 2,
  "errors": [],
  "message": "Successfully synced 5 projects from GitHub. Created 3 new projects. Updated 2 existing projects."
}
```

**GitHub Stats Fetched:**
- Commits count
- Stars count
- Forks count
- Languages (top 5)
- Contributors count
- Last updated timestamp

**Use Case:** Student auto-imports GitHub projects to O-Disha profile

---

### GET /api/projects/{project_id}/similar

Find students building similar projects.

**Query Parameters:**
- `top_k` (optional): Number of similar projects to return (default: 10)

**Response (200 OK):**
```json
{
  "similar_projects": [
    {
      "project_id": "uuid",
      "project_title": "Another Microservices App",
      "student_id": "uuid",
      "student_name": "Jane Smith",
      "tech_stack": ["React", "Docker", "Node.js"],
      "similarity_score": 85,
      "github_url": "https://github.com/jane/project"
    }
  ],
  "project_title": "My Microservices Platform",
  "tech_stack": ["React", "Node.js", "Docker"]
}
```

---

## Project Suggestion Algorithm

The suggestion engine uses a multi-factor scoring system:

1. **Skill Gap Coverage (40%):** How many identified gaps this project addresses
2. **Difficulty Match (30%):** Appropriate challenge level based on student's CRS and project history
3. **Role Relevance (20%):** Alignment with target career path
4. **Popularity (10%):** Usage count and completion rate from other students

**Difficulty Matching:**
- Beginner: CRS < 40, < 2 projects
- Intermediate: CRS 40-70, 2-5 projects
- Advanced: CRS > 70, > 5 projects

**Personalized Time Estimates:**
- Reduced 20-30% if student has required skills
- Increased 30-50% for beginners

---

## Collaboration Matching

**Scoring Algorithm:**
- **Skill Complementarity (40%):** Skills they have that you lack
- **Availability (30%):** Fewer active projects = more available
- **Compatibility (30%):** Similar CRS and past collaboration experience

**Match Filters:**
- Same college
- Similar year (±1 year)
- Active account

---

## GitHub Integration

**Authentication:**
- Optional: GitHub Personal Access Token in `.env`
- Without token: 60 API requests/hour
- With token: 5000 API requests/hour

**Auto-Populated Fields:**
- Project title from repository name
- Description from repository description
- Tech stack from top 5 languages
- Start date from repository creation date
- GitHub stats (commits, stars, forks, languages)

**Periodic Sync:**
- Celery Beat task updates stats daily at 2 AM
- Batch sync all students weekly on Sunday

**Rate Limiting:**
- 1-2 second delay between requests to avoid API limits

---

## Error Responses

**400 Bad Request:**
```json
{
  "detail": "GitHub URL not set in profile"
}
```

**404 Not Found:**
```json
{
  "detail": "Project not found"
}
```

**403 Forbidden:**
```json
{
  "detail": "Project collaboration is not enabled"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Failed to generate project suggestions: <error details>"
}
```

---

## Usage Examples

### cURL

```bash
# Get project suggestions
curl -X POST http://localhost:8000/api/projects/suggestions \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"target_role": "Full Stack Developer", "count": 5}'

# Browse templates
curl -X GET "http://localhost:8000/api/projects/templates?domain=web_development&difficulty=intermediate" \
  -H "Authorization: Bearer <token>"

# Sync GitHub projects
curl -X POST http://localhost:8000/api/students/me/github/sync \
  -H "Authorization: Bearer <token>"
```

### JavaScript/TypeScript (React Query)

```typescript
import { useQuery, useMutation } from '@tanstack/react-query';
import api from './api';

// Get project suggestions
const { data: suggestions } = useQuery({
  queryKey: ['project-suggestions'],
  queryFn: async () => {
    const response = await api.post('/api/projects/suggestions', {
      target_role: 'Full Stack Developer',
      count: 5
    });
    return response.data;
  }
});

// Sync GitHub projects
const syncGitHub = useMutation({
  mutationFn: async () => {
    const response = await api.post('/api/students/me/github/sync');
    return response.data;
  },
  onSuccess: (data) => {
    console.log(`Synced ${data.projects_synced} projects`);
  }
});
```

---

## Rate Limits

- API requests: Standard platform rate limits apply
- GitHub API: 60/hour (unauthenticated), 5000/hour (with token)
- Caching reduces API load significantly

---

## Best Practices

1. **Set GitHub URL in profile** before syncing for optimal experience
2. **Review suggestions regularly** as your skills grow
3. **Enable collaboration** on projects you want to share
4. **Provide detailed messages** when sending collaboration requests
5. **Keep project info updated** for better collaboration matches

---

For more information, see:
- [Architecture Documentation](../architecture/project-collaboration-system.md)
- [Backend README](../../backend/README.md)

