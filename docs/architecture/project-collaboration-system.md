# Project Idea Generator & Collaboration System Architecture

## Overview

The Project Idea Generator & Collaboration System provides AI-powered project suggestions based on skill gap analysis, a curated catalog of 50+ project templates, and collaboration features for team formation and code review exchange.

**Key Features:**
- Personalized project suggestions aligned with career goals
- 50+ curated templates across web dev, ML, mobile, IoT, data science, DevOps
- Intelligent collaboration matching for team formation
- GitHub integration for auto-importing projects
- Real-time collaboration request notifications

---

## System Components

### 1. Project Template Catalog

**Model:** `ProjectTemplate`

**Purpose:** Stores curated project ideas that serve as suggestions for students

**Data Structure:**
- **Metadata:** title, description, domain, difficulty, difficulty_level (1-5)
- **Skills:** skills_required, skills_learned (JSONB arrays)
- **Content:** learning_outcomes, example_features, tech_stack (JSONB arrays)
- **Resources:** resource_links, github_examples (JSONB arrays)
- **Tracking:** usage_count, avg_completion_rate, is_active

**Indexes:**
- B-tree indexes: domain, difficulty, (domain, difficulty) composite
- GIN indexes: skills_required, skills_learned (for JSONB array queries)

**Template Coverage:**
- Web Development: 15 templates (beginner to advanced)
- Machine Learning: 8 templates (sentiment analysis, image classification, etc.)
- Mobile Development: 6 templates (React Native, Flutter)
- Data Science: 7 templates (forecasting, visualization, analytics)
- DevOps: 5 templates (Docker, Kubernetes, CI/CD)
- IoT: 4 templates (home automation, sensors)

---

### 2. Project Suggestion Engine

**Service:** `ProjectSuggestionService`

**Algorithm:**

**Step 1: Skill Gap Identification**
- Analyze student skills vs target role requirements (reuses `SkillGapAnalyzer`)
- Extract critical gaps needing practical demonstration
- Alternatively, use student-provided skill gaps

**Step 2: Template Matching**
- Query `ProjectTemplate` where `skills_learned` overlaps with gaps
- Filter by domain (if specified) and difficulty (appropriate for student)
- Use GIN indexes for efficient JSONB array queries

**Step 3: Scoring & Ranking**

Multi-factor scoring (0-100):
```
score = (gap_coverage × 0.4) + 
        (difficulty_match × 0.3) + 
        (role_relevance × 0.2) + 
        (popularity × 0.1)
```

**Gap Coverage (40%):**
- Percentage of identified gaps addressed by template
- `gaps_addressed / total_gaps`

**Difficulty Match (30%):**
- Determines if difficulty appropriate for student level
- Student level based on: CRS, project count, skill proficiency
- Match matrix ensures challenging but not overwhelming projects

**Role Relevance (20%):**
- Keyword matching between role and template content
- Ensures alignment with career goals

**Popularity (10%):**
- Usage count (normalized to 100 uses)
- Average completion rate from other students
- Indicates proven quality

**Step 4: Difficulty Progression**
- Select top suggestions with progression: beginner → intermediate → advanced
- Prevents all easy or all hard suggestions

**Step 5: Personalization**
- Adjust time estimates based on student's existing skills
- Generate "why recommended" explanations
- Identify specific gaps addressed

**Output:**
- 3-5 ranked project suggestions
- Personalized completion times
- Explanations and learning outcomes
- Resource links and examples

---

### 3. Collaboration Matching

**Service:** `CollaborationMatchingService`

**Collaboration Types:**

**1. Team Member Matching**

**Purpose:** Find students for building projects together

