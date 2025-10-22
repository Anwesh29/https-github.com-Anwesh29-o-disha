"""
Mock Interview Bot router for interview practice endpoints.
"""

import logging
from datetime import datetime
from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc

from database import get_db
from models import Student, InterviewSession, InterviewQuestion
from schemas.interview import (
    StartInterviewRequest,
    StartInterviewResponse,
    ProcessResponseRequest,
    ProcessResponseResponse,
    SessionFeedbackResponse,
    InterviewHistoryResponse,
    InterviewQuestionResponse,
    ResponseEvaluation,
    SessionFeedback,
    InterviewHistoryItem,
)
from core.deps import get_current_student
from services import InterviewBotService, MongoDBClient, RedisClient


logger = logging.getLogger(__name__)


async def update_question_avg_scores(responses: List[Dict], db: AsyncSession):
    """
    Background task to update average scores for interview questions.
    
    Args:
        responses: List of response dictionaries from the transcript
        db: Database session
    """
    try:
        # Group scores by question_id
        question_scores = {}
        for response in responses:
            question_id = response.get("question_id")
            score = response.get("score")
            
            # Only process responses with valid question_id (skip GPT-4 generated ones)
            if question_id and score is not None:
                if question_id not in question_scores:
                    question_scores[question_id] = []
                question_scores[question_id].append(score)
        
        # Update avg_score for each question
        for question_id, scores in question_scores.items():
            if scores:
                # Fetch the question
                result = await db.execute(
                    select(InterviewQuestion).where(InterviewQuestion.id == question_id)
                )
                question = result.scalar_one_or_none()
                
                if question:
                    # Calculate new average score
                    current_avg = question.avg_score or 0
                    current_count = question.usage_count
                    
                    # Compute running average
                    # New avg = ((old_avg * old_count) + sum(new_scores)) / (old_count + len(new_scores))
                    total_score = (current_avg * max(current_count - len(scores), 0)) + sum(scores)
                    new_count = max(current_count, len(scores))
                    new_avg = total_score / new_count if new_count > 0 else sum(scores) / len(scores)
                    
                    question.avg_score = round(new_avg, 2)
                    logger.info(f"Updated avg_score for question {question_id}: {new_avg:.2f}")
        
        await db.commit()
        logger.info(f"Successfully updated avg_scores for {len(question_scores)} questions")
        
    except Exception as e:
        logger.error(f"Error updating question avg_scores: {e}")
        await db.rollback()

router = APIRouter(prefix="/api/interview-bot", tags=["Mock Interview Bot"])

# Initialize services
interview_service = InterviewBotService()
mongodb_client = MongoDBClient()
redis_client = RedisClient()


