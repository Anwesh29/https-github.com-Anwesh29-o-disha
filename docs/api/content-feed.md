# Industry Insights Feed API Documentation

## Overview

The Content Feed API provides personalized industry insights, tech news, career tips, and local ecosystem updates to students. The system uses collaborative filtering to recommend relevant content based on user engagement history.

**Base URL:** `http://localhost:8000/api/content`

**Authentication:** Required for all endpoints (Bearer token)

## Content Categories

- **Industry News:** Tech trends, company news, funding announcements
- **Local Ecosystem:** Odisha startups, local events, government initiatives
- **Skill Trends:** Emerging technologies, salary trends, skill demand analysis
- **Career Tips:** Interview preparation, resume writing, career advice
- **Company Spotlight:** Featured companies and success stories

## Content Types

- **article:** In-depth articles and guides
- **news:** Breaking news and updates
- **event:** Upcoming events and meetups
- **alumni_story:** Success stories from alumni
- **career_tip:** Quick career advice and tips

## Endpoints

### GET /api/content/feed

Get personalized content feed with infinite scroll pagination.

**Authentication:** Required (Student only)

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| category | string | No | "all" | Filter by category (industry_news, local_ecosystem, skill_trends, career_tips, all) |
| content_type | string | No | "all" | Filter by type (article, news, event, alumni_story, all) |
| tags | string | No | - | Comma-separated tags to filter (e.g., "Python,AI") |
| limit | integer | No | 20 | Items per page (1-50) |
| cursor | string | No | - | Pagination cursor (content_id from last item) |

**Response:**

```json
{
  "items": [
    {
      "id": "uuid-123",
      "title": "AI Revolution in Software Development",
      "content_type": "news",
      "category": "industry_news",
      "tags": ["AI", "Programming", "GPT-4"],
      "summary": "How GPT-4 is transforming coding...",
      "content_body": "<p>Full HTML content...</p>",
      "author": "Tech Insights Team",
      "source_url": "https://example.com/article",
      "image_url": "https://example.com/image.jpg",
      "published_at": "2025-10-15T10:00:00Z",
      "is_featured": true,
      "view_count": 250,
      "engagement_count": 45,
      "created_at": "2025-10-15T10:00:00Z",
      "user_engagement": "like"
    }
  ],
  "next_cursor": "uuid-456",
  "has_more": true,
  "personalized": true
}
```

**Caching:** Results cached for 1 hour per user

**Personalization:**
- Uses collaborative filtering (40% weight) based on engagement history
- Content-based filtering (30% weight) matches tags with student skills
- Recency boost (20% weight) for content from last 7 days
- Popularity factor (10% weight) based on engagement rate

**Example:**

