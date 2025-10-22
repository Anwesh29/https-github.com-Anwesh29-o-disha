"""
GitHub Integration Service - Fetches repository statistics and enriches student profiles.
Uses PyGithub library for GitHub API v3 access.
All blocking GitHub API calls are wrapped in anyio.to_thread.run_sync to prevent blocking the event loop.
"""

import logging
import re
from typing import Dict, Optional, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from github import Github, GithubException
from models.student import Student
from models.project import Project
from config import settings
import anyio

logger = logging.getLogger(__name__)


class GitHubIntegrationService:
    """
    Service for GitHub API integration and repository data fetching.
    """

    def __init__(self):
        """Initialize GitHub client with access token."""
        try:
            # Initialize GitHub client
            token = getattr(settings, 'GITHUB_ACCESS_TOKEN', None)
            if token and token.strip():
                self.github = Github(token)
                logger.info("GitHub client initialized with access token")
            else:
                self.github = Github()  # Unauthenticated (60 requests/hour limit)
                logger.warning("GitHub client initialized without access token (rate limited to 60 requests/hour)")
        except Exception as e:
            logger.error(f"Error initializing GitHub client: {str(e)}")
            self.github = None

    def validate_github_url(self, url: str) -> bool:
        """
        Check if URL is valid GitHub repository URL.
        
        Args:
            url: GitHub URL
            
        Returns:
            True if valid, False otherwise
        """
        if not url:
            return False
        
        # GitHub URL patterns
        patterns = [
            r'^https?://github\.com/[\w-]+/[\w.-]+/?$',
            r'^https?://www\.github\.com/[\w-]+/[\w.-]+/?$'
        ]
        
        return any(re.match(pattern, url.strip()) for pattern in patterns)

    def _parse_repo_url(self, url: str) -> Optional[tuple]:
        """
        Parse GitHub URL to extract owner and repo name.
        
        Args:
            url: GitHub repository URL
            
        Returns:
            Tuple of (owner, repo_name) or None if invalid
        """
        try:
            # Remove trailing slashes and .git extension
            url = url.strip().rstrip('/').replace('.git', '')
            
            # Extract owner and repo from URL
            match = re.search(r'github\.com/([\w-]+)/([\w.-]+)', url)
            if match:
                return match.group(1), match.group(2)
            
            return None
        except Exception as e:
            logger.error(f"Error parsing GitHub URL {url}: {str(e)}")
            return None

    async def fetch_repository_stats(self, repo_url: str) -> Dict:
        """
        Fetch repository statistics from GitHub API.
        All blocking GitHub API calls are wrapped in anyio.to_thread.run_sync.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Dict with repository statistics
        """
        if not self.github:
            raise Exception("GitHub client not initialized")
        
        try:
            # Parse repo URL
            parsed = self._parse_repo_url(repo_url)
            if not parsed:
                raise ValueError(f"Invalid GitHub URL: {repo_url}")
            
            owner, repo_name = parsed
            
            # Fetch repository (blocking call wrapped in thread)
            repo = await anyio.to_thread.run_sync(
                lambda: self.github.get_repo(f"{owner}/{repo_name}")
            )
            
            # Get languages (blocking call wrapped in thread)
            languages = await anyio.to_thread.run_sync(repo.get_languages)
            
            # Get commits count (blocking call wrapped in thread)
            commits_count = await anyio.to_thread.run_sync(
                lambda: repo.get_commits().totalCount
            )
            
            # Get contributors count (blocking call wrapped in thread)
            contributors_count = await anyio.to_thread.run_sync(
                lambda: repo.get_contributors().totalCount
            )
            
            # Extract statistics
            stats = {
                'commits': commits_count,
                'stars': repo.stargazers_count,
                'forks': repo.forks_count,
                'languages': languages,
                'contributors': contributors_count,
                'last_updated': repo.updated_at.isoformat() if repo.updated_at else None,
                'description': repo.description,
                'created_at': repo.created_at.isoformat() if repo.created_at else None,
                'default_branch': repo.default_branch,
                'open_issues': repo.open_issues_count,
                'watchers': repo.watchers_count
            }
            
            return stats
            
        except GithubException as e:
            if e.status == 404:
                logger.warning(f"Repository not found or private: {repo_url}")
                raise ValueError("Repository not found or is private")
            elif e.status == 403:
                logger.warning("GitHub API rate limit exceeded")
                raise ValueError("GitHub API rate limit exceeded. Please try again later.")
            else:
                logger.error(f"GitHub API error: {str(e)}")
                raise ValueError(f"GitHub API error: {str(e)}")
        except Exception as e:
            logger.error(f"Error fetching repository stats: {str(e)}")
            raise

    def extract_tech_stack(self, languages: Dict[str, int], readme_content: Optional[str] = None) -> List[str]:
        """
        Convert GitHub languages to tech stack list.
        
        Args:
            languages: Dict with language: bytes from GitHub
            readme_content: Optional README content for framework detection
            
        Returns:
            List of technologies used
        """
        tech_stack = []
        
        # Add primary languages (sorted by bytes, top 5)
        if languages:
            sorted_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)
            tech_stack.extend([lang for lang, _ in sorted_languages[:5]])
        
        # Parse README for framework mentions (if provided)
        if readme_content:
            frameworks = [
                'React', 'Angular', 'Vue', 'Django', 'Flask', 'FastAPI', 'Express',
                'Spring', 'TensorFlow', 'PyTorch', 'Keras', 'scikit-learn',
                'Node.js', 'Next.js', 'Nuxt.js', 'React Native', 'Flutter',
                'Docker', 'Kubernetes', 'PostgreSQL', 'MongoDB', 'Redis'
            ]
            
            readme_lower = readme_content.lower()
            for framework in frameworks:
                if framework.lower() in readme_lower and framework not in tech_stack:
                    tech_stack.append(framework)
        
        return tech_stack

    async def sync_student_github_projects(
        self,
        student: Student,
        db: AsyncSession
    ) -> Dict:
        """
        Sync student's GitHub repositories to their profile.
        
        Args:
            student: Student object
            db: Database session
            
        Returns:
            Dict with sync results (projects_synced, projects_created, projects_updated, errors)
        """
        if not self.github:
            raise Exception("GitHub client not initialized")
        
        results = {
            'projects_synced': 0,
            'projects_created': 0,
            'projects_updated': 0,
            'errors': []
        }
        
        try:
            # Extract GitHub username from student's github_url
            if not student.github_url:
                raise ValueError("Student does not have a GitHub URL set")
            
            # Parse username from URL (e.g., https://github.com/username)
            username_match = re.search(r'github\.com/([\w-]+)', student.github_url)
            if not username_match:
                raise ValueError("Invalid GitHub URL format")
            
            username = username_match.group(1)
            
            # Get user's repositories (blocking call wrapped in thread)
            try:
                user = await anyio.to_thread.run_sync(
                    lambda: self.github.get_user(username)
                )
                repos = await anyio.to_thread.run_sync(
                    lambda: user.get_repos(type='public')
                )
                # Convert to list to make it subscriptable for iteration
                repos_list = await anyio.to_thread.run_sync(
                    lambda: list(repos)
                )
            except GithubException as e:
                if e.status == 404:
                    raise ValueError(f"GitHub user '{username}' not found")
                elif e.status == 403:
                    raise ValueError("GitHub API rate limit exceeded")
                else:
                    raise ValueError(f"GitHub API error: {str(e)}")
            
            # Process each repository
            for repo in repos_list:
                try:
                    # Check if project already exists (match by github_url)
                    repo_url = repo.html_url
                    
                    query = select(Project).where(
                        Project.github_url == repo_url
                    )
                    result = await db.execute(query)
                    existing_project = result.scalar_one_or_none()
                    
                    # Get repository stats (blocking calls wrapped in thread)
                    languages = await anyio.to_thread.run_sync(repo.get_languages)
                    tech_stack = self.extract_tech_stack(languages)
                    
                    # Get commits count with limit (blocking call)
                    commits_total = await anyio.to_thread.run_sync(
                        lambda: repo.get_commits().totalCount
                    )
                    
                    repo_stats = {
                        'commits': commits_total if commits_total < 1000 else 1000,  # Limit for performance
                        'stars': repo.stargazers_count,
                        'forks': repo.forks_count,
                        'languages': languages,
                        'last_updated': repo.updated_at.isoformat() if repo.updated_at else None
                    }
                    
                    if existing_project:
                        # Update existing project
                        existing_project.github_repo_stats = repo_stats
                        existing_project.github_last_synced = datetime.utcnow()
                        
                        # Update tech stack if empty
                        if not existing_project.tech_stack and tech_stack:
                            existing_project.tech_stack = tech_stack
                        
                        results['projects_updated'] += 1
                    else:
                        # Create new project
                        new_project = Project(
                            student_id=student.id,
                            title=repo.name.replace('-', ' ').replace('_', ' ').title(),
                            description=repo.description or f"GitHub repository: {repo.name}",
                            tech_stack=tech_stack,
                            github_url=repo_url,
                            start_date=repo.created_at.date() if repo.created_at else None,
                            github_repo_stats=repo_stats,
                            github_last_synced=datetime.utcnow(),
                            project_type='personal'
                        )
                        
                        db.add(new_project)
                        results['projects_created'] += 1
                    
                    results['projects_synced'] += 1
                    
                except Exception as repo_error:
                    error_msg = f"Error processing repo {repo.name}: {str(repo_error)}"
                    logger.error(error_msg)
                    results['errors'].append(error_msg)
                    continue
            
            # Commit changes
            await db.commit()
            
            logger.info(f"GitHub sync completed for student {student.id}: {results}")
            return results
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Error syncing GitHub projects for student {student.id}: {str(e)}")
            raise

    async def sync_single_repository(
        self,
        student: Student,
        repo_url: str,
        db: AsyncSession
    ) -> Dict:
        """
        Sync a single GitHub repository to student's profile.
        
        Args:
            student: Student object
            repo_url: GitHub repository URL
            db: Database session
            
        Returns:
            Dict with sync results (projects_synced, projects_created, projects_updated, errors)
        """
        if not self.github:
            raise Exception("GitHub client not initialized")
        
        results = {
            'projects_synced': 0,
            'projects_created': 0,
            'projects_updated': 0,
            'errors': []
        }
        
        try:
            # Validate URL
            if not self.validate_github_url(repo_url):
                raise ValueError("Invalid GitHub repository URL")
            
            # Parse repo URL
            parsed = self._parse_repo_url(repo_url)
            if not parsed:
                raise ValueError(f"Invalid GitHub URL: {repo_url}")
            
            owner, repo_name = parsed
            
            # Fetch repository (blocking call wrapped in thread)
            try:
                repo = await anyio.to_thread.run_sync(
                    lambda: self.github.get_repo(f"{owner}/{repo_name}")
                )
            except GithubException as e:
                if e.status == 404:
                    raise ValueError(f"Repository not found or is private: {repo_url}")
                elif e.status == 403:
                    raise ValueError("GitHub API rate limit exceeded")
                else:
                    raise ValueError(f"GitHub API error: {str(e)}")
            
            # Check if project already exists
            query = select(Project).where(
                Project.github_url == repo_url
            )
            result = await db.execute(query)
            existing_project = result.scalar_one_or_none()
            
            # Get repository stats (blocking calls wrapped in thread)
            languages = await anyio.to_thread.run_sync(repo.get_languages)
            tech_stack = self.extract_tech_stack(languages)
            
            # Get commits count with limit (blocking call)
            commits_total = await anyio.to_thread.run_sync(
                lambda: repo.get_commits().totalCount
            )
            
            repo_stats = {
                'commits': commits_total if commits_total < 1000 else 1000,
                'stars': repo.stargazers_count,
                'forks': repo.forks_count,
                'languages': languages,
                'last_updated': repo.updated_at.isoformat() if repo.updated_at else None
            }
            
            if existing_project:
                # Update existing project
                existing_project.github_repo_stats = repo_stats
                existing_project.github_last_synced = datetime.utcnow()
                
                # Update tech stack if empty
                if not existing_project.tech_stack and tech_stack:
                    existing_project.tech_stack = tech_stack
                
                results['projects_updated'] += 1
            else:
                # Create new project
                new_project = Project(
                    student_id=student.id,
                    title=repo.name.replace('-', ' ').replace('_', ' ').title(),
                    description=repo.description or f"GitHub repository: {repo.name}",
                    tech_stack=tech_stack,
                    github_url=repo_url,
                    start_date=repo.created_at.date() if repo.created_at else None,
                    github_repo_stats=repo_stats,
                    github_last_synced=datetime.utcnow(),
                    project_type='personal'
                )
                
                db.add(new_project)
                results['projects_created'] += 1
            
            results['projects_synced'] += 1
            
            # Commit changes
            await db.commit()
            
            logger.info(f"Synced single GitHub repo {repo_url} for student {student.id}")
            return results
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Error syncing single GitHub repo {repo_url}: {str(e)}")
            raise

    async def update_project_github_stats(
        self,
        project: Project,
        db: AsyncSession
    ) -> bool:
        """
        Update project's GitHub stats with latest data.
        
        Args:
            project: Project object
            db: Database session
            
        Returns:
            True if successful, False otherwise
        """
        if not self.github:
            logger.warning("GitHub client not initialized")
            return False
        
        try:
            if not project.github_url:
                return False
            
            # Fetch latest stats
            stats = await self.fetch_repository_stats(project.github_url)
            
            # Update project
            project.github_repo_stats = {
                'commits': stats.get('commits'),
                'stars': stats.get('stars'),
                'forks': stats.get('forks'),
                'languages': stats.get('languages'),
                'last_updated': stats.get('last_updated')
            }
            project.github_last_synced = datetime.utcnow()
            
            # Commit changes
            await db.commit()
            
            logger.info(f"Updated GitHub stats for project {project.id}")
            return True
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Error updating GitHub stats for project {project.id}: {str(e)}")
            return False

