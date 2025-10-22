"""
Vector Search Service for Semantic Matching

Manages Weaviate vector database operations for AI-powered semantic search using
BERT embeddings (768-dimensional all-mpnet-base-v2 model).
"""

import logging
from typing import List, Dict, Optional
import numpy as np
from datetime import datetime

# Initialize logger before any logging calls
logger = logging.getLogger(__name__)

try:
    import weaviate
    from weaviate.auth import AuthApiKey
    WEAVIATE_AVAILABLE = True
except ImportError:
    WEAVIATE_AVAILABLE = False
    logger.warning("weaviate-client not installed. Semantic search will be disabled.")

from sentence_transformers import SentenceTransformer

from config import settings
from models.student import Student
from models.job import Job


class VectorSearchService:
    """Service for managing Weaviate vector database operations and semantic search"""
    
    def __init__(self):
        """Initialize Weaviate client and sentence-transformers model"""
        self.client = None
        self.embedding_model = None
        self._model_loaded = False
        
        if not WEAVIATE_AVAILABLE:
            logger.warning("Weaviate client not available. Semantic search disabled.")
            return
        
        try:
            # Initialize Weaviate client
            if settings.WEAVIATE_API_KEY:
                self.client = weaviate.Client(
                    url=settings.WEAVIATE_URL,
                    auth_client_secret=AuthApiKey(api_key=settings.WEAVIATE_API_KEY)
                )
            else:
                self.client = weaviate.Client(url=settings.WEAVIATE_URL)
            
            # Test connection
            if self.client.is_ready():
                logger.info(f"Weaviate client connected to {settings.WEAVIATE_URL}")
                self._initialize_schema()
            else:
                logger.warning("Weaviate is not ready. Semantic search will be disabled.")
                self.client = None
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate client: {e}")
            self.client = None
    
    def _load_embedding_model(self):
        """Lazy load sentence-transformers model (420MB download)"""
        if not self._model_loaded:
            try:
                logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
                self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
                self._model_loaded = True
                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise
    
    def _initialize_schema(self):
        """Create Weaviate schema if not exists"""
        if not self.client:
            return
        
        try:
            # Check if StudentProfiles class exists
            schema = self.client.schema.get()
            existing_classes = [cls["class"] for cls in schema.get("classes", [])]
            
            # Create StudentProfiles class
            if settings.WEAVIATE_STUDENT_INDEX not in existing_classes:
                student_class = {
                    "class": settings.WEAVIATE_STUDENT_INDEX,
                    "description": "Student profile embeddings for semantic search",
                    "vectorizer": "none",  # We provide embeddings externally
                    "properties": [
                        {
                            "name": "student_id",
                            "dataType": ["string"],
                            "description": "Student UUID"
                        },
                        {
                            "name": "branch",
                            "dataType": ["string"],
                            "description": "Academic branch (CSE, ECE, etc.)"
                        },
                        {
                            "name": "year",
                            "dataType": ["int"],
                            "description": "Current academic year"
                        },
                        {
                            "name": "college_id",
                            "dataType": ["string"],
                            "description": "College UUID"
                        },
                        {
                            "name": "skills_text",
                            "dataType": ["text"],
                            "description": "Comma-separated skills list"
                        },
                        {
                            "name": "profile_text",
                            "dataType": ["text"],
                            "description": "Full profile text for embedding"
                        },
                        {
                            "name": "updated_at",
                            "dataType": ["date"],
                            "description": "Last update timestamp"
                        }
                    ],
                    "vectorIndexConfig": {
                        "distance": "cosine"
                    }
                }
                self.client.schema.create_class(student_class)
                logger.info(f"Created Weaviate class: {settings.WEAVIATE_STUDENT_INDEX}")
            
            # Create JobPostings class
            if settings.WEAVIATE_JOB_INDEX not in existing_classes:
                job_class = {
                    "class": settings.WEAVIATE_JOB_INDEX,
                    "description": "Job posting embeddings for semantic search",
                    "vectorizer": "none",
                    "properties": [
                        {
                            "name": "job_id",
                            "dataType": ["string"],
                            "description": "Job UUID"
                        },
                        {
                            "name": "title",
                            "dataType": ["string"],
                            "description": "Job title"
                        },
                        {
                            "name": "company_id",
                            "dataType": ["string"],
                            "description": "Employer UUID"
                        },
                        {
                            "name": "job_type",
                            "dataType": ["string"],
                            "description": "Job type (full-time, internship, etc.)"
                        },
                        {
                            "name": "location",
                            "dataType": ["string"],
                            "description": "Job location"
                        },
                        {
                            "name": "description_text",
                            "dataType": ["text"],
                            "description": "Job description text"
                        },
                        {
                            "name": "skills_text",
                            "dataType": ["text"],
                            "description": "Required and preferred skills"
                        },
                        {
                            "name": "updated_at",
                            "dataType": ["date"],
                            "description": "Last update timestamp"
                        }
                    ],
                    "vectorIndexConfig": {
                        "distance": "cosine"
                    }
                }
                self.client.schema.create_class(job_class)
                logger.info(f"Created Weaviate class: {settings.WEAVIATE_JOB_INDEX}")
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate schema: {e}")
            raise
    
    def generate_student_embedding(self, student: Student) -> np.ndarray:
        """
        Generate 768-dimensional embedding from student profile
        
        Args:
            student: Student model instance with relationships loaded
            
        Returns:
            768-dimensional numpy array (normalized)
        """
        if not self._model_loaded:
            self._load_embedding_model()
        
        # Build comprehensive profile text
        profile_parts = [
            f"Student Profile: {student.first_name} {student.last_name}",
            f"Branch: {student.branch}, Year: {student.year}"
        ]
        
        # Add skills with proficiency (top 10)
        if hasattr(student, 'skills') and student.skills:
            skills_sorted = sorted(student.skills, key=lambda s: s.proficiency_level, reverse=True)[:10]
            skills_text = ", ".join([f"{s.skill_name} ({s.proficiency_level})" for s in skills_sorted])
            profile_parts.append(f"Skills: {skills_text}")
        
        # Add projects (top 5)
        if hasattr(student, 'projects') and student.projects:
            projects = student.projects[:5]
            for project in projects:
                tech_stack = project.technologies_used if project.technologies_used else ""
                profile_parts.append(f"Project: {project.title}. {tech_stack}")
        
        # Add certifications
        if hasattr(student, 'certifications') and student.certifications:
            certs_text = ", ".join([c.certification_name for c in student.certifications])
            profile_parts.append(f"Certifications: {certs_text}")
        
        # Add education
        if hasattr(student, 'college') and student.college:
            cgpa_text = f", CGPA: {student.cgpa}" if student.cgpa else ""
            profile_parts.append(f"Education: {student.college.name}{cgpa_text}")
        
        profile_text = ". ".join(profile_parts) + "."
        
        # Generate embedding
        embedding = self.embedding_model.encode(
            profile_text,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        
        return embedding
    
    def generate_job_embedding(self, job: Job) -> np.ndarray:
        """
        Generate 768-dimensional embedding from job posting
        
        Args:
            job: Job model instance with relationships loaded
            
        Returns:
            768-dimensional numpy array (normalized)
        """
        if not self._model_loaded:
            self._load_embedding_model()
        
        # Build job text
        job_parts = []
        
        # Basic info
        company_name = job.employer.company_name if hasattr(job, 'employer') and job.employer else "Company"
        job_parts.append(f"Job Posting: {job.title} at {company_name}")
        job_parts.append(f"Type: {job.job_type}. Location: {job.location}")
        
        # Description (first 500 chars)
        if job.description:
            desc_text = job.description[:500]
            job_parts.append(f"Description: {desc_text}")
        
        # Skills
        if hasattr(job, 'skills') and job.skills:
            required_skills = [s.skill_name for s in job.skills if (s.importance or '').lower() == 'required']
            preferred_skills = [s.skill_name for s in job.skills if (s.importance or '').lower() == 'preferred']
            
            if required_skills:
                job_parts.append(f"Required Skills: {', '.join(required_skills)}")
            if preferred_skills:
                job_parts.append(f"Preferred Skills: {', '.join(preferred_skills)}")
        
        job_text = ". ".join(job_parts) + "."
        
        # Generate embedding
        embedding = self.embedding_model.encode(
            job_text,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        
        return embedding
    
    async def index_student(self, student: Student) -> Optional[str]:
        """
        Index student profile in Weaviate
        
        Args:
            student: Student model instance
            
        Returns:
            Weaviate object ID or None if failed
        """
        if not self.client:
            logger.warning("Weaviate client not available. Skipping indexing.")
            return None
        
        try:
            # Generate embedding
            embedding = self.generate_student_embedding(student)
            
            # Build metadata
            skills_text = ""
            if hasattr(student, 'skills') and student.skills:
                skills_text = ", ".join([s.skill_name for s in student.skills])
            
            metadata = {
                "student_id": student.id,
                "branch": student.branch or "",
                "year": student.year or 0,
                "college_id": student.college_id or "",
                "skills_text": skills_text,
                "profile_text": "",  # Optional: store full text
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Upsert to Weaviate (using student.id as UUID for idempotency)
            # Use replace for idempotent writes
            try:
                self.client.data_object.replace(
                    data_object=metadata,
                    class_name=settings.WEAVIATE_STUDENT_INDEX,
                    vector=embedding.tolist(),
                    uuid=student.id
                )
            except Exception as e:
                # If replace fails (object doesn't exist), create it
                logger.warning(f"Replace failed for student {student.id}, creating new: {e}")
                self.client.data_object.create(
                    data_object=metadata,
                    class_name=settings.WEAVIATE_STUDENT_INDEX,
                    vector=embedding.tolist(),
                    uuid=student.id
                )
            
            logger.info(f"Indexed student {student.id} in Weaviate")
            return student.id
        except Exception as e:
            logger.error(f"Failed to index student {student.id}: {e}")
            return None
    
    async def index_job(self, job: Job) -> Optional[str]:
        """
        Index job posting in Weaviate
        
        Args:
            job: Job model instance
            
        Returns:
            Weaviate object ID or None if failed
        """
        if not self.client:
            logger.warning("Weaviate client not available. Skipping indexing.")
            return None
        
        try:
            # Generate embedding
            embedding = self.generate_job_embedding(job)
            
            # Build metadata
            skills_text = ""
            if hasattr(job, 'skills') and job.skills:
                skills_text = ", ".join([s.skill_name for s in job.skills])
            
            company_name = job.employer.company_name if hasattr(job, 'employer') and job.employer else ""
            
            metadata = {
                "job_id": job.id,
                "title": job.title or "",
                "company_id": job.employer_id or "",
                "job_type": job.job_type or "",
                "location": job.location or "",
                "description_text": job.description[:500] if job.description else "",
                "skills_text": skills_text,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Upsert to Weaviate
            # Use replace for idempotent writes
            try:
                self.client.data_object.replace(
                    data_object=metadata,
                    class_name=settings.WEAVIATE_JOB_INDEX,
                    vector=embedding.tolist(),
                    uuid=job.id
                )
            except Exception as e:
                # If replace fails (object doesn't exist), create it
                logger.warning(f"Replace failed for job {job.id}, creating new: {e}")
                self.client.data_object.create(
                    data_object=metadata,
                    class_name=settings.WEAVIATE_JOB_INDEX,
                    vector=embedding.tolist(),
                    uuid=job.id
                )
            
            logger.info(f"Indexed job {job.id} in Weaviate")
            return job.id
        except Exception as e:
            logger.error(f"Failed to index job {job.id}: {e}")
            return None
    
    async def search_similar_students(
        self,
        query_text: str,
        filters: Optional[Dict] = None,
        top_k: int = 20
    ) -> List[Dict]:
        """
        Search for similar students using semantic similarity
        
        Args:
            query_text: Natural language search query
            filters: Optional filters (branch, year, college_id)
            top_k: Number of results to return
            
        Returns:
            List of dicts with student_id, similarity_score, metadata
        """
        if not self.client:
            logger.warning("Weaviate client not available. Returning empty results.")
            return []
        
        try:
            if not self._model_loaded:
                self._load_embedding_model()
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode(
                query_text,
                normalize_embeddings=True,
                show_progress_bar=False
            )
            
            # Build Weaviate query
            query = (
                self.client.query
                .get(settings.WEAVIATE_STUDENT_INDEX, ["student_id", "branch", "year", "skills_text"])
                .with_near_vector({"vector": query_embedding.tolist()})
                .with_limit(top_k)
                .with_additional(["distance", "certainty"])
            )
            
            # Add filters if provided
            if filters:
                where_filters = []
                if "branch" in filters:
                    where_filters.append({
                        "path": ["branch"],
                        "operator": "Equal",
                        "valueString": filters["branch"]
                    })
                if "year" in filters:
                    where_filters.append({
                        "path": ["year"],
                        "operator": "Equal",
                        "valueInt": filters["year"]
                    })
                if "college_id" in filters:
                    where_filters.append({
                        "path": ["college_id"],
                        "operator": "Equal",
                        "valueString": filters["college_id"]
                    })
                
                if where_filters:
                    if len(where_filters) == 1:
                        query = query.with_where(where_filters[0])
                    else:
                        query = query.with_where({
                            "operator": "And",
                            "operands": where_filters
                        })
            
            # Execute query
            result = query.do()
            
            # Parse results
            results = []
            if "data" in result and "Get" in result["data"]:
                items = result["data"]["Get"].get(settings.WEAVIATE_STUDENT_INDEX, [])
                for item in items:
                    # Convert distance to similarity (cosine distance: 0 = identical, 2 = opposite)
                    distance = item.get("_additional", {}).get("distance", 1.0)
                    similarity = 1.0 - (distance / 2.0)  # Normalize to 0-1 range
                    
                    results.append({
                        "student_id": item.get("student_id"),
                        "similarity_score": max(0.0, min(1.0, similarity)),  # Clamp to 0-1
                        "metadata": {
                            "branch": item.get("branch"),
                            "year": item.get("year"),
                            "skills_text": item.get("skills_text")
                        }
                    })
            
            logger.info(f"Found {len(results)} similar students for query: {query_text[:50]}")
            return results
        except Exception as e:
            logger.error(f"Failed to search similar students: {e}")
            return []
    
    async def search_similar_jobs(
        self,
        query_text: str,
        filters: Optional[Dict] = None,
        top_k: int = 20
    ) -> List[Dict]:
        """
        Search for similar jobs using semantic similarity
        
        Args:
            query_text: Natural language search query
            filters: Optional filters (job_type, location)
            top_k: Number of results to return
            
        Returns:
            List of dicts with job_id, similarity_score, metadata
        """
        if not self.client:
            logger.warning("Weaviate client not available. Returning empty results.")
            return []
        
        try:
            if not self._model_loaded:
                self._load_embedding_model()
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode(
                query_text,
                normalize_embeddings=True,
                show_progress_bar=False
            )
            
            # Build Weaviate query
            query = (
                self.client.query
                .get(settings.WEAVIATE_JOB_INDEX, ["job_id", "title", "job_type", "location", "skills_text"])
                .with_near_vector({"vector": query_embedding.tolist()})
                .with_limit(top_k)
                .with_additional(["distance", "certainty"])
            )
            
            # Add filters if provided
            if filters:
                where_filters = []
                if "job_type" in filters:
                    where_filters.append({
                        "path": ["job_type"],
                        "operator": "Equal",
                        "valueString": filters["job_type"]
                    })
                if "location" in filters:
                    where_filters.append({
                        "path": ["location"],
                        "operator": "Equal",
                        "valueString": filters["location"]
                    })
                
                if where_filters:
                    if len(where_filters) == 1:
                        query = query.with_where(where_filters[0])
                    else:
                        query = query.with_where({
                            "operator": "And",
                            "operands": where_filters
                        })
            
            # Execute query
            result = query.do()
            
            # Parse results
            results = []
            if "data" in result and "Get" in result["data"]:
                items = result["data"]["Get"].get(settings.WEAVIATE_JOB_INDEX, [])
                for item in items:
                    distance = item.get("_additional", {}).get("distance", 1.0)
                    similarity = 1.0 - (distance / 2.0)
                    
                    results.append({
                        "job_id": item.get("job_id"),
                        "similarity_score": max(0.0, min(1.0, similarity)),
                        "metadata": {
                            "title": item.get("title"),
                            "job_type": item.get("job_type"),
                            "location": item.get("location"),
                            "skills_text": item.get("skills_text")
                        }
                    })
            
            logger.info(f"Found {len(results)} similar jobs for query: {query_text[:50]}")
            return results
        except Exception as e:
            logger.error(f"Failed to search similar jobs: {e}")
            return []
    
    def calculate_semantic_similarity(self, student: Student, job: Job) -> float:
        """
        Calculate semantic similarity between student and job
        
        Args:
            student: Student model instance
            job: Job model instance
            
        Returns:
            Similarity score (0-1 range)
        """
        if not self._model_loaded:
            try:
                self._load_embedding_model()
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                return 0.0
        
        try:
            # Generate embeddings
            student_embedding = self.generate_student_embedding(student)
            job_embedding = self.generate_job_embedding(job)
            
            # Calculate cosine similarity (embeddings are normalized, so dot product = cosine)
            similarity = float(np.dot(student_embedding, job_embedding))
            
            # Clamp to 0-1 range
            return max(0.0, min(1.0, similarity))
        except Exception as e:
            logger.error(f"Failed to calculate semantic similarity: {e}")
            return 0.0
    
    async def delete_student_embedding(self, student_id: str) -> bool:
        """
        Delete student embedding from Weaviate
        
        Args:
            student_id: Student UUID
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            self.client.data_object.delete(
                uuid=student_id,
                class_name=settings.WEAVIATE_STUDENT_INDEX
            )
            logger.info(f"Deleted student {student_id} from Weaviate")
            return True
        except Exception as e:
            logger.error(f"Failed to delete student embedding: {e}")
            return False
    
    async def delete_job_embedding(self, job_id: str) -> bool:
        """
        Delete job embedding from Weaviate
        
        Args:
            job_id: Job UUID
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            self.client.data_object.delete(
                uuid=job_id,
                class_name=settings.WEAVIATE_JOB_INDEX
            )
            logger.info(f"Deleted job {job_id} from Weaviate")
            return True
        except Exception as e:
            logger.error(f"Failed to delete job embedding: {e}")
            return False
    
    async def batch_index_students(self, students: List[Student]) -> int:
        """
        Batch index multiple students
        
        Args:
            students: List of Student model instances
            
        Returns:
            Count of successfully indexed students
        """
        if not self.client:
            logger.warning("Weaviate client not available. Skipping batch indexing.")
            return 0
        
        count = 0
        try:
            # Pre-delete existing objects for idempotency
            for student in students:
                try:
                    self.client.data_object.delete(
                        uuid=student.id,
                        class_name=settings.WEAVIATE_STUDENT_INDEX
                    )
                except Exception:
                    # Ignore errors if object doesn't exist
                    pass
            
            # Weaviate batch API for efficiency
            with self.client.batch as batch:
                batch.batch_size = 100
                
                for student in students:
                    try:
                        embedding = self.generate_student_embedding(student)
                        
                        skills_text = ""
                        if hasattr(student, 'skills') and student.skills:
                            skills_text = ", ".join([s.skill_name for s in student.skills])
                        
                        metadata = {
                            "student_id": student.id,
                            "branch": student.branch or "",
                            "year": student.year or 0,
                            "college_id": student.college_id or "",
                            "skills_text": skills_text,
                            "profile_text": "",
                            "updated_at": datetime.utcnow().isoformat()
                        }
                        
                        batch.add_data_object(
                            data_object=metadata,
                            class_name=settings.WEAVIATE_STUDENT_INDEX,
                            vector=embedding.tolist(),
                            uuid=student.id
                        )
                        count += 1
                    except Exception as e:
                        logger.error(f"Failed to batch add student {student.id}: {e}")
            
            logger.info(f"Batch indexed {count} students")
            return count
        except Exception as e:
            logger.error(f"Failed to batch index students: {e}")
            return count
    
    async def batch_index_jobs(self, jobs: List[Job]) -> int:
        """
        Batch index multiple jobs
        
        Args:
            jobs: List of Job model instances
            
        Returns:
            Count of successfully indexed jobs
        """
        if not self.client:
            logger.warning("Weaviate client not available. Skipping batch indexing.")
            return 0
        
        count = 0
        try:
            # Pre-delete existing objects for idempotency
            for job in jobs:
                try:
                    self.client.data_object.delete(
                        uuid=job.id,
                        class_name=settings.WEAVIATE_JOB_INDEX
                    )
                except Exception:
                    # Ignore errors if object doesn't exist
                    pass
            
            with self.client.batch as batch:
                batch.batch_size = 100
                
                for job in jobs:
                    try:
                        embedding = self.generate_job_embedding(job)
                        
                        skills_text = ""
                        if hasattr(job, 'skills') and job.skills:
                            skills_text = ", ".join([s.skill_name for s in job.skills])
                        
                        metadata = {
                            "job_id": job.id,
                            "title": job.title or "",
                            "company_id": job.employer_id or "",
                            "job_type": job.job_type or "",
                            "location": job.location or "",
                            "description_text": job.description[:500] if job.description else "",
                            "skills_text": skills_text,
                            "updated_at": datetime.utcnow().isoformat()
                        }
                        
                        batch.add_data_object(
                            data_object=metadata,
                            class_name=settings.WEAVIATE_JOB_INDEX,
                            vector=embedding.tolist(),
                            uuid=job.id
                        )
                        count += 1
                    except Exception as e:
                        logger.error(f"Failed to batch add job {job.id}: {e}")
            
            logger.info(f"Batch indexed {count} jobs")
            return count
        except Exception as e:
            logger.error(f"Failed to batch index jobs: {e}")
            return count
    
    def get_index_stats(self) -> Dict:
        """
        Get statistics about indexed objects
        
        Returns:
            Dict with students_indexed, jobs_indexed, index_health
        """
        if not self.client:
            return {
                "students_indexed": 0,
                "jobs_indexed": 0,
                "index_health": "unavailable"
            }
        
        try:
            # Count students
            student_result = self.client.query.aggregate(settings.WEAVIATE_STUDENT_INDEX).with_meta_count().do()
            students_count = student_result.get("data", {}).get("Aggregate", {}).get(settings.WEAVIATE_STUDENT_INDEX, [{}])[0].get("meta", {}).get("count", 0)
            
            # Count jobs
            job_result = self.client.query.aggregate(settings.WEAVIATE_JOB_INDEX).with_meta_count().do()
            jobs_count = job_result.get("data", {}).get("Aggregate", {}).get(settings.WEAVIATE_JOB_INDEX, [{}])[0].get("meta", {}).get("count", 0)
            
            return {
                "students_indexed": students_count,
                "jobs_indexed": jobs_count,
                "index_health": "healthy"
            }
        except Exception as e:
            logger.error(f"Failed to get index stats: {e}")
            return {
                "students_indexed": 0,
                "jobs_indexed": 0,
                "index_health": "degraded"
            }