```bash
# Get personalized feed
curl -X GET "http://localhost:8000/api/content/feed" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get industry news only
curl -X GET "http://localhost:8000/api/content/feed?category=industry_news&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get next page
curl -X GET "http://localhost:8000/api/content/feed?cursor=uuid-456&limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

### POST /api/content/{content_id}/engage

Engage with content (like, save, share).

**Authentication:** Required (Student only)

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| content_id | string (UUID) | Yes | Content article ID |

**Request Body:**

```json
{
  "engagement_type": "like"
}
```

**Engagement Types:**

| Type | Description | Score Weight |
|------|-------------|--------------|
| view | Automatic tracking | 1 |
| like | User explicitly likes | 3 |
| save | User bookmarks for later | 4 |
| share | User shares with peers | 5 |
| click | User clicks to external source | 2 |

**Response:**

```json
{
  "content_id": "uuid-123",
  "engagement_type": "like",
  "engagement_count": 46,
  "user_engaged": true,
  "message": "Successfully liked"
}
```

**Side Effects:**
- ContentEngagement record created
- content.engagement_count incremented
- Analytics event tracked
- User's feed cache invalidated

**Example:**

```bash
curl -X POST "http://localhost:8000/api/content/uuid-123/engage" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"engagement_type": "like"}'
```

---

### GET /api/content/{content_id}

Get single content article by ID.

**Authentication:** Required (Student only)

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| content_id | string (UUID) | Yes | Content article ID |

**Response:**

```json
{
  "id": "uuid-123",
  "title": "Article Title",
  "content_type": "article",
  "category": "skill_trends",
  "tags": ["Python", "AI"],
  "summary": "Brief summary",
  "content_body": "<p>Full content with HTML formatting</p>",
  "author": "Author Name",
  "source_url": "https://example.com/original",
  "image_url": "https://example.com/image.jpg",
  "published_at": "2025-10-15T10:00:00Z",
  "is_featured": false,
  "view_count": 251,
  "engagement_count": 45,
  "created_at": "2025-10-15T10:00:00Z",
  "user_engagement": "like"
}
```

**Side Effects:**
- view_count incremented
- View tracked in analytics

---

### POST /api/content

Create new content article (CMS - Admin Only).

**Authentication:** Required (University Admin with role='admin' or 'principal')

**Request Body:**

```json
{
  "title": "New Article Title",
  "content_type": "article",
  "category": "career_tips",
  "tags": ["Interview", "Career", "Tips"],
  "summary": "Brief 200-300 character summary of the article",
  "content_body": "<h2>Introduction</h2><p>Full HTML content here...</p>",
  "author": "Admin Name",
  "source_url": "https://example.com/source",
  "image_url": "https://example.com/featured.jpg",
  "published_at": "2025-10-20T10:00:00Z",
  "is_featured": true
}
```

**Response:** HTTP 201 Created

```json
{
  "id": "uuid-789",
  "title": "New Article Title",
  ...
}
```

**Side Effects:**
- All feed caches invalidated
- Content appears in all student feeds

**Validation:**
- title: 5-500 characters
- summary: 50-300 characters
- content_body: minimum 100 characters
- tags: 1-10 items
- content_type: Must be one of: article, news, event, alumni_story, career_tip
- category: Must be one of: industry_news, local_ecosystem, skill_trends, career_tips, company_spotlight

---

### PUT /api/content/{content_id}

Update existing content article (CMS - Admin Only).

**Authentication:** Required (University Admin with role='admin' or 'principal')

**Request Body:** (All fields optional for partial updates)

```json
{
  "title": "Updated Title",
  "is_active": true,
  "is_featured": false
}
```

**Response:** HTTP 200 OK

---

### DELETE /api/content/{content_id}

Soft delete content article (CMS - Admin Only).

**Authentication:** Required (University Admin with role='admin' or 'principal')

**Response:** HTTP 204 No Content

**Implementation:** Sets `is_active = False` instead of hard delete

---

## Personalization Algorithm

The feed uses a hybrid recommendation approach:

1. **Collaborative Filtering (40%):**
   - Finds students with similar engagement patterns
   - Recommends content they engaged with
   - Uses NearestNeighbors with cosine similarity

2. **Content-Based Filtering (30%):**
   - Matches content tags with student skills
   - Matches category with career interests
   - Scores based on overlap

3. **Recency Boost (20%):**
   - Content from last 7 days: 100 points
   - 7-30 days: 60-100 points (linear decay)
   - 30-90 days: 0-60 points (linear decay)
   - Over 90 days: 0 points

4. **Popularity Factor (10%):**
   - Based on engagement rate: engagements / views
   - Normalized to 0-100 scale

Final score is weighted combination, content ranked by total score.

## Infinite Scroll Pagination

Uses cursor-based pagination for consistent results:

1. **First Request:** `GET /api/content/feed?limit=20`
2. **Response:** Returns 20 items + `next_cursor` if more exist
3. **Next Request:** `GET /api/content/feed?cursor={next_cursor}&limit=20`
4. **Repeat:** Until `has_more = false`

**Advantages:**
- Consistent results even with new content added
- Better performance than offset pagination
- No skipped or duplicate items

## Content Curation

### Automated Scraping

- **Frequency:** Every 6 hours via Celery Beat
- **Sources:** TechCrunch, YourStory, Inc42, local Odisha feeds
- **Process:**
  1. Fetch RSS feeds using feedparser
  2. Extract title, summary, link, date
  3. Auto-categorize using keyword matching
  4. Auto-tag using TF-IDF keyword extraction
  5. Check for duplicates (URL and title similarity)
  6. Insert new articles

### Manual Publishing

- Admins can publish curated content via CMS
- Full control over all fields
- Marked with `source_type = "manual"`

## Frontend Integration

### React Query with Infinite Scroll

```typescript
const {
  data,
  fetchNextPage,
  hasNextPage,
  isFetchingNextPage,
} = useInfiniteQuery({
  queryKey: ["content-feed", category],
  queryFn: async ({ pageParam = null }) => {
    const params = new URLSearchParams();
    if (pageParam) params.append("cursor", pageParam);
    params.append("limit", "20");
    const response = await api.get(`/api/content/feed?${params}`);
    return response.data;
  },
  getNextPageParam: (lastPage) =>
    lastPage.has_more ? lastPage.next_cursor : undefined,
  staleTime: 5 * 60 * 1000, // 5 minutes
});

// Flatten pages
const allArticles = data?.pages.flatMap((page) => page.items) || [];

// Load more
<Button onClick={() => fetchNextPage()} disabled={!hasNextPage}>
  Load More
</Button>
```

### Engagement Mutations

```typescript
const engagementMutation = useMutation({
  mutationFn: async ({ contentId, engagementType }) => {
    await api.post(`/api/content/${contentId}/engage`, {
      engagement_type: engagementType,
    });
  },
  onSuccess: () => {
    queryClient.invalidateQueries(["content-feed"]);
  },
});

// Use
engagementMutation.mutate({ contentId: "uuid-123", engagementType: "like" });
```

## Error Handling

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 201 | Created (new content) |
| 204 | No Content (deleted) |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found (content doesn't exist) |
| 500 | Internal Server Error |

## Rate Limiting

- Feed endpoint: Cached 1 hour, minimal load
- Engagement endpoint: No specific limit (reasonable use expected)
- Content creation: Admin only, no public limit

## Best Practices

1. **Use cursor pagination** for infinite scroll
2. **Cache aggressively** on frontend (staleTime: 5 minutes)
3. **Optimistic updates** for engagement actions
4. **Batch requests** when possible
5. **Handle offline** gracefully (show cached content)

## Example Workflow

```bash
# 1. Student loads feed
GET /api/content/feed?limit=20
→ Returns 20 personalized articles + next_cursor

# 2. Student scrolls down
GET /api/content/feed?cursor=uuid-456&limit=20
→ Returns next 20 articles

# 3. Student likes an article
POST /api/content/uuid-123/engage
Body: {"engagement_type": "like"}
→ Engagement recorded, count updated

# 4. Student saves for later
POST /api/content/uuid-789/engage
Body: {"engagement_type": "save"}
→ Article bookmarked

# 5. Admin publishes new content
POST /api/content
Body: {title, category, tags, content...}
→ Content created, appears in all feeds

# 6. Student sees new content on refresh
GET /api/content/feed?limit=20
→ New content appears at top
```

