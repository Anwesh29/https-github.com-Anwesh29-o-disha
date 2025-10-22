"""
Email Notification Service using SendGrid for transactional emails.
"""
import logging
from typing import Optional, Dict, Any
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from config import settings

logger = logging.getLogger(__name__)


class EmailNotificationService:
    """Service for sending email notifications using SendGrid."""
    
    def __init__(self):
        """Initialize SendGrid client."""
        self.client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        self.from_email = Email(settings.SENDGRID_FROM_EMAIL, settings.SENDGRID_FROM_NAME)
    
    async def send_application_status_update(
        self,
        student_email: str,
        student_name: str,
        job_title: str,
        company_name: str,
        new_status: str,
        message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send application status update email to student.
        
        Args:
            student_email: Student's email address
            student_name: Student's name
            job_title: Job title
            company_name: Company name
            new_status: New application status
            message: Optional personalized message
            
        Returns:
            Dict with status and message_id or error
        """
        try:
            status_messages = {
                "screening": "Your application is being reviewed by the hiring team.",
                "shortlisted": "Congratulations! You've been shortlisted for the next round.",
                "interviewed": "You have been selected for an interview.",
                "offered": "Congratulations! You have received a job offer.",
                "rejected": "Thank you for your interest. We've decided to move forward with other candidates."
            }
            
            status_message = status_messages.get(new_status, "Your application status has been updated.")
            
            subject = f"Application Status Update: {job_title} at {company_name}"
            
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #2563eb;">Application Status Update</h2>
                        <p>Dear {student_name},</p>
                        <p>{status_message}</p>
                        <div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <p style="margin: 5px 0;"><strong>Job Title:</strong> {job_title}</p>
                            <p style="margin: 5px 0;"><strong>Company:</strong> {company_name}</p>
                            <p style="margin: 5px 0;"><strong>New Status:</strong> {new_status.title()}</p>
                        </div>
                        {f'<p style="background-color: #fef3c7; padding: 10px; border-radius: 5px;">{message}</p>' if message else ''}
                        <a href="{settings.FRONTEND_BASE_URL}/student/applications" 
                           style="display: inline-block; background-color: #2563eb; color: white; padding: 12px 24px; 
                                  text-decoration: none; border-radius: 5px; margin: 20px 0;">
                            View Application
                        </a>
                        <hr style="margin-top: 30px; border: none; border-top: 1px solid #e5e7eb;">
                        <p style="font-size: 12px; color: #6b7280;">
                            This is an automated notification from O-Disha Platform. 
                            <a href="#" style="color: #2563eb;">Unsubscribe</a>
                        </p>
                    </div>
                </body>
            </html>
            """
            
            mail = Mail(
                from_email=self.from_email,
                to_emails=To(student_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.client.send(mail)
            logger.info(f"Status update email sent to {student_email}: {response.status_code}")
            
            return {
                "success": True,
                "status_code": response.status_code,
                "message_id": response.headers.get("X-Message-Id")
            }
            
        except Exception as e:
            logger.error(f"Failed to send status update email to {student_email}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_new_application_notification(
        self,
        employer_email: str,
        employer_name: str,
        student_name: str,
        job_title: str,
        match_score: float,
        application_id: str
    ) -> Dict[str, Any]:
        """
        Send new application notification to employer.
        
        Args:
            employer_email: Employer's email address
            employer_name: Employer's name
            student_name: Student's name
            job_title: Job title
            match_score: Match score percentage
            application_id: Application ID
            
        Returns:
            Dict with status and message_id or error
        """
        try:
            subject = f"New Application: {student_name} for {job_title}"
            
            match_badge_color = "#10b981" if match_score >= 80 else "#f59e0b" if match_score >= 60 else "#ef4444"
            
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #2563eb;">New Application Received</h2>
                        <p>Dear {employer_name},</p>
                        <p>You have received a new application for <strong>{job_title}</strong>.</p>
                        <div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <p style="margin: 5px 0;"><strong>Candidate:</strong> {student_name}</p>
                            <p style="margin: 5px 0;">
                                <strong>Match Score:</strong> 
                                <span style="background-color: {match_badge_color}; color: white; padding: 3px 8px; 
                                             border-radius: 3px; font-weight: bold;">
                                    {match_score:.1f}%
                                </span>
                            </p>
                        </div>
                        <a href="{settings.FRONTEND_BASE_URL}/employer/applications/{application_id}" 
                           style="display: inline-block; background-color: #2563eb; color: white; padding: 12px 24px; 
                                  text-decoration: none; border-radius: 5px; margin: 20px 0;">
                            View Candidate
                        </a>
                        <hr style="margin-top: 30px; border: none; border-top: 1px solid #e5e7eb;">
                        <p style="font-size: 12px; color: #6b7280;">
                            This is an automated notification from O-Disha Platform.
                        </p>
                    </div>
                </body>
            </html>
            """
            
            mail = Mail(
                from_email=self.from_email,
                to_emails=To(employer_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.client.send(mail)
            logger.info(f"New application email sent to {employer_email}: {response.status_code}")
            
            return {
                "success": True,
                "status_code": response.status_code,
                "message_id": response.headers.get("X-Message-Id")
            }
            
        except Exception as e:
            logger.error(f"Failed to send new application email to {employer_email}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_interview_invitation(
        self,
        student_email: str,
        student_name: str,
        job_title: str,
        company_name: str,
        interview_details: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send interview invitation email to student.
        
        Args:
            student_email: Student's email address
            student_name: Student's name
            job_title: Job title
            company_name: Company name
            interview_details: Dict with date, time, location/link, notes
            
        Returns:
            Dict with status and message_id or error
        """
        try:
            subject = f"Interview Invitation: {job_title} at {company_name}"
            
            interview_date = interview_details.get("date", "TBD")
            interview_time = interview_details.get("time", "TBD")
            interview_location = interview_details.get("location", "TBD")
            interview_notes = interview_details.get("notes", "")
            
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #2563eb;">Interview Invitation</h2>
                        <p>Dear {student_name},</p>
                        <p>Congratulations! You have been invited for an interview.</p>
                        <div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <p style="margin: 5px 0;"><strong>Job Title:</strong> {job_title}</p>
                            <p style="margin: 5px 0;"><strong>Company:</strong> {company_name}</p>
                            <p style="margin: 5px 0;"><strong>Date:</strong> {interview_date}</p>
                            <p style="margin: 5px 0;"><strong>Time:</strong> {interview_time}</p>
                            <p style="margin: 5px 0;"><strong>Location:</strong> {interview_location}</p>
                        </div>
                        {f'<div style="background-color: #dbeafe; padding: 10px; border-radius: 5px; margin: 20px 0;"><p><strong>Additional Notes:</strong></p><p>{interview_notes}</p></div>' if interview_notes else ''}
                        <a href="{settings.FRONTEND_BASE_URL}/student/applications" 
                           style="display: inline-block; background-color: #2563eb; color: white; padding: 12px 24px; 
                                  text-decoration: none; border-radius: 5px; margin: 20px 0;">
                            View Details
                        </a>
                        <hr style="margin-top: 30px; border: none; border-top: 1px solid #e5e7eb;">
                        <p style="font-size: 12px; color: #6b7280;">
                            This is an automated notification from O-Disha Platform.
                        </p>
                    </div>
                </body>
            </html>
            """
            
            mail = Mail(
                from_email=self.from_email,
                to_emails=To(student_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.client.send(mail)
            logger.info(f"Interview invitation sent to {student_email}: {response.status_code}")
            
            return {
                "success": True,
                "status_code": response.status_code,
                "message_id": response.headers.get("X-Message-Id")
            }
            
        except Exception as e:
            logger.error(f"Failed to send interview invitation to {student_email}: {str(e)}")
            return {"success": False, "error": str(e)}

