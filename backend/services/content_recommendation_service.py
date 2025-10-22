"""
ContentRecommendationService for personalizing content feed using collaborative and content-based filtering.
"""

import logging
import pickle
import json
from typing import List, Tuple, Dict, Optional
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models.student import Student
from models.content_article import ContentArticle
from models.content_engagement import ContentEngagement

logger = logging.getLogger(__name__)

# Global cache for the trained model (in-memory singleton)
_CACHED_MODEL = {
    'model': None,
    'interaction_matrix': None,
    'student_ids': None,
    'content_ids': None,
    'trained_at': None
}


class ContentRecommendationService:
    """Service for personalizing content feed with collaborative and content-based filtering."""
    
    def __init__(self, use_cache: bool = True):
        """
        Initialize the recommendation service.
        
        Args:
            use_cache: Whether to use the cached model (default: True)
        """
        self.use_cache = use_cache
        self.interaction_matrix = None
        self.student_ids = None
        self.content_ids = None
        self.model = None
        
        # Load from cache if available and requested
        if use_cache and _CACHED_MODEL['model'] is not None:
            self._load_from_cache()
    
    def _load_from_cache(self):
        """Load trained model from global cache."""
        self.model = _CACHED_MODEL['model']
        self.interaction_matrix = _CACHED_MODEL['interaction_matrix']
        self.student_ids = _CACHED_MODEL['student_ids']
        self.content_ids = _CACHED_MODEL['content_ids']
        logger.info(f"Loaded cached recommendation model trained at {_CACHED_MODEL['trained_at']}")
    
    def _save_to_cache(self):
        """Save trained model to global cache."""
        _CACHED_MODEL['model'] = self.model
        _CACHED_MODEL['interaction_matrix'] = self.interaction_matrix
        _CACHED_MODEL['student_ids'] = self.student_ids
        _CACHED_MODEL['content_ids'] = self.content_ids
        _CACHED_MODEL['trained_at'] = datetime.utcnow()
        logger.info("Saved recommendation model to cache")
    
    @staticmethod
    def get_cache_status() -> Dict:
        """Get status of cached model."""
        return {
            'is_cached': _CACHED_MODEL['model'] is not None,
            'trained_at': _CACHED_MODEL['trained_at'],
            'num_students': len(_CACHED_MODEL['student_ids']) if _CACHED_MODEL['student_ids'] else 0,
            'num_content': len(_CACHED_MODEL['content_ids']) if _CACHED_MODEL['content_ids'] else 0
        }
    
    @staticmethod
    def clear_cache():
        """Clear the cached model."""
        _CACHED_MODEL['model'] = None
        _CACHED_MODEL['interaction_matrix'] = None
        _CACHED_MODEL['student_ids'] = None
        _CACHED_MODEL['content_ids'] = None
        _CACHED_MODEL['trained_at'] = None
        logger.info("Cleared recommendation model cache")
    
    async def build_interaction_matrix(self, db: AsyncSession) -> pd.DataFrame:
        """
        Build user-item interaction matrix from ContentEngagement data.
        
        Args:
            db: Database session
            
        Returns:
            DataFrame with students as rows, content as columns, engagement scores as values
        """
        # Query all engagement data
        stmt = select(ContentEngagement).order_by(ContentEngagement.created_at.desc())
        result = await db.execute(stmt)
        engagements = result.scalars().all()
        
        if not engagements:
            logger.warning("No engagement data available for building interaction matrix")
            return pd.DataFrame()
        
        # Create list of dicts for DataFrame
        data = []
        for engagement in engagements:
            data.append({
                'student_id': engagement.student_id,
                'content_id': engagement.content_id,
                'score': engagement.engagement_score
            })
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Aggregate scores (sum if multiple engagements)
        df = df.groupby(['student_id', 'content_id'])['score'].sum().reset_index()
        
        # Create pivot table (interaction matrix)
        interaction_matrix = df.pivot(
            index='student_id',
            columns='content_id',
            values='score'
        ).fillna(0)
        
        logger.info(f"Built interaction matrix: {interaction_matrix.shape[0]} students × {interaction_matrix.shape[1]} content items")
        
        return interaction_matrix
    
    def train_collaborative_filtering(self, interaction_matrix: pd.DataFrame, save_to_cache: bool = True) -> None:
        """
        Train collaborative filtering model using NearestNeighbors.
        
        Args:
            interaction_matrix: User-item interaction matrix
            save_to_cache: Whether to save to global cache (default: True)
        """
        if interaction_matrix.empty:
            logger.warning("Cannot train collaborative filtering: empty interaction matrix")
            return
        
        # Store matrix and IDs
        self.interaction_matrix = interaction_matrix
        self.student_ids = interaction_matrix.index.tolist()
        self.content_ids = interaction_matrix.columns.tolist()
        
        # Train NearestNeighbors model with cosine similarity
        self.model = NearestNeighbors(metric='cosine', algorithm='brute', n_neighbors=min(10, len(self.student_ids)))
        self.model.fit(interaction_matrix.values)
        
        logger.info(f"Trained collaborative filtering model with {len(self.student_ids)} students")
        
        # Save to cache for reuse across requests
        if save_to_cache:
            self._save_to_cache()
    
    def recommend_collaborative(self, student_id: str, top_k: int = 20) -> List[Tuple[str, float]]:
        """
        Recommend content based on similar students' engagement (collaborative filtering).
        
        Args:
            student_id: Target student ID
            top_k: Number of recommendations
            
        Returns:
            List of (content_id, score) tuples
        """
        if self.model is None or self.interaction_matrix is None:
            logger.warning("Collaborative filtering model not trained")
            return []
        
        # Check if student exists in matrix
        if student_id not in self.student_ids:
            logger.debug(f"Student {student_id} not in interaction matrix (cold start)")
            return []
        
        # Get student index
        student_idx = self.student_ids.index(student_id)
        student_vector = self.interaction_matrix.iloc[student_idx].values.reshape(1, -1)
        
        # Find similar students
        distances, indices = self.model.kneighbors(student_vector)
        
        # Aggregate content from similar students
        content_scores = {}
        for i, neighbor_idx in enumerate(indices[0]):
            if neighbor_idx == student_idx:
                continue  # Skip self
            
            similarity = 1 - distances[0][i]  # Convert distance to similarity
            neighbor_id = self.student_ids[neighbor_idx]
            neighbor_engagements = self.interaction_matrix.iloc[neighbor_idx]
            
            # Add weighted scores
            for content_id, score in neighbor_engagements.items():
                if score > 0:
                    content_scores[content_id] = content_scores.get(content_id, 0) + (score * similarity)
        
        # Filter out content student already engaged with
        student_engagements = self.interaction_matrix.iloc[student_idx]
        already_engaged = set(student_engagements[student_engagements > 0].index)
        
        # Sort by score
        recommendations = [
            (content_id, score)
            for content_id, score in content_scores.items()
            if content_id not in already_engaged
        ]
        recommendations.sort(key=lambda x: x[1], reverse=True)
        
        return recommendations[:top_k]
    
    def recommend_content_based(
        self,
        student: Student,
        content_articles: List[ContentArticle],
        top_k: int = 20
    ) -> List[Tuple[str, float]]:
        """
        Recommend content based on student profile (content-based filtering).
        
        Args:
            student: Student object with skills and career interests
            content_articles: List of available content articles
            top_k: Number of recommendations
            
        Returns:
            List of (content_id, score) tuples
        """
        # Extract student skills and interests
        student_skills = set()
        if hasattr(student, 'skills') and student.skills:
            student_skills = {skill.skill_name.lower() for skill in student.skills}
        
        student_interests = set()
        if hasattr(student, 'career_interests') and student.career_interests:
            # Get career paths and extract related skills/domains
            for interest in student.career_interests:
                if hasattr(interest, 'career_path') and interest.career_path:
                    student_interests.add(interest.career_path.title.lower())
        
        # Score each content article
        content_scores = []
        for article in content_articles:
            score = 0
            
            # Tag matching with student skills
            article_tags = {tag.lower() for tag in (article.tags or [])}
            tag_overlap = len(student_skills & article_tags)
            score += tag_overlap * 5  # 5 points per matching tag
            
            # Category matching with student interests
            if article.category and any(interest in article.category.lower() for interest in student_interests):
                score += 10
            
            # Branch/domain matching
            if hasattr(student, 'branch') and student.branch:
                branch_lower = student.branch.lower()
                if any(keyword in article.title.lower() or keyword in article.summary.lower()
                       for keyword in branch_lower.split()):
                    score += 5
            
            if score > 0:
                content_scores.append((article.id, score))
        
        # Sort by score
        content_scores.sort(key=lambda x: x[1], reverse=True)
        
        return content_scores[:top_k]
    
    async def recommend_hybrid(
        self,
        student: Student,
        content_articles: List[ContentArticle],
        db: AsyncSession,
        top_k: int = 10
    ) -> List[Dict]:
        """
        Generate hybrid recommendations blending collaborative, content-based, recency, and popularity.
        
        Args:
            student: Student object
            content_articles: List of available content articles
            db: Database session
            top_k: Number of recommendations
            
        Returns:
            List of content articles with scores
        """
        # Get collaborative recommendations
        collaborative_recs = self.recommend_collaborative(student.id, top_k=50)
        collaborative_dict = {content_id: score for content_id, score in collaborative_recs}
        
        # Get content-based recommendations
        content_based_recs = self.recommend_content_based(student, content_articles, top_k=50)
        content_based_dict = {content_id: score for content_id, score in content_based_recs}
        
        # Calculate recency and popularity scores
        recency_dict = {}
        popularity_dict = {}
        for article in content_articles:
            recency_dict[article.id] = self.calculate_recency_score(article.published_at)
            popularity_dict[article.id] = self.calculate_popularity_score(article.view_count, article.engagement_count)
        
        # Normalize scores to 0-100 range
        def normalize_scores(score_dict):
            if not score_dict:
                return {}
            max_score = max(score_dict.values())
            if max_score == 0:
                return {k: 0 for k in score_dict}
            return {k: (v / max_score) * 100 for k, v in score_dict.items()}
        
        collaborative_norm = normalize_scores(collaborative_dict)
        content_based_norm = normalize_scores(content_based_dict)
        recency_norm = recency_dict  # Already 0-100
        popularity_norm = popularity_dict  # Already 0-100
        
        # Blend scores with weights
        # Collaborative (40%), Content-based (30%), Recency (20%), Popularity (10%)
        blended_scores = {}
        for article in content_articles:
            content_id = article.id
            
            collab_score = collaborative_norm.get(content_id, 0) * 0.4
            content_score = content_based_norm.get(content_id, 0) * 0.3
            recency_score = recency_norm.get(content_id, 0) * 0.2
            popularity_score = popularity_norm.get(content_id, 0) * 0.1
            
            total_score = collab_score + content_score + recency_score + popularity_score
            
            blended_scores[content_id] = {
                'article': article,
                'total_score': total_score,
                'collaborative': collab_score,
                'content_based': content_score,
                'recency': recency_score,
                'popularity': popularity_score
            }
        
        # Sort by total score
        ranked_content = sorted(blended_scores.values(), key=lambda x: x['total_score'], reverse=True)
        
        return ranked_content[:top_k]
    
    def calculate_recency_score(self, published_at: datetime) -> float:
        """
        Calculate recency score based on how recent the content is.
        
        Args:
            published_at: Publication date
            
        Returns:
            Score from 0-100 (100 = most recent)
        """
        now = datetime.utcnow()
        days_old = (now - published_at).days
        
        # Exponential decay: 100 for last 7 days, decays to 0 over 90 days
        if days_old <= 7:
            return 100
        elif days_old <= 30:
            return 100 - ((days_old - 7) / 23) * 40  # Decay to 60
        elif days_old <= 90:
            return 60 - ((days_old - 30) / 60) * 60  # Decay to 0
        else:
            return 0
    
    def calculate_popularity_score(self, view_count: int, engagement_count: int) -> float:
        """
        Calculate popularity score based on engagement rate.
        
        Args:
            view_count: Number of views
            engagement_count: Number of engagements
            
        Returns:
            Score from 0-100
        """
        if view_count == 0:
            return 0
        
        engagement_rate = engagement_count / max(view_count, 1)
        
        # Normalize to 0-100 (assume max engagement rate of 0.5 = 50%)
        score = min(engagement_rate * 200, 100)
        
        return score

