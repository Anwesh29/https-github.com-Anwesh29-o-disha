"""
Tests for content feed and engagement endpoints.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import feedparser

from models.content_article import ContentArticle
from models.content_engagement import ContentEngagement
from services.content_curation_service import ContentCurationService
from conftest import create_test_student, test_student, student_token, test_university_admin, university_admin_token


@pytest_asyncio.fixture
async def test_content_articles(db_session: AsyncSession):
    """Create test content articles."""
    articles = []
    for i in range(10):
        article = ContentArticle(
            title=f"Test Article {i}",
            content_type="article" if i % 2 == 0 else "news",
            category="industry_news" if i % 2 == 0 else "skill_trends",
            tags=["Python", "AI"] if i % 2 == 0 else ["JavaScript", "React"],
            summary=f"Summary for article {i}",
            content_body=f"<p>Content body for article {i}</p>",
            author=f"Author {i}",
            source_url=f"https://example.com/article-{i}",
            published_at=datetime.utcnow() - timedelta(days=i),
            is_active=True
        )
        db_session.add(article)
        articles.append(article)
    
    await db_session.commit()
    for article in articles:
        await db_session.refresh(article)
    
    return articles


@pytest.mark.asyncio
async def test_get_feed_success(client: AsyncClient, student_token: str, test_content_articles: list):
    """Test successful content feed retrieval."""
    response = await client.get(
        "/api/content/feed",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "items" in data
    assert "next_cursor" in data
    assert "has_more" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) > 0


@pytest.mark.asyncio
async def test_get_feed_with_filters(client: AsyncClient, student_token: str, test_content_articles: list):
    """Test feed with category filter."""
    response = await client.get(
        "/api/content/feed?category=industry_news&content_type=article",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Check that all returned items match filter
    for item in data["items"]:
        assert item["category"] == "industry_news" or item["content_type"] == "article"


@pytest.mark.asyncio
async def test_get_feed_pagination(client: AsyncClient, student_token: str, test_content_articles: list):
    """Test feed pagination with cursor."""
    # Get first page
    response1 = await client.get(
        "/api/content/feed?limit=5",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response1.status_code == 200
    data1 = response1.json()
    assert len(data1["items"]) <= 5
    
    # Get second page if available
    if data1["has_more"] and data1["next_cursor"]:
        response2 = await client.get(
            f"/api/content/feed?cursor={data1['next_cursor']}&limit=5",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Ensure different items returned
        page1_ids = {item["id"] for item in data1["items"]}
        page2_ids = {item["id"] for item in data2["items"]}
        assert page1_ids.isdisjoint(page2_ids)


@pytest.mark.asyncio
async def test_engage_with_content(
    client: AsyncClient,
    student_token: str,
    test_content_articles: list,
    db_session: AsyncSession
):
    """Test engaging with content (like)."""
    article = test_content_articles[0]
    
    response = await client.post(
        f"/api/content/{article.id}/engage",
        json={"engagement_type": "like"},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["content_id"] == article.id
    assert data["engagement_type"] == "like"
    assert data["user_engaged"] is True
    
    # Verify engagement created in database
    from sqlalchemy import select
    stmt = select(ContentEngagement).where(
        ContentEngagement.content_id == article.id
    )
    result = await db_session.execute(stmt)
    engagement = result.scalar_one_or_none()
    
    assert engagement is not None
    assert engagement.engagement_type == "like"


@pytest.mark.asyncio
async def test_duplicate_engagement(
    client: AsyncClient,
    student_token: str,
    test_content_articles: list
):
    """Test that duplicate engagement returns success without creating duplicate."""
    article = test_content_articles[0]
    
    # First engagement
    response1 = await client.post(
        f"/api/content/{article.id}/engage",
        json={"engagement_type": "like"},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert response1.status_code == 200
    
    # Second engagement (duplicate)
    response2 = await client.post(
        f"/api/content/{article.id}/engage",
        json={"engagement_type": "like"},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert response2.status_code == 200
    data = response2.json()
    assert "already" in data["message"].lower()


@pytest.mark.asyncio
async def test_create_content_as_admin(
    client: AsyncClient,
    university_admin_token: str,
    db_session: AsyncSession
):
    """Test creating content as university admin."""
    content_data = {
        "title": "New Admin Article",
        "content_type": "article",
        "category": "career_tips",
        "tags": ["Career", "Tips"],
        "summary": "This is a summary of the admin article",
        "content_body": "<p>Full content body here</p>",
        "author": "Admin",
        "is_featured": True
    }
    
    response = await client.post(
        "/api/content",
        json=content_data,
        headers={"Authorization": f"Bearer {university_admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    
    assert data["title"] == content_data["title"]
    assert data["category"] == content_data["category"]
    
    # Verify in database
    from sqlalchemy import select
    stmt = select(ContentArticle).where(ContentArticle.id == data["id"])
    result = await db_session.execute(stmt)
    article = result.scalar_one_or_none()
    
    assert article is not None
    assert article.title == content_data["title"]


@pytest.mark.asyncio
async def test_create_content_as_student_forbidden(
    client: AsyncClient,
    student_token: str
):
    """Test that students cannot create content."""
    content_data = {
        "title": "Student Article",
        "content_type": "article",
        "category": "industry_news",
        "tags": ["Test"],
        "summary": "Summary",
        "content_body": "<p>Content</p>"
    }
    
    response = await client.post(
        "/api/content",
        json=content_data,
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Should fail authorization (student cannot access admin endpoint)
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_get_single_content(
    client: AsyncClient,
    student_token: str,
    test_content_articles: list
):
    """Test getting single content article."""
    article = test_content_articles[0]
    
    response = await client.get(
        f"/api/content/{article.id}",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == article.id
    assert data["title"] == article.title
    assert "content_body" in data


@pytest.mark.asyncio
async def test_cursor_pagination_when_fetch_limit_equals_limit(
    client: AsyncClient,
    student_token: str,
    db_session: AsyncSession
):
    """
    Test cursor pagination edge case where fetch_limit == limit.
    
    This covers the scenario where filters or cursor are used, causing
    fetch_limit to equal limit. The test verifies that next_cursor is
    still set correctly when has_more is true.
    """
    # Create exactly 15 articles with specific tags to ensure filtering
    articles = []
    for i in range(15):
        article = ContentArticle(
            title=f"Filtered Article {i}",
            content_type="article",
            category="career_tips",
            tags=["FilterTag", "Career"],
            summary=f"Summary for filtered article {i}",
            content_body=f"<p>Content body for filtered article {i}</p>",
            author=f"Author {i}",
            source_url=f"https://example.com/filtered-{i}",
            published_at=datetime.utcnow() - timedelta(days=i),
            is_active=True
        )
        db_session.add(article)
        articles.append(article)
    
    await db_session.commit()
    for article in articles:
        await db_session.refresh(article)
    
    # Request first page with filter (this sets fetch_limit == limit)
    response = await client.get(
        "/api/content/feed?category=career_tips&tags=FilterTag&limit=5",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify we got exactly 5 items
    assert len(data["items"]) == 5
    
    # Verify has_more is true (we have 15 articles, so more exist)
    assert data["has_more"] is True
    
    # CRITICAL: Verify next_cursor is NOT None despite fetch_limit == limit
    assert data["next_cursor"] is not None
    
    # Verify next_cursor equals the 5th item's ID in chronological order
    assert data["next_cursor"] == data["items"][4]["id"]
    
    # Test second page using cursor
    response2 = await client.get(
        f"/api/content/feed?category=career_tips&tags=FilterTag&cursor={data['next_cursor']}&limit=5",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Verify we got different items
    page1_ids = {item["id"] for item in data["items"]}
    page2_ids = {item["id"] for item in data2["items"]}
    assert page1_ids.isdisjoint(page2_ids)
    
    # Verify second page also has has_more and next_cursor
    assert data2["has_more"] is True
    assert data2["next_cursor"] is not None


@pytest.mark.asyncio
async def test_rss_content_sanitization(db_session: AsyncSession):
    """
    Test that RSS-scraped content is sanitized before saving to prevent XSS.
    
    This test verifies that malicious script tags and other XSS vectors
    are removed from RSS feed content before persistence.
    """
    # Create a mock RSS feed with XSS content
    mock_feed = Mock()
    mock_feed.bozo = False
    mock_feed.feed = {'title': 'Test Feed'}
    
    # Create a malicious entry with script tag
    malicious_entry = {
        'title': 'Test Article with XSS',
        'summary': '<p>Safe content</p><script>alert("XSS")</script>',
        'link': 'https://example.com/malicious',
        'author': 'Attacker',
        'content': [{'value': '<p>Article content</p><script>document.cookie</script><img src=x onerror="alert(1)">'}],
        'published_parsed': datetime.utcnow().timetuple()[:6]
    }
    
    mock_feed.entries = [malicious_entry]
    
    # Mock feedparser to return our malicious feed
    with patch('feedparser.parse', return_value=mock_feed):
        service = ContentCurationService()
        
        # Scrape the feed
        count = await service.scrape_rss_feeds(
            feed_urls=['https://example.com/feed'],
            category='industry_news',
            db=db_session
        )
        
        assert count == 1
        
        # Retrieve the saved article
        from sqlalchemy import select
        stmt = select(ContentArticle).where(
            ContentArticle.source_url == 'https://example.com/malicious'
        )
        result = await db_session.execute(stmt)
        article = result.scalar_one_or_none()
        
        assert article is not None
        
        # CRITICAL: Verify script tags are removed from content_body
        assert '<script>' not in article.content_body
        assert 'alert' not in article.content_body.lower()
        assert 'document.cookie' not in article.content_body
        
        # Verify onerror attribute is removed
        assert 'onerror' not in article.content_body
        
        # Verify safe content is preserved
        assert 'Article content' in article.content_body
        
        # CRITICAL: Verify script tags are also removed from summary
        assert '<script>' not in article.summary
        assert 'alert("XSS")' not in article.summary
        
        # Verify safe summary content is preserved
        assert 'Safe content' in article.summary


@pytest.mark.asyncio
async def test_admin_content_sanitization(
    client: AsyncClient,
    university_admin_token: str,
    db_session: AsyncSession
):
    """
    Test that admin-created content is also sanitized.
    
    This verifies the existing sanitization in the create_content endpoint.
    """
    malicious_content = {
        "title": "Admin Article with XSS",
        "content_type": "article",
        "category": "industry_news",
        "tags": ["Test"],
        "summary": "Safe summary",
        "content_body": '<p>Content</p><script>alert("XSS")</script><img src=x onerror="evil()">',
        "author": "Admin"
    }
    
    response = await client.post(
        "/api/content",
        json=malicious_content,
        headers={"Authorization": f"Bearer {university_admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    
    # Verify script tags are removed
    assert '<script>' not in data['content_body']
    assert 'alert' not in data['content_body'].lower()
    assert 'onerror' not in data['content_body']
    
    # Verify safe content is preserved
    assert 'Content' in data['content_body']
