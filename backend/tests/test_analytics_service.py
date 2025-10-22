"""
Tests for analytics service.
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from services.analytics_service import AnalyticsService
from models import AnalyticsEvent


class TestAnalyticsService:
    """Tests for AnalyticsService with event tracking and assertions."""

    @pytest.fixture
    def analytics_service(self):
        """Create AnalyticsService instance."""
        return AnalyticsService()

    @pytest.mark.asyncio
    async def test_track_job_view(self, analytics_service, db_session: AsyncSession):
        """Test tracking job view event."""
        # Track job view
        result = await analytics_service.track_job_view(
            student_id="student-123",
            job_id="job-456",
            session_id="session-789"
        )
        
        # Verify event was recorded
        assert result is not None
        
        # Query database to verify
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.event_type == "job_view",
                AnalyticsEvent.job_id == "job-456"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert event.student_id == "student-123"
        assert event.job_id == "job-456"

    @pytest.mark.asyncio
    async def test_track_application_submitted(self, analytics_service, db_session: AsyncSession):
        """Test tracking application submission event."""
        result = await analytics_service.track_application_submitted(
            student_id="student-123",
            job_id="job-456",
            match_score=78.5
        )
        
        assert result is not None
        
        # Verify in database
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.event_type == "application_submitted",
                AnalyticsEvent.student_id == "student-123"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert event.job_id == "job-456"

    @pytest.mark.asyncio
    async def test_track_status_change(self, analytics_service, db_session: AsyncSession):
        """Test tracking application status change event."""
        result = await analytics_service.track_status_change(
            application_id="app-123",
            old_status="applied",
            new_status="screening",
            changed_by="employer-456",
            job_id="job-789"
        )
        
        assert result is not None
        
        # Verify in database
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.event_type == "status_change",
                AnalyticsEvent.application_id == "app-123"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert event.metadata["old_status"] == "applied"
        assert event.metadata["new_status"] == "screening"

    @pytest.mark.asyncio
    async def test_track_cover_letter_generated(self, analytics_service, db_session: AsyncSession):
        """Test tracking AI cover letter generation event."""
        result = await analytics_service.track_cover_letter_generated(
            student_id="student-123",
            job_id="job-456",
            used_ai=True
        )
        
        assert result is not None
        
        # Verify event
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.event_type == "cover_letter_generated",
                AnalyticsEvent.student_id == "student-123"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert event.metadata["used_ai"] is True

    @pytest.mark.asyncio
    async def test_get_job_funnel_analytics(self, analytics_service, db_session: AsyncSession):
        """Test retrieving job funnel analytics."""
        # Create some test events
        job_id = "job-funnel-test"
        
        # Create events for different stages
        await analytics_service.track_job_view(None, job_id, None)
        await analytics_service.track_application_submitted("student-1", job_id, 80.0)
        await analytics_service.track_application_submitted("student-2", job_id, 75.0)
        
        # Get funnel analytics
        analytics = await analytics_service.get_job_funnel_analytics(job_id)
        
        assert analytics is not None
        assert "views" in analytics or "applications" in analytics
        # Further assertions depend on your analytics service implementation

    @pytest.mark.asyncio
    async def test_track_event_with_null_student(self, analytics_service, db_session: AsyncSession):
        """Test tracking event with null student_id (anonymous user)."""
        result = await analytics_service.track_job_view(
            student_id=None,
            job_id="job-anonymous",
            session_id="session-anon"
        )
        
        # Should succeed even without student_id
        assert result is not None
        
        # Verify event
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.job_id == "job-anonymous"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert event.student_id is None

    @pytest.mark.asyncio
    async def test_analytics_event_timestamp(self, analytics_service, db_session: AsyncSession):
        """Test that analytics events have proper timestamps."""
        before = datetime.utcnow()
        
        await analytics_service.track_job_view(
            student_id="student-time-test",
            job_id="job-time-test",
            session_id=None
        )
        
        after = datetime.utcnow()
        
        # Verify timestamp is between before and after
        events = await db_session.execute(
            select(AnalyticsEvent).where(
                AnalyticsEvent.job_id == "job-time-test"
            )
        )
        event = events.scalar_one_or_none()
        
        assert event is not None
        assert before <= event.created_at <= after

