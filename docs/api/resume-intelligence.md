# Resume Intelligence Suite API Documentation

Complete API reference for the Resume Intelligence Suite endpoints with BERT-based parsing, ATS scoring, quality analysis, resume builder, and A/B testing.

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints require authentication. Include JWT token in headers:

```http
Authorization: Bearer <your_jwt_token>
```

---

## Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/students/me/resume` | Upload resume with enhanced parsing |
| POST | `/students/me/resume/versions` | Upload additional resume version |
| GET | `/students/me/resume/versions` | List all resume versions |
| GET | `/students/me/resume/versions/{id}` | Get specific version details |
| PUT | `/students/me/resume/versions/{id}/primary` | Set version as primary |
| DELETE | `/students/me/resume/versions/{id}` | Delete resume version |
| POST | `/students/me/resume/analyze` | Analyze resume for ATS/quality |
| POST | `/students/me/resume/build` | Generate resume from profile |
| GET | `/students/me/resume/ab-testing` | Get A/B testing results |

---

## 1. Upload Resume with Enhanced Parsing

### `POST /students/me/resume`

Upload a resume file with advanced BERT-based NER parsing, ATS scoring, and quality analysis.

**Request:**

```http
POST /api/students/me/resume
Content-Type: multipart/form-data

file: (binary)
```

**Response:** `200 OK`

```json
{
  "message": "Resume uploaded successfully",
  "resume_url": "https://s3.amazonaws.com/bucket/resume-uuid.pdf",
  "extracted_skills": [
    "Python",
    "React",
    "Machine Learning",
    "Docker",
    "PostgreSQL"
  ],
  "version_id": "550e8400-e29b-41d4-a716-446655440000",
  "ats_score": 85,
  "quality_score": 78,
  "recommendations": [
    "Add more action verbs in experience section",
    "Quantify achievements with metrics (e.g., increased by 25%)",
    "Ensure consistent date formatting (MM/YYYY recommended)"
  ]
}
```

**Processing:**
1. Upload file to S3
2. Extract text (PyPDF2 for PDF, python-docx for DOCX)
3. Run BERT NER for skill extraction and experience timeline
4. Calculate ATS score (format, keywords, structure, readability)
5. Calculate quality score (content, action verbs, quantification, formatting)
6. Create ResumeVersion with `is_primary=true`
7. Update student.resume_url

**Supported File Types:**
- PDF (`.pdf`)
- Microsoft Word (`.docx`)

**File Size Limit:** 5 MB

---

## 2. Upload Additional Resume Version

### `POST /students/me/resume/versions`

Upload a new resume version without replacing the primary resume.

**Request:**

```http
POST /api/students/me/resume/versions
Content-Type: multipart/form-data

file: (binary)
version_name: "Software Engineer Resume"
version_type: "technical"
```

**Form Fields:**
- `file` (required): Resume file
- `version_name` (required): Descriptive name (max 100 chars)
- `version_type` (required): `technical` | `research` | `startup` | `general` | `custom`

**Response:** `201 Created`

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "student_id": "student-uuid",
  "version_name": "Software Engineer Resume",
  "version_type": "technical",
  "resume_url": "https://s3.amazonaws.com/bucket/resume-uuid.pdf",
  "resume_filename": "my_resume_v2.pdf",
  "file_format": "pdf",
  "is_primary": false,
  "ats_score": 92,
  "quality_score": 85,
  "applications_count": 0,
  "response_count": 0,
  "interview_count": 0,
  "success_rate": null,
  "created_at": "2025-10-20T10:30:00Z",
  "updated_at": "2025-10-20T10:30:00Z"
}
```

---

## 3. List Resume Versions

### `GET /students/me/resume/versions`

Get all resume versions with performance metrics, ordered by most recent first.

**Response:** `200 OK`

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "version_name": "Technical Resume - Full Stack",
    "version_type": "technical",
    "resume_url": "https://s3.amazonaws.com/bucket/resume-1.pdf",
    "resume_filename": "resume_technical.pdf",
    "file_format": "pdf",
    "is_primary": true,
    "ats_score": 92,
    "quality_score": 85,
    "applications_count": 15,
    "response_count": 11,
    "interview_count": 7,
    "success_rate": 0.73,
    "created_at": "2025-10-15T10:00:00Z",
    "updated_at": "2025-10-20T10:30:00Z"
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "version_name": "Research Resume",
    "version_type": "research",
    "resume_url": "https://s3.amazonaws.com/bucket/resume-2.pdf",
    "resume_filename": "resume_research.pdf",
    "file_format": "pdf",
    "is_primary": false,
    "ats_score": 78,
    "quality_score": 82,
    "applications_count": 5,
    "response_count": 2,
    "interview_count": 1,
    "success_rate": 0.40,
    "created_at": "2025-10-18T14:20:00Z",
    "updated_at": "2025-10-18T14:20:00Z"
  }
]
```

---

## 4. Get Specific Resume Version

### `GET /students/me/resume/versions/{version_id}`

Get details of a specific resume version.

