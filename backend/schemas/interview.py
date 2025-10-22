"""
Pydantic schemas for Mock Interview Bot endpoints.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class InterviewType(str, Enum):
    """Interview type enumeration."""

    technical = "technical"
    hr = "hr"
    behavioral = "behavioral"
    mixed = "mixed"


class Difficulty(str, Enum):
    """Difficulty level enumeration."""

    easy = "easy"
    medium = "medium"
    hard = "hard"


class StartInterviewRequest(BaseModel):
    """Request schema for starting an interview session."""

    interview_type: InterviewType
    difficulty: Difficulty
    target_role: Optional[str] = Field(None, max_length=255)
    question_count: int = Field(default=5, ge=3, le=15)


class InterviewQuestionResponse(BaseModel):
    """Response schema for an interview question."""

    question_id: Optional[str] = None
    question_text: str
    question_number: int
    difficulty: str
    category: Optional[str] = None
    source: str  # 'question_bank' or 'gpt4_generated'


class StartInterviewResponse(BaseModel):
    """Response schema for starting an interview session."""

    session_id: str
    interview_type: str
    difficulty: str
    target_role: Optional[str] = None
    first_question: InterviewQuestionResponse
    total_questions: int
    started_at: str


class ProcessResponseRequest(BaseModel):
    """Request schema for processing a response."""

    session_id: str
    question_id: Optional[str] = None
    response_text: str = Field(..., min_length=10)

    @validator("response_text")
    def validate_response_text(cls, v):
        """Ensure response has meaningful content."""
        if not v.strip():
            raise ValueError("Response cannot be empty")
        return v.strip()


class ResponseEvaluation(BaseModel):
    """Evaluation details for a response."""

    score: float = Field(..., ge=0, le=10)
    feedback: str
    strengths: List[str]
    improvements: List[str]
    evaluated_at: str


class ProcessResponseResponse(BaseModel):
    """Response schema for processing a response."""

    evaluation: ResponseEvaluation
    next_question: Optional[InterviewQuestionResponse] = None
    session_complete: bool
    questions_remaining: int


class SessionFeedback(BaseModel):
    """Comprehensive session feedback."""

    overall_score: int = Field(..., ge=0, le=100)
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    confidence_score: Optional[float] = None
    questions_asked: int
    questions_answered: int
    summary: str
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    improvement_areas: List[str]


class SessionFeedbackResponse(BaseModel):
    """Response schema for session feedback."""

    session_id: str
    interview_type: str
    difficulty: str
    duration_minutes: int
    feedback: SessionFeedback
    transcript_available: bool
    completed_at: str


class InterviewHistoryItem(BaseModel):
    """Single interview session in history."""

    session_id: str
    interview_type: str
    difficulty: str
    overall_score: int
    questions_asked: int
    duration_minutes: int
    completed_at: str

    class Config:
        from_attributes = True


class InterviewHistoryResponse(BaseModel):
    """Response schema for interview history."""

    sessions: List[InterviewHistoryItem]
    total_sessions: int
    avg_score: float
    score_trend: str  # 'improving', 'stable', or 'declining'

