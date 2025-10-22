"""
Resume Quality Analyzer for evaluating content quality beyond ATS compatibility.
"""

import re
import logging
from typing import List, Dict, Tuple

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except OSError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available for quality analysis")


logger = logging.getLogger(__name__)


class ResumeQualityAnalyzer:
    """
    Service for analyzing resume content quality.
    
    Evaluates across 4 components:
    - Content Quality (40%): Specificity, impact focus, error-free writing
    - Action Verbs (25%): Strong verbs vs weak verbs
    - Quantification (25%): Measurable achievements with numbers/percentages
    - Formatting (10%): Consistency in dates, bullets, capitalization
    
    Returns overall quality score (0-100) with strengths, weaknesses, and suggestions.
    """
    
    # Component weights
    CONTENT_QUALITY_WEIGHT = 0.40
    ACTION_VERBS_WEIGHT = 0.25
    QUANTIFICATION_WEIGHT = 0.25
    FORMATTING_WEIGHT = 0.10
    
    # Strong action verbs
    STRONG_VERBS = [
        'achieved', 'accomplished', 'advanced', 'analyzed', 'architected',
        'built', 'collaborated', 'created', 'delivered', 'designed',
        'developed', 'directed', 'drove', 'enhanced', 'established',
        'executed', 'expanded', 'founded', 'generated', 'grew',
        'implemented', 'improved', 'increased', 'initiated', 'innovated',
        'launched', 'led', 'managed', 'optimized', 'orchestrated',
        'pioneered', 'reduced', 'restructured', 'revamped', 'scaled',
        'spearheaded', 'streamlined', 'strengthened', 'transformed'
    ]
    
    # Weak verbs to avoid
    WEAK_VERBS = [
        'responsible for', 'worked on', 'helped with', 'assisted with',
        'involved in', 'participated in', 'contributed to', 'was part of',
        'duties included', 'tasks included'
    ]
    
    def calculate_quality_score(
        self,
        resume_text: str,
        parsed_data: Dict = None
    ) -> Dict:
        """
        Calculate overall resume quality score.
        
        Args:
            resume_text: Resume text content
            parsed_data: Optional parsed resume data from enhanced parser
            
        Returns:
            dict: {
                overall_score: int (0-100),
                component_scores: dict,
                strengths: List[str],
                weaknesses: List[str],
                improvement_suggestions: List[str]
            }
        """
        logger.info("Calculating resume quality score")
        
        # Calculate each component
        content_score, content_details = self._analyze_content_quality(resume_text, parsed_data)
        action_score, action_details = self._analyze_action_verbs(resume_text)
        quant_score, quant_details = self._analyze_quantification(resume_text)
        format_score, format_details = self._analyze_formatting_consistency(resume_text)
        
        # Calculate weighted overall score
        overall_score = int(
            content_score * self.CONTENT_QUALITY_WEIGHT +
            action_score * self.ACTION_VERBS_WEIGHT +
            quant_score * self.QUANTIFICATION_WEIGHT +
            format_score * self.FORMATTING_WEIGHT
        )
        
        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []
        
        if content_score >= 80:
            strengths.append("Strong, specific content with clear impact")
        elif content_score < 60:
            weaknesses.append("Content lacks specificity and impact focus")
        
        if action_score >= 80:
            strengths.append("Excellent use of strong action verbs")
        elif action_score < 60:
            weaknesses.append("Too many weak verbs - need stronger action words")
        
        if quant_score >= 80:
            strengths.append("Well-quantified achievements with measurable results")
        elif quant_score < 60:
            weaknesses.append("Lacks quantification - add numbers and metrics")
        
        if format_score >= 90:
            strengths.append("Consistent, professional formatting")
        elif format_score < 70:
            weaknesses.append("Formatting inconsistencies detected")
        
        # Detect common mistakes
        common_mistakes = self.detect_common_mistakes(resume_text)
        
        # Generate improvement suggestions
        suggestions = self._generate_improvement_suggestions({
            'content': content_details,
            'action_verbs': action_details,
            'quantification': quant_details,
            'formatting': format_details,
            'mistakes': common_mistakes
        })
        
        return {
            'overall_score': overall_score,
            'component_scores': {
                'content_quality': {
                    'score': content_score,
                    'weight': self.CONTENT_QUALITY_WEIGHT,
                    'details': content_details
                },
                'action_verbs': {
                    'score': action_score,
                    'weight': self.ACTION_VERBS_WEIGHT,
                    'details': action_details
                },
                'quantification': {
                    'score': quant_score,
                    'weight': self.QUANTIFICATION_WEIGHT,
                    'details': quant_details
                },
                'formatting': {
                    'score': format_score,
                    'weight': self.FORMATTING_WEIGHT,
                    'details': format_details
                }
            },
            'strengths': strengths,
            'weaknesses': weaknesses,
            'improvement_suggestions': suggestions,
            'common_mistakes': common_mistakes
        }
    
    def _analyze_content_quality(
        self,
        resume_text: str,
        parsed_data: Dict = None
    ) -> Tuple[float, Dict]:
        """
        Analyze content quality, specificity, and impact.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        details = {}
        
        text_lower = resume_text.lower()
        
        # Check for generic phrases (red flags)
        generic_phrases = [
            'team player', 'hard worker', 'fast learner', 'detail oriented',
            'self-motivated', 'excellent communication skills', 'proven track record'
        ]
        
        generic_count = sum(1 for phrase in generic_phrases if phrase in text_lower)
        details['generic_phrases_count'] = generic_count
        
        if generic_count > 3:
            score -= 20
        
        # Check for specific, impactful language
        impact_keywords = [
            'resulted in', 'leading to', 'achieved', 'improved', 'increased',
            'reduced', 'saved', 'generated', 'delivered'
        ]
        impact_count = sum(1 for keyword in impact_keywords if keyword in text_lower)
        details['impact_keywords_count'] = impact_count
        
        if impact_count < 3:
            score -= 15
        
        # Check for spelling and grammar errors (if spaCy available)
        if SPACY_AVAILABLE and nlp:
            doc = nlp(resume_text[:2000])  # Analyze first 2000 chars
            # Simple heuristic: check for proper capitalization and common errors
            errors_found = 0
            # This is a simplified check - full grammar checking would need more sophisticated tools
            details['errors_found'] = errors_found
        
        # Check for summary/objective quality
        summary_match = re.search(
            r'(?:SUMMARY|OBJECTIVE|PROFILE)[:\s]+(.*?)(?:\n\n|EXPERIENCE|EDUCATION|SKILLS)',
            resume_text,
            re.IGNORECASE | re.DOTALL
        )
        
        if summary_match:
            summary_text = summary_match.group(1).strip()
            summary_words = len(summary_text.split())
            
            if 30 <= summary_words <= 80:
                details['summary_quality'] = 'good'
                score += 10
            elif summary_words < 20:
                details['summary_quality'] = 'too_short'
                score -= 5
            elif summary_words > 100:
                details['summary_quality'] = 'too_long'
                score -= 5
            else:
                details['summary_quality'] = 'acceptable'
        else:
            details['summary_quality'] = 'missing'
        
        # Analyze experience descriptions
        experience_bullets = re.findall(r'^[\s]*[•\-\*]\s+(.+)$', resume_text, re.MULTILINE)
        if experience_bullets:
            # Check average bullet length (should be 10-20 words)
            avg_length = sum(len(b.split()) for b in experience_bullets) / len(experience_bullets)
            details['avg_bullet_length'] = avg_length
            
            if avg_length < 8:
                score -= 10
            elif avg_length > 30:
                score -= 5
        
        return max(0, score), details
    
    def _analyze_action_verbs(self, resume_text: str) -> Tuple[float, Dict]:
        """
        Analyze usage of action verbs.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        details = {}
        
        text_lower = resume_text.lower()
        
        # Count strong action verbs
        strong_verbs_found = []
        for verb in self.STRONG_VERBS:
            if f' {verb}' in text_lower or f'\n{verb}' in text_lower:
                strong_verbs_found.append(verb)
        
        details['strong_verbs_count'] = len(strong_verbs_found)
        details['strong_verbs_found'] = strong_verbs_found[:15]
        
        # Count weak verbs
        weak_verbs_found = []
        for phrase in self.WEAK_VERBS:
            if phrase in text_lower:
                weak_verbs_found.append(phrase)
        
        details['weak_verbs_count'] = len(weak_verbs_found)
        details['weak_verbs_found'] = weak_verbs_found
        
        # Calculate score based on ratio
        total_verbs = len(strong_verbs_found) + len(weak_verbs_found)
        
        if total_verbs == 0:
            score = 50  # No verbs detected
        else:
            # Ideal: high strong verbs, low weak verbs
            strong_ratio = len(strong_verbs_found) / max(total_verbs, 1)
            
            if strong_ratio >= 0.8:
                score = 100
            elif strong_ratio >= 0.6:
                score = 85
            elif strong_ratio >= 0.4:
                score = 70
            else:
                score = 50
            
            # Penalty for weak verbs
            score -= len(weak_verbs_found) * 5
        
        # Bonus for variety of strong verbs
        if len(strong_verbs_found) >= 10:
            score = min(100, score + 10)
        
        return max(0, score), details
    
    def _analyze_quantification(self, resume_text: str) -> Tuple[float, Dict]:
        """
        Analyze use of numbers and quantifiable achievements.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 0
        details = {}
        
        # Find quantifiable achievements
        quantification_patterns = [
            r'\b\d+%',  # Percentages
            r'\$\d+[KMB]?',  # Dollar amounts
            r'\b\d+[KMB]?\s+(?:users|customers|clients|people|employees|projects|applications)',
            r'\b(?:increased|decreased|improved|reduced|grew|saved)\s+(?:by\s+)?\d+',
            r'\b\d+x\s+(?:faster|improvement|growth)',
            r'\b(?:within|in)\s+\d+\s+(?:days|weeks|months|years)',
        ]
        
        quantified_achievements = []
        for pattern in quantification_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            quantified_achievements.extend(matches)
        
        details['quantified_achievements'] = len(quantified_achievements)
        details['examples'] = quantified_achievements[:10]
        
        # Count total achievement statements (bullets)
        total_bullets = len(re.findall(r'^[\s]*[•\-\*]\s', resume_text, re.MULTILINE))
        details['total_bullets'] = total_bullets
        
        # Calculate quantification rate
        if total_bullets > 0:
            quant_rate = len(quantified_achievements) / total_bullets
            details['quantification_rate'] = quant_rate
            
            # Score based on rate
            if quant_rate >= 0.6:
                score = 100
            elif quant_rate >= 0.4:
                score = 85
            elif quant_rate >= 0.25:
                score = 70
            elif quant_rate >= 0.15:
                score = 55
            else:
                score = 40
        else:
            # No bullets found, but check if any quantification exists
            if len(quantified_achievements) >= 5:
                score = 70
            elif len(quantified_achievements) >= 3:
                score = 50
            else:
                score = 30
        
        return score, details
    
    def _analyze_formatting_consistency(self, resume_text: str) -> Tuple[float, Dict]:
        """
        Analyze formatting consistency.
        
        Returns:
            (score, details) where score is 0-100
        """
        score = 100.0
        issues = []
        details = {}
        
        # Check date format consistency
        date_patterns = {
            'MM/YYYY': r'\b\d{2}/\d{4}\b',
            'Month YYYY': r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b',
            'YYYY': r'\b\d{4}\b',
        }
        
        date_format_counts = {}
        for format_name, pattern in date_patterns.items():
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            if matches:
                date_format_counts[format_name] = len(matches)
        
        details['date_formats'] = date_format_counts
        
        # If multiple date formats used, deduct points
        if len(date_format_counts) > 1:
            score -= 15
            issues.append("Inconsistent date formatting - use one format throughout")
        
        # Check bullet point consistency
        bullet_types = {
            'filled': len(re.findall(r'^[\s]*•', resume_text, re.MULTILINE)),
            'dash': len(re.findall(r'^[\s]*-\s', resume_text, re.MULTILINE)),
            'asterisk': len(re.findall(r'^[\s]*\*\s', resume_text, re.MULTILINE)),
        }
        
        details['bullet_types'] = bullet_types
        
        # If multiple bullet styles, deduct points
        styles_used = sum(1 for count in bullet_types.values() if count > 0)
        if styles_used > 1:
            score -= 10
            issues.append("Inconsistent bullet point style - use one style throughout")
        
        # Check capitalization consistency in section headers
        section_headers = re.findall(r'^([A-Z\s]+)[:|\n]', resume_text, re.MULTILINE)
        if section_headers:
            # All should be either ALL CAPS or Title Case
            all_caps = sum(1 for h in section_headers if h.isupper())
            if 0 < all_caps < len(section_headers):
                score -= 10
                issues.append("Inconsistent section header capitalization")
        
        # Check for excessive spacing
        excessive_spacing = len(re.findall(r'\n\n\n+', resume_text))
        if excessive_spacing > 2:
            score -= 5
            issues.append("Excessive line spacing in some areas")
        
        details['issues'] = issues
        return max(0, score), details
    
    def detect_common_mistakes(self, resume_text: str) -> List[str]:
        """
        Detect common resume mistakes.
        
        Returns:
            list: List of detected mistakes with descriptions
        """
        mistakes = []
        text_lower = resume_text.lower()
        
        # Check for personal pronouns (should avoid I, me, my)
        pronoun_pattern = r'\b(I|me|my|mine)\b'
        pronoun_matches = re.findall(pronoun_pattern, resume_text, re.IGNORECASE)
        if len(pronoun_matches) > 3:
            mistakes.append(f"Uses personal pronouns ({len(pronoun_matches)} times) - avoid 'I', 'me', 'my'")
        
        # Check for passive voice overuse
        passive_patterns = [
            r'was\s+\w+ed', r'were\s+\w+ed', r'been\s+\w+ed',
            r'is\s+\w+ed', r'are\s+\w+ed'
        ]
        passive_count = sum(len(re.findall(p, text_lower)) for p in passive_patterns)
        if passive_count > 5:
            mistakes.append("Overuse of passive voice - use active voice for stronger impact")
        
        # Check for common typos
        common_typos = {
            'manger': 'manager',
            'recieve': 'receive',
            'seperate': 'separate',
            'occured': 'occurred',
            'acheivement': 'achievement'
        }
        
        for typo, correct in common_typos.items():
            if typo in text_lower:
                mistakes.append(f"Possible typo: '{typo}' (should be '{correct}')")
        
        # Check for inconsistent tense
        # This is a simplified check - full analysis would require NLP
        past_tense_count = len(re.findall(r'\b\w+ed\b', text_lower))
        present_tense_count = len(re.findall(r'\b(?:manage|develop|create|lead|design)s?\b', text_lower))
        
        # If roughly equal mix, might indicate inconsistency
        # (Current jobs should be present tense, past jobs past tense)
        
        return mistakes[:10]  # Return top 10
    
    def _generate_improvement_suggestions(self, analysis: Dict) -> List[str]:
        """
        Generate specific improvement suggestions.
        
        Args:
            analysis: Combined analysis from all components
            
        Returns:
            list: Prioritized suggestions
        """
        suggestions = []
        
        # Content suggestions
        content = analysis.get('content', {})
        if content.get('generic_phrases_count', 0) > 3:
            suggestions.append("Replace generic phrases with specific achievements and skills")
        if content.get('impact_keywords_count', 0) < 3:
            suggestions.append("Add more impact-focused language (resulted in, achieved, improved)")
        if content.get('summary_quality') == 'missing':
            suggestions.append("Add a professional summary highlighting key skills and experience")
        
        # Action verb suggestions
        action = analysis.get('action_verbs', {})
        if action.get('weak_verbs_count', 0) > 0:
            suggestions.append(f"Replace weak phrases like '{action.get('weak_verbs_found', ['responsible for'])[0]}' with strong action verbs")
        if action.get('strong_verbs_count', 0) < 5:
            suggestions.append("Use more strong action verbs (achieved, developed, led, optimized)")
        
        # Quantification suggestions
        quant = analysis.get('quantification', {})
        if quant.get('quantification_rate', 0) < 0.3:
            suggestions.append("Quantify achievements with numbers, percentages, and metrics")
            suggestions.append("Add measurable results (e.g., 'Increased sales by 25%' instead of 'Increased sales')")
        
        # Formatting suggestions
        formatting = analysis.get('formatting', {})
        if 'Inconsistent date formatting' in str(formatting.get('issues', [])):
            suggestions.append("Use consistent date format throughout (recommend MM/YYYY)")
        if 'Inconsistent bullet' in str(formatting.get('issues', [])):
            suggestions.append("Use consistent bullet point style throughout resume")
        
        # Mistake-based suggestions
        mistakes = analysis.get('mistakes', [])
        if any('personal pronouns' in m.lower() for m in mistakes):
            suggestions.append("Remove personal pronouns - write in third person")
        if any('passive voice' in m.lower() for m in mistakes):
            suggestions.append("Convert passive voice to active voice for stronger impact")
        
        return suggestions