@router.post("/start-session", response_model=StartInterviewResponse)
async def start_interview_session(
    request: StartInterviewRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    """
    Start a new mock interview session.

    Creates a session in PostgreSQL, transcript in MongoDB, and generates first question.
    """
    try:
        logger.info(
            f"Starting {request.interview_type} interview for student {current_student.id}"
        )

        # Create InterviewSession record
        session = InterviewSession(
            student_id=current_student.id,
            interview_type=request.interview_type.value,
            difficulty=request.difficulty.value,
            target_role=request.target_role,
            status="in_progress",
            started_at=datetime.utcnow(),
        )

        db.add(session)
        await db.commit()
        await db.refresh(session)

        # Get first question from service
        session_data = await interview_service.start_interview_session(
            current_student,
            request.interview_type.value,
            request.difficulty.value,
            request.target_role or "Software Engineer",
            db,
        )

        first_question = session_data["first_question"]

        # Create MongoDB transcript
        transcript_id = await mongodb_client.store_transcript(
            str(session.id),
            str(current_student.id),
            {
                "interview_type": request.interview_type.value,
                "difficulty": request.difficulty.value,
                "target_role": request.target_role,
                "target_question_count": request.question_count,
            },
        )

        # Update session with transcript_id
        session.transcript_id = transcript_id
        session.questions_asked = 1
        await db.commit()

        # Append first question to transcript
        await mongodb_client.append_question_response(
            transcript_id,
            {
                "question_id": first_question.get("question_id"),
                "question_text": first_question["question_text"],
                "question_number": 1,
                "difficulty": first_question["difficulty"],
                "category": first_question.get("category"),
                "source": first_question["source"],
                "evaluation_criteria": first_question.get("evaluation_criteria"),
                "asked_at": datetime.utcnow().isoformat(),
            },
            {},  # Empty response for now
        )

        # Build response
        response = StartInterviewResponse(
            session_id=str(session.id),
            interview_type=request.interview_type.value,
            difficulty=request.difficulty.value,
            target_role=request.target_role,
            first_question=InterviewQuestionResponse(
                question_id=first_question.get("question_id"),
                question_text=first_question["question_text"],
                question_number=1,
                difficulty=first_question["difficulty"],
                category=first_question.get("category"),
                source=first_question["source"],
            ),
            total_questions=request.question_count,
            started_at=session.started_at.isoformat(),
        )

        logger.info(f"Started interview session {session.id}")
        return response

    except Exception as e:
        logger.error(f"Error starting interview session: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start interview session: {str(e)}",
        )


@router.post("/process-response", response_model=ProcessResponseResponse)
async def process_interview_response(
    request: ProcessResponseRequest,
    background_tasks: BackgroundTasks,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    """
    Process student's response to interview question.

    Evaluates response with GPT-4, provides feedback, and generates next question.
    """
    try:
        # Load session
        result = await db.execute(
            select(InterviewSession).where(InterviewSession.id == request.session_id)
        )
        session = result.scalar_one_or_none()

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Verify ownership
        if session.student_id != current_student.id:
            raise HTTPException(
                status_code=403, detail="Not authorized to access this session"
            )

        # Verify session is in progress
        if session.status != "in_progress":
            raise HTTPException(status_code=400, detail="Session already completed")

        # Load transcript
        transcript = await mongodb_client.get_transcript(session.transcript_id)
        if not transcript:
            raise HTTPException(status_code=500, detail="Transcript not found")

        # Get current question (last in questions array)
        questions = transcript.get("questions", [])
        if not questions:
            raise HTTPException(status_code=500, detail="No questions in transcript")

        current_question = questions[-1]

        # Evaluate response
        evaluation = await interview_service.evaluate_response(
            current_question["question_text"],
            request.response_text,
            session.interview_type,
            current_question.get("evaluation_criteria"),
        )

        # Update response in transcript
        response_data = {
            "question_id": current_question.get("question_id"),
            "response_text": request.response_text,
            "score": evaluation["score"],
            "feedback": evaluation["feedback"],
            "strengths": evaluation["strengths"],
            "improvements": evaluation["improvements"],
            "responded_at": datetime.utcnow().isoformat(),
        }

        # Update the last response in transcript (it was added as empty dict)
        responses = transcript.get("responses", [])
        if len(responses) < len(questions):
            responses.append(response_data)
        else:
            responses[-1] = response_data

        await mongodb_client.update_transcript(
            session.transcript_id, {"responses": responses}
        )

        # Increment questions_answered
        session.questions_answered += 1
        await db.commit()

        # Determine if session should continue
        # Get target count from transcript metadata
        metadata = transcript.get("metadata", {})
        target_question_count = metadata.get("target_question_count", 5)

        if session.questions_answered < target_question_count:
            # Generate next question
            previous_question_texts = [q["question_text"] for q in questions]

            next_question_data = await interview_service.generate_question(
                current_student,
                session.interview_type,
                session.difficulty,
                session.target_role or "Software Engineer",
                previous_question_texts,
                db,
            )

            # Append to transcript
            question_number = len(questions) + 1
            next_question_doc = {
                "question_id": next_question_data.get("question_id"),
                "question_text": next_question_data["question_text"],
                "question_number": question_number,
                "difficulty": next_question_data["difficulty"],
                "category": next_question_data.get("category"),
                "source": next_question_data["source"],
                "evaluation_criteria": next_question_data.get("evaluation_criteria"),
                "asked_at": datetime.utcnow().isoformat(),
            }

            questions.append(next_question_doc)
            await mongodb_client.update_transcript(
                session.transcript_id, {"questions": questions}
            )

            # Update session
            session.questions_asked += 1
            await db.commit()

            # Return response with next question
            return ProcessResponseResponse(
                evaluation=ResponseEvaluation(**evaluation),
                next_question=InterviewQuestionResponse(
                    question_id=next_question_data.get("question_id"),
                    question_text=next_question_data["question_text"],
                    question_number=question_number,
                    difficulty=next_question_data["difficulty"],
                    category=next_question_data.get("category"),
                    source=next_question_data["source"],
                ),
                session_complete=False,
                questions_remaining=target_question_count - session.questions_answered,
            )
        else:
            # Session complete
            session.status = "completed"
            session.completed_at = datetime.utcnow()

            # Calculate duration
            duration = (session.completed_at - session.started_at).total_seconds() / 60
            session.duration_minutes = int(duration)

            # Re-fetch transcript to get the latest responses
            transcript = await mongodb_client.get_transcript(session.transcript_id)
            
            # Calculate scores
            all_responses = transcript.get("responses", [])
            scores = [r.get("score", 0) for r in all_responses if r.get("score")]

            if scores:
                score_data = interview_service.calculate_session_scores(scores)
                session.overall_score = score_data["overall_score"]
                session.technical_score = score_data.get("technical_score")
                session.communication_score = score_data.get("communication_score")
                session.confidence_score = score_data.get("confidence_score")

            # Generate comprehensive feedback
            feedback = await interview_service.generate_session_feedback(
                questions, all_responses, session.overall_score or 0
            )

            session.feedback_summary = feedback["summary"]
            session.improvement_areas = feedback["improvement_areas"]

            # Update MongoDB with completion metadata
            await mongodb_client.update_transcript(
                session.transcript_id,
                {
                    "metadata.completed_at": datetime.utcnow(),
                    "metadata.duration_minutes": session.duration_minutes,
                    "metadata.overall_score": session.overall_score,
                },
            )

            await db.commit()

            # Schedule background task to update question avg_scores
            background_tasks.add_task(
                update_question_avg_scores,
                all_responses,
                db
            )

            logger.info(f"Completed interview session {session.id}")

            # Return response without next question
            return ProcessResponseResponse(
                evaluation=ResponseEvaluation(**evaluation),
                next_question=None,
                session_complete=True,
                questions_remaining=0,
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing response: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process response: {str(e)}",
        )


@router.get("/session/{session_id}/feedback", response_model=SessionFeedbackResponse)
async def get_session_feedback(
    session_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    """
    Get comprehensive feedback for a completed interview session.
    """
    try:
        # Check cache first
        cache_key = f"interview:feedback:{session_id}"
        cached = await redis_client.get(cache_key)
        if cached:
            logger.info(f"Returning cached feedback for session {session_id}")
            import json

            return json.loads(cached)

        # Load session
        result = await db.execute(
            select(InterviewSession).where(InterviewSession.id == session_id)
        )
        session = result.scalar_one_or_none()

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Verify ownership
        if session.student_id != current_student.id:
            raise HTTPException(
                status_code=403, detail="Not authorized to access this session"
            )

        # Verify session is completed
        if session.status != "completed":
            raise HTTPException(status_code=400, detail="Session not completed yet")

        # Load transcript for detailed feedback
        transcript = await mongodb_client.get_transcript(session.transcript_id)

        # Build comprehensive feedback
        all_responses = transcript.get("responses", []) if transcript else []

        # Aggregate strengths and weaknesses from individual responses
        all_strengths = []
        all_weaknesses = []
        for response in all_responses:
            all_strengths.extend(response.get("strengths", []))
            all_weaknesses.extend(response.get("improvements", []))

        # Get unique top items
        unique_strengths = list(set(all_strengths))[:5]
        unique_weaknesses = list(set(all_weaknesses))[:5]

        feedback = SessionFeedback(
            overall_score=session.overall_score or 0,
            technical_score=session.technical_score,
            communication_score=session.communication_score,
            confidence_score=session.confidence_score,
            questions_asked=session.questions_asked,
            questions_answered=session.questions_answered,
            summary=session.feedback_summary or "Session completed.",
            strengths=unique_strengths or ["Completed all questions"],
            weaknesses=unique_weaknesses or ["Keep practicing"],
            recommendations=[
                "Practice regularly to improve interview skills",
                "Focus on identified weak areas",
                "Review feedback from each response",
            ],
            improvement_areas=session.improvement_areas or [],
        )

        response = SessionFeedbackResponse(
            session_id=str(session.id),
            interview_type=session.interview_type,
            difficulty=session.difficulty,
            duration_minutes=session.duration_minutes or 0,
            feedback=feedback,
            transcript_available=transcript is not None,
            completed_at=session.completed_at.isoformat(),
        )

        # Cache for 24 hours
        import json

        await redis_client.set(cache_key, json.dumps(response.dict()), ex=86400)

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session feedback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get feedback: {str(e)}",
        )


@router.get("/sessions/history", response_model=InterviewHistoryResponse)
async def get_interview_history(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    """
    Get interview session history with performance trends.
    """
    try:
        # Query completed sessions
        result = await db.execute(
            select(InterviewSession)
            .where(
                and_(
                    InterviewSession.student_id == current_student.id,
                    InterviewSession.status == "completed",
                )
            )
            .order_by(desc(InterviewSession.completed_at))
            .limit(20)
        )
        sessions = result.scalars().all()

        if not sessions:
            return InterviewHistoryResponse(
                sessions=[],
                total_sessions=0,
                avg_score=0.0,
                score_trend="stable",
            )

        # Build session items
        session_items = [
            InterviewHistoryItem(
                session_id=str(s.id),
                interview_type=s.interview_type,
                difficulty=s.difficulty,
                overall_score=s.overall_score or 0,
                questions_asked=s.questions_asked,
                duration_minutes=s.duration_minutes or 0,
                completed_at=s.completed_at.isoformat(),
            )
            for s in sessions
        ]

        # Calculate aggregate metrics
        total_sessions = len(sessions)
        scores = [s.overall_score for s in sessions if s.overall_score]
        avg_score = sum(scores) / len(scores) if scores else 0.0

        # Calculate trend (compare first 5 vs last 5)
        score_trend = "stable"
        if len(scores) >= 10:
            first_half_avg = sum(scores[-5:]) / 5
            second_half_avg = sum(scores[:5]) / 5

            if second_half_avg > first_half_avg + 5:
                score_trend = "improving"
            elif second_half_avg < first_half_avg - 5:
                score_trend = "declining"

        return InterviewHistoryResponse(
            sessions=session_items,
            total_sessions=total_sessions,
            avg_score=round(avg_score, 1),
            score_trend=score_trend,
        )

    except Exception as e:
        logger.error(f"Error getting interview history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get history: {str(e)}",
        )