**Response:** `200 OK`

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "version_name": "Technical Resume - Full Stack",
  "version_type": "technical",
  "resume_url": "https://s3.amazonaws.com/bucket/resume-1.pdf",
  "resume_filename": "resume_technical.pdf",
  "file_format": "pdf",
  "is_primary": true,
  "ats_score": 92,
  "quality_score": 85,
  "applications_count": 15,
  "response_count": 11,
  "interview_count": 7,
  "success_rate": 0.73,
  "created_at": "2025-10-15T10:00:00Z",
  "updated_at": "2025-10-20T10:30:00Z"
}
```

**Error:** `404 Not Found` if version doesn't exist or doesn't belong to student.

---

## 5. Set Primary Resume Version

### `PUT /students/me/resume/versions/{version_id}/primary`

Set a resume version as the primary/default resume.

**Response:** `200 OK`

```json
{
  "message": "Primary resume version updated successfully",
  "version_id": "660e8400-e29b-41d4-a716-446655440001"
}
```

**Effects:**
- Sets `is_primary=true` for selected version
- Sets `is_primary=false` for all other versions
- Updates `student.resume_url` to point to this version

---

## 6. Delete Resume Version

### `DELETE /students/me/resume/versions/{version_id}`

Delete a resume version from S3 and database.

**Response:** `204 No Content`

**Restrictions:**
- Cannot delete if it's the primary version AND has applications
- Can delete non-primary versions anytime
- Files are deleted from S3 immediately

---

## 7. Analyze Resume

### `POST /students/me/resume/analyze`

Get detailed ATS compatibility and quality analysis for a resume version.

**Request:**

```http
POST /api/students/me/resume/analyze
Content-Type: application/json

