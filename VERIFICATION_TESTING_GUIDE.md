# Verification Testing Guide

This guide provides manual testing steps to verify the fixes for pagination cursor logic and RSS content sanitization.

## Prerequisites

1. Backend server running with database connection
2. Test user accounts (student and university admin)
3. At least 15 content articles in the database
4. Postman, curl, or similar API testing tool

## Test 1: Cursor Pagination with Filters

### Objective
Verify that `next_cursor` is correctly set when using filters or cursor-based pagination.

### Setup
```bash
# Ensure you have at least 15 articles with "career_tips" category
# and "FilterTag" in tags
```

### Test Steps

**Step 1: Request First Page with Filter**
```bash
GET /api/content/feed?category=career_tips&tags=FilterTag&limit=5
Authorization: Bearer {student_token}
```

**Expected Response:**
```json
{
  "items": [...],  // 5 items
  "next_cursor": "some-uuid-here",  // NOT NULL
  "has_more": true,
  "personalized": false
}
```

✅ **PASS**: `next_cursor` is NOT null despite filter reducing fetch_limit to equal limit
✅ **PASS**: `next_cursor` equals the 5th item's `id` from the response
✅ **PASS**: `has_more` is true

**Step 2: Request Second Page Using Cursor**
```bash
GET /api/content/feed?category=career_tips&tags=FilterTag&cursor={next_cursor}&limit=5
Authorization: Bearer {student_token}
```

**Expected Response:**
```json
{
  "items": [...],  // 5 different items
  "next_cursor": "another-uuid-here",  // NOT NULL if more pages exist
  "has_more": true,  // if more than 10 total items
  "personalized": false
}
```

✅ **PASS**: Items are different from first page (no duplicate IDs)
✅ **PASS**: Pagination continues correctly
✅ **PASS**: `next_cursor` is set if more pages exist

**Step 3: Verify Chronological Ordering**
- First page items should be more recent than second page items
- Items should be ordered by `published_at DESC, id DESC`

## Test 2: RSS Content Sanitization

### Objective
Verify that malicious HTML in RSS feeds is sanitized before storage.

### Setup - Option A: Mock RSS Feed Test (Recommended)
```python
# Run the test directly
cd backend
python -m pytest tests/test_content_endpoints.py::test_rss_content_sanitization -v
```

### Setup - Option B: Manual Database Verification

**Step 1: Check Existing RSS Articles**
```sql
-- Query articles from RSS source
SELECT id, title, source_type, 
       content_body LIKE '%<script%' as has_script_tag,
       content_body LIKE '%onerror%' as has_onerror,
       summary LIKE '%<script%' as summary_has_script
FROM content_articles 
WHERE source_type = 'rss_feed'
LIMIT 10;
```

**Expected Result:**
```
has_script_tag  | has_onerror | summary_has_script
----------------|-------------|-------------------
false           | false       | false
```

✅ **PASS**: No script tags in content_body
✅ **PASS**: No onerror attributes in content_body
✅ **PASS**: No script tags in summary

**Step 2: Trigger RSS Scraping**
```python
# Create a test script or use Django shell
from services.content_curation_service import ContentCurationService
from database import SessionLocal

async def test_rss_scraping():
    db = SessionLocal()
    service = ContentCurationService()
    
    # Scrape a feed
    count = await service.scrape_tech_news(db)
    print(f"Scraped {count} articles")
    
    # Check latest article
    from models.content_article import ContentArticle
    from sqlalchemy import select, desc
    
    stmt = select(ContentArticle).where(
        ContentArticle.source_type == 'rss_feed'
    ).order_by(desc(ContentArticle.created_at)).limit(1)
    
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if article:
        print(f"Title: {article.title}")
        print(f"Has script tag: {'<script' in article.content_body}")
        print(f"Has onerror: {'onerror' in article.content_body}")
        print(f"Content preview: {article.content_body[:200]}")
    
    await db.close()

# Run
import asyncio
asyncio.run(test_rss_scraping())
```

## Test 3: Admin CMS Content Sanitization

### Objective
Verify that admin-created content is also sanitized.

### Test Steps

**Step 1: Create Content with Malicious HTML**
```bash
POST /api/content
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "title": "Test Article with XSS",
  "content_type": "article",
  "category": "industry_news",
  "tags": ["Test"],
  "summary": "Safe summary",
  "content_body": "<p>Content</p><script>alert('XSS')</script><img src=x onerror='evil()'>",
  "author": "Admin"
}
```

**Expected Response:**
```json
{
  "id": "...",
  "title": "Test Article with XSS",
  "content_body": "<p>Content</p>",  // Script tags removed
  "summary": "Safe summary",
  ...
}
```

✅ **PASS**: `<script>` tags completely removed
✅ **PASS**: `onerror` attribute stripped from img tag
✅ **PASS**: Safe content (like `<p>`) preserved
✅ **PASS**: Article created successfully (201 status)

