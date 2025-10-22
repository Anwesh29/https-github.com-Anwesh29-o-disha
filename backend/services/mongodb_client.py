"""
MongoDB client service for storing interview transcripts.
Uses Motor (async MongoDB driver) for async operations.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

from config import settings


logger = logging.getLogger(__name__)


class MongoDBClient:
    """Async MongoDB client for interview transcript storage."""

    def __init__(self):
        """Initialize MongoDB client and collections."""
        try:
            self.client = AsyncIOMotorClient(settings.MONGODB_URL)
            self.db = self.client.get_database()
            self.transcripts = self.db.interview_transcripts
            logger.info("MongoDB client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize MongoDB client: {e}")
            raise

    async def store_transcript(
        self, session_id: str, student_id: str, interview_data: Dict
    ) -> str:
        """
        Create a new interview transcript document.

        Args:
            session_id: Interview session UUID
            student_id: Student UUID
            interview_data: Dict with interview_type, difficulty, target_role

        Returns:
            transcript_id as string
        """
        try:
            transcript_doc = {
                "session_id": session_id,
                "student_id": student_id,
                "interview_type": interview_data.get("interview_type"),
                "difficulty": interview_data.get("difficulty"),
                "target_role": interview_data.get("target_role"),
                "questions": [],
                "responses": [],
                "metadata": {
                    "started_at": datetime.utcnow(),
                    "completed_at": None,
                    "duration_minutes": None,
                },
                "created_at": datetime.utcnow(),
            }

            result = await self.transcripts.insert_one(transcript_doc)
            logger.info(f"Stored transcript for session {session_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error storing transcript: {e}")
            raise

    async def get_transcript(self, transcript_id: str) -> Optional[Dict]:
        """
        Retrieve transcript by ID.

        Args:
            transcript_id: MongoDB ObjectId as string

        Returns:
            Transcript document or None
        """
        try:
            transcript = await self.transcripts.find_one({"_id": ObjectId(transcript_id)})
            if transcript:
                # Convert ObjectId to string for JSON serialization
                transcript["_id"] = str(transcript["_id"])
            return transcript
        except Exception as e:
            logger.error(f"Error getting transcript {transcript_id}: {e}")
            return None

    async def update_transcript(self, transcript_id: str, updates: Dict) -> bool:
        """
        Update transcript document.

        Args:
            transcript_id: MongoDB ObjectId as string
            updates: Dict with fields to update

        Returns:
            True if updated, False otherwise
        """
        try:
            result = await self.transcripts.update_one(
                {"_id": ObjectId(transcript_id)}, {"$set": updates}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating transcript {transcript_id}: {e}")
            return False

    async def append_question_response(
        self, transcript_id: str, question: Dict, response: Dict
    ) -> bool:
        """
        Append question and response to transcript arrays.

        Args:
            transcript_id: MongoDB ObjectId as string
            question: Question dict
            response: Response dict

        Returns:
            True if appended, False otherwise
        """
        try:
            result = await self.transcripts.update_one(
                {"_id": ObjectId(transcript_id)},
                {"$push": {"questions": question, "responses": response}},
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error appending to transcript {transcript_id}: {e}")
            return False

    async def get_student_transcripts(
        self, student_id: str, limit: int = 10
    ) -> List[Dict]:
        """
        Get recent transcripts for a student.

        Args:
            student_id: Student UUID
            limit: Max number of transcripts to return

        Returns:
            List of transcript documents
        """
        try:
            cursor = (
                self.transcripts.find({"student_id": student_id})
                .sort("created_at", -1)
                .limit(limit)
            )
            transcripts = await cursor.to_list(length=limit)

            # Convert ObjectIds to strings
            for transcript in transcripts:
                transcript["_id"] = str(transcript["_id"])

            return transcripts
        except Exception as e:
            logger.error(f"Error getting student transcripts: {e}")
            return []

    async def delete_transcript(self, transcript_id: str) -> bool:
        """
        Delete a transcript document.

        Args:
            transcript_id: MongoDB ObjectId as string

        Returns:
            True if deleted, False otherwise
        """
        try:
            result = await self.transcripts.delete_one({"_id": ObjectId(transcript_id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting transcript {transcript_id}: {e}")
            return False