**Algorithm:**
```
1. Query students:
   - Same college
   - Similar year (±1 year)
   - Has collaboration-enabled projects OR open to collaboration
   - Different from current student

2. Calculate complementary skills:
   - Skills in project tech stack that partner has but student lacks
   - More complementary skills = better match

3. Calculate availability:
   - Count active projects
   - Fewer active projects = more available
   - availability_score = max(1.0 - (active_projects / 5), 0.2)

4. Calculate compatibility:
   - CRS difference: max(1.0 - (abs(crs_diff) / 100), 0.5)
   - Collaboration history: bonus for past collaborations
   - compatibility_score = crs_score + collaboration_bonus

5. Score:
   match_score = (complementary_skills × 0.4) + 
                 (availability × 0.3) + 
                 (compatibility × 0.3)

6. Return top-k matches with explanations
```

**2. Code Review Partner Matching**

**Purpose:** Find students with expertise for code review

**Algorithm:**
```
1. Query students with:
   - High proficiency (≥4) in project tech stack
   - Completed projects using same technologies
   - Different from current student

2. Score by expertise:
   - Skill proficiency levels in tech stack (70%)
   - Completed projects with same tech (30%)

3. Return top-k reviewers with expertise areas
```

**3. Similar Projects Discovery**

**Purpose:** Find students building similar things (for inspiration/collaboration)

**Algorithm:**
```
1. Query all projects (exclude student's own)

2. Calculate similarity:
   - Tech stack similarity: Jaccard similarity
   - Domain match: same or related domains
   - similarity = (tech_similarity × 0.7) + (domain_match × 0.3)

3. Return projects with similarity > 0.2
```

---

### 4. Collaboration Request Management

**Model:** `ProjectCollaboration`

**Fields:**
- project_id, student_id (target student)
- collaboration_type (team_member, code_review, mentor, mentee)
- status (pending, accepted, declined, active, completed)
- message (request message)

**Workflow:**

```
1. Student A sends request to Student B:
   POST /api/projects/{id}/collaboration-request
   Creates ProjectCollaboration with status='pending'
   Notification sent to Student B

2. Student B receives notification:
   Views via GET /api/projects/collaboration-requests
   
3. Student B accepts/declines:
   PUT /api/projects/collaboration-requests/{id}/status
   
4. If accepted and type='team_member':
   - Add to project.team_members JSONB array
   - Update project.collaboration_status to 'team_formed'
   - Notification sent to Student A

5. Collaboration tracked for analytics:
   - Used in future collaboration matching
   - Contributes to student's collaboration history score
```

**Indexes:**
- project_id, student_id, status (B-tree indexes for filtering)
- (student_id, status, created_at) composite index for efficient query on collaboration history
- Note: Composite index on (project_id, student_id) is NOT created separately as the unique constraint automatically creates its own unique index

**Constraints:**
- Unique constraint `uq_proj_collab_project_student` on (project_id, student_id) to prevent duplicate collaboration requests
- This constraint is enforced at the database level to handle race conditions that could bypass application-level checks
- PostgreSQL automatically creates a unique index for this constraint, serving both uniqueness enforcement and query optimization
- Application layer performs pre-insert checks as a fast path to provide friendly error messages
- IntegrityError exceptions are caught and translated to HTTP 409 Conflict responses

---

### 5. Enhanced Project Model

**Extensions to Existing Model:**

```python
# New collaboration fields
collaboration_enabled: bool = False  # Open to collaboration?
team_members: JSONB = []  # [{student_id, role}]
collaboration_status: str = 'solo'  # solo, seeking_collaborators, team_formed

# GitHub integration fields
github_repo_stats: JSONB = {}  # {commits, stars, forks, languages, last_updated}
github_last_synced: DateTime  # Last sync timestamp

# New relationship
collaborations: relationship(ProjectCollaboration)
```

**Benefits:**
- Backward compatible (all new fields nullable or default)
- Enables collaboration tracking
- Enriches profile with GitHub data

---

### 6. GitHub Integration

**Service:** `GitHubIntegrationService`

**Features:**

**1. Repository Stats Fetching**

Uses PyGithub library:
```python
repo = github.get_repo(f"{owner}/{repo_name}")

stats = {
    'commits': repo.get_commits().totalCount,
    'stars': repo.stargazers_count,
    'forks': repo.forks_count,
    'languages': repo.get_languages(),  # {language: bytes}
    'contributors': repo.get_contributors().totalCount,
    'last_updated': repo.updated_at
}
```

