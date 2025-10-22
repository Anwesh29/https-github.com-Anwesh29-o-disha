"""
Celery tasks for async email sending to avoid blocking API responses.
"""
import logging
from typing import List, Dict, Any
from celery_app import celery_app
from services.email_notification_service import EmailNotificationService
from database import AsyncSessionLocal
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models import Application, Job, Student, Employer
import asyncio

logger = logging.getLogger(__name__)


@celery_app.task(name='tasks.send_email', bind=True, max_retries=3)
def send_email_task(self, to_email: str, subject: str, html_content: str, template_data: dict = None):
    """
    Send email asynchronously with retry logic.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_content: HTML email content
        template_data: Optional template data for dynamic emails
        
    Returns:
        Dict with status and message_id
    """
    try:
        email_service = EmailNotificationService()
        
        # SendGrid API call (synchronous)
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Email, To, Content
        from config import settings
        
        mail = Mail(
            from_email=Email(settings.SENDGRID_FROM_EMAIL, settings.SENDGRID_FROM_NAME),
            to_emails=To(to_email),
            subject=subject,
            html_content=Content("text/html", html_content)
        )
        
        client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = client.send(mail)
        
        logger.info(f"Email sent to {to_email}: {response.status_code}")
        
        return {
            "success": True,
            "status_code": response.status_code,
            "message_id": response.headers.get("X-Message-Id")
        }
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        # Retry with exponential backoff
        try:
            raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))
        except self.MaxRetriesExceededError:
            return {"success": False, "error": str(e)}


@celery_app.task(name='tasks.send_bulk_emails', bind=True)
def send_bulk_emails_task(self, email_list: List[dict]):
    """
    Send multiple emails in batch (for university interventions in future phase).
    
    Args:
        email_list: List of dicts with to_email, subject, html_content
        
    Returns:
        Summary with success/failure counts
    """
    success_count = 0
    failure_count = 0
    
    for email_data in email_list:
        try:
            result = send_email_task.apply_async(
                args=[email_data['to_email'], email_data['subject'], email_data['html_content']]
            )
            success_count += 1
        except Exception as e:
            logger.error(f"Failed to enqueue email to {email_data.get('to_email')}: {str(e)}")
            failure_count += 1
    
    return {
        "total": len(email_list),
        "success": success_count,
        "failure": failure_count
    }


@celery_app.task(name='tasks.send_application_notification', bind=True)
def send_application_notification_task(self, application_id: str, notification_type: str):
    """
    Send application-related notifications (status update, new application, interview invite).
    
    Args:
        application_id: Application ID
        notification_type: Type of notification ('status_update', 'new_application', 'interview_invite')
        
    Returns:
        Status dict
    """
    try:
        # Use asyncio to run async database queries
        async def send_notification():
            async with AsyncSessionLocal() as db:
                # Load application with relationships
                result = await db.execute(
                    select(Application)
                    .options(
                        selectinload(Application.student),
                        selectinload(Application.job).selectinload(Job.employer)
                    )
                    .where(Application.id == application_id)
                )
                application = result.scalar_one_or_none()
                
                if not application:
                    logger.error(f"Application {application_id} not found")
                    return {"success": False, "error": "Application not found"}
                
                email_service = EmailNotificationService()
                
                if notification_type == 'status_update':
                    result = await email_service.send_application_status_update(
                        student_email=application.student.email,
                        student_name=f"{application.student.first_name} {application.student.last_name}",
                        job_title=application.job.title,
                        company_name=application.job.employer.company_name,
                        new_status=application.status,
                        message=None
                    )
                elif notification_type == 'new_application':
                    result = await email_service.send_new_application_notification(
                        employer_email=application.job.employer.email,
                        employer_name=application.job.employer.company_name,
                        student_name=f"{application.student.first_name} {application.student.last_name}",
                        job_title=application.job.title,
                        match_score=application.match_score or 0.0,
                        application_id=application.id
                    )
                else:
                    logger.error(f"Unknown notification type: {notification_type}")
                    return {"success": False, "error": "Unknown notification type"}
                
                return result
        
        # Run async function in event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(send_notification())
        loop.close()
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to send application notification: {str(e)}")
        try:
            raise self.retry(exc=e, countdown=60)
        except self.MaxRetriesExceededError:
            return {"success": False, "error": str(e)}


@celery_app.task(name='tasks.send_interview_invitation', bind=True)
def send_interview_invitation_task(self, application_id: str, interview_details: Dict[str, Any]):
    """
    Send interview invitation email to student.
    
    Args:
        application_id: Application ID
        interview_details: Dict with date, time, location, notes
        
    Returns:
        Status dict
    """
    try:
        async def send_invitation():
            async with AsyncSessionLocal() as db:
                # Load application with relationships
                result = await db.execute(
                    select(Application)
                    .options(
                        selectinload(Application.student),
                        selectinload(Application.job).selectinload(Job.employer)
                    )
                    .where(Application.id == application_id)
                )
                application = result.scalar_one_or_none()
                
                if not application:
                    logger.error(f"Application {application_id} not found")
                    return {"success": False, "error": "Application not found"}
                
                email_service = EmailNotificationService()
                
                result = await email_service.send_interview_invitation(
                    student_email=application.student.email,
                    student_name=f"{application.student.first_name} {application.student.last_name}",
                    job_title=application.job.title,
                    company_name=application.job.employer.company_name,
                    interview_details=interview_details
                )
                
                return result
        
        # Run async function in event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(send_invitation())
        loop.close()
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to send interview invitation: {str(e)}")
        try:
            raise self.retry(exc=e, countdown=60)
        except self.MaxRetriesExceededError:
            return {"success": False, "error": str(e)}
