"""
Pydantic schemas for content feed and engagement endpoints.
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class ContentTypeEnum(str, Enum):
    """Content type enumeration."""
    article = "article"
    news = "news"
    event = "event"
    alumni_story = "alumni_story"
    career_tip = "career_tip"
    all = "all"


class CategoryEnum(str, Enum):
    """Content category enumeration."""
    industry_news = "industry_news"
    local_ecosystem = "local_ecosystem"
    skill_trends = "skill_trends"
    career_tips = "career_tips"
    company_spotlight = "company_spotlight"
    all = "all"


class EngagementTypeEnum(str, Enum):
    """Engagement type enumeration."""
    view = "view"
    like = "like"
    save = "save"
    share = "share"
    click = "click"


class ContentArticleResponse(BaseModel):
    """Response schema for content article."""
    
    id: str
    title: str
    content_type: str
    category: str
    tags: List[str]
    summary: str
    content_body: str
    author: Optional[str] = None
    source_url: Optional[str] = None
    image_url: Optional[str] = None
    published_at: datetime
    is_featured: bool
    view_count: int
    engagement_count: int
    created_at: datetime
    user_engagement: Optional[str] = None  # User's engagement type if they've engaged
    
    model_config = {"from_attributes": True}


class ContentFeedRequest(BaseModel):
    """Request schema for content feed."""
    
    category: str = Field(default="all", description="Filter by category")
    tags: Optional[str] = Field(default=None, description="Comma-separated tags to filter")
    content_type: str = Field(default="all", description="Filter by content type")
    limit: int = Field(default=20, ge=1, le=50, description="Items per page")
    cursor: Optional[str] = Field(default=None, description="Cursor for pagination (content_id of last item)")
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        """Validate category enum."""
        valid_categories = ['all', 'industry_news', 'local_ecosystem', 'skill_trends', 'career_tips', 'company_spotlight']
        if v not in valid_categories:
            raise ValueError(f"Category must be one of: {', '.join(valid_categories)}")
        return v
    
    @field_validator('content_type')
    @classmethod
    def validate_content_type(cls, v):
        """Validate content type enum."""
        valid_types = ['all', 'article', 'news', 'event', 'alumni_story', 'career_tip']
        if v not in valid_types:
            raise ValueError(f"Content type must be one of: {', '.join(valid_types)}")
        return v


class ContentFeedResponse(BaseModel):
    """Response schema for content feed."""
    
    items: List[ContentArticleResponse]
    next_cursor: Optional[str] = None
    has_more: bool
    total_count: Optional[int] = None
    personalized: bool = False


class ContentEngagementRequest(BaseModel):
    """Request schema for content engagement."""
    
    engagement_type: str = Field(description="Type of engagement (like, save, share, click)")
    
    @field_validator('engagement_type')
    @classmethod
    def validate_engagement_type(cls, v):
        """Validate engagement type enum."""
        valid_types = ['like', 'save', 'share', 'click']
        if v not in valid_types:
            raise ValueError(f"Engagement type must be one of: {', '.join(valid_types)}")
        return v


class ContentEngagementResponse(BaseModel):
    """Response schema for content engagement."""
    
    content_id: str
    engagement_type: str
    engagement_count: int
    user_engaged: bool
    message: str


class ContentCreateRequest(BaseModel):
    """Request schema for creating content (CMS)."""
    
    title: str = Field(min_length=5, max_length=500)
    content_type: str = Field(description="Type of content")
    category: str = Field(description="Content category")
    tags: List[str] = Field(min_items=1, max_items=10, description="Content tags")
    summary: str = Field(min_length=50, max_length=300, description="Brief summary")
    content_body: str = Field(min_length=100, description="Full content (HTML or Markdown)")
    author: Optional[str] = None
    source_url: Optional[str] = None
    image_url: Optional[str] = None
    published_at: Optional[datetime] = None
    is_featured: bool = False
    
    @field_validator('content_type')
    @classmethod
    def validate_content_type(cls, v):
        """Validate content type enum."""
        valid_types = ['article', 'news', 'event', 'alumni_story', 'career_tip']
        if v not in valid_types:
            raise ValueError(f"Content type must be one of: {', '.join(valid_types)}")
        return v
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        """Validate category enum."""
        valid_categories = ['industry_news', 'local_ecosystem', 'skill_trends', 'career_tips', 'company_spotlight']
        if v not in valid_categories:
            raise ValueError(f"Category must be one of: {', '.join(valid_categories)}")
        return v


class ContentUpdateRequest(BaseModel):
    """Request schema for updating content (CMS)."""
    
    title: Optional[str] = Field(default=None, min_length=5, max_length=500)
    content_type: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = Field(default=None, min_items=1, max_items=10)
    summary: Optional[str] = Field(default=None, min_length=50, max_length=300)
    content_body: Optional[str] = Field(default=None, min_length=100)
    author: Optional[str] = None
    source_url: Optional[str] = None
    image_url: Optional[str] = None
    published_at: Optional[datetime] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    
    @field_validator('content_type')
    @classmethod
    def validate_content_type(cls, v):
        """Validate content type enum."""
        if v is not None:
            valid_types = ['article', 'news', 'event', 'alumni_story', 'career_tip']
            if v not in valid_types:
                raise ValueError(f"Content type must be one of: {', '.join(valid_types)}")
        return v
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        """Validate category enum."""
        if v is not None:
            valid_categories = ['industry_news', 'local_ecosystem', 'skill_trends', 'career_tips', 'company_spotlight']
            if v not in valid_categories:
                raise ValueError(f"Category must be one of: {', '.join(valid_categories)}")
        return v

