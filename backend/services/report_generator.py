"""
Report Generator Service

Generates PDF and Excel reports from university analytics data.
Uses WeasyPrint for PDF generation and pandas for Excel exports.
"""

from typing import Dict, List
from datetime import datetime
from io import BytesIO
import logging
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    Service for generating professional reports from analytics data.
    
    Supports:
    - PDF reports with charts and tables (using WeasyPrint)
    - Excel reports with multiple sheets (using pandas)
    - Multiple report types: overview, department, at-risk, trends
    """
    
    def __init__(self):
        """Initialize report generator with Jinja2 environment."""
        # Get templates directory
        backend_path = Path(__file__).parent.parent
        templates_path = backend_path / "templates" / "reports"
        
        # Create Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(templates_path)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        logger.info(f"Report templates loaded from: {templates_path}")
    
    async def generate_overview_report_pdf(
        self,
        college_name: str,
        metrics_data: Dict,
        report_date: datetime = None
    ) -> bytes:
        """
        Generate PDF overview report for college.
        
        Args:
            college_name: Name of the college
            metrics_data: Dictionary with overview metrics
            report_date: Date of report generation
            
        Returns:
            PDF file as bytes
        """
        try:
            # Import WeasyPrint (lazy import to avoid dependency issues)
            try:
                from weasyprint import HTML
            except ImportError:
                logger.error("WeasyPrint not installed. Install with: pip install weasyprint")
                raise ImportError("WeasyPrint is required for PDF generation")
            
            # Prepare template data
            template_data = {
                "college_name": college_name,
                "report_date": (report_date or datetime.now()).strftime("%B %d, %Y"),
                "metrics": metrics_data,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Render HTML template
            template = self.jinja_env.get_template("overview.html")
            html_content = template.render(**template_data)
            
            # Convert HTML to PDF
            pdf_bytes = HTML(string=html_content).write_pdf()
            
            logger.info(f"Generated overview PDF report for {college_name}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error generating overview PDF report: {str(e)}")
            raise
    
    async def generate_overview_report_excel(
        self,
        college_name: str,
        metrics_data: Dict
    ) -> bytes:
        """
        Generate Excel overview report for college.
        
        Args:
            college_name: Name of the college
            metrics_data: Dictionary with overview metrics
            
        Returns:
            Excel file as bytes
        """
        try:
            # Import pandas (lazy import)
            try:
                import pandas as pd
            except ImportError:
                logger.error("pandas not installed. Install with: pip install pandas openpyxl")
                raise ImportError("pandas is required for Excel generation")
            
            # Create BytesIO buffer
            buffer = BytesIO()
            
            # Create Excel writer
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                # Summary sheet
                summary_data = {
                    "Metric": [
                        "Total Students",
                        "Placement Rate (%)",
                        "Average CTC (LPA)",
                        "Median CTC (LPA)",
                        "Highest CTC (LPA)",
                        "Total Placements"
                    ],
                    "Value": [
                        metrics_data.get("total_students", 0),
                        metrics_data.get("placement_rate", 0.0),
                        metrics_data.get("average_ctc", 0.0),
                        metrics_data.get("median_ctc", 0.0) or "N/A",
                        metrics_data.get("highest_ctc", 0.0) or "N/A",
                        metrics_data.get("total_placements", 0)
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name="Summary", index=False)
                
                # CRS Distribution sheet
                crs_dist = metrics_data.get("crs_distribution", {})
                crs_df = pd.DataFrame([
                    {"CRS Range": k, "Student Count": v} 
                    for k, v in crs_dist.items()
                ])
                crs_df.to_excel(writer, sheet_name="CRS Distribution", index=False)
                
                # Branch Distribution sheet
                branch_dist = metrics_data.get("branch_distribution", {})
                branch_df = pd.DataFrame([
                    {"Branch": k, "Student Count": v} 
                    for k, v in branch_dist.items()
                ])
                branch_df.to_excel(writer, sheet_name="Branch Distribution", index=False)
            
            # Get buffer value
            buffer.seek(0)
            excel_bytes = buffer.getvalue()
            
            logger.info(f"Generated overview Excel report for {college_name}")
            return excel_bytes
            
        except Exception as e:
            logger.error(f"Error generating overview Excel report: {str(e)}")
            raise
    
    async def generate_at_risk_report_pdf(
        self,
        college_name: str,
        at_risk_students: List[Dict],
        interventions: Dict,
        report_date: datetime = None
    ) -> bytes:
        """
        Generate PDF report for at-risk students with interventions.
        
        Args:
            college_name: Name of the college
            at_risk_students: List of at-risk student data
            interventions: Aggregated intervention recommendations
            report_date: Date of report generation
            
        Returns:
            PDF file as bytes
        """
        try:
            from weasyprint import HTML
            
            # Group students by risk level
            students_by_risk = {
                "critical": [s for s in at_risk_students if s.get("risk_level") == "critical"],
                "high": [s for s in at_risk_students if s.get("risk_level") == "high"],
                "medium": [s for s in at_risk_students if s.get("risk_level") == "medium"]
            }
            
            template_data = {
                "college_name": college_name,
                "report_date": (report_date or datetime.now()).strftime("%B %d, %Y"),
                "total_at_risk": len(at_risk_students),
                "students_by_risk": students_by_risk,
                "interventions": interventions.get("interventions", []),
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Render HTML template
            template = self.jinja_env.get_template("at_risk.html")
            html_content = template.render(**template_data)
            
            # Convert HTML to PDF
            pdf_bytes = HTML(string=html_content).write_pdf()
            
            logger.info(f"Generated at-risk PDF report for {college_name}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error generating at-risk PDF report: {str(e)}")
            raise
    
    async def generate_department_report_pdf(
        self,
        college_name: str,
        department: str,
        dept_metrics: Dict,
        report_date: datetime = None
    ) -> bytes:
        """
        Generate PDF report for specific department.
        
        Args:
            college_name: Name of the college
            department: Department/branch name
            dept_metrics: Department metrics data
            report_date: Date of report generation
            
        Returns:
            PDF file as bytes
        """
        try:
            from weasyprint import HTML
            
            template_data = {
                "college_name": college_name,
                "department": department,
                "report_date": (report_date or datetime.now()).strftime("%B %d, %Y"),
                "metrics": dept_metrics,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Use overview template for now (can create department-specific later)
            template = self.jinja_env.get_template("overview.html")
            html_content = template.render(**template_data)
            
            # Convert HTML to PDF
            pdf_bytes = HTML(string=html_content).write_pdf()
            
            logger.info(f"Generated department PDF report for {department} at {college_name}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error generating department PDF report: {str(e)}")
            raise
    
    async def generate_trends_report_pdf(
        self,
        college_name: str,
        trends_data: Dict,
        report_date: datetime = None
    ) -> bytes:
        """
        Generate PDF report for year-over-year trends.
        
        Args:
            college_name: Name of the college
            trends_data: Year-over-year trends data
            report_date: Date of report generation
            
        Returns:
            PDF file as bytes
        """
        try:
            from weasyprint import HTML
            
            template_data = {
                "college_name": college_name,
                "report_date": (report_date or datetime.now()).strftime("%B %d, %Y"),
                "trends": trends_data,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Use overview template for now
            template = self.jinja_env.get_template("overview.html")
            html_content = template.render(**template_data)
            
            # Convert HTML to PDF
            pdf_bytes = HTML(string=html_content).write_pdf()
            
            logger.info(f"Generated trends PDF report for {college_name}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Error generating trends PDF report: {str(e)}")
            raise
    
    def _format_currency(self, amount: float) -> str:
        """Format amount as Indian Rupees."""
        return f"₹{amount:,.2f} LPA"
    
    def _format_percentage(self, value: float) -> str:
        """Format value as percentage."""
        return f"{value:.1f}%"

