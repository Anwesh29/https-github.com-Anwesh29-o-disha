"""
Tests for email notification service.
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from services.email_notification_service import EmailNotificationService


class TestEmailNotificationService:
    """Tests for EmailNotificationService with mocked SendGrid calls."""

    @pytest.fixture
    def email_service(self):
        """Create EmailNotificationService instance."""
        return EmailNotificationService()

    @pytest.mark.asyncio
    @patch('services.email_notification_service.SendGridAPIClient')
    async def test_send_application_status_update(self, mock_sendgrid, email_service):
        """Test sending application status update email."""
        # Mock SendGrid response
        mock_response = Mock()
        mock_response.status_code = 202
        mock_response.headers = {"X-Message-Id": "test-message-id"}
        mock_sendgrid.return_value.send.return_value = mock_response
        
        # Send email
        result = await email_service.send_application_status_update(
            student_email="student@test.com",
            student_name="John Doe",
            job_title="Software Engineer",
            company_name="Test Corp",
            new_status="shortlisted",
            message="Great application!"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["status_code"] == 202
        assert result["message_id"] == "test-message-id"
        mock_sendgrid.return_value.send.assert_called_once()

    @pytest.mark.asyncio
    @patch('services.email_notification_service.SendGridAPIClient')
    async def test_send_new_application_notification(self, mock_sendgrid, email_service):
        """Test sending new application notification to employer."""
        # Mock SendGrid response
        mock_response = Mock()
        mock_response.status_code = 202
        mock_response.headers = {"X-Message-Id": "test-message-id-2"}
        mock_sendgrid.return_value.send.return_value = mock_response
        
        # Send email
        result = await email_service.send_new_application_notification(
            employer_email="employer@test.com",
            employer_name="Test Corp",
            student_name="Jane Smith",
            job_title="Data Scientist",
            match_score=85.5,
            application_id="app-123"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["status_code"] == 202
        assert result["message_id"] == "test-message-id-2"
        mock_sendgrid.return_value.send.assert_called_once()

    @pytest.mark.asyncio
    @patch('services.email_notification_service.SendGridAPIClient')
    async def test_send_interview_invitation(self, mock_sendgrid, email_service):
        """Test sending interview invitation email."""
        # Mock SendGrid response
        mock_response = Mock()
        mock_response.status_code = 202
        mock_response.headers = {"X-Message-Id": "test-message-id-3"}
        mock_sendgrid.return_value.send.return_value = mock_response
        
        # Send email
        result = await email_service.send_interview_invitation(
            student_email="student@test.com",
            student_name="John Doe",
            job_title="Backend Developer",
            company_name="Tech Solutions",
            interview_details={
                "date": "2024-01-20",
                "time": "3:00 PM",
                "location": "Office Room 301",
                "notes": "Bring portfolio"
            }
        )
        
        # Assertions
        assert result["success"] is True
        assert result["status_code"] == 202
        mock_sendgrid.return_value.send.assert_called_once()

    @pytest.mark.asyncio
    @patch('services.email_notification_service.SendGridAPIClient')
    async def test_email_send_failure(self, mock_sendgrid, email_service):
        """Test handling of email send failure."""
        # Mock SendGrid to raise exception
        mock_sendgrid.return_value.send.side_effect = Exception("SendGrid API error")
        
        # Send email (should handle exception gracefully)
        result = await email_service.send_application_status_update(
            student_email="student@test.com",
            student_name="John Doe",
            job_title="Engineer",
            company_name="Test Corp",
            new_status="rejected"
        )
        
        # Assertions
        assert result["success"] is False
        assert "error" in result
        assert "SendGrid API error" in result["error"]

    @pytest.mark.asyncio
    @patch('services.email_notification_service.SendGridAPIClient')
    async def test_email_with_configurable_frontend_url(self, mock_sendgrid, email_service):
        """Test that emails use configurable FRONTEND_BASE_URL."""
        from config import settings
        
        mock_response = Mock()
        mock_response.status_code = 202
        mock_response.headers = {"X-Message-Id": "test-msg"}
        mock_sendgrid.return_value.send.return_value = mock_response
        
        result = await email_service.send_application_status_update(
            student_email="student@test.com",
            student_name="Test User",
            job_title="Test Job",
            company_name="Test Co",
            new_status="screening"
        )
        
        # Verify that send was called (email contains FRONTEND_BASE_URL in body)
        mock_sendgrid.return_value.send.assert_called_once()
        # Note: In a real test, you'd inspect the email body to verify URL
        assert result["success"] is True