**2. Auto-Import Student Projects**

```
1. Parse student.github_url to extract username
2. Fetch all public repositories
3. For each repo:
   a. Check if project exists (match by github_url)
   b. If not exists: Create Project with auto-populated fields
   c. If exists: Update github_repo_stats
4. Extract tech stack from languages
5. Return sync results
```

**Auto-Populated Fields:**
- title: from repo name (cleaned)
- description: from repo description
- tech_stack: top 5 languages from repo.get_languages()
- start_date: repo.created_at
- github_url, github_repo_stats, github_last_synced

**3. Periodic Stats Update**

**Celery Task:** `update_all_github_stats_task`
- Runs daily at 2 AM
- Queries all projects with github_url
- Fetches latest stats for each
- Updates github_repo_stats and github_last_synced
- Rate limiting: 1-2 second delay between requests

**Rate Limits:**
- Unauthenticated: 60 requests/hour
- With PAT: 5000 requests/hour
- Conservative approach: 1 request per 2 seconds for batch operations

---

## Data Flow

### Project Suggestion Flow

```
1. Student → Frontend: Click "Get Suggestions"
2. Frontend → API: POST /api/projects/suggestions
3. API → Redis: Check cache (key: projects:suggestions:{student_id}:{role})
4. If cache miss:
   a. API → SkillGapAnalyzer: Identify skill gaps
   b. API → ProjectSuggestionService: Generate suggestions
   c. Service → Database: Query templates with skill overlap
   d. Service: Score and rank templates
   e. Service → API: Return top 3-5 suggestions
   f. API → Redis: Cache results (TTL: 24h)
5. API → Frontend: Return ProjectSuggestionsResponse
6. Frontend: Display with "Start Project" buttons
```

### Collaboration Flow

```
1. Student A → Frontend: Click "Find Team Members"
2. Frontend → API: POST /api/projects/collaborate
3. API → CollaborationMatchingService: Find matches
4. Service → Database: Query students with filters
5. Service: Score by complementarity, availability, compatibility
6. Service → API: Return top-k matches
7. API → Frontend: Display matches
8. Student A → Frontend: Click "Send Request"
9. Frontend → API: POST /api/projects/{id}/collaboration-request
10. API → Database: Create ProjectCollaboration (status='pending')
11. API → NotificationService: Send notification to Student B
12. Student B: Receives notification
13. Student B → API: PUT /api/projects/collaboration-requests/{id}/status
14. API → Database: Update status to 'accepted'
15. API → Database: Add to project.team_members
16. API → NotificationService: Notify Student A
```

### GitHub Sync Flow

```
1. Student → Frontend: Click "Sync from GitHub"
2. Frontend → API: POST /api/students/me/github/sync
3. API: Validate student.github_url exists
4. API → GitHubIntegrationService: Sync projects
5. Service → GitHub API: Fetch user repositories
6. For each repo:
   a. Service → GitHub API: Fetch repo stats
   b. Service → Database: Check if project exists
   c. If not: Create new Project
   d. If yes: Update github_repo_stats
7. Service → API: Return sync results
8. API → CRS Calculator: Trigger recalculation (project count changed)
9. API → Frontend: Return GitHubSyncResponse
10. Frontend: Display "Synced X projects"
```

---

## Integration Points

### With Skill Gap Analysis
- **Reuses** `SkillGapAnalyzer` to identify gaps needing practical demonstration
- Project suggestions directly address identified gaps
- Provides actionable learning path through building

### With Career Recommendations
- Suggests projects aligned with recommended career paths
- Target role parameter influences template selection
- Role relevance factor in scoring

### With Learning Roadmaps
- Projects serve as milestones in learning roadmaps
- "Build a project" steps in roadmaps link to suggestions
- Tracks project completion as roadmap progress

