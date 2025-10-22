"""
JobDescriptionAnalyzer service for extracting skills and requirements from job descriptions using spaCy.
"""

import re
import logging
from typing import List, Dict, Set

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


# Comprehensive skill keywords database (reused from ResumeParser)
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

# Context indicators for skill importance
REQUIRED_INDICATORS = [
    "must have", "required", "essential", "mandatory", "need to have",
    "must be", "should have strong", "proficient in", "expert in"
]

PREFERRED_INDICATORS = [
    "nice to have", "preferred", "bonus", "plus", "desirable",
    "good to have", "familiarity with", "knowledge of", "experience with"
]


class JobDescriptionAnalyzer:
    """Service for analyzing job descriptions and extracting structured requirements."""
    
    def analyze_job_description(self, description: str) -> Dict:
        """
        Analyze job description and extract skills, requirements, and other details.
        
        Args:
            description: Job description text
            
        Returns:
            dict: Analyzed data including required skills, preferred skills, experience, etc.
        """
        # Clean and normalize text
        text = self._clean_text(description)
        
        # Extract all skills
        all_skills = self._extract_skills(text)
        
        # Classify skills as required or preferred
        required_skills = []
        preferred_skills = []
        
        for skill in all_skills:
            importance = self.classify_skill_importance(text, skill)
            
            if importance == "required":
                required_skills.append({
                    "skill_name": skill,
                    "min_proficiency": None  # Could be enhanced with proficiency level detection
                })
            else:
                preferred_skills.append({
                    "skill_name": skill
                })
        
        # Extract other requirements
        experience_months = self.extract_experience_requirement(text)
        min_cgpa = self._extract_cgpa_requirement(text)
        location = self._extract_location(text)
        remote_allowed = self._check_remote_allowed(text)
        salary_range = self._extract_salary_range(text)
        
        return {
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "experience_months": experience_months,
            "min_cgpa": min_cgpa,
            "location": location,
            "remote_allowed": remote_allowed,
            "salary_range": salary_range,
            "all_skills": [skill["skill_name"] for skill in required_skills] + 
                          [skill["skill_name"] for skill in preferred_skills]
        }
    
    def classify_skill_importance(self, text: str, skill: str) -> str:
        """
        Classify skill as required or preferred based on surrounding context.
        
        Args:
            text: Job description text
            skill: Skill name to classify
            
        Returns:
            str: "required" or "preferred"
        """
        text_lower = text.lower()
        skill_lower = skill.lower()
        
        # Find skill occurrences and check surrounding context
        skill_index = text_lower.find(skill_lower)
        
        if skill_index == -1:
            return "required"  # Default to required if not found
        
        # Get context (±50 characters around skill mention)
        context_start = max(0, skill_index - 50)
        context_end = min(len(text), skill_index + len(skill) + 50)
        context = text_lower[context_start:context_end]
        
        # Check for preferred indicators
        for indicator in PREFERRED_INDICATORS:
            if indicator in context:
                return "preferred"
        
        # Check for required indicators
        for indicator in REQUIRED_INDICATORS:
            if indicator in context:
                return "required"
        
        # Default to required
        return "required"
    
    def extract_experience_requirement(self, text: str) -> int:
        """
        Extract experience requirement in months.
        
        Args:
            text: Job description text
            
        Returns:
            int: Experience required in months (0 if not found)
        """
        text_lower = text.lower()
        
        # Patterns for experience mentions
        patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'minimum\s+(\d+)\+?\s*years?',
            r'at least\s+(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:professional\s+)?experience',
            r'experience:\s*(\d+)\+?\s*years?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                years = int(match.group(1))
                return years * 12  # Convert to months
        
        # Check for fresher-friendly keywords
        fresher_keywords = ["fresher", "entry level", "no experience required", "0 years"]
        for keyword in fresher_keywords:
            if keyword in text_lower:
                return 0
        
        # If no mention, assume 0 (fresher-friendly)
        return 0
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text using keyword matching."""
        text_lower = text.lower()
        extracted_skills = set()
        
        for category, skills in SKILL_KEYWORDS.items():
            for skill in skills:
                if skill.lower() in text_lower:
                    extracted_skills.add(skill)
        
        return list(extracted_skills)
    
    def _extract_cgpa_requirement(self, text: str) -> float:
        """Extract minimum CGPA requirement."""
        text_lower = text.lower()
        
        # Patterns for CGPA mentions
        patterns = [
            r'minimum\s+cgpa\s+(?:of\s+)?(\d+\.?\d*)',
            r'cgpa\s+(?:of\s+)?(\d+\.?\d*)\s+(?:or\s+)?(?:above|higher)',
            r'(\d+\.?\d*)\s+cgpa\s+(?:required|minimum|or above)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                return float(match.group(1))
        
        return None
    
    def _extract_location(self, text: str) -> str:
        """Extract job location from text."""
        # Simple city name extraction (can be enhanced with NER)
        indian_cities = [
            "bangalore", "bengaluru", "mumbai", "delhi", "hyderabad", 
            "chennai", "kolkata", "pune", "ahmedabad", "bhubaneswar",
            "gurgaon", "noida", "kochi", "jaipur", "lucknow"
        ]
        
        text_lower = text.lower()
        for city in indian_cities:
            if city in text_lower:
                return city.capitalize()
        
        return None
    
    def _check_remote_allowed(self, text: str) -> bool:
        """Check if remote work is allowed."""
        text_lower = text.lower()
        remote_keywords = [
            "remote", "work from home", "wfh", "hybrid", 
            "distributed", "remote-friendly"
        ]
        
        return any(keyword in text_lower for keyword in remote_keywords)
    
    def _extract_salary_range(self, text: str) -> Dict:
        """Extract salary range if mentioned."""
        text_lower = text.lower()
        
        # Patterns for Indian salary mentions (LPA, INR, etc.)
        patterns = [
            r'(\d+)\s*-\s*(\d+)\s*lpa',
            r'₹\s*(\d+)\s*-\s*₹?\s*(\d+)\s*(?:lakhs?|lpa)',
            r'inr\s*(\d+)\s*-\s*(\d+)\s*(?:lakhs?|lpa)',
            r'salary:\s*₹?\s*(\d+)\s*-\s*₹?\s*(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                min_sal = int(match.group(1))
                max_sal = int(match.group(2))
                # Convert LPA to annual amount (assuming values are in lakhs)
                return {
                    "min": min_sal * 100000,
                    "max": max_sal * 100000
                }
        
        return {"min": None, "max": None}
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep necessary punctuation
        text = re.sub(r'[^\w\s\-\.\,\(\)]', ' ', text)
        return text.strip()


# Singleton instance
job_analyzer = JobDescriptionAnalyzer()

