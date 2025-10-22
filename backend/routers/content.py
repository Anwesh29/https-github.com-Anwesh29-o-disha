"""
Content router for feed, engagement, and CMS endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, func
from typing import List, Optional
import logging
import json

from database import get_db
from models.student import Student
from models.content_article import ContentArticle
from models.content_engagement import ContentEngagement
from models.university_admin import UniversityAdmin
from schemas.content import (
    ContentArticleResponse,
    ContentFeedRequest,
    ContentFeedResponse,
    ContentEngagementRequest,
    ContentEngagementResponse,
    ContentCreateRequest,
    ContentUpdateRequest,
)
from core.deps import get_current_student, get_current_university_admin
from services.content_recommendation_service import ContentRecommendationService
from services.content_curation_service import ContentCurationService
from services.redis_client import RedisClient
from services.analytics_service import AnalyticsService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/content", tags=["Content Feed"])

# Initialize services
redis_client = RedisClient()
analytics_service = AnalyticsService()


@router.get("", response_model=ContentFeedResponse)
async def list_content_admin(
    category: str = "all",
    content_type: str = "all",
    is_active: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_admin: UniversityAdmin = Depends(get_current_university_admin)
):
    """
    List all content for admin CMS (admin only).
    
    Args:
        category: Filter by category
        content_type: Filter by content type
        is_active: Filter by active status
        limit: Items per page (default: 100)
        offset: Offset for pagination
        db: Database session
        current_admin: Current authenticated admin
        
    Returns:
        ContentFeedResponse with items
    """
    try:
        # Build query
        query = select(ContentArticle)
        
        # Apply filters
        if category != "all":
            query = query.where(ContentArticle.category == category)
        
        if content_type != "all":
            query = query.where(ContentArticle.content_type == content_type)
        
        if is_active is not None:
            query = query.where(ContentArticle.is_active == is_active)
        
        # Order by most recent
        query = query.order_by(desc(ContentArticle.created_at))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total_count = total_result.scalar()
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        # Execute query
        result = await db.execute(query)
        articles = result.scalars().all()
        
        # Build response items
        items = []
        for article in articles:
            article_dict = {
                "id": article.id,
                "title": article.title,
                "content_type": article.content_type,
                "category": article.category,
                "tags": article.tags or [],
                "summary": article.summary,
                "content_body": article.content_body,
                "author": article.author,
                "source_url": article.source_url,
                "image_url": article.image_url,
                "published_at": article.published_at,
                "is_featured": article.is_featured,
                "view_count": article.view_count,
                "engagement_count": article.engagement_count,
                "created_at": article.created_at,
                "user_engagement": None
            }
            items.append(ContentArticleResponse(**article_dict))
        
        # Build response
        has_more = (offset + len(items)) < total_count
        
        return ContentFeedResponse(
            items=items,
            next_cursor=None,
            has_more=has_more,
            total_count=total_count,
            personalized=False
        )
        
    except Exception as e:
        logger.error(f"Error listing content for admin: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list content"
        )


@router.get("/feed", response_model=ContentFeedResponse)
async def get_content_feed(
    filters: ContentFeedRequest = Depends(),
    db: AsyncSession = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """
    Get personalized content feed with filters and cursor-based pagination.
    
    Args:
        filters: Content feed filter request
        db: Database session
        current_student: Current authenticated student
        
    Returns:
        ContentFeedResponse with items, next_cursor, has_more flag
    """
    try:
        # Extract validated filter values
        category = filters.category
        tags = filters.tags
        content_type = filters.content_type
        limit = filters.limit
        cursor = filters.cursor
        
        # Check Redis cache
        tag_filter = tags or "null"
        cache_key = f"content:feed:{current_student.id}:{category}:{tag_filter}:{cursor or 'null'}:{limit}"
        
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            # RedisClient.get() already deserializes JSON, no need for json.loads()
            logger.info(f"Cache hit for content feed: {current_student.id}")
            return ContentFeedResponse(**cached_result)
        
        # Build query
        query = select(ContentArticle).where(ContentArticle.is_active == True)
        
        # Apply filters
        if category != "all":
            query = query.where(ContentArticle.category == category)
        
        if content_type != "all":
            query = query.where(ContentArticle.content_type == content_type)
        
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",")]
            # JSONB array contains check
            for tag in tag_list:
                query = query.where(ContentArticle.tags.contains([tag]))
        
        # Cursor-based pagination
        if cursor:
            # Get cursor article to get published_at for comparison
            cursor_stmt = select(ContentArticle).where(ContentArticle.id == cursor)
            cursor_result = await db.execute(cursor_stmt)
            cursor_article = cursor_result.scalar_one_or_none()
            if cursor_article:
                query = query.where(
                    or_(
                        ContentArticle.published_at < cursor_article.published_at,
                        and_(
                            ContentArticle.published_at == cursor_article.published_at,
                            ContentArticle.id < cursor
                        )
                    )
                )
        
        # Order by recency
        query = query.order_by(desc(ContentArticle.published_at), desc(ContentArticle.id))
        
        # Fetch larger candidate pool for personalization (5x limit) if no cursor
        # Otherwise use normal limit for paginated requests
        fetch_limit = (limit * 5) if (category == "all" and not tags and not cursor) else limit
        
        # Limit to one more than requested to check if more items exist
        query = query.limit(fetch_limit + 1)
        
        # Execute query
        result = await db.execute(query)
        all_articles = result.scalars().all()
        
        # Check if more items exist based on fetch_limit
        has_more = len(all_articles) > fetch_limit
        
        # Trim to fetch_limit
        if has_more:
            all_articles = all_articles[:fetch_limit]
        
        # Store chronological tail ID before any reordering for pagination consistency
        # This is based on the requested limit, not fetch_limit
        chronological_tail_id = None
        
        # Guardrail: Ensure we have enough articles for the requested limit
        if len(all_articles) < limit:
            has_more = False
        
        # Compute chronological_tail_id when has_more is true and we have at least limit articles
        if has_more and len(all_articles) >= limit:
            chronological_tail_id = all_articles[limit - 1].id
        
        # For non-personalized requests, trim to requested limit immediately
        articles = all_articles
        
        # Get personalized ranking if no specific filters and student has engagement history
        personalized = False
        if category == "all" and not tags and not cursor:
            try:
                # Initialize recommendation service with caching enabled
                # This reuses the model trained by the Celery task instead of retraining
                rec_service = ContentRecommendationService(use_cache=True)
                
                # Check if we have a cached model
                cache_status = ContentRecommendationService.get_cache_status()
                
                if cache_status['is_cached'] and rec_service.model is not None:
                    # Use cached model for recommendations
                    hybrid_recs = await rec_service.recommend_hybrid(current_student, all_articles, db, top_k=limit)
                    
                    if hybrid_recs:
                        # Use top recommendations as final articles
                        articles = [rec['article'] for rec in hybrid_recs[:limit]]
                        personalized = True
                        logger.info(f"Personalized feed for student {current_student.id} using cached model from {len(all_articles)} candidates")
                else:
                    # No cached model available, build and train on-demand
                    # This is a fallback for when the Celery task hasn't run yet
                    logger.warning("No cached model available, building on-demand (consider running update_content_recommendations_task)")
                    interaction_matrix = await rec_service.build_interaction_matrix(db)
                    if not interaction_matrix.empty:
                        # Train but don't cache (let Celery task handle caching)
                        rec_service.train_collaborative_filtering(interaction_matrix, save_to_cache=False)
                        
                        hybrid_recs = await rec_service.recommend_hybrid(current_student, all_articles, db, top_k=limit)
                        
                        if hybrid_recs:
                            articles = [rec['article'] for rec in hybrid_recs[:limit]]
                            personalized = True
                            logger.info(f"Personalized feed for student {current_student.id} using on-demand model")
            except Exception as e:
                logger.warning(f"Personalization failed, using default feed: {e}")
                # Fall back to simple limit if personalization fails
                articles = all_articles[:limit]
        else:
            # For filtered or paginated requests, use simple limit
            articles = all_articles[:limit]
        
        # Get user engagements for returned items
        article_ids = [article.id for article in articles]
        if article_ids:
            engagement_stmt = select(ContentEngagement).where(
                and_(
                    ContentEngagement.student_id == current_student.id,
                    ContentEngagement.content_id.in_(article_ids)
                )
            )
            engagement_result = await db.execute(engagement_stmt)
            engagements = engagement_result.scalars().all()
            
            # Map content_id to engagement_type
            engagement_map = {eng.content_id: eng.engagement_type for eng in engagements}
        else:
            engagement_map = {}
        
        # Build response items
        items = []
        for article in articles:
            article_dict = {
                "id": article.id,
                "title": article.title,
                "content_type": article.content_type,
                "category": article.category,
                "tags": article.tags or [],
                "summary": article.summary,
                "content_body": article.content_body,
                "author": article.author,
                "source_url": article.source_url,
                "image_url": article.image_url,
                "published_at": article.published_at,
                "is_featured": article.is_featured,
                "view_count": article.view_count,
                "engagement_count": article.engagement_count,
                "created_at": article.created_at,
                "user_engagement": engagement_map.get(article.id)
            }
            items.append(ContentArticleResponse(**article_dict))
        
        # Determine next cursor from chronological order, not reordered list
        next_cursor = chronological_tail_id if has_more else None
        
        # Build response
        response = ContentFeedResponse(
            items=items,
            next_cursor=next_cursor,
            has_more=has_more,
            personalized=personalized
        )
        
        # Cache result for 1 hour
        # RedisClient.set() handles JSON serialization automatically
        await redis_client.set(cache_key, response.model_dump(mode='json'), ttl=3600)
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting content feed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get content feed"
        )


@router.post("/{content_id}/engage", response_model=ContentEngagementResponse)
async def engage_with_content(
    content_id: str,
    request: ContentEngagementRequest,
    db: AsyncSession = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """
    Engage with content (like, save, share).
    
    Args:
        content_id: Content article ID
        request: Engagement request with engagement_type
        db: Database session
        current_student: Current authenticated student
        
    Returns:
        ContentEngagementResponse with engagement details
    """
    try:
        # Verify content exists
        stmt = select(ContentArticle).where(ContentArticle.id == content_id)
        result = await db.execute(stmt)
        content = result.scalar_one_or_none()
        
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found"
            )
        
        # Check if student already engaged with this content and engagement type
        existing_stmt = select(ContentEngagement).where(
            and_(
                ContentEngagement.student_id == current_student.id,
                ContentEngagement.content_id == content_id,
                ContentEngagement.engagement_type == request.engagement_type
            )
        )
        existing_result = await db.execute(existing_stmt)
        existing_engagement = existing_result.scalar_one_or_none()
        
        if existing_engagement:
            # Already engaged, return success
            logger.info(f"Student {current_student.id} already {request.engagement_type}d content {content_id}")
            return ContentEngagementResponse(
                content_id=content_id,
                engagement_type=request.engagement_type,
                engagement_count=content.engagement_count,
                user_engaged=True,
                message=f"Already {request.engagement_type}d"
            )
        
        # Map engagement type to score
        score_map = {
            'view': 1,
            'like': 3,
            'save': 4,
            'share': 5,
            'click': 2
        }
        engagement_score = score_map.get(request.engagement_type, 1)
        
        # Create engagement record
        engagement = ContentEngagement(
            student_id=current_student.id,
            content_id=content_id,
            engagement_type=request.engagement_type,
            engagement_score=engagement_score
        )
        db.add(engagement)
        
        # Increment content engagement count
        content.engagement_count += 1
        
        # Commit changes
        await db.commit()
        
        # Track in analytics
        await analytics_service.track_content_engagement(
            current_student.id,
            content_id,
            request.engagement_type
        )
        
        # Invalidate feed cache for this user
        await redis_client.delete_pattern(f"content:feed:{current_student.id}:*")
        
        logger.info(f"Student {current_student.id} {request.engagement_type}d content {content_id}")
        
        return ContentEngagementResponse(
            content_id=content_id,
            engagement_type=request.engagement_type,
            engagement_count=content.engagement_count,
            user_engaged=True,
            message=f"Successfully {request.engagement_type}d"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error engaging with content: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to engage with content"
        )


@router.get("/{content_id}", response_model=ContentArticleResponse)
async def get_content_article(
    content_id: str,
    db: AsyncSession = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """
    Get single content article by ID.
    
    Args:
        content_id: Content article ID
        db: Database session
        current_student: Current authenticated student
        
    Returns:
        ContentArticleResponse
    """
    try:
        # Get content article
        stmt = select(ContentArticle).where(ContentArticle.id == content_id)
        result = await db.execute(stmt)
        content = result.scalar_one_or_none()
        
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found"
            )
        
        # Increment view count
        content.view_count += 1
        await db.commit()
        
        # Track view in analytics
        await analytics_service.track_content_view(current_student.id, content_id)
        
        # Get user engagement
        engagement_stmt = select(ContentEngagement).where(
            and_(
                ContentEngagement.student_id == current_student.id,
                ContentEngagement.content_id == content_id
            )
        )
        engagement_result = await db.execute(engagement_stmt)
        engagement = engagement_result.scalar_one_or_none()
        
        user_engagement = engagement.engagement_type if engagement else None
        
        # Build response
        article_dict = {
            "id": content.id,
            "title": content.title,
            "content_type": content.content_type,
            "category": content.category,
            "tags": content.tags or [],
            "summary": content.summary,
            "content_body": content.content_body,
            "author": content.author,
            "source_url": content.source_url,
            "image_url": content.image_url,
            "published_at": content.published_at,
            "is_featured": content.is_featured,
            "view_count": content.view_count,
            "engagement_count": content.engagement_count,
            "created_at": content.created_at,
            "user_engagement": user_engagement
        }
        
        return ContentArticleResponse(**article_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content article: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get content article"
        )


@router.post("", response_model=ContentArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_content(
    request: ContentCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_admin: UniversityAdmin = Depends(get_current_university_admin)
):
    """
    Create new content article (CMS - admin only).
    
    Args:
        request: Content creation request
        db: Database session
        current_admin: Current authenticated university admin
        
    Returns:
        ContentArticleResponse
    """
    try:
        # Verify admin has content publishing permission
        if current_admin.role not in ['admin', 'principal']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins and principals can publish content"
            )
        
        # Sanitize HTML content to prevent XSS
        sanitized_content_body = ContentCurationService.sanitize_html(request.content_body)
        
        # Create content article
        article = ContentArticle(
            title=request.title,
            content_type=request.content_type,
            category=request.category,
            tags=request.tags,
            summary=request.summary,
            content_body=sanitized_content_body,
            author=request.author or f"{current_admin.first_name} {current_admin.last_name}",
            source_url=request.source_url,
            image_url=request.image_url,
            published_at=request.published_at or func.now(),
            is_featured=request.is_featured,
            source_type='manual',
            is_active=True
        )
        
        db.add(article)
        await db.commit()
        await db.refresh(article)
        
        # Invalidate all feed caches
        await redis_client.delete_pattern("content:feed:*")
        
        logger.info(f"Admin {current_admin.id} created content {article.id}")
        
        article_dict = {
            "id": article.id,
            "title": article.title,
            "content_type": article.content_type,
            "category": article.category,
            "tags": article.tags or [],
            "summary": article.summary,
            "content_body": article.content_body,
            "author": article.author,
            "source_url": article.source_url,
            "image_url": article.image_url,
            "published_at": article.published_at,
            "is_featured": article.is_featured,
            "view_count": article.view_count,
            "engagement_count": article.engagement_count,
            "created_at": article.created_at,
            "user_engagement": None
        }
        
        return ContentArticleResponse(**article_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating content: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create content"
        )


@router.put("/{content_id}", response_model=ContentArticleResponse)
async def update_content(
    content_id: str,
    request: ContentUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_admin: UniversityAdmin = Depends(get_current_university_admin)
):
    """
    Update existing content article (CMS - admin only).
    
    Args:
        content_id: Content article ID
        request: Content update request
        db: Database session
        current_admin: Current authenticated university admin
        
    Returns:
        ContentArticleResponse
    """
    try:
        # Verify admin has permission
        if current_admin.role not in ['admin', 'principal']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins and principals can update content"
            )
        
        # Get content article
        stmt = select(ContentArticle).where(ContentArticle.id == content_id)
        result = await db.execute(stmt)
        content = result.scalar_one_or_none()
        
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found"
            )
        
        # Update fields
        update_data = request.model_dump(exclude_unset=True)
        
        # Sanitize content_body if it's being updated
        if 'content_body' in update_data:
            update_data['content_body'] = ContentCurationService.sanitize_html(update_data['content_body'])
        
        for field, value in update_data.items():
            setattr(content, field, value)
        
        await db.commit()
        await db.refresh(content)
        
        # Invalidate all feed caches
        await redis_client.delete_pattern("content:feed:*")
        
        logger.info(f"Admin {current_admin.id} updated content {content_id}")
        
        article_dict = {
            "id": content.id,
            "title": content.title,
            "content_type": content.content_type,
            "category": content.category,
            "tags": content.tags or [],
            "summary": content.summary,
            "content_body": content.content_body,
            "author": content.author,
            "source_url": content.source_url,
            "image_url": content.image_url,
            "published_at": content.published_at,
            "is_featured": content.is_featured,
            "view_count": content.view_count,
            "engagement_count": content.engagement_count,
            "created_at": content.created_at,
            "user_engagement": None
        }
        
        return ContentArticleResponse(**article_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating content: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update content"
        )


@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_content(
    content_id: str,
    db: AsyncSession = Depends(get_db),
    current_admin: UniversityAdmin = Depends(get_current_university_admin)
):
    """
    Soft delete content article (CMS - admin only).
    
    Args:
        content_id: Content article ID
        db: Database session
        current_admin: Current authenticated university admin
    """
    try:
        # Verify admin has permission
        if current_admin.role not in ['admin', 'principal']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins and principals can delete content"
            )
        
        # Get content article
        stmt = select(ContentArticle).where(ContentArticle.id == content_id)
        result = await db.execute(stmt)
        content = result.scalar_one_or_none()
        
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found"
            )
        
        # Soft delete
        content.is_active = False
        await db.commit()
        
        # Invalidate all feed caches
        await redis_client.delete_pattern("content:feed:*")
        
        logger.info(f"Admin {current_admin.id} deleted content {content_id}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting content: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete content"
        )

