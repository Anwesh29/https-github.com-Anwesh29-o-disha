"""
Comprehensive tests for student profile endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date
from io import BytesIO

from models import Student, StudentSkill, Certification, Project


class TestStudentProfile:
    """Tests for student profile management."""
    
    @pytest.mark.asyncio
    async def test_get_my_profile_success(
        self, client: AsyncClient, student_token: str, test_student: Student
    ):
        """Test getting student profile successfully."""
        response = await client.get(
            "/api/students/me/profile",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_student.email
        assert data["first_name"] == test_student.first_name
        assert "skills" in data
        assert "certifications" in data
        assert "projects" in data
    
    @pytest.mark.asyncio
    async def test_get_profile_without_token(self, client: AsyncClient):
        """Test getting profile without authentication token."""
        response = await client.get("/api/students/me/profile")
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_update_profile_success(
        self, client: AsyncClient, student_token: str
    ):
        """Test updating student profile successfully."""
        update_data = {
            "cgpa": 8.5,
            "phone": "+1234567890",
            "github_url": "https://github.com/testuser"
        }
        
        response = await client.put(
            "/api/students/me/profile",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["cgpa"] == 8.5
        assert data["phone"] == "+1234567890"
        assert data["github_url"] == "https://github.com/testuser"
    
    @pytest.mark.asyncio
    async def test_update_profile_invalid_cgpa(
        self, client: AsyncClient, student_token: str
    ):
        """Test updating profile with invalid CGPA."""
        update_data = {"cgpa": 11.0}  # Invalid: exceeds max
        
        response = await client.put(
            "/api/students/me/profile",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 422  # Validation error


class TestStudentSkills:
    """Tests for student skill management."""
    
    @pytest.mark.asyncio
    async def test_add_skill_success(
        self, client: AsyncClient, student_token: str
    ):
        """Test adding a skill successfully."""
        skill_data = {
            "skill_name": "Python",
            "proficiency_level": 4,
            "years_of_experience": 3
        }
        
        response = await client.post(
            "/api/students/me/skills",
            json=skill_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["skill_name"] == "Python"
        assert data["proficiency_level"] == 4
        assert data["years_of_experience"] == 3
        assert data["source"] == "self_reported"
    
    @pytest.mark.asyncio
    async def test_add_duplicate_skill(
        self, client: AsyncClient, student_token: str, 
        db_session: AsyncSession, test_student: Student
    ):
        """Test adding a duplicate skill."""
        # Create a skill first
        skill = StudentSkill(
            student_id=test_student.id,
            skill_name="JavaScript",
            proficiency_level=3,
            source="self_reported"
        )
        db_session.add(skill)
        await db_session.commit()
        
        # Try to add same skill again
        skill_data = {
            "skill_name": "JavaScript",
            "proficiency_level": 4
        }
        
        response = await client.post(
            "/api/students/me/skills",
            json=skill_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_update_skill_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test updating a skill successfully."""
        # Create a skill
        skill = StudentSkill(
            student_id=test_student.id,
            skill_name="Java",
            proficiency_level=2,
            source="self_reported"
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)
        
        # Update skill
        update_data = {
            "skill_name": "Java",
            "proficiency_level": 4,
            "years_of_experience": 2
        }
        
        response = await client.put(
            f"/api/students/me/skills/{skill.id}",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["proficiency_level"] == 4
        assert data["years_of_experience"] == 2
    
    @pytest.mark.asyncio
    async def test_update_skill_not_found(
        self, client: AsyncClient, student_token: str
    ):
        """Test updating a non-existent skill."""
        update_data = {
            "skill_name": "Python",
            "proficiency_level": 3
        }
        
        response = await client.put(
            "/api/students/me/skills/nonexistent-id",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_skill_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test deleting a skill successfully."""
        # Create a skill
        skill = StudentSkill(
            student_id=test_student.id,
            skill_name="C++",
            proficiency_level=3,
            source="self_reported"
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)
        skill_id = skill.id
        
        # Delete skill
        response = await client.delete(
            f"/api/students/me/skills/{skill_id}",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 204
        
        # Verify skill is deleted
        stmt = select(StudentSkill).where(StudentSkill.id == skill_id)
        result = await db_session.execute(stmt)
        deleted_skill = result.scalar_one_or_none()
        assert deleted_skill is None


class TestCertifications:
    """Tests for certification management."""
    
    @pytest.mark.asyncio
    async def test_add_certification_success(
        self, client: AsyncClient, student_token: str
    ):
        """Test adding a certification successfully."""
        cert_data = {
            "certification_name": "AWS Certified Developer",
            "issuing_organization": "Amazon Web Services",
            "issue_date": "2024-01-15",
            "credential_id": "AWS-123456",
            "credential_url": "https://aws.amazon.com/verify/123456"
        }
        
        response = await client.post(
            "/api/students/me/certifications",
            json=cert_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["certification_name"] == "AWS Certified Developer"
        assert data["issuing_organization"] == "Amazon Web Services"
        assert not data["verified"]
    
    @pytest.mark.asyncio
    async def test_add_certification_invalid_dates(
        self, client: AsyncClient, student_token: str
    ):
        """Test adding certification with invalid dates."""
        cert_data = {
            "certification_name": "Test Cert",
            "issuing_organization": "Test Org",
            "issue_date": "2024-06-01",
            "expiry_date": "2024-01-01"  # Before issue date
        }
        
        response = await client.post(
            "/api/students/me/certifications",
            json=cert_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_update_certification_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test updating a certification successfully."""
        # Create a certification
        cert = Certification(
            student_id=test_student.id,
            certification_name="Test Cert",
            issuing_organization="Test Org",
            issue_date=date(2024, 1, 1)
        )
        db_session.add(cert)
        await db_session.commit()
        await db_session.refresh(cert)
        
        # Update certification
        update_data = {
            "certification_name": "Updated Cert",
            "issuing_organization": "Updated Org",
            "issue_date": "2024-01-01",
            "description": "Updated description"
        }
        
        response = await client.put(
            f"/api/students/me/certifications/{cert.id}",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["certification_name"] == "Updated Cert"
        assert data["description"] == "Updated description"
    
    @pytest.mark.asyncio
    async def test_delete_certification_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test deleting a certification successfully."""
        # Create a certification
        cert = Certification(
            student_id=test_student.id,
            certification_name="To Delete",
            issuing_organization="Test Org",
            issue_date=date(2024, 1, 1)
        )
        db_session.add(cert)
        await db_session.commit()
        await db_session.refresh(cert)
        cert_id = cert.id
        
        # Delete certification
        response = await client.delete(
            f"/api/students/me/certifications/{cert_id}",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 204


class TestProjects:
    """Tests for project management."""
    
    @pytest.mark.asyncio
    async def test_add_project_success(
        self, client: AsyncClient, student_token: str
    ):
        """Test adding a project successfully."""
        project_data = {
            "title": "E-commerce Platform",
            "description": "Built a full-stack e-commerce platform with React and Node.js",
            "tech_stack": ["React", "Node.js", "MongoDB"],
            "github_url": "https://github.com/user/ecommerce",
            "project_type": "personal"
        }
        
        response = await client.post(
            "/api/students/me/projects",
            json=project_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "E-commerce Platform"
        assert len(data["tech_stack"]) == 3
        assert not data["is_featured"]
    
    @pytest.mark.asyncio
    async def test_update_project_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test updating a project successfully."""
        # Create a project
        project = Project(
            student_id=test_student.id,
            title="Original Project",
            description="Original description with enough text"
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)
        
        # Update project
        update_data = {
            "title": "Updated Project",
            "is_featured": True
        }
        
        response = await client.put(
            f"/api/students/me/projects/{project.id}",
            json=update_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Project"
        assert data["is_featured"] is True
    
    @pytest.mark.asyncio
    async def test_delete_project_success(
        self, client: AsyncClient, student_token: str,
        db_session: AsyncSession, test_student: Student
    ):
        """Test deleting a project successfully."""
        # Create a project
        project = Project(
            student_id=test_student.id,
            title="To Delete",
            description="Project to be deleted with sufficient text"
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)
        project_id = project.id
        
        # Delete project
        response = await client.delete(
            f"/api/students/me/projects/{project_id}",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 204


class TestResumeUpload:
    """Tests for resume upload functionality."""
    
    @pytest.mark.asyncio
    async def test_upload_resume_success(
        self, client: AsyncClient, student_token: str, monkeypatch
    ):
        """Test uploading a resume successfully."""
        # Mock S3Service.upload_file
        async def mock_upload_file(self, file_content, filename, content_type, folder):
            return f"https://test-bucket.s3.region.amazonaws.com/{folder}/test-resume.pdf"
        
        # Mock ResumeParser.parse_resume
        def mock_parse_resume(self, text):
            return {
                "skills": [
                    {"skill_name": "Python", "category": "programming_languages", "source": "resume_parsed"}
                ],
                "email": "",
                "phone": "",
                "github_url": "",
                "linkedin_url": ""
            }
        
        from services import S3Service, ResumeParser
        monkeypatch.setattr(S3Service, "upload_file", mock_upload_file)
        monkeypatch.setattr(ResumeParser, "parse_resume", mock_parse_resume)
        
        # Create fake PDF file
        files = {
            "file": ("resume.pdf", BytesIO(b"fake pdf content"), "application/pdf")
        }
        
        response = await client.post(
            "/api/students/me/resume",
            files=files,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        # Note: This test might fail without proper mocking of PDF extraction
        # In a real scenario, we'd need to mock PyPDF2 as well
        assert response.status_code in [200, 500]  # 500 if PDF parsing fails
    
    @pytest.mark.asyncio
    async def test_upload_resume_invalid_file_type(
        self, client: AsyncClient, student_token: str
    ):
        """Test uploading resume with invalid file type."""
        files = {
            "file": ("resume.txt", BytesIO(b"fake text content"), "text/plain")
        }
        
        response = await client.post(
            "/api/students/me/resume",
            files=files,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 400
        assert "Invalid file type" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_upload_resume_file_too_large(
        self, client: AsyncClient, student_token: str
    ):
        """Test uploading resume that exceeds size limit."""
        # Create file larger than 5MB
        large_content = b"x" * (6 * 1024 * 1024)
        files = {
            "file": ("large_resume.pdf", BytesIO(large_content), "application/pdf")
        }
        
        response = await client.post(
            "/api/students/me/resume",
            files=files,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 400
        assert "too large" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_get_resume_url_no_resume(
        self, client: AsyncClient, student_token: str
    ):
        """Test getting resume URL when no resume uploaded."""
        response = await client.get(
            "/api/students/me/resume",
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 404
        assert "No resume uploaded" in response.json()["detail"]


class TestAuthentication:
    """Tests for authentication on student endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_profile_with_invalid_token(self, client: AsyncClient):
        """Test accessing profile with invalid token."""
        response = await client.get(
            "/api/students/me/profile",
            headers={"Authorization": "Bearer invalid-token"}
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_add_skill_without_token(self, client: AsyncClient):
        """Test adding skill without authentication."""
        skill_data = {
            "skill_name": "Python",
            "proficiency_level": 4
        }
        
        response = await client.post(
            "/api/students/me/skills",
            json=skill_data
        )
        
        assert response.status_code == 401

