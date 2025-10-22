"""
Analytics Service for tracking application funnel metrics and user events.
"""
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from models.analytics_event import AnalyticsEvent
from database import AsyncSessionLocal

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for tracking user events and application funnel metrics."""
    
    async def track_event(
        self,
        user_id: Optional[str],
        user_type: str,
        event_type: str,
        event_data: Dict[str, Any],
        session_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> bool:
        """
        Track a user event to the analytics_events table.
        
        Args:
            user_id: User ID (student_id, employer_id, or None for anonymous)
            user_type: Type of user ('student', 'employer', 'university', 'anonymous')
            event_type: Type of event (e.g., 'job_viewed', 'application_submitted')
            event_data: Additional event metadata as JSON
            session_id: Browser session identifier
            ip_address: User's IP address
            user_agent: Browser/device information
            
        Returns:
            True if event was tracked successfully
        """
        try:
            async with AsyncSessionLocal() as db:
                event = AnalyticsEvent(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    user_type=user_type,
                    event_type=event_type,
                    event_data=event_data,
                    session_id=session_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    created_at=datetime.utcnow()
                )
                
                db.add(event)
                await db.commit()
                
                logger.info(f"Tracked event: {event_type} for user {user_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to track event {event_type}: {str(e)}")
            return False
    
    async def track_job_view(
        self,
        student_id: Optional[str],
        job_id: str,
        session_id: Optional[str] = None
    ) -> bool:
        """Track when a student views a job posting."""
        return await self.track_event(
            user_id=student_id,
            user_type='student' if student_id else 'anonymous',
            event_type='job_viewed',
            event_data={'job_id': job_id},
            session_id=session_id
        )
    
    async def track_application_started(
        self,
        student_id: str,
        job_id: str
    ) -> bool:
        """Track when a student clicks 'Apply Now'."""
        return await self.track_event(
            user_id=student_id,
            user_type='student',
            event_type='application_started',
            event_data={'job_id': job_id}
        )
    
    async def track_cover_letter_generated(
        self,
        student_id: str,
        job_id: str,
        used_ai: bool = True
    ) -> bool:
        """Track when a student generates a cover letter."""
        return await self.track_event(
            user_id=student_id,
            user_type='student',
            event_type='cover_letter_generated',
            event_data={'job_id': job_id, 'used_ai': used_ai}
        )
    
    async def track_application_submitted(
        self,
        student_id: str,
        job_id: str,
        match_score: float
    ) -> bool:
        """Track when a student successfully submits an application."""
        return await self.track_event(
            user_id=student_id,
            user_type='student',
            event_type='application_submitted',
            event_data={'job_id': job_id, 'match_score': match_score}
        )
    
    async def track_status_change(
        self,
        application_id: str,
        old_status: str,
        new_status: str,
        changed_by: str,
        job_id: Optional[str] = None
    ) -> bool:
        """Track when an application status changes."""
        return await self.track_event(
            user_id=changed_by,
            user_type='employer',
            event_type='status_changed',
            event_data={
                'application_id': application_id,
                'job_id': job_id,
                'old_status': old_status,
                'new_status': new_status
            }
        )
    
    async def track_content_view(
        self,
        student_id: str,
        content_id: str,
        session_id: Optional[str] = None
    ) -> bool:
        """
        Track content view event.
        
        Args:
            student_id: Student viewing content
            content_id: Content being viewed
            session_id: Optional session identifier
            
        Returns:
            True if tracked successfully
        """
        return await self.track_event(
            user_id=student_id,
            user_type='student',
            event_type='content_viewed',
            event_data={'content_id': content_id, 'session_id': session_id}
        )
    
    async def track_content_engagement(
        self,
        student_id: str,
        content_id: str,
        engagement_type: str
    ) -> bool:
        """
        Track content engagement event (like, save, share).
        
        Args:
            student_id: Student engaging with content
            content_id: Content being engaged with
            engagement_type: Type of engagement (like, save, share)
            
        Returns:
            True if tracked successfully
        """
        return await self.track_event(
            user_id=student_id,
            user_type='student',
            event_type='content_engaged',
            event_data={
                'content_id': content_id,
                'engagement_type': engagement_type
            }
        )
    
    async def get_content_engagement_metrics(
        self,
        content_id: str,
        db: AsyncSession
    ) -> Dict:
        """
        Get engagement metrics for specific content.
        
        Args:
            content_id: Content ID to analyze
            db: Database session
            
        Returns:
            Dict with engagement metrics
        """
        # Query analytics events for this content
        stmt = select(AnalyticsEvent).where(
            and_(
                AnalyticsEvent.event_data['content_id'].astext == content_id,
                or_(
                    AnalyticsEvent.event_type == 'content_viewed',
                    AnalyticsEvent.event_type == 'content_engaged'
                )
            )
        )
        result = await db.execute(stmt)
        events = result.scalars().all()
        
        # Calculate metrics
        views = sum(1 for e in events if e.event_type == 'content_viewed')
        likes = sum(1 for e in events if e.event_type == 'content_engaged' and e.event_data.get('engagement_type') == 'like')
        saves = sum(1 for e in events if e.event_type == 'content_engaged' and e.event_data.get('engagement_type') == 'save')
        shares = sum(1 for e in events if e.event_type == 'content_engaged' and e.event_data.get('engagement_type') == 'share')
        
        total_engagements = likes + saves + shares
        engagement_rate = (total_engagements / views * 100) if views > 0 else 0
        
        return {
            'content_id': content_id,
            'views': views,
            'likes': likes,
            'saves': saves,
            'shares': shares,
            'total_engagements': total_engagements,
            'engagement_rate': round(engagement_rate, 2)
        }
    
    async def get_application_funnel(
        self,
        job_id: str,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Calculate application funnel metrics for a specific job.
        
        Args:
            job_id: Job ID to analyze
            db: Database session
            
        Returns:
            Dict with funnel metrics and conversion rates
        """
        try:
            # Count events by type for this job
            funnel_stages = {
                'views': 0,
                'started': 0,
                'cover_letters_generated': 0,
                'submitted': 0
            }
            
            # Query job_viewed events
            result = await db.execute(
                select(func.count(AnalyticsEvent.id))
                .where(AnalyticsEvent.event_type == 'job_viewed')
                .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
            )
            funnel_stages['views'] = result.scalar() or 0
            
            # Query application_started events
            result = await db.execute(
                select(func.count(AnalyticsEvent.id))
                .where(AnalyticsEvent.event_type == 'application_started')
                .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
            )
            funnel_stages['started'] = result.scalar() or 0
            
            # Query cover_letter_generated events
            result = await db.execute(
                select(func.count(AnalyticsEvent.id))
                .where(AnalyticsEvent.event_type == 'cover_letter_generated')
                .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
            )
            funnel_stages['cover_letters_generated'] = result.scalar() or 0
            
            # Query application_submitted events
            result = await db.execute(
                select(func.count(AnalyticsEvent.id))
                .where(AnalyticsEvent.event_type == 'application_submitted')
                .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
            )
            funnel_stages['submitted'] = result.scalar() or 0
            
            # Calculate conversion rates
            conversion_rates = {}
            if funnel_stages['views'] > 0:
                conversion_rates['view_to_start'] = (funnel_stages['started'] / funnel_stages['views']) * 100
                conversion_rates['view_to_submit'] = (funnel_stages['submitted'] / funnel_stages['views']) * 100
            
            if funnel_stages['started'] > 0:
                conversion_rates['start_to_submit'] = (funnel_stages['submitted'] / funnel_stages['started']) * 100
            
            return {
                'job_id': job_id,
                'funnel_stages': funnel_stages,
                'conversion_rates': conversion_rates
            }
            
        except Exception as e:
            logger.error(f"Failed to get application funnel for job {job_id}: {str(e)}")
            return {
                'job_id': job_id,
                'funnel_stages': {},
                'conversion_rates': {},
                'error': str(e)
            }
    
    async def get_student_engagement_metrics(
        self,
        student_id: str,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Get engagement metrics for a specific student.
        
        Args:
            student_id: Student ID
            db: Database session
            
        Returns:
            Dict with student engagement metrics
        """
        try:
            # Count events by type
            result = await db.execute(
                select(
                    AnalyticsEvent.event_type,
                    func.count(AnalyticsEvent.id).label('count')
                )
                .where(AnalyticsEvent.user_id == student_id)
                .group_by(AnalyticsEvent.event_type)
            )
            
            events_by_type = {row.event_type: row.count for row in result}
            
            return {
                'student_id': student_id,
                'events_by_type': events_by_type,
                'total_events': sum(events_by_type.values())
            }
            
        except Exception as e:
            logger.error(f"Failed to get engagement metrics for student {student_id}: {str(e)}")
            return {
                'student_id': student_id,
                'events_by_type': {},
                'total_events': 0,
                'error': str(e)
            }
    
    # ============================================================================
    # AUDIT LOGGING METHODS (Security & Compliance)
    # ============================================================================
    
    async def log_authentication_event(
        self,
        user_id: Optional[str],
        user_type: str,
        action: str,
        success: bool,
        ip_address: str,
        user_agent: Optional[str] = None
    ) -> bool:
        """
        Log authentication events for security monitoring.
        
        Args:
            user_id: User ID (None for failed logins)
            user_type: Type of user ('student', 'employer', 'university_admin')
            action: Authentication action ('login', 'logout', 'failed_login', 'password_change', 'token_refresh')
            success: Whether action was successful
            ip_address: User's IP address
            user_agent: Browser/device information
            
        Returns:
            True if logged successfully
        """
        return await self.track_event(
            user_id=user_id or 'anonymous',
            user_type=user_type,
            event_type=f'auth_{action}',
            event_data={
                'action': action,
                'success': success,
                'ip_address': ip_address
            },
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    async def log_profile_change(
        self,
        user_id: str,
        user_type: str,
        field_changed: str,
        old_value: Any,
        new_value: Any,
        ip_address: str
    ) -> bool:
        """
        Log profile changes for audit trail.
        
        Args:
            user_id: User ID
            user_type: Type of user
            field_changed: Field that was changed
            old_value: Previous value
            new_value: New value
            ip_address: User's IP address
            
        Returns:
            True if logged successfully
        """
        # Sanitize sensitive fields (don't log actual values)
        sensitive_fields = ['password', 'password_hash', 'token']
        if field_changed.lower() in sensitive_fields:
            old_value = '[REDACTED]'
            new_value = '[REDACTED]'
        
        return await self.track_event(
            user_id=user_id,
            user_type=user_type,
            event_type='profile_changed',
            event_data={
                'field_changed': field_changed,
                'old_value': str(old_value)[:500] if old_value else None,  # Limit length
                'new_value': str(new_value)[:500] if new_value else None,
                'ip_address': ip_address
            },
            ip_address=ip_address
        )
    
    async def log_admin_action(
        self,
        admin_id: str,
        action_type: str,
        target_entity: str,
        target_id: str,
        details: Dict[str, Any],
        ip_address: str
    ) -> bool:
        """
        Log admin actions for accountability.
        
        Args:
            admin_id: Admin user ID
            action_type: Type of action ('user_create', 'user_delete', 'content_publish', 'report_generate', 'intervention_assign')
            target_entity: Entity being acted upon ('student', 'employer', 'content', 'job')
            target_id: ID of target entity
            details: Additional action details
            ip_address: Admin's IP address
            
        Returns:
            True if logged successfully
        """
        return await self.track_event(
            user_id=admin_id,
            user_type='university_admin',
            event_type=f'admin_{action_type}',
            event_data={
                'action_type': action_type,
                'target_entity': target_entity,
                'target_id': target_id,
                'details': details,
                'ip_address': ip_address
            },
            ip_address=ip_address
        )
    
    async def log_data_export(
        self,
        user_id: str,
        export_type: str,
        record_count: int,
        ip_address: str
    ) -> bool:
        """
        Log GDPR data exports for compliance.
        
        Args:
            user_id: User ID
            export_type: Type of export ('full_export', 'partial_export')
            record_count: Number of records exported
            ip_address: User's IP address
            
        Returns:
            True if logged successfully
        """
        return await self.track_event(
            user_id=user_id,
            user_type='gdpr',
            event_type='data_export',
            event_data={
                'export_type': export_type,
                'record_count': record_count,
                'ip_address': ip_address,
                'timestamp': datetime.utcnow().isoformat()
            },
            ip_address=ip_address
        )
    
    async def log_data_deletion(
        self,
        user_id: str,
        deletion_type: str,
        record_count: int,
        ip_address: str
    ) -> bool:
        """
        Log GDPR data deletions for compliance.
        
        Args:
            user_id: User ID
            deletion_type: Type of deletion ('soft', 'hard')
            record_count: Number of records deleted
            ip_address: User's IP address
            
        Returns:
            True if logged successfully
        """
        return await self.track_event(
            user_id=user_id,
            user_type='gdpr',
            event_type='data_deletion',
            event_data={
                'deletion_type': deletion_type,
                'record_count': record_count,
                'ip_address': ip_address,
                'timestamp': datetime.utcnow().isoformat()
            },
            ip_address=ip_address
        )
    
    async def log_rate_limit_violation(
        self,
        user_id: str,
        ip_address: str,
        limit_type: str
    ) -> bool:
        """
        Log rate limit violations for security monitoring.
        
        Args:
            user_id: User ID (or 'anonymous')
            ip_address: User's IP address
            limit_type: Type of limit violated ('user_minute', 'ip_hourly')
            
        Returns:
            True if logged successfully
        """
        return await self.track_event(
            user_id=user_id,
            user_type='security',
            event_type='rate_limit_violation',
            event_data={
                'ip_address': ip_address,
                'limit_type': limit_type,
                'timestamp': datetime.utcnow().isoformat()
            },
            ip_address=ip_address
        )
    
    async def get_audit_trail(
        self,
        user_id: str,
        event_types: List[str],
        start_date: datetime,
        end_date: datetime,
        db: AsyncSession
    ) -> List[Dict]:
        """
        Query audit trail for compliance reporting and investigations.
        
        Args:
            user_id: User ID to filter by
            event_types: List of event types to include
            start_date: Start date for query
            end_date: End date for query
            db: Database session
            
        Returns:
            List of audit events
        """
        try:
            # Build query
            stmt = (
                select(AnalyticsEvent)
                .where(AnalyticsEvent.user_id == user_id)
                .where(AnalyticsEvent.event_type.in_(event_types))
                .where(AnalyticsEvent.created_at >= start_date)
                .where(AnalyticsEvent.created_at <= end_date)
                .order_by(AnalyticsEvent.created_at.desc())
            )
            
            result = await db.execute(stmt)
            events = result.scalars().all()
            
            # Convert to dict
            audit_trail = [
                {
                    'id': event.id,
                    'user_id': event.user_id,
                    'user_type': event.user_type,
                    'event_type': event.event_type,
                    'event_data': event.event_data,
                    'ip_address': event.ip_address,
                    'user_agent': event.user_agent,
                    'created_at': event.created_at.isoformat() if event.created_at else None
                }
                for event in events
            ]
            
            return audit_trail
            
        except Exception as e:
            logger.error(f"Failed to get audit trail for user {user_id}: {str(e)}")
            return []

