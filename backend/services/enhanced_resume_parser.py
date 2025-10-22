"""
Enhanced Resume Parser with BERT-based NER for advanced skill extraction 
and experience timeline reconstruction.
"""

import re
import logging
from typing import List, Dict, Optional
from datetime import datetime
from dateutil import parser as date_parser

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("transformers library not available. BERT NER will not be used.")

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except OSError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy model not available. Falling back to keyword matching only.")

from services.resume_parser import ResumeParser, SKILL_KEYWORDS


logger = logging.getLogger(__name__)


# Load BERT NER model for resume parsing (lazy loading)
_bert_ner = None


def get_bert_ner():
    """Lazy load BERT NER model to avoid startup overhead."""
    global _bert_ner
    if _bert_ner is None and TRANSFORMERS_AVAILABLE:
        try:
            logger.info("Loading BERT NER model: yashpwr/resume-ner-bert-v2")
            _bert_ner = pipeline(
                "ner",
                model="yashpwr/resume-ner-bert-v2",
                aggregation_strategy="simple"
            )
            logger.info("BERT NER model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load BERT NER model: {e}")
            _bert_ner = None
    return _bert_ner


class EnhancedResumeParser:
    """
    Enhanced resume parser using BERT-based NER for accurate skill extraction
    and experience timeline reconstruction.
    
    Features:
    - BERT NER for entity extraction (skills, companies, titles, dates)
    - Experience timeline reconstruction
    - Skill proficiency estimation
    - Fallback to keyword matching if BERT fails
    """
    
    def __init__(self):
        self.basic_parser = ResumeParser()
        self.bert_ner = None
        self._bert_initialized = False
    
    def _initialize_bert(self):
        """Initialize BERT NER model (lazy loading)."""
        if not self._bert_initialized:
            self.bert_ner = get_bert_ner()
            self._bert_initialized = True
    
    def parse_resume_advanced(self, text: str) -> Dict:
        """
        Parse resume with advanced BERT-based NER and timeline reconstruction.
        
        Args:
            text: Resume text content
            
        Returns:
            dict: Comprehensive parsed data including skills, experience timeline,
                  education, certifications, projects, and contact info
        """
        logger.info("Starting advanced resume parsing")
        
        # Extract basic information (contact, URLs)
        basic_info = self.basic_parser.parse_resume(text)
        
        # Extract skills with BERT and keyword matching
        skills = self.extract_skills_with_bert(text)
        
        # If BERT found few skills, merge with keyword matching
        if len(skills) < 5:
            keyword_skills = self.basic_parser.extract_skills(text)
            skills = self._merge_skills(skills, keyword_skills)
        
        # Extract experience timeline
        experience_timeline = self.reconstruct_experience_timeline(text)
        total_experience_months = self._calculate_total_experience(experience_timeline)
        
        # Extract education
        education = self._extract_education(text)
        
        # Extract certifications
        certifications = self._extract_certifications(text)
        
        # Extract projects
        projects = self._extract_projects(text)
        
        # Estimate skill proficiency
        for skill in skills:
            skill['proficiency'] = self.estimate_skill_proficiency(
                skill['skill_name'], text, experience_timeline
            )
        
        return {
            "skills": skills,
            "experience_timeline": experience_timeline,
            "total_experience_months": total_experience_months,
            "education": education,
            "certifications": certifications,
            "projects": projects,
            "contact_info": {
                "email": basic_info.get("email", ""),
                "phone": basic_info.get("phone", ""),
                "github_url": basic_info.get("github_url", ""),
                "linkedin_url": basic_info.get("linkedin_url", "")
            }
        }
    
    def extract_skills_with_bert(self, text: str) -> List[Dict]:
        """
        Extract skills using BERT NER model.
        
        Args:
            text: Resume text content
            
        Returns:
            list: List of skill dicts with skill_name, category, proficiency_estimate, source
        """
        self._initialize_bert()
        
        if self.bert_ner is None:
            logger.warning("BERT NER not available, falling back to keyword matching")
            return self.basic_parser.extract_skills(text)
        
        try:
            # Run BERT NER pipeline
            entities = self.bert_ner(text[:1000])  # Limit to first 1000 chars for efficiency
            
            skills = []
            seen = set()
            
            # Filter for skill-related entities
            skill_labels = ['SKILL', 'SKILLS', 'HSKILL', 'SSKILL', 'TECHNOLOGY']
            
            for entity in entities:
                if entity['entity_group'] in skill_labels:
                    skill_name = entity['word'].strip()
                    skill_name = self._clean_skill_name(skill_name)
                    
                    skill_key = skill_name.lower()
                    if skill_key and skill_key not in seen and len(skill_name) > 2:
                        seen.add(skill_key)
                        
                        # Categorize skill
                        category = self._categorize_skill(skill_name)
                        
                        skills.append({
                            "skill_name": skill_name.title(),
                            "category": category,
                            "proficiency_estimate": 0,  # Will be estimated later
                            "source": "bert_ner"
                        })
            
            logger.info(f"Extracted {len(skills)} skills using BERT NER")
            return skills
            
        except Exception as e:
            logger.error(f"BERT NER extraction failed: {e}", exc_info=True)
            return self.basic_parser.extract_skills(text)
    
    def reconstruct_experience_timeline(self, text: str) -> List[Dict]:
        """
        Reconstruct work experience timeline using BERT NER.
        
        Args:
            text: Resume text content
            
        Returns:
            list: List of experience dicts with company, title, start_date, end_date, duration_months
        """
        self._initialize_bert()
        
        if self.bert_ner is None:
            logger.warning("BERT NER not available, cannot reconstruct timeline")
            return []
        
        try:
            # Run BERT NER
            entities = self.bert_ner(text)
            
            # Group entities by proximity (within 100 characters = likely same job)
            experiences = []
            current_exp = {}
            last_position = 0
            
            for entity in entities:
                label = entity['entity_group']
                text_value = entity['word'].strip()
                position = entity.get('start', 0)
                
                # If position jumped by more than 200 chars, start new experience
                if position - last_position > 200 and current_exp:
                    if 'company' in current_exp or 'title' in current_exp:
                        experiences.append(current_exp)
                    current_exp = {}
                
                if label in ['COMPANY', 'ORGANIZATION', 'ORG']:
                    current_exp['company'] = text_value
                elif label in ['TITLE', 'POSITION', 'DESIGNATION']:
                    current_exp['title'] = text_value
                elif label in ['DATE', 'DURATION', 'PERIOD']:
                    if 'start_date' not in current_exp:
                        current_exp['start_date'] = text_value
                    else:
                        current_exp['end_date'] = text_value
                
                last_position = position
            
            # Add last experience
            if current_exp and ('company' in current_exp or 'title' in current_exp):
                experiences.append(current_exp)
            
            # Calculate durations
            for exp in experiences:
                exp['duration_months'] = self._calculate_duration(
                    exp.get('start_date'), exp.get('end_date')
                )
            
            logger.info(f"Reconstructed {len(experiences)} experience entries")
            return experiences
            
        except Exception as e:
            logger.error(f"Experience timeline reconstruction failed: {e}")
            return []
    
    def estimate_skill_proficiency(self, skill: str, text: str, experience_timeline: List[Dict]) -> int:
        """
        Estimate skill proficiency based on context and experience.
        
        Args:
            skill: Skill name
            text: Resume text
            experience_timeline: Parsed experience timeline
            
        Returns:
            int: Proficiency estimate (1-5 scale)
        """
        proficiency = 1  # Default beginner
        text_lower = text.lower()
        skill_lower = skill.lower()
        
        # Check for explicit years mention
        years_match = re.search(
            rf'(\d+)\s*(?:\+)?\s*years?\s+(?:of\s+)?(?:experience\s+)?(?:with\s+)?{re.escape(skill_lower)}',
            text_lower
        )
        if years_match:
            years = int(years_match.group(1))
            if years >= 5:
                return 5  # Expert
            elif years >= 3:
                return 4  # Advanced
            elif years >= 1:
                return 3  # Intermediate
            else:
                return 2  # Beginner+
        
        # Check if skill mentioned in recent jobs
        for exp in experience_timeline[:2]:  # Check recent 2 jobs
            job_text = f"{exp.get('company', '')} {exp.get('title', '')}".lower()
            if skill_lower in job_text:
                proficiency = max(proficiency, 3)
        
        # Check for project context
        if re.search(rf'project\s+(?:using|with|in)\s+{re.escape(skill_lower)}', text_lower):
            proficiency = max(proficiency, 2)
        
        # Check for expertise keywords
        expertise_keywords = ['expert', 'proficient', 'advanced', 'strong', 'extensive']
        for keyword in expertise_keywords:
            if re.search(rf'{keyword}\s+(?:in\s+)?{re.escape(skill_lower)}', text_lower):
                proficiency = max(proficiency, 4)
        
        return proficiency
    
    def _merge_skills(self, bert_skills: List[Dict], keyword_skills: List[Dict]) -> List[Dict]:
        """Merge BERT and keyword-extracted skills, avoiding duplicates."""
        merged = {s['skill_name'].lower(): s for s in bert_skills}
        
        for skill in keyword_skills:
            skill_key = skill['skill_name'].lower()
            if skill_key not in merged:
                merged[skill_key] = skill
        
        return list(merged.values())
    
    def _clean_skill_name(self, skill: str) -> str:
        """Clean and normalize skill name."""
        # Remove special characters at start/end
        skill = re.sub(r'^[^\w\s]+|[^\w\s]+$', '', skill)
        # Remove extra whitespace
        skill = ' '.join(skill.split())
        return skill
    
    def _categorize_skill(self, skill: str) -> str:
        """Categorize skill based on SKILL_KEYWORDS mapping."""
        skill_lower = skill.lower()
        
        for category, keywords in SKILL_KEYWORDS.items():
            if skill_lower in [k.lower() for k in keywords]:
                return category
        
        # Try partial match
        for category, keywords in SKILL_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in skill_lower or skill_lower in keyword.lower():
                    return category
        
        return "other"
    
    def _extract_education(self, text: str) -> List[Dict]:
        """Extract education information from resume text."""
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(B\.?Tech|Bachelor of Technology|B\.?E\.?|Bachelor of Engineering)',
            r'(M\.?Tech|Master of Technology|M\.?E\.?|Master of Engineering)',
            r'(B\.?S\.?|Bachelor of Science|M\.?S\.?|Master of Science)',
            r'(MBA|Master of Business Administration)',
            r'(Ph\.?D\.?|Doctorate)'
        ]
        
        for pattern in degree_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract surrounding context
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end]
                
                # Try to find CGPA/GPA
                cgpa_match = re.search(r'(?:CGPA|GPA)[:\s]+(\d+\.?\d*)', context, re.IGNORECASE)
                
                education.append({
                    "degree": match.group(0),
                    "cgpa": float(cgpa_match.group(1)) if cgpa_match else None
                })
        
        return education
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications from resume text."""
        certifications = []
        
        # Look for certification section
        cert_section_match = re.search(
            r'(?:CERTIFICATIONS?|CERTIFICATES?)[:\s]+(.*?)(?:\n\n|$)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        
        if cert_section_match:
            cert_text = cert_section_match.group(1)
            # Split by newlines or bullets
            cert_lines = re.split(r'[\n•\-\*]', cert_text)
            certifications = [c.strip() for c in cert_lines if c.strip() and len(c.strip()) > 5]
        
        return certifications[:10]  # Limit to 10 certifications
    
    def _extract_projects(self, text: str) -> List[Dict]:
        """Extract projects from resume text."""
        projects = []
        
        # Look for project section
        project_section_match = re.search(
            r'(?:PROJECTS?|ACADEMIC PROJECTS?)[:\s]+(.*?)(?:(?:EDUCATION|EXPERIENCE|SKILLS|CERTIFICATIONS?)|$)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        
        if project_section_match:
            project_text = project_section_match.group(1)
            # Split by project titles (usually have bold markers or start with capitals)
            project_entries = re.split(r'\n(?=[A-Z][^a-z\n]{5,})', project_text)
            
            for entry in project_entries[:5]:  # Limit to 5 projects
                lines = entry.strip().split('\n')
                if lines:
                    projects.append({
                        "title": lines[0].strip(),
                        "description": ' '.join(lines[1:]).strip()[:200]  # Limit description
                    })
        
        return projects
    
    def _calculate_duration(self, start_date: Optional[str], end_date: Optional[str]) -> int:
        """Calculate duration in months from date strings."""
        try:
            if not start_date:
                return 0
            
            start = date_parser.parse(start_date, fuzzy=True)
            
            if end_date and 'present' not in end_date.lower():
                end = date_parser.parse(end_date, fuzzy=True)
            else:
                end = datetime.now()
            
            # Calculate months difference
            months = (end.year - start.year) * 12 + (end.month - start.month)
            return max(0, months)
            
        except Exception as e:
            logger.debug(f"Could not parse dates: {start_date} - {end_date}: {e}")
            return 0
    
    def _calculate_total_experience(self, experience_timeline: List[Dict]) -> int:
        """Calculate total experience in months from timeline."""
        return sum(exp.get('duration_months', 0) for exp in experience_timeline)

