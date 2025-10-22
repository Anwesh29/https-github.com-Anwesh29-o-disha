"""
Tests for InterviewBotService
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from services.interview_bot_service import InterviewBotService
from models import Student, InterviewQuestion


class MockStudent:
    """Mock Student model for testing"""
    def __init__(self):
        self.id = "test-student-id"
        self.skills = [
            MagicMock(skill_name="Python"),
            MagicMock(skill_name="JavaScript"),
            MagicMock(skill_name="React"),
        ]


@pytest.fixture
def interview_service():
    """Create InterviewBotService instance"""
    return InterviewBotService()


@pytest.fixture
def mock_student():
    """Create mock student"""
    return MockStudent()


@pytest.mark.asyncio
async def test_interview_service_initialization(interview_service):
    """Test that InterviewBotService initializes correctly"""
    assert interview_service is not None
    assert interview_service.model is not None
    assert interview_service.system_prompts is not None
    assert "technical" in interview_service.system_prompts
    assert "hr" in interview_service.system_prompts
    assert "behavioral" in interview_service.system_prompts


@pytest.mark.asyncio
async def test_calculate_session_scores(interview_service):
    """Test session score calculation"""
    # Test with valid scores
    scores = [7.5, 8.0, 6.5, 9.0, 7.0]
    result = interview_service.calculate_session_scores(scores)
    
    assert "overall_score" in result
    assert result["overall_score"] == 76  # Average 7.6 * 10 = 76
    assert result["technical_score"] == 7.6
    
    # Test with empty scores
    result = interview_service.calculate_session_scores([])
    assert result["overall_score"] == 0


@pytest.mark.asyncio
@patch('openai.ChatCompletion.create')
async def test_evaluate_response(mock_openai, interview_service):
    """Test response evaluation with mocked GPT-4"""
    # Mock OpenAI response
    mock_openai.return_value = MagicMock(
        choices=[
            MagicMock(
                message=MagicMock(
                    content='{"score": 8.5, "feedback": "Good answer", "strengths": ["Clear explanation"], "improvements": ["Add more details"]}'
                )
            )
        ]
    )
    
    result = await interview_service.evaluate_response(
        "What is a REST API?",
        "REST is an architectural style for web services using HTTP methods.",
        "technical"
    )
    
    assert "score" in result
    assert "feedback" in result
    assert "strengths" in result
    assert "improvements" in result
    assert result["score"] >= 0 and result["score"] <= 10


@pytest.mark.asyncio
async def test_select_question_from_bank(interview_service, mock_student):
    """Test question selection from bank (with mocked DB)"""
    # This would require actual database setup
    # For now, test that the method signature is correct
    from sqlalchemy.ext.asyncio import AsyncSession
    
    mock_db = AsyncMock(spec=AsyncSession)
    mock_db.execute = AsyncMock(return_value=MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))))
    
    result = await interview_service.select_question_from_bank(
        "technical",
        "medium",
        "Software Engineer",
        ["Python", "JavaScript"],
        [],
        mock_db
    )
    
    # Should return None when no questions found
    assert result is None


@pytest.mark.asyncio
@patch('openai.ChatCompletion.create')
async def test_generate_session_feedback(mock_openai, interview_service):
    """Test session feedback generation"""
    # Mock OpenAI response
    mock_openai.return_value = MagicMock(
        choices=[
            MagicMock(
                message=MagicMock(
                    content='{"summary": "Good performance", "strengths": ["Clear communication"], "weaknesses": ["Technical depth"], "recommendations": ["Practice more"], "improvement_areas": ["Algorithms"]}'
                )
            )
        ]
    )
    
    questions = [
        {"question_text": "What is Python?"},
        {"question_text": "Explain REST API"},
    ]
    responses = [
        {"score": 7.5, "feedback": "Good"},
        {"score": 8.0, "feedback": "Very good"},
    ]
    
    result = await interview_service.generate_session_feedback(questions, responses, 75)
    
    assert "summary" in result
    assert "strengths" in result
    assert "weaknesses" in result
    assert "recommendations" in result


def test_interview_service_system_prompts(interview_service):
    """Test that system prompts are properly defined"""
    assert interview_service.system_prompts["technical"] != ""
    assert interview_service.system_prompts["hr"] != ""
    assert interview_service.system_prompts["behavioral"] != ""
    assert interview_service.system_prompts["mixed"] != ""