**Step 2: Verify in Database**
```sql
SELECT content_body 
FROM content_articles 
WHERE title = 'Test Article with XSS';
```

Expected: No script tags or event handlers in the result.

## Test 4: Frontend Rendering Safety

### Objective
Verify content renders safely in the frontend.

### Test Steps

**Step 1: View Content in Browser**
- Navigate to content feed page
- Open browser DevTools Console
- Check for any JavaScript errors or alerts

**Step 2: Inspect Rendered HTML**
```javascript
// In browser console
const contentCards = document.querySelectorAll('[dangerouslySetInnerHTML]');
contentCards.forEach(card => {
  const hasScript = card.innerHTML.includes('<script');
  const hasOnError = card.innerHTML.includes('onerror');
  console.log('Has script:', hasScript);  // Should be false
  console.log('Has onerror:', hasOnError);  // Should be false
});
```

✅ **PASS**: No script tags rendered
✅ **PASS**: No event handlers in HTML
✅ **PASS**: Content displays correctly
✅ **PASS**: No XSS alerts or console errors

## Test 5: Allowed HTML Preservation

### Objective
Verify that safe, allowed HTML tags are preserved.

### Test Data
```json
{
  "title": "Test Safe HTML",
  "content_type": "article",
  "category": "industry_news",
  "tags": ["Test"],
  "summary": "Summary with <strong>bold</strong> and <em>italic</em>",
  "content_body": "<h2>Heading</h2><p>Paragraph with <a href='https://example.com'>link</a></p><ul><li>Item 1</li></ul>",
  "author": "Admin"
}
```

### Expected Preservation
- `<strong>`, `<em>`, `<h2>`, `<p>`, `<a>`, `<ul>`, `<li>` - **Preserved**
- `href` attribute on `<a>` - **Preserved**
- All text content - **Preserved**

✅ **PASS**: Safe HTML tags preserved
✅ **PASS**: Safe attributes preserved
✅ **PASS**: Content formatting maintained

## Regression Testing

### Verify Existing Features Still Work

1. **Personalized Feed**
   - Request feed without filters: `GET /api/content/feed?limit=10`
   - Verify `personalized: true` if user has engagement history
   - Verify larger candidate pool (5x limit) used for initial page

2. **Content Engagement**
   - Like, save, share content
   - Verify engagement counts update
   - Verify user_engagement field populated

3. **Feed Caching**
   - Request same feed twice
   - Verify second request faster (cache hit)
   - Clear cache and verify fresh data returned

4. **Feed Filters**
   - Filter by category
   - Filter by tags
   - Filter by content_type
   - Verify all filters work correctly

## Automated Test Execution

### Run All Content Tests
```bash
cd backend
source venv/bin/activate  # or .\venv\Scripts\Activate.ps1 on Windows

# Run all content endpoint tests
python -m pytest tests/test_content_endpoints.py -v

# Run specific tests
python -m pytest tests/test_content_endpoints.py::test_cursor_pagination_when_fetch_limit_equals_limit -v
python -m pytest tests/test_content_endpoints.py::test_rss_content_sanitization -v
python -m pytest tests/test_content_endpoints.py::test_admin_content_sanitization -v
```

## Success Criteria

### Comment 1: Pagination Fix
- ✅ `next_cursor` is never `None` when `has_more` is `true`
- ✅ Cursor-based pagination works for filtered requests
- ✅ Chronological ordering preserved across pages
- ✅ No duplicate items across pages
- ✅ Test passes: `test_cursor_pagination_when_fetch_limit_equals_limit`

### Comment 2: Sanitization Fix
- ✅ No `<script>` tags in persisted RSS content
- ✅ No event handlers (onerror, onclick, etc.) in persisted content
- ✅ No `javascript:` URLs in links
- ✅ Safe HTML tags and attributes preserved
- ✅ Both `content_body` and `summary` sanitized
- ✅ Tests pass: `test_rss_content_sanitization`, `test_admin_content_sanitization`

## Rollback Plan

If issues are discovered:

1. **Revert Pagination Changes**
   ```bash
   git diff backend/routers/content.py
   # Review changes at lines 225-235
   # Revert if needed
   ```

2. **Revert Sanitization Changes**
   ```bash
   git diff backend/services/content_curation_service.py
   # Review changes at lines 120-122, 130-131
   # Revert if needed
   ```

3. **Remove Tests**
   ```bash
   git diff backend/tests/test_content_endpoints.py
   # Remove new tests if needed
   ```

## Notes

- All tests require proper database setup with test fixtures
- RSS scraping tests use mocked feeds to avoid external dependencies
- Frontend rendering tests require the React app to be running
- Some tests may be skipped if optional dependencies (Redis) are not available

## Support

For issues or questions:
1. Check logs: `backend/logs/app.log`
2. Review error messages in test output
3. Verify database schema matches expected structure
4. Ensure all dependencies installed: `pip install -r requirements.txt`