### With CRS (Career Readiness Score)
- Project count contributes to industry alignment component
- GitHub stats (commits, stars) indicate project quality
- Collaboration history shows teamwork skills
- Triggers CRS recalculation after GitHub sync

### With Job Matching
- GitHub activity and project portfolio enhance candidate profiles
- Projects demonstrate skills to employers
- Collaboration projects show teamwork capability

---

## Caching Strategy

**Purpose:** Reduce database load, improve response times

**Cache Keys & TTL:**

| Cache Key Pattern | TTL | Rationale |
|-------------------|-----|-----------|
| `projects:suggestions:{student_id}:{role}:{domain}` | 24h | Skill gaps change slowly |
| `projects:templates:{filters}` | 7 days | Templates infrequently updated |
| `projects:collaboration:{project_id}:{type}` | 1h | Student availability dynamic |

**Cache Invalidation:**
- Manual: After GitHub sync (invalidate suggestion cache)
- Automatic: TTL expiration
- Update: When student adds skills (invalidate suggestions)

**Cache Miss Handling:**
- Generate fresh data from database
- Store in Redis with appropriate TTL
- Return to client

---

## Performance

**Typical Response Times:**

| Operation | Time | Notes |
|-----------|------|-------|
| Get suggestions (cached) | 10-20ms | Redis lookup |
| Get suggestions (uncached) | 100-200ms | DB query, scoring, ranking |
| Find collaborators | 150-300ms | Student query, scoring |
| GitHub sync (5 repos) | 2-5s | GitHub API latency |
| Browse templates (cached) | <50ms | Redis + indexed query |

**Optimizations:**
- GIN indexes on JSONB arrays for fast skill matching
- Composite indexes for common filter combinations
- Aggressive caching of static/slow-changing data
- Rate limiting on GitHub API to avoid exhaustion
- Batch processing for periodic tasks

---

## Future Enhancements

1. **ML-Based Difficulty Prediction**
   - Train model to predict project difficulty based on student profile
   - More accurate than rule-based difficulty matching

2. **Automated Project Idea Generation**
   - Use GPT-4 to generate custom project ideas beyond templates
   - Input: skills, interests, career goals
   - Output: Unique, personalized project descriptions

3. **Project Completion Tracking**
   - Milestones and progress bars
   - Deadlines and reminders
   - Completion certificates

4. **Peer Code Review Platform**
   - Integrated code review tool within O-Disha
   - Comment on code, suggest improvements
   - Track review activity for CRS

5. **Project Showcase Gallery**
   - Public gallery of completed projects
   - Voting and comments from community
   - Featured projects on homepage

6. **GitHub Actions Integration**
   - Track CI/CD activity
   - Monitor test coverage, build status
   - Award badges for good practices

7. **Team Chat Integration**
   - Built-in chat for project teams
   - File sharing, task assignment
   - Integration with Socket.io

---

## Security Considerations

1. **GitHub Token Storage**
   - Tokens stored in environment variables
   - Never exposed in API responses
   - Optional for operation (graceful degradation)

2. **Collaboration Request Spam**
   - Rate limit: Max 10 requests per hour per student
   - Prevent spam to same student
   - Report/block abusive users

3. **Data Privacy**
   - Only public GitHub repos accessed
   - Student profiles visible only to same college
   - Collaboration history private

4. **Input Validation**
   - GitHub URLs validated before fetching
   - Sanitize project descriptions from GitHub
   - Limit message lengths in requests

---

## Monitoring & Observability

**Key Metrics:**
- Suggestion generation time (p50, p95, p99)
- Cache hit rate (should be >70%)
- GitHub API rate limit usage
- Collaboration request acceptance rate
- Average match scores

**Logging:**
- All GitHub API calls (for rate limit tracking)
- Suggestion generation (for algorithm tuning)
- Collaboration requests (for abuse detection)

**Alerts:**
- GitHub API rate limit approaching
- High suggestion generation time
- Database query timeouts

---

For API documentation, see [Project Ideas API](../api/project-ideas.md)

