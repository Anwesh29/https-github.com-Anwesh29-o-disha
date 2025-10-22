"""
ContentCurationService for automated content scraping from RSS feeds and external sources.
"""

import feedparser
import logging
import bleach
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from difflib import SequenceMatcher

from models.content_article import ContentArticle

logger = logging.getLogger(__name__)


class ContentCurationService:
    """Service for automated content curation from RSS feeds and external sources."""
    
    # Allowed HTML tags and attributes for sanitization
    ALLOWED_TAGS = [
        'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'a', 'blockquote', 'code', 'pre', 'img', 'div', 'span'
    ]
    ALLOWED_ATTRIBUTES = {
        'a': ['href', 'title', 'target', 'rel'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        'div': ['class'],
        'span': ['class'],
    }
    
    # Predefined tag vocabulary for auto-tagging
    TAG_VOCABULARY = {
        # Technologies
        'Python', 'Java', 'JavaScript', 'TypeScript', 'React', 'Node.js', 'Django', 'Flask',
        'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Machine Learning', 'AI', 'Data Science',
        'DevOps', 'Blockchain', 'Cybersecurity', 'Cloud', 'Frontend', 'Backend', 'Full Stack',
        # Companies
        'Google', 'Amazon', 'Microsoft', 'Meta', 'Apple', 'Netflix', 'Tesla', 'Uber',
        # Locations
        'Odisha', 'Bhubaneswar', 'India', 'Bangalore', 'Hyderabad', 'Pune',
        # Topics
        'Startups', 'Funding', 'Interview', 'Resume', 'Career', 'Salary', 'Remote Work',
        'Internship', 'Placement', 'Skill Development', 'Learning', 'Events', 'Hackathon',
    }
    
    # Category keywords for auto-categorization
    CATEGORY_KEYWORDS = {
        'local_ecosystem': ['startup', 'odisha', 'bhubaneswar', 'local', 'ecosystem', 'government', 'kiit', 'nit'],
        'skill_trends': ['skill', 'learning', 'trend', 'salary', 'demand', 'technology', 'emerging'],
        'career_tips': ['interview', 'resume', 'career', 'job search', 'negotiation', 'portfolio', 'linkedin'],
        'industry_news': ['company', 'funding', 'acquisition', 'launch', 'announcement', 'news'],
    }
    
    async def scrape_rss_feeds(
        self,
        feed_urls: List[str],
        category: str,
        db: AsyncSession
    ) -> int:
        """
        Scrape content from RSS feeds and store in database.
        
        Args:
            feed_urls: List of RSS feed URLs to scrape
            category: Default category for scraped content
            db: Database session
            
        Returns:
            Count of new articles added
        """
        new_articles_count = 0
        
        for feed_url in feed_urls:
            try:
                logger.info(f"Scraping RSS feed: {feed_url}")
                
                # Parse RSS feed
                feed = feedparser.parse(feed_url)
                
                if feed.bozo:
                    logger.warning(f"Feed parsing error for {feed_url}: {feed.bozo_exception}")
                    continue
                
                # Process each entry
                for entry in feed.entries:
                    try:
                        # Extract entry data
                        title = entry.get('title', 'Untitled')
                        summary = entry.get('summary', entry.get('description', ''))[:500]
                        link = entry.get('link', '')
                        author = entry.get('author', feed.feed.get('title', 'Unknown'))
                        
                        # Parse published date
                        published_at = datetime.utcnow()
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            try:
                                published_at = datetime(*entry.published_parsed[:6])
                            except (TypeError, ValueError):
                                pass
                        
                        # Check for duplicates
                        is_duplicate = await self.deduplicate_content(link, title, db)
                        if is_duplicate:
                            logger.debug(f"Skipping duplicate: {title}")
                            continue
                        
                        # Extract tags from title and summary
                        tags = self.extract_tags_from_text(title, summary)
                        
                        # Auto-categorize if not specified
                        auto_category = self.categorize_content(title, summary, feed_url)
                        final_category = auto_category if auto_category else category
                        
                        # Get content body (may be full text or just summary)
                        content_body = entry.get('content', [{}])[0].get('value', summary) if hasattr(entry, 'content') else summary
                        
                        # Sanitize HTML content to prevent XSS attacks
                        sanitized_content_body = self.sanitize_html(content_body)
                        sanitized_summary = self.sanitize_html(summary) if summary else None
                        
                        # Create ContentArticle
                        article = ContentArticle(
                            title=title[:500],
                            content_type='article',
                            category=final_category,
                            tags=tags,
                            summary=sanitized_summary[:300] if sanitized_summary else title[:200],
                            content_body=sanitized_content_body,
                            author=author[:255] if author else None,
                            source_url=link[:500] if link else None,
                            source_type='rss_feed',
                            published_at=published_at,
                            is_active=True
                        )
                        
                        db.add(article)
                        new_articles_count += 1
                        logger.info(f"Added article: {title}")
                        
                    except Exception as e:
                        logger.error(f"Error processing entry from {feed_url}: {e}")
                        continue
                
                # Commit after each feed
                await db.commit()
                
            except Exception as e:
                logger.error(f"Error scraping feed {feed_url}: {e}")
                continue
        
        logger.info(f"Scraping complete. Added {new_articles_count} new articles.")
        return new_articles_count
    
    async def scrape_tech_news(self, db: AsyncSession) -> int:
        """
        Scrape tech news from popular RSS feeds.
        
        Returns:
            Count of articles scraped
        """
        tech_feeds = [
            'https://techcrunch.com/feed/',
            'https://www.theverge.com/rss/index.xml',
            'https://yourstory.com/feed',
            'https://inc42.com/feed/',
        ]
        
        return await self.scrape_rss_feeds(tech_feeds, 'industry_news', db)
    
    async def scrape_odisha_ecosystem(self, db: AsyncSession) -> int:
        """
        Scrape Odisha-specific startup and tech ecosystem content.
        
        Returns:
            Count of articles scraped
        """
        # Note: These are placeholder URLs - replace with actual Odisha sources
        odisha_feeds = [
            # Add actual Odisha news feeds, startup directories, government portals
            # Example: 'https://odishanews.com/feed'
        ]
        
        if not odisha_feeds:
            logger.info("No Odisha-specific feeds configured yet")
            return 0
        
        return await self.scrape_rss_feeds(odisha_feeds, 'local_ecosystem', db)
    
    def extract_tags_from_text(self, title: str, summary: str) -> List[str]:
        """
        Extract relevant tags from title and summary using keyword matching.
        
        Args:
            title: Article title
            summary: Article summary
            
        Returns:
            List of 3-10 relevant tags
        """
        combined_text = f"{title} {summary}".lower()
        matched_tags = []
        
        for tag in self.TAG_VOCABULARY:
            if tag.lower() in combined_text:
                matched_tags.append(tag)
        
        # Limit to 10 tags, prioritize title matches
        title_tags = [tag for tag in matched_tags if tag.lower() in title.lower()]
        summary_tags = [tag for tag in matched_tags if tag not in title_tags]
        
        final_tags = (title_tags + summary_tags)[:10]
        
        # Ensure at least one tag
        if not final_tags:
            final_tags = ['Technology']
        
        return final_tags
    
    def categorize_content(self, title: str, summary: str, source: str) -> str:
        """
        Auto-categorize content based on keywords.
        
        Args:
            title: Article title
            summary: Article summary
            source: Source URL
            
        Returns:
            Category string
        """
        combined_text = f"{title} {summary} {source}".lower()
        
        # Score each category
        category_scores = {}
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in combined_text)
            if score > 0:
                category_scores[category] = score
        
        # Return category with highest score
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        # Default to industry_news
        return 'industry_news'
    
    async def deduplicate_content(
        self,
        new_url: str,
        new_title: str,
        db: AsyncSession
    ) -> bool:
        """
        Check if content already exists based on URL or title similarity.
        
        Args:
            new_url: URL of new content
            new_title: Title of new content
            db: Database session
            
        Returns:
            True if duplicate, False if unique
        """
        # Check exact URL match
        if new_url:
            stmt = select(ContentArticle).where(ContentArticle.source_url == new_url)
            result = await db.execute(stmt)
            if result.scalar_one_or_none():
                return True
        
        # Check similar titles (fuzzy matching)
        stmt = select(ContentArticle).limit(100).order_by(ContentArticle.created_at.desc())
        result = await db.execute(stmt)
        recent_articles = result.scalars().all()
        
        for article in recent_articles:
            similarity = SequenceMatcher(None, new_title.lower(), article.title.lower()).ratio()
            if similarity > 0.85:  # 85% similarity threshold
                return True
        
        return False
    
    @staticmethod
    def sanitize_html(html_content: str) -> str:
        """
        Sanitize HTML content to prevent XSS attacks.
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            Sanitized HTML content
        """
        if not html_content:
            return ""
        
        # Sanitize HTML using bleach
        sanitized = bleach.clean(
            html_content,
            tags=ContentCurationService.ALLOWED_TAGS,
            attributes=ContentCurationService.ALLOWED_ATTRIBUTES,
            strip=True
        )
        
        # Also clean attributes like href to prevent javascript: URLs
        sanitized = bleach.linkify(
            sanitized,
            callbacks=[],
            skip_tags=['pre', 'code']
        )
        
        return sanitized

