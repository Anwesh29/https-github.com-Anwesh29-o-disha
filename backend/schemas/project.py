"""
Pydantic schemas for project suggestion, template, and collaboration endpoints.
Follows the pattern from recommendation.py and learning.py.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# Project Suggestion Schemas

class ProjectSuggestionRequest(BaseModel):
    """Request schema for getting personalized project suggestions."""
    target_role: Optional[str] = Field(None, description="Target career path for context")
    skill_gaps: Optional[List[str]] = Field(None, description="Specific skills to focus on")
    domain: Optional[str] = Field('all', description="Domain filter: web_development, machine_learning, mobile, iot, data_science, devops, all")
    difficulty: Optional[str] = Field('all', description="Difficulty filter: beginner, intermediate, advanced, all")
    count: int = Field(default=5, ge=1, le=10, description="Number of suggestions to return")


class ProjectSuggestion(BaseModel):
    """Individual project suggestion with scoring and explanations."""
    template_id: str
    title: str
    description: str
    domain: str
    difficulty: str
    skills_required: List[str]
    skills_learned: List[str]
    estimated_hours: int
    personalized_hours: int
    learning_outcomes: List[str]
    example_features: List[str]
    tech_stack: List[str]
    resource_links: List[str]
    github_examples: List[str]
    why_recommended: str
    skill_gaps_addressed: List[str]
    match_score: int = Field(ge=0, le=100, description="Match score (0-100)")


class ProjectSuggestionsResponse(BaseModel):
    """Response with multiple project suggestions."""
    suggestions: List[ProjectSuggestion]
    total_templates_analyzed: int
    skill_gaps_identified: List[str]
    generated_at: str


# Project Template Schemas

class ProjectTemplateResponse(BaseModel):
    """Response schema for project template details."""
    id: str
    title: str
    description: str
    domain: str
    difficulty: str
    skills_required: List[str]
    skills_learned: List[str]
    estimated_hours: int
    learning_outcomes: List[str]
    example_features: List[str]
    tech_stack: List[str]
    prerequisites: Optional[List[str]] = None
    difficulty_level: int
    resource_links: Optional[List[str]] = None
    github_examples: Optional[List[str]] = None
    is_active: bool
    usage_count: int
    avg_completion_rate: Optional[float] = None
    created_at: str
    updated_at: str

    model_config = ConfigDict(from_attributes=True)


# Collaboration Schemas

class CollaborationMatchRequest(BaseModel):
    """Request schema for finding collaboration partners."""
    project_id: str = Field(description="Project to find collaborators for")
    collaboration_type: str = Field(
        default='team_member',
        description="Type: team_member, code_review, mentor"
    )
    top_k: int = Field(default=5, ge=1, le=20, description="Number of matches to return")


class CollaborationMatch(BaseModel):
    """Individual collaboration match with scoring."""
    student_id: str
    student_name: str
    branch: str
    year: int
    match_score: int = Field(ge=0, le=100, description="Collaboration compatibility score")
    complementary_skills: List[str] = Field(description="Skills they have that you lack")
    common_skills: List[str] = Field(description="Skills both have")
    active_projects: int
    collaboration_history: int
    explanation: str


class CollaborationMatchResponse(BaseModel):
    """Response with collaboration matches."""
    matches: List[CollaborationMatch]
    project_title: str
    tech_stack: List[str]
    generated_at: str


class CollaborationRequestCreate(BaseModel):
    """Request schema for creating collaboration request."""
    target_student_id: str
    collaboration_type: str = Field(description="Type: team_member, code_review, mentor, mentee")
    message: str = Field(min_length=10, max_length=500, description="Collaboration request message")


class CollaborationRequestResponse(BaseModel):
    """Response schema for collaboration request."""
    id: str
    project_id: str
    student_id: str
    collaboration_type: str
    status: str
    message: Optional[str] = None
    created_at: str
    updated_at: str
    
    # Nested fields
    project_title: Optional[str] = None
    student_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class CollaborationStatusUpdate(BaseModel):
    """Schema for updating collaboration request status."""
    status: str = Field(description="New status: accepted or declined")


# GitHub Integration Schemas

class GitHubSyncRequest(BaseModel):
    """Request schema for GitHub sync."""
    github_url: Optional[str] = Field(None, description="Specific repo URL to sync, or sync all if not provided")


class GitHubSyncResponse(BaseModel):
    """Response schema for GitHub sync results."""
    projects_synced: int
    projects_created: int
    projects_updated: int
    errors: List[str]
    message: str