{
  "version_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

If `version_id` is omitted, analyzes the primary resume.

**Response:** `200 OK`

```json
{
  "ats_analysis": {
    "overall_score": 85,
    "grade": "Good",
    "format_score": {
      "component_name": "format",
      "score": 95,
      "weight": 0.35,
      "issues": [],
      "recommendations": []
    },
    "keyword_score": {
      "component_name": "keywords",
      "score": 78,
      "weight": 0.30,
      "issues": ["Low keyword density for job description match"],
      "recommendations": ["Add more relevant technical skills mentioned in job description"]
    },
    "structure_score": {
      "component_name": "structure",
      "score": 90,
      "weight": 0.25,
      "issues": [],
      "recommendations": []
    },
    "readability_score": {
      "component_name": "readability",
      "score": 75,
      "weight": 0.10,
      "issues": ["Few quantifiable achievements found"],
      "recommendations": ["Add numbers and metrics to show impact"]
    },
    "top_issues": [
      "Low keyword density for job description match",
      "Few quantifiable achievements found"
    ],
    "top_recommendations": [
      "Add more relevant technical skills",
      "Add numbers and metrics (e.g., increased by 25%)",
      "Use more strong action verbs"
    ]
  },
  "quality_analysis": {
    "overall_score": 78,
    "content_quality": {
      "component_name": "content_quality",
      "score": 82,
      "weight": 0.40,
      "details": {
        "summary_quality": "good",
        "experience_quality": "strong",
        "errors_found": 2
      }
    },
    "action_verbs": {
      "component_name": "action_verbs",
      "score": 75,
      "weight": 0.25,
      "details": {
        "strong_verbs_count": 12,
        "weak_verbs_count": 3
      }
    },
    "quantification": {
      "component_name": "quantification",
      "score": 70,
      "weight": 0.25,
      "details": {
        "quantified_achievements": 8,
        "total_bullets": 15,
        "quantification_rate": 0.53
      }
    },
    "formatting": {
      "component_name": "formatting",
      "score": 90,
      "weight": 0.10,
      "details": {
        "formatting_issues": []
      }
    },
    "strengths": [
      "Strong, specific content with clear impact",
      "Consistent, professional formatting"
    ],
    "weaknesses": [
      "Could use more strong action verbs",
      "Some achievements lack quantification"
    ],
    "improvement_suggestions": [
      "Replace 'responsible for' with action verbs like 'led', 'managed'",
      "Add metrics to achievements (percentages, dollar amounts, time saved)",
      "Ensure all experience bullets start with strong action verbs"
    ],
    "common_mistakes": [
      "Uses personal pronouns (3 times) - avoid 'I', 'me', 'my'",
      "Some passive voice usage - use active voice for stronger impact"
    ]
  },
  "extracted_data": {
    "skills": ["Python", "React", "Docker", "PostgreSQL"],
    "total_experience_months": 24
  },
  "generated_at": "2025-10-20T10:45:00Z"
}
```

**Caching:** Results are cached in Redis for 24 hours.

---

## 8. Build Resume from Profile

### `POST /students/me/resume/build`

Generate a professional ATS-friendly resume from student profile data.

**Request:**

```http
POST /api/students/me/resume/build
Content-Type: application/json

{
  "template_name": "modern",
  "version_name": "Generated Resume - Software Engineer",
  "version_type": "technical",
  "auto_generate_summary": true,
  "customizations": {
    "accent_color": "#3b82f6"
  }
}
```

**Parameters:**
- `template_name` (required): `modern` | `classic` | `minimal`
- `version_name` (required): Name for this resume version
- `version_type` (required): Version type
- `auto_generate_summary` (optional, default: true): Auto-generate professional summary
- `customizations` (optional): Custom styling options

**Response:** `201 Created`

```json
{
  "resume_version_id": "770e8400-e29b-41d4-a716-446655440002",
  "resume_url": "https://s3.amazonaws.com/bucket/generated-resume.pdf",
  "preview_url": null,
  "ats_score": 95,
  "quality_score": 88,
  "message": "Resume generated successfully"
}
```

**Generation Process:**
1. Extract student profile data (skills, projects, education, certifications)
2. Auto-generate professional summary based on profile
3. Render Jinja2 HTML template with student data
4. Convert HTML to PDF using WeasyPrint
5. Upload PDF to S3
6. Calculate ATS and quality scores
7. Create ResumeVersion record

**Required Profile Data:**
- Name, email, branch, year (required)
- At least 3 skills (recommended)
- At least 1 project or certification (recommended)

**Error:** `400 Bad Request` if profile data is insufficient.

---

## 9. Get A/B Testing Results

### `GET /students/me/resume/ab-testing`

Get performance comparison of all resume versions with A/B testing metrics.

**Response:** `200 OK`

```json
{
  "versions": [
    {
      "version_id": "550e8400-e29b-41d4-a716-446655440000",
      "version_name": "Technical Resume - Full Stack",
      "version_type": "technical",
      "applications_count": 15,
      "response_count": 11,
      "interview_count": 7,
      "success_rate": 0.73,
      "avg_match_score": 82.5,
      "ats_score": 92,
      "quality_score": 85
    },
    {
      "version_id": "660e8400-e29b-41d4-a716-446655440001",
      "version_name": "Research Resume",
      "version_type": "research",
      "applications_count": 5,
      "response_count": 2,
      "interview_count": 1,
      "success_rate": 0.40,
      "avg_match_score": 75.0,
      "ats_score": 78,
      "quality_score": 82
    }
  ],
  "best_performing_version": "550e8400-e29b-41d4-a716-446655440000",
  "recommendations": [
    "Technical Resume has 73% success rate - use for software engineering roles",
    "Research Resume performs better for academic positions",
    "Consider creating a startup-focused version for early-stage company applications"
  ],
  "total_applications": 20,
  "average_success_rate": 0.65
}
```

**Metrics Explanation:**
- `applications_count`: Times this version was used in applications
- `response_count`: Employer responses (views, shortlists)
- `interview_count`: Interview invitations
- `success_rate`: response_count / applications_count
- `avg_match_score`: Average job match score for applications using this version

**Recommendations Algorithm:**
- Identifies version with highest success rate (min 5 applications for statistical significance)
- Provides job-type specific recommendations based on version_type performance
- Suggests creating missing version types if gaps identified

---

## Error Responses

### Common Error Codes

**400 Bad Request**
```json
{
  "detail": "Invalid file format. Supported formats: PDF, DOCX"
}
```

**401 Unauthorized**
```json
{
  "detail": "Not authenticated"
}
```

**404 Not Found**
```json
{
  "detail": "Resume version not found"
}
```

**413 Payload Too Large**
```json
{
  "detail": "File size exceeds 5MB limit"
}
```

**500 Internal Server Error**
```json
{
  "detail": "Resume parsing failed. Please try again or contact support."
}
```

---

## Rate Limiting

- Upload endpoints: 10 requests per hour per user
- Analysis endpoints: 20 requests per hour per user
- List/Get endpoints: 100 requests per hour per user

---

## Code Examples

### Python

```python
import requests

# Upload resume
files = {'file': open('resume.pdf', 'rb')}
response = requests.post(
    'http://localhost:8000/api/students/me/resume',
    headers={'Authorization': f'Bearer {token}'},
    files=files
)
data = response.json()
print(f"ATS Score: {data['ats_score']}")

# Get A/B testing results
response = requests.get(
    'http://localhost:8000/api/students/me/resume/ab-testing',
    headers={'Authorization': f'Bearer {token}'}
)
results = response.json()
best_version = results['best_performing_version']
```

### JavaScript/TypeScript

```typescript
// Build resume from profile
const buildResume = async () => {
  const response = await fetch('http://localhost:8000/api/students/me/resume/build', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      template_name: 'modern',
      version_name: 'Software Engineer Resume',
      version_type: 'technical',
      auto_generate_summary: true
    })
  });
  
  const data = await response.json();
  console.log(`Generated resume with ATS score: ${data.ats_score}`);
  return data.resume_url;
};
```

---

## Webhooks (Future Enhancement)

Planned webhook support for:
- Resume analysis completion
- Version performance milestone reached (e.g., 10 applications)
- New ATS/quality recommendations available

---

For architecture details and system design, see [resume-intelligence.md](../architecture/resume-intelligence.md).

