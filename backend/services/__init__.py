"""
Services package for business logic services.
"""

from services.s3_service import S3Service
from services.resume_parser import ResumeParser
from services.redis_client import RedisClient
from services.crs_calculator import CRSCalculator
from services.recommendation_service import RecommendationService
from services.skill_gap_analyzer import SkillGapAnalyzer
from services.learning_roadmap_generator import LearningRoadmapGenerator
from services.job_description_analyzer import JobDescriptionAnalyzer
from services.cover_letter_generator import CoverLetterGenerator
from services.matching_service import MatchingService
from services.email_notification_service import EmailNotificationService
from services.socket_service import SocketService
from services.analytics_service import AnalyticsService
from services.prediction_service import PredictionService
from services.enhanced_resume_parser import EnhancedResumeParser
from services.ats_scorer import ATSScorer
from services.resume_quality_analyzer import ResumeQualityAnalyzer
from services.resume_builder import ResumeBuilder
from services.mongodb_client import MongoDBClient
from services.interview_bot_service import InterviewBotService
from services.university_analytics_service import UniversityAnalyticsService
from services.intervention_recommender import InterventionRecommender
from services.report_generator import ReportGenerator
from services.vector_search_service import VectorSearchService
from services.content_curation_service import ContentCurationService
from services.content_recommendation_service import ContentRecommendationService
from services.project_suggestion_service import ProjectSuggestionService
from services.collaboration_matching_service import CollaborationMatchingService
from services.github_integration_service import GitHubIntegrationService

__all__ = ["S3Service", "ResumeParser", "RedisClient", "CRSCalculator", "RecommendationService", "SkillGapAnalyzer", "LearningRoadmapGenerator", "JobDescriptionAnalyzer", "CoverLetterGenerator", "MatchingService", "EmailNotificationService", "SocketService", "AnalyticsService", "PredictionService", "EnhancedResumeParser", "ATSScorer", "ResumeQualityAnalyzer", "ResumeBuilder", "MongoDBClient", "InterviewBotService", "UniversityAnalyticsService", "InterventionRecommender", "ReportGenerator", "VectorSearchService", "ContentCurationService", "ContentRecommendationService", "ProjectSuggestionService", "CollaborationMatchingService", "GitHubIntegrationService"]

