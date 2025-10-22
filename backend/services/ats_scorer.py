"""
ATS (Applicant Tracking System) Scorer for analyzing resume compatibility.
"""

import re
import logging
from typing import List, Dict, Tuple, Optional
import io

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


logger = logging.getLogger(__name__)


class ATSScorer:
    """
    Service for calculating ATS (Applicant Tracking System) compatibility scores.
    
    Analyzes resumes across 4 components:
    - Format (35%): File type, text-based, no problematic elements
    - Keywords (30%): Skill coverage, relevance, natural usage
    - Structure (25%): Standard sections, reverse chronological order
    - Readability (10%): Length, clarity, action verbs
    
    Returns overall score (0-100) with detailed breakdown and recommendations.
    """
    
    # Component weights
    FORMAT_WEIGHT = 0.35
    KEYWORD_WEIGHT = 0.30
    STRUCTURE_WEIGHT = 0.25
    READABILITY_WEIGHT = 0.10
    
    # Standard resume sections
    STANDARD_SECTIONS = [
        'contact', 'summary', 'objective', 'experience', 'work history',
        'education', 'skills', 'certifications', 'projects'
    ]
    
    # Strong action verbs
    ACTION_VERBS = [
        'achieved', 'developed', 'implemented', 'led', 'managed', 'designed',
        'created', 'improved', 'increased', 'reduced', 'optimized', 'launched',
        'built', 'delivered', 'executed', 'initiated', 'established', 'directed'
    ]
    
    def calculate_ats_score(
        self,
        resume_text: str,
        file_content: bytes,
        file_type: str,
        target_job_skills: Optional[List[str]] = None
    ) -> Dict:
        """
        Calculate overall ATS compatibility score.
        
        Args:
            resume_text: Extracted resume text
            file_content: Binary file content
            file_type: File MIME type or extension
            target_job_skills: Optional list of target job skills for keyword matching
            
        Returns:
            dict: {
                overall_score: int (0-100),
                component_scores: dict,
                issues: List[str],
                recommendations: List[str],
                grade: str
            }
        """
        logger.info("Calculating ATS compatibility score")
        
        # Calculate each component
        format_score, format_details = self._analyze_format(file_content, file_type)
        keyword_score, keyword_details = self._analyze_keywords(resume_text, target_job_skills)
        structure_score, structure_details = self._analyze_structure(resume_text)
        readability_score, readability_details = self._analyze_readability(resume_text)
        
        # Calculate weighted overall score
        overall_score = int(
            format_score * self.FORMAT_WEIGHT +
            keyword_score * self.KEYWORD_WEIGHT +
            structure_score * self.STRUCTURE_WEIGHT +
            readability_score * self.READABILITY_WEIGHT
        )
        
        # Determine grade
        if overall_score >= 90:
            grade = "Excellent"
        elif overall_score >= 75:
            grade = "Good"
        elif overall_score >= 60:
            grade = "Fair"
        else:
            grade = "Needs Improvement"
        
        # Collect all issues and recommendations
        all_issues = (
            format_details.get('issues', []) +
            keyword_details.get('issues', []) +
            structure_details.get('issues', []) +
            readability_details.get('issues', [])
        )
        
        # Generate recommendations
        recommendations = self.generate_recommendations({
            'format': format_details,
            'keywords': keyword_details,
            'structure': structure_details,
            'readability': readability_details
        })
        
        # Build response with standardized structure
        return {
            'overall_score': overall_score,
            'grade': grade,
            # New standardized structure for frontend compatibility
            'format_score': {
                'component_name': 'format',
                'score': format_score,
                'weight': self.FORMAT_WEIGHT,
                'issues': format_details.get('issues', []),
                'recommendations': []  # Will be populated from general recommendations
            },
            'keyword_score': {
                'component_name': 'keywords',
                'score': keyword_score,
                'weight': self.KEYWORD_WEIGHT,
                'issues': keyword_details.get('issues', []),
                'recommendations': []
            },
            'structure_score': {
                'component_name': 'structure',
                'score': structure_score,
                'weight': self.STRUCTURE_WEIGHT,
                'issues': structure_details.get('issues', []),
                'recommendations': []
            },
            'readability_score': {
                'component_name': 'readability',
                'score': readability_score,
                'weight': self.READABILITY_WEIGHT,
                'issues': readability_details.get('issues', []),
                'recommendations': []
            },
            'top_issues': all_issues[:10],  # Top 10 issues
            'top_recommendations': recommendations[:10],  # Top 10 recommendations
            # Keep legacy structure for backward compatibility with tests
            'breakdown': {
                'format_score': format_score,
                'keyword_score': keyword_score,
                'structure_score': structure_score,
                'readability_score': readability_score,
            },
            'component_scores': {
                'format': {
                    'score': format_score,
                    'weight': self.FORMAT_WEIGHT,
                    'details': format_details
                },
                'keywords': {
                    'score': keyword_score,
                    'weight': self.KEYWORD_WEIGHT,
                    'details': keyword_details
                },
                'structure': {
                    'score': structure_score,
                    'weight': self.STRUCTURE_WEIGHT,
                    'details': structure_details
                },
                'readability': {
                    'score': readability_score,
                    'weight': self.READABILITY_WEIGHT,
                    'details': readability_details
                }
            },
            'issues': all_issues[:10],
            'recommendations': recommendations[:10]
        }
    
    def _analyze_format(self, file_content: bytes, file_type: str) -> Tuple[float, Dict]:
        """
        Analyze resume file format for ATS compatibility.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        issues = []
        details = {}
        
        # Normalize file type
        file_type_lower = file_type.lower()
        
        # Check file type compatibility
        if 'pdf' in file_type_lower:
            details['file_type'] = 'pdf'
            # Check if PDF is text-based (not scanned image)
            if PDF_AVAILABLE:
                try:
                    pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
                    if len(pdf_reader.pages) > 0:
                        first_page_text = pdf_reader.pages[0].extract_text()
                        if len(first_page_text.strip()) < 50:
                            score -= 30
                            issues.append("PDF appears to be a scanned image, not text-based")
                            details['is_text_based'] = False
                        else:
                            details['is_text_based'] = True
                except Exception as e:
                    logger.warning(f"Could not analyze PDF: {e}")
                    score -= 10
                    issues.append("Could not verify if PDF is text-based")
        elif 'docx' in file_type_lower or 'word' in file_type_lower:
            details['file_type'] = 'docx'
            # DOCX is generally ATS-friendly
        elif 'doc' in file_type_lower:
            details['file_type'] = 'doc'
            score -= 10
            issues.append("Old .doc format - consider using .docx or PDF")
        else:
            details['file_type'] = 'other'
            score -= 50
            issues.append("File format may not be ATS-compatible (use PDF or DOCX)")
        
        # Check for problematic elements (based on text analysis heuristics)
        # Note: Full layout analysis would require more complex PDF parsing
        
        details['issues'] = issues
        return max(0, score), details
    
    def _analyze_keywords(
        self,
        resume_text: str,
        target_job_skills: Optional[List[str]] = None
    ) -> Tuple[float, Dict]:
        """
        Analyze keyword usage and relevance.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        issues = []
        details = {}
        
        text_lower = resume_text.lower()
        
        # Extract keywords (skills, technologies, tools)
        # This is a simplified version - could be enhanced with NLP
        words = re.findall(r'\b[a-z]{3,}\b', text_lower)
        word_count = len(words)
        
        if target_job_skills:
            # Calculate match with target job skills
            matched_skills = []
            missing_skills = []
            
            for skill in target_job_skills:
                if skill.lower() in text_lower:
                    matched_skills.append(skill)
                else:
                    missing_skills.append(skill)
            
            match_percentage = (len(matched_skills) / len(target_job_skills) * 100) if target_job_skills else 0
            score = match_percentage
            
            details['matched_skills'] = matched_skills
            details['missing_skills'] = missing_skills[:5]  # Top 5 missing
            details['match_percentage'] = match_percentage
            
            if match_percentage < 50:
                issues.append(f"Only {match_percentage:.0f}% of target job skills found in resume")
            if missing_skills:
                issues.append(f"Missing key skills: {', '.join(missing_skills[:3])}")
        else:
            # General keyword density check
            keyword_density = len(set(words)) / len(words) if words else 0
            details['keyword_density'] = keyword_density
            
            if keyword_density < 0.3:
                score -= 20
                issues.append("Low keyword diversity - resume may be too repetitive")
            elif keyword_density > 0.8:
                score -= 15
                issues.append("Very high keyword density - may appear as keyword stuffing")
        
        # Check for acronym + full form pairs (good practice)
        acronym_patterns = re.findall(r'\b([A-Z]{2,})\s*\(([^)]+)\)', resume_text)
        details['acronym_pairs'] = len(acronym_patterns)
        if acronym_patterns:
            score = min(100, score + 5)  # Bonus for using acronyms properly
        
        details['issues'] = issues
        return max(0, score), details
    
    def _analyze_structure(self, resume_text: str) -> Tuple[float, Dict]:
        """
        Analyze resume structure and section organization.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 0
        issues = []
        details = {}
        
        text_lower = resume_text.lower()
        
        # Detect sections
        sections_found = []
        for section in self.STANDARD_SECTIONS:
            # Look for section headers (usually followed by colon or newline)
            pattern = rf'\b{re.escape(section)}\b\s*[:|\n]'
            if re.search(pattern, text_lower):
                sections_found.append(section)
        
        details['sections_found'] = sections_found
        
        # Score based on sections
        required_sections = ['experience', 'education', 'skills']
        optional_sections = ['summary', 'projects', 'certifications']
        
        # Points for required sections
        for section in required_sections:
            if any(s in sections_found for s in [section, section.replace(' ', '')]):
                score += 25  # 75 points total for required sections
            else:
                issues.append(f"Missing required section: {section.title()}")
        
        # Points for optional sections
        for section in optional_sections:
            if any(s in sections_found for s in [section, section.replace(' ', '')]):
                score += 8  # Up to 24 points for optional sections
        
        # Check for consistent date formatting
        date_formats = re.findall(r'\b\d{1,2}/\d{4}\b|\b\d{4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b', resume_text, re.IGNORECASE)
        if date_formats:
            details['date_formats_count'] = len(date_formats)
            # Check consistency - all should be similar format
        else:
            if 'experience' in sections_found:
                issues.append("No clear date formatting found in experience section")
                score -= 10
        
        # Check for bullet points (good for readability and parsing)
        bullet_points = re.findall(r'^[\s]*[•\-\*]\s', resume_text, re.MULTILINE)
        details['bullet_points'] = len(bullet_points)
        if len(bullet_points) < 3 and 'experience' in sections_found:
            issues.append("Few or no bullet points found - use bullets for experience items")
            score -= 10
        
        details['issues'] = issues
        return min(100, max(0, score)), details
    
    def _analyze_readability(self, resume_text: str) -> Tuple[float, Dict]:
        """
        Analyze resume readability and clarity.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        issues = []
        details = {}
        
        # Word count analysis
        words = re.findall(r'\b\w+\b', resume_text)
        word_count = len(words)
        details['word_count'] = word_count
        
        # Ideal resume length: 300-800 words (1-2 pages)
        if word_count < 200:
            score -= 30
            issues.append("Resume is too short - add more detail about experience and skills")
        elif word_count > 1000:
            score -= 20
            issues.append("Resume is too long - aim for 1-2 pages (300-800 words)")
        
        # Count action verbs
        text_lower = resume_text.lower()
        action_verbs_found = [verb for verb in self.ACTION_VERBS if f' {verb}' in text_lower]
        details['action_verbs_count'] = len(action_verbs_found)
        details['action_verbs_found'] = action_verbs_found[:10]
        
        if len(action_verbs_found) < 5:
            score -= 20
            issues.append("Few action verbs found - use strong action verbs to describe achievements")
        
        # Check for quantifiable achievements (numbers, percentages)
        quantified = re.findall(r'\b\d+%|\$\d+[KMB]?|\b\d+\s+(?:people|users|customers|projects)\b', resume_text, re.IGNORECASE)
        details['quantified_achievements'] = len(quantified)
        
        if len(quantified) < 3:
            score -= 15
            issues.append("Few quantifiable achievements - add numbers and metrics to show impact")
        
        # Check for overly complex sentences (more than 30 words)
        sentences = re.split(r'[.!?]', resume_text)
        long_sentences = [s for s in sentences if len(s.split()) > 30]
        if long_sentences:
            score -= 10
            issues.append("Some sentences are too long - keep sentences concise")
        
        details['issues'] = issues
        return max(0, score), details
    
    def generate_recommendations(self, score_breakdown: Dict) -> List[str]:
        """
        Generate actionable recommendations based on component scores.
        
        Args:
            score_breakdown: Dict with component details
            
        Returns:
            list: Prioritized recommendations
        """
        recommendations = []
        
        # Format recommendations
        format_details = score_breakdown.get('format', {})
        if format_details.get('is_text_based') == False:
            recommendations.append("Convert resume to text-based PDF (not scanned image)")
        if format_details.get('file_type') not in ['pdf', 'docx']:
            recommendations.append("Use PDF or DOCX format for best ATS compatibility")
        
        # Keyword recommendations
        keyword_details = score_breakdown.get('keywords', {})
        missing_skills = keyword_details.get('missing_skills', [])
        if missing_skills:
            recommendations.append(f"Add missing skills if applicable: {', '.join(missing_skills[:3])}")
        
        # Structure recommendations
        structure_details = score_breakdown.get('structure', {})
        if 'Missing required section' in str(structure_details.get('issues', [])):
            recommendations.append("Add standard sections: Contact, Experience, Education, Skills")
        if structure_details.get('bullet_points', 0) < 5:
            recommendations.append("Use bullet points to list experience and achievements")
        
        # Readability recommendations
        readability_details = score_breakdown.get('readability', {})
        if readability_details.get('action_verbs_count', 0) < 5:
            recommendations.append("Start experience bullets with strong action verbs (achieved, developed, led)")
        if readability_details.get('quantified_achievements', 0) < 3:
            recommendations.append("Add numbers and metrics to quantify your achievements")
        if readability_details.get('word_count', 0) > 1000:
            recommendations.append("Reduce resume length to 1-2 pages for better readability")
        
        return recommendations

