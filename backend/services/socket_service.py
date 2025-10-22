"""
Socket.io Service for real-time WebSocket communication.
"""
import logging
from typing import Optional, Dict, Any
import socketio
from jose import jwt
from config import settings
from database import AsyncSessionLocal
from sqlalchemy import select

logger = logging.getLogger(__name__)


class SocketService:
    """Service for managing Socket.io WebSocket connections."""
    
    def __init__(self):
        """Initialize Socket.io AsyncServer."""
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins=settings.SOCKETIO_CORS_ORIGINS.split(','),
            logger=True,
            engineio_logger=False,
            ping_timeout=settings.SOCKETIO_PING_TIMEOUT,
            ping_interval=settings.SOCKETIO_PING_INTERVAL
        )
        
        # Register event handlers
        self._register_handlers()
    
    async def _determine_user_type_from_db(self, user_id: str) -> Optional[str]:
        """
        Determine user type by querying the database.
        
        Args:
            user_id: User ID from JWT token
            
        Returns:
            User type ('student', 'employer', or None if not found)
        """
        try:
            # Import models here to avoid circular imports
            from models.student import Student
            from models.employer import Employer
            
            async with AsyncSessionLocal() as session:
                # Check if user exists in students table
                result = await session.execute(
                    select(Student).where(Student.id == user_id)
                )
                student = result.scalar_one_or_none()
                if student:
                    return 'student'
                
                # Check if user exists in employers table
                result = await session.execute(
                    select(Employer).where(Employer.id == user_id)
                )
                employer = result.scalar_one_or_none()
                if employer:
                    return 'employer'
                
                # User not found in either table
                return None
                
        except Exception as e:
            logger.error(f"Database error while determining user type for {user_id}: {str(e)}")
            return None
    
    def _register_handlers(self):
        """Register Socket.io event handlers."""
        
        @self.sio.event
        async def connect(sid, environ, auth):
            """Handle client connection with JWT authentication."""
            try:
                # Extract token from auth
                token = auth.get('token', '') if auth else ''
                if token.startswith('Bearer '):
                    token = token[7:]
                
                # Verify JWT token
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
                user_id = payload.get('sub')
                user_type = payload.get('user_type')
                
                if not user_id:
                    logger.warning(f"Connection rejected for sid {sid}: No user_id in token")
                    return False
                
                # Handle missing user_type claim with database lookup (Option B)
                if not user_type:
                    logger.warning(f"Missing user_type in token for user {user_id}, performing database lookup")
                    user_type = await self._determine_user_type_from_db(user_id)
                    
                    if not user_type:
                        logger.error(f"Connection rejected for sid {sid}: Could not determine user_type for user {user_id}")
                        return False
                    
                    logger.info(f"Determined user_type '{user_type}' from database for user {user_id}")
                
                # Validate user_type is a known type
                if user_type not in ['student', 'employer', 'admin']:
                    logger.error(f"Connection rejected for sid {sid}: Invalid user_type '{user_type}'")
                    return False
                
                # Store user info in session
                async with self.sio.session(sid) as session:
                    session['user_id'] = user_id
                    session['user_type'] = user_type
                
                # Join user to their personal room
                room_name = f"{user_type}:{user_id}"
                await self.sio.enter_room(sid, room_name)
                
                logger.info(f"Client {sid} connected as {user_type}:{user_id}")
                return True
                
            except jwt.ExpiredSignatureError:
                logger.warning(f"Connection rejected for sid {sid}: Token expired")
                return False
            except jwt.JWTError as e:
                logger.warning(f"Connection rejected for sid {sid}: Invalid token - {str(e)}")
                return False
            except Exception as e:
                logger.error(f"Connection error for sid {sid}: {str(e)}")
                return False
        
        @self.sio.event
        async def disconnect(sid):
            """Handle client disconnection."""
            try:
                async with self.sio.session(sid) as session:
                    user_id = session.get('user_id')
                    user_type = session.get('user_type')
                
                logger.info(f"Client {sid} disconnected ({user_type}:{user_id})")
            except Exception as e:
                logger.error(f"Disconnect error for sid {sid}: {str(e)}")
    
    async def emit_application_status_update(
        self,
        student_id: str,
        application_data: Dict[str, Any]
    ) -> bool:
        """
        Emit application status update event to student.
        
        Args:
            student_id: Student's ID
            application_data: Dict with application_id, job_title, company_name, 
                            old_status, new_status, message
                            
        Returns:
            True if event was emitted successfully
        """
        try:
            room_name = f"student:{student_id}"
            await self.sio.emit(
                'application_status_changed',
                application_data,
                room=room_name
            )
            logger.info(f"Emitted status update to {room_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to emit status update to student {student_id}: {str(e)}")
            return False
    
    async def emit_new_application(
        self,
        employer_id: str,
        application_data: Dict[str, Any]
    ) -> bool:
        """
        Emit new application event to employer.
        
        Args:
            employer_id: Employer's ID
            application_data: Dict with application_id, job_id, student_id,
                            student_name, match_score
                            
        Returns:
            True if event was emitted successfully
        """
        try:
            room_name = f"employer:{employer_id}"
            await self.sio.emit(
                'new_application_received',
                application_data,
                room=room_name
            )
            logger.info(f"Emitted new application to {room_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to emit new application to employer {employer_id}: {str(e)}")
            return False
    
    async def emit_match_score_update(
        self,
        student_id: str,
        job_id: str,
        old_score: float,
        new_score: float
    ) -> bool:
        """
        Emit match score update event to student.
        
        Args:
            student_id: Student's ID
            job_id: Job ID
            old_score: Previous match score
            new_score: Updated match score
            
        Returns:
            True if event was emitted successfully
        """
        try:
            room_name = f"student:{student_id}"
            await self.sio.emit(
                'match_score_updated',
                {
                    'student_id': student_id,
                    'job_id': job_id,
                    'old_score': old_score,
                    'new_score': new_score
                },
                room=room_name
            )
            logger.info(f"Emitted match score update to {room_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to emit match score update to student {student_id}: {str(e)}")
            return False
    
    async def initialize(self):
        """Initialize the Socket.io service (called during app startup)."""
        logger.info("Socket.io service initialized")

