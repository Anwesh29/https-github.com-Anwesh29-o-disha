"""
ResumeParser service for extracting skills from resumes using spaCy.
"""

import re
import logging
from typing import List, Dict

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logging.warning(
        "spaCy model 'en_core_web_sm' not found. "
        "Please download it using: python -m spacy download en_core_web_sm"
    )
    nlp = None


logger = logging.getLogger(__name__)


# Comprehensive skill keywords database
SKILL_KEYWORDS = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", 
        "rust", "php", "ruby", "swift", "kotlin", "scala", "r", "matlab"
    ],
    "web_technologies": [
        "react", "angular", "vue", "node.js", "express", "django", "flask", 
        "fastapi", "spring boot", "asp.net", "html", "css", "sass", "tailwind", "bootstrap"
    ],
    "databases": [
        "mysql", "postgresql", "mongodb", "redis", "elasticsearch", 
        "cassandra", "oracle", "sql server", "dynamodb"
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", 
        "gitlab ci", "github actions", "terraform", "ansible"
    ],
    "data_science": [
        "machine learning", "deep learning", "nlp", "computer vision", 
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "matplotlib"
    ],
    "mobile": [
        "android", "ios", "react native", "flutter", "xamarin"
    ],
    "tools": [
        "git", "jira", "confluence", "postman", "figma", "adobe xd"
    ]
}


class ResumeParser:
    """Service for parsing resumes and extracting information."""
    
    def parse_resume(self, text: str) -> Dict[str, any]:
        """
        Parse resume text and extract information.
        
        Args:
            text: Resume text content
            
        Returns:
            dict: Extracted information including skills, email, phone, URLs
        """
        # Clean and normalize text
        text = self._clean_text(text)
        
        # Extract information
        skills = self.extract_skills(text)
        email = self._extract_email(text)
        phone = self._extract_phone(text)
        github_url = self._extract_github(text)
        linkedin_url = self._extract_linkedin(text)
        
        return {
            "skills": skills,
            "email": email,
            "phone": phone,
            "github_url": github_url,
            "linkedin_url": linkedin_url
        }
    
    def extract_skills(self, text: str) -> List[Dict[str, str]]:
        """
        Extract skills from resume text using keyword matching.
        
        Args:
            text: Resume text content
            
        Returns:
            list: List of extracted skills with category and source
        """
        text_lower = text.lower()
        extracted_skills = []
        
        for category, skills in SKILL_KEYWORDS.items():
            for skill in skills:
                if skill.lower() in text_lower:
                    extracted_skills.append({
                        "skill_name": skill.title(),
                        "category": category,
                        "source": "resume_parsed"
                    })
        
        # Remove duplicates
        unique_skills = []
        seen = set()
        for skill in extracted_skills:
            skill_key = skill["skill_name"].lower()
            if skill_key not in seen:
                seen.add(skill_key)
                unique_skills.append(skill)
        
        return unique_skills
    
    def extract_experience_years(self, text: str, skill: str) -> int:
        """
        Extract years of experience for a specific skill.
        
        Args:
            text: Resume text content
            skill: Skill name to find experience for
            
        Returns:
            int: Estimated years of experience (0 if not found)
        """
        # Pattern to match "X years of [skill]" or "[skill] (X years)"
        patterns = [
            rf'(\d+)\s+years?\s+(?:of\s+)?{re.escape(skill)}',
            rf'{re.escape(skill)}\s*\((\d+)\s+years?\)',
        ]
        
        text_lower = text.lower()
        skill_lower = skill.lower()
        
        for pattern in patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue
        
        return 0
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _extract_email(self, text: str) -> str:
        """Extract email address from text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        return match.group(0) if match else ""
    
    def _extract_phone(self, text: str) -> str:
        """Extract phone number from text."""
        phone_pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        match = re.search(phone_pattern, text)
        return match.group(0) if match else ""
    
    def _extract_github(self, text: str) -> str:
        """Extract GitHub URL from text."""
        github_pattern = r'https?://(?:www\.)?github\.com/[\w-]+'
        match = re.search(github_pattern, text, re.IGNORECASE)
        return match.group(0) if match else ""
    
    def _extract_linkedin(self, text: str) -> str:
        """Extract LinkedIn URL from text."""
        linkedin_pattern = r'https?://(?:www\.)?linkedin\.com/in/[\w-]+'
        match = re.search(linkedin_pattern, text, re.IGNORECASE)
        return match.group(0) if match else ""

