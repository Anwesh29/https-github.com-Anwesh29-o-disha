"""
Interview Bot Service for managing interview sessions with GPT-4 integration.
Handles question generation, response evaluation, and session feedback.
"""

import logging
import random
from typing import List, Dict, Optional
from datetime import datetime
from openai import OpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from config import settings
from models import Student, InterviewQuestion


logger = logging.getLogger(__name__)


class InterviewBotService:
    """AI-powered interview bot with GPT-4 question generation and evaluation."""

    def __init__(self):
        """Initialize OpenAI client and system prompts."""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

        # System prompts for different interview types
        self.system_prompts = {
            "technical": "You are an expert technical interviewer for software engineering positions. Ask clear, relevant questions and provide constructive feedback.",
            "hr": "You are an experienced HR interviewer. Ask behavioral and situational questions to assess cultural fit and soft skills.",
            "behavioral": "You are a behavioral interview expert. Use the STAR method to evaluate responses about past experiences and behaviors.",
            "mixed": "You are a comprehensive interviewer covering technical, behavioral, and cultural fit aspects.",
        }

        logger.info(f"InterviewBotService initialized with model: {self.model}")

    async def start_interview_session(
        self,
        student: Student,
        interview_type: str,
        difficulty: str,
        target_role: str,
        db: AsyncSession,
    ) -> Dict:
        """
        Start interview session and generate first question.

        Args:
            student: Student model instance
            interview_type: Type of interview (technical, hr, behavioral, mixed)
            difficulty: Difficulty level (easy, medium, hard)
            target_role: Target job role
            db: Database session

        Returns:
            Dict with first question and session context
        """
        logger.info(
            f"Starting {interview_type} interview for student {student.id} with difficulty {difficulty}"
        )

        # Generate first question
        first_question = await self.generate_question(
            student, interview_type, difficulty, target_role, [], db
        )

        return {
            "first_question": first_question,
            "interview_context": {
                "interview_type": interview_type,
                "difficulty": difficulty,
                "target_role": target_role,
            },
        }

    async def generate_question(
        self,
        student: Student,
        interview_type: str,
        difficulty: str,
        target_role: str,
        previous_questions: List[str],
        db: AsyncSession,
    ) -> Dict:
        """
        Generate interview question using question bank (70%) or GPT-4 (30%).

        Args:
            student: Student model instance
            interview_type: Type of interview
            difficulty: Difficulty level
            target_role: Target job role
            previous_questions: List of previously asked question texts
            db: Database session

        Returns:
            Dict with question details
        """
        # Decide strategy: 70% question bank, 30% GPT-4
        use_question_bank = random.random() < 0.7

        if use_question_bank:
            # Try to get from question bank
            student_skills = [skill.skill_name for skill in student.skills]
            question = await self.select_question_from_bank(
                interview_type,
                difficulty,
                target_role,
                student_skills,
                previous_questions,
                db,
            )

            if question:
                logger.info(f"Selected question from bank: {question.id}")
                return {
                    "question_id": str(question.id),
                    "question_text": question.question_text,
                    "difficulty": question.difficulty,
                    "category": question.category,
                    "source": "question_bank",
                    "evaluation_criteria": question.evaluation_criteria,
                }

        # Fall back to GPT-4 generation
        logger.info("Generating question with GPT-4")
        generated_question = await self._generate_question_with_gpt4(
            student, interview_type, difficulty, target_role, previous_questions
        )

        return generated_question

    async def select_question_from_bank(
        self,
        interview_type: str,
        difficulty: str,
        target_role: str,
        skills: List[str],
        exclude_questions: List[str],
        db: AsyncSession,
    ) -> Optional[InterviewQuestion]:
        """
        Select appropriate question from question bank.

        Args:
            interview_type: Type of interview
            difficulty: Difficulty level
            target_role: Target job role
            skills: Student's skills
            exclude_questions: Question texts to exclude
            db: Database session

        Returns:
            InterviewQuestion or None
        """
        try:
            # Build query with filters
            query = select(InterviewQuestion).where(
                and_(
                    InterviewQuestion.question_type == interview_type,
                    InterviewQuestion.difficulty == difficulty,
                    InterviewQuestion.is_active == True,
                )
            )

            # Filter by target_role if provided
            if target_role:
                query = query.where(
                    InterviewQuestion.target_roles.contains([target_role])
                )

            # Filter by skills if provided
            if skills:
                query = query.where(
                    InterviewQuestion.skills_tested.overlap(skills)
                )

            # Exclude previously asked questions
            if exclude_questions:
                query = query.where(
                    InterviewQuestion.question_text.notin_(exclude_questions)
                )

            # Order by usage_count for variety
            query = query.order_by(InterviewQuestion.usage_count.asc()).limit(5)

            result = await db.execute(query)
            questions = result.scalars().all()

            if not questions:
                return None

            # Select random from top 5
            selected = random.choice(questions)

            # Update usage count
            selected.usage_count += 1
            await db.flush()

            return selected

        except Exception as e:
            logger.error(f"Error selecting question from bank: {e}")
            return None

    async def _generate_question_with_gpt4(
        self,
        student: Student,
        interview_type: str,
        difficulty: str,
        target_role: str,
        previous_questions: List[str],
    ) -> Dict:
        """
        Generate personalized question using GPT-4.

        Args:
            student: Student model instance
            interview_type: Type of interview
            difficulty: Difficulty level
            target_role: Target job role
            previous_questions: Previously asked questions

        Returns:
            Dict with generated question
        """
        try:
            # Build context from student profile
            student_skills = [skill.skill_name for skill in student.skills]
            skills_str = ", ".join(student_skills[:5]) if student_skills else "general"

            # Build prompt
            prompt = f"""Generate a {difficulty} {interview_type} interview question for a {target_role} position.

Student's skills: {skills_str}

Requirements:
- Make it relevant to the target role
- Appropriate for {difficulty} difficulty level
- Different from previous questions: {', '.join(previous_questions[-3:]) if previous_questions else 'None'}

Provide only the question text, no additional commentary."""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompts[interview_type]},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
                max_tokens=300,
            )

            question_text = response.choices[0].message.content.strip()

            return {
                "question_id": None,
                "question_text": question_text,
                "difficulty": difficulty,
                "category": interview_type,
                "source": "gpt4_generated",
                "evaluation_criteria": None,
            }

        except Exception as e:
            logger.error(f"Error generating question with GPT-4: {e}")
            # Return fallback question
            return {
                "question_id": None,
                "question_text": f"Tell me about your experience with {student_skills[0] if student_skills else 'software development'}.",
                "difficulty": difficulty,
                "category": interview_type,
                "source": "fallback",
                "evaluation_criteria": None,
            }

    async def evaluate_response(
        self,
        question: str,
        student_response: str,
        interview_type: str,
        evaluation_criteria: Dict = None,
    ) -> Dict:
        """
        Evaluate student's response using GPT-4.

        Args:
            question: The interview question
            student_response: Student's answer
            interview_type: Type of interview
            evaluation_criteria: Optional evaluation criteria from question bank

        Returns:
            Dict with score, feedback, strengths, improvements
        """
        try:
            # Build evaluation prompt
            criteria_str = ""
            if evaluation_criteria:
                criteria_str = f"\nEvaluation criteria: {evaluation_criteria}"

            prompt = f"""Evaluate this interview response:

Question: {question}

Candidate Response: {student_response}

Evaluate on:
1. Completeness - Does it fully answer the question?
2. Technical accuracy - Is the information correct? (if applicable)
3. Communication clarity - Is it well-structured and clear?
4. Confidence - Does it demonstrate competence?
{criteria_str}

Provide:
1. Score (0-10)
2. Specific feedback (2-3 sentences)
3. Strengths (2-3 points)
4. Areas for improvement (2-3 points)

Format as JSON:
{{
  "score": <number>,
  "feedback": "<text>",
  "strengths": ["<point1>", "<point2>"],
  "improvements": ["<point1>", "<point2>"]
}}"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert interviewer providing constructive, specific feedback. Be encouraging but honest.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=500,
            )

            # Parse response
            import json

            result_text = response.choices[0].message.content.strip()

            # Extract JSON from response
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()

            evaluation = json.loads(result_text)

            # Ensure all fields are present
            evaluation.setdefault("score", 5.0)
            evaluation.setdefault("feedback", "Good effort on this response.")
            evaluation.setdefault("strengths", ["Clear communication"])
            evaluation.setdefault("improvements", ["Provide more specific examples"])
            evaluation["evaluated_at"] = datetime.utcnow().isoformat()

            return evaluation

        except Exception as e:
            logger.error(f"Error evaluating response: {e}")
            # Return default evaluation
            return {
                "score": 5.0,
                "feedback": "Unable to evaluate response at this time. Please try again.",
                "strengths": ["Attempted to answer the question"],
                "improvements": ["N/A"],
                "evaluated_at": datetime.utcnow().isoformat(),
            }

    async def generate_session_feedback(
        self, questions: List[Dict], responses: List[Dict], overall_score: int
    ) -> Dict:
        """
        Generate comprehensive session feedback.

        Args:
            questions: List of questions asked
            responses: List of responses with evaluations
            overall_score: Overall session score

        Returns:
            Dict with summary, strengths, weaknesses, recommendations
        """
        try:
            # Build summary of session
            qa_summary = []
            for i, (q, r) in enumerate(zip(questions, responses), 1):
                qa_summary.append(
                    f"Q{i}: {q.get('question_text', 'N/A')}\nScore: {r.get('score', 'N/A')}/10"
                )

            qa_text = "\n\n".join(qa_summary[:5])  # Limit to avoid token limits

            prompt = f"""Summarize this interview performance:

{qa_text}

Overall Score: {overall_score}/100

Provide a comprehensive assessment with:
1. Overall performance summary (2-3 sentences)
2. Top 3 strengths demonstrated
3. Top 3 areas for improvement
4. Specific recommendations for next practice session

Format as JSON:
{{
  "summary": "<text>",
  "strengths": ["<strength1>", "<strength2>", "<strength3>"],
  "weaknesses": ["<weakness1>", "<weakness2>", "<weakness3>"],
  "recommendations": ["<rec1>", "<rec2>", "<rec3>"],
  "improvement_areas": ["<area1>", "<area2>"]
}}"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert career coach providing actionable interview feedback.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.4,
                max_tokens=600,
            )

            # Parse response
            import json

            result_text = response.choices[0].message.content.strip()

            # Extract JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()

            feedback = json.loads(result_text)

            # Ensure all fields present
            feedback.setdefault("summary", "Overall good performance.")
            feedback.setdefault("strengths", ["Good communication"])
            feedback.setdefault("weaknesses", ["Practice more"])
            feedback.setdefault("recommendations", ["Keep practicing"])
            feedback.setdefault("improvement_areas", ["General interview skills"])

            return feedback

        except Exception as e:
            logger.error(f"Error generating session feedback: {e}")
            return {
                "summary": "Interview session completed.",
                "strengths": ["Completed all questions"],
                "weaknesses": ["N/A"],
                "recommendations": ["Continue practicing regularly"],
                "improvement_areas": ["Interview skills"],
            }

    def calculate_session_scores(self, response_scores: List[float]) -> Dict:
        """
        Calculate aggregate session scores.

        Args:
            response_scores: List of individual response scores (0-10)

        Returns:
            Dict with overall and component scores
        """
        if not response_scores:
            return {
                "overall_score": 0,
                "technical_score": None,
                "communication_score": None,
                "confidence_score": None,
            }

        # Calculate overall score (0-100 scale)
        avg_score = sum(response_scores) / len(response_scores)
        overall_score = int(avg_score * 10)

        return {
            "overall_score": overall_score,
            "technical_score": avg_score,  # Can be broken down further if needed
            "communication_score": avg_score,
            "confidence_score": avg_score,
        }

