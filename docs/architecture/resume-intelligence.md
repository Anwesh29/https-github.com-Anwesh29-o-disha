# Resume Intelligence Suite - Architecture

Comprehensive system architecture for resume management with BERT-based NLP, ATS scoring, quality analysis, resume builder, version control, and A/B testing.

## Table of Contents

1. [System Overview](#system-overview)
2. [Component Architecture](#component-architecture)
3. [Data Flow](#data-flow)
4. [Technology Stack](#technology-stack)
5. [Database Schema](#database-schema)
6. [Integration Points](#integration-points)
7. [Performance & Scalability](#performance--scalability)
8. [Security Considerations](#security-considerations)

---

## System Overview

The Resume Intelligence Suite is a comprehensive resume management system that helps students optimize their resumes for better job application outcomes. It combines state-of-the-art NLP (BERT), rule-based analysis, and A/B testing to provide actionable insights.

### Key Features

1. **Enhanced Resume Parsing** - BERT NER for accurate skill extraction
2. **ATS Compatibility Scoring** - 4-component scoring system
3. **Quality Analysis** - Content evaluation with actionable feedback
4. **Resume Builder** - Generate ATS-friendly resumes from profiles
5. **Version Control** - Manage multiple resume variants
6. **A/B Testing** - Track performance metrics and identify best performers

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  ┌────────────┐  ┌──────────────┐  ┌────────────┐              │
│  │  Resume    │  │   Analysis   │  │  Builder   │              │
│  │   Page     │  │     Cards    │  │   Dialog   │              │
│  └─────┬──────┘  └──────┬───────┘  └─────┬──────┘              │
└────────┼─────────────────┼──────────────────┼───────────────────┘
         │                 │                  │
         │         API Gateway (FastAPI)      │
         ▼                 ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend Router Layer                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              /api/students/me/resume/*                    │  │
│  └─────┬────────────────────────────────────────────────────┘  │
└────────┼─────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Service Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Enhanced   │  │     ATS      │  │   Quality    │          │
│  │Resume Parser │  │    Scorer    │  │   Analyzer   │          │
│  │   (BERT)     │  │              │  │              │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                 │                  │                  │
│  ┌──────┴───────┐  ┌──────┴───────┐                            │
│  │   Resume     │  │      S3      │                            │
│  │   Builder    │  │   Service    │                            │
│  └──────────────┘  └──────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
         │                 │                  │
         ▼                 ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Layer                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  PostgreSQL  │  │    Redis     │  │      S3      │          │
│  │  (versions)  │  │   (cache)    │  │    (files)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### 1. Enhanced Resume Parser

**Purpose:** Extract structured data from resume files using BERT-based NER.

**Components:**
- **BERT NER Model:** `yashpwr/resume-ner-bert-v2` from Hugging Face
  - 90.87% F1 score
  - 25 entity types (SKILL, HSKILL, SSKILL, COMPANY, TITLE, DATE, etc.)
  - ~500MB model size
- **spaCy Fallback:** Keyword matching if BERT unavailable
- **Experience Timeline Reconstructor:** Groups entities by proximity
- **Skill Proficiency Estimator:** Analyzes context for proficiency level

**Data Flow:**
```
Resume Text → BERT NER Pipeline → Entity Extraction →
Skill Categorization → Experience Grouping → Timeline Reconstruction →
Proficiency Estimation → Structured Output
```

**Output Schema:**
```python
{
  "skills": [
    {
      "skill_name": "Python",
      "category": "programming_languages",
      "proficiency": 4,  # 1-5 scale
      "source": "bert_ner"
    }
  ],
  "experience_timeline": [
    {
      "company": "Tech Corp",
      "title": "Software Engineer",
      "start_date": "Jan 2023",
      "end_date": "Present",
      "duration_months": 10
    }
  ],
  "total_experience_months": 24,
  "education": [...],
  "certifications": [...],
  "projects": [...]
}
```

### 2. ATS Compatibility Scorer

**Purpose:** Evaluate resume compatibility with Applicant Tracking Systems.

**Scoring Algorithm:**

```
Overall Score = 
  Format Score × 0.35 +
  Keyword Score × 0.30 +
  Structure Score × 0.25 +
  Readability Score × 0.10
```

**Components:**

| Component | Weight | Criteria |
|-----------|--------|----------|
| **Format** | 35% | File type (PDF/DOCX), text-based vs scanned, no tables/images |
| **Keywords** | 30% | Skill coverage, job description match, keyword density |
| **Structure** | 25% | Standard sections, chronological order, consistent formatting |
| **Readability** | 10% | Length (1-2 pages), action verbs, quantification |

**Scoring Process:**
```python
1. Analyze file format (PyPDF2 for PDF inspection)
2. Extract and match keywords (TF-IDF similarity if job skills provided)
3. Detect standard sections (regex patterns)
4. Evaluate readability (action verb count, quantification rate)
5. Aggregate scores with weights
6. Generate grade (Excellent/Good/Fair/Needs Improvement)
7. Produce actionable recommendations
```

### 3. Resume Quality Analyzer

**Purpose:** Evaluate resume content quality beyond ATS compatibility.

**Scoring Algorithm:**

```
Overall Score = 
  Content Quality × 0.40 +
  Action Verbs × 0.25 +
  Quantification × 0.25 +
  Formatting × 0.10
```

**Analysis Components:**

1. **Content Quality (40%)**
   - Specificity vs generic phrases
   - Impact-focused language
   - Grammar and spelling (spaCy)
   - Summary/objective quality

2. **Action Verbs (25%)**
   - Strong verbs: achieved, developed, led (18 tracked)
   - Weak verbs: responsible for, worked on (10 tracked)
   - Verb density per bullet point

3. **Quantification (25%)**
   - Numbers: percentages, dollar amounts
   - Metrics: time saved, users impacted
   - Quantification rate: quantified / total bullets

4. **Formatting (10%)**
   - Date format consistency
   - Bullet point style consistency
   - Capitalization consistency

### 4. Resume Builder

**Purpose:** Generate professional ATS-friendly resumes from student profiles.

**Architecture:**

```
Student Profile → Data Extraction → Template Selection →
Jinja2 Rendering → HTML Generation → WeasyPrint →
PDF Generation → S3 Upload → Scoring → Version Creation
```

**Templates:**

1. **Modern (`modern.html`)**
   - Font: Arial/Calibri
   - Layout: Single column
   - Style: Clean, professional
   - Target: General tech roles

2. **Classic (`classic.html`)**
   - Font: Times New Roman
   - Layout: Education-first
   - Style: Traditional, formal
   - Target: Academic, research roles

3. **Minimal (`minimal.html`)**
   - Font: Helvetica
   - Layout: Skills-prominent
   - Style: Ultra-clean, compact
   - Target: Startups, modern tech

**Data Extraction:**
```python
student_data = {
  "personal": {name, email, phone, location},
  "summary": auto_generated or custom,
  "skills": grouped_by_category,
  "projects": treated_as_experience,
  "education": {degree, college, cgpa, year},
  "certifications": with_dates_and_issuers
}
```

**PDF Generation:**
```python
# WeasyPrint CSS Paged Media support
@page {
  size: A4;
  margin: 0.75in;
}

# Modern CSS features (WeasyPrint 62.3)
- CSS Grid
- Flexbox
- Custom fonts
- Page breaks
```

### 5. Version Control System

**Purpose:** Manage multiple resume variants with performance tracking.

**Data Model:**

```sql
ResumeVersion {
  id: UUID
  student_id: FK → students.id
  version_name: String(100)
  version_type: Enum(technical, research, startup, general, custom)
  resume_url: String(500)
  is_primary: Boolean
  ats_score: Integer
  quality_score: Integer
  applications_count: Integer
  response_count: Integer
  interview_count: Integer
  success_rate: Float
  parsed_data: JSONB
}
```

**Version Types:**
- **Technical:** Skills-focused, for software/engineering roles
- **Research:** Academic emphasis, publications, coursework
- **Startup:** Innovation-focused, projects, adaptability
- **General:** Balanced for various roles
- **Custom:** User-defined customizations

### 6. A/B Testing Framework

**Purpose:** Track which resume version performs better in real applications.

**Metrics Tracked:**

```
For each ResumeVersion:
  applications_count: # of applications using this version
  response_count: # of employer responses (views, shortlists)
  interview_count: # of interview invitations
  success_rate: response_count / applications_count
```

**Tracking Mechanism:**

```python
# Application creation
application.resume_version = version.version_name
version.applications_count += 1

# Status updates
if status == "shortlisted":
    version.response_count += 1
    version.success_rate = version.response_count / version.applications_count

if status == "interviewed":
    version.interview_count += 1
```

**Analysis:**
- Identify best performer (highest success_rate, min 5 applications)
- Compare versions by type
- Generate recommendations by job category

---

## Data Flow

### 1. Resume Upload Flow

```mermaid
sequenceDiagram
    Student->>API: Upload resume file
    API->>S3: Store file
    S3-->>API: Resume URL
    API->>PyPDF2: Extract text
    PyPDF2-->>API: Resume text
    API->>BERT NER: Parse text
    BERT NER-->>API: Entities + timeline
    API->>ATS Scorer: Score resume
    ATS Scorer-->>API: ATS breakdown
    API->>Quality Analyzer: Analyze content
    Quality Analyzer-->>API: Quality breakdown
    API->>Database: Create ResumeVersion
    API-->>Student: Scores + recommendations
```

### 2. Resume Builder Flow

```mermaid
sequenceDiagram
    Student->>API: Build request (template, version)
    API->>Database: Load student profile
    Database-->>API: Profile data
    API->>Builder: Extract + format data
    Builder->>Builder: Generate summary
    Builder->>Jinja2: Render template
    Jinja2-->>Builder: HTML
    Builder->>WeasyPrint: Convert to PDF
    WeasyPrint-->>Builder: PDF bytes
    Builder->>S3: Upload PDF
    S3-->>Builder: Resume URL
    Builder->>ATS Scorer: Score generated resume
    ATS Scorer-->>Builder: ATS score
    Builder->>Database: Create ResumeVersion
    API-->>Student: Resume URL + scores
```

### 3. A/B Testing Flow

```mermaid
sequenceDiagram
    Student->>API: Apply to job
    API->>Database: Create application (resume_version_id)
    Database->>Database: Increment applications_count
    Employer->>API: Update status (shortlisted)
    API->>Database: Update application status
    Database->>Database: Increment response_count
    Database->>Database: Recalculate success_rate
    Student->>API: View A/B testing results
    API->>Database: Query versions with metrics
    Database-->>API: Performance data
    API->>API: Identify best performer
    API-->>Student: Comparison + recommendations
```

---

## Technology Stack

### Backend

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | FastAPI 0.104.1 | Async REST API |
| ORM | SQLAlchemy 2.0.23 | Database interactions |
| Migrations | Alembic 1.12.1 | Schema versioning |
| NLP | Transformers 4.35.2 | BERT model inference |
| | spaCy 3.7.2 | Fallback NLP |
| PDF | WeasyPrint 62.3 | HTML to PDF conversion |
| | PyPDF2 3.0.1 | PDF text extraction |
| Templates | Jinja2 3.1.2 | HTML template rendering |
| Storage | AWS S3 (boto3) | Resume file storage |
| Cache | Redis 5.0.1 | Analysis result caching |

### Frontend

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | Next.js 14.0.4 | React framework |
| UI | Radix UI | Accessible components |
| Forms | React Hook Form + Zod | Form validation |
| Charts | Recharts 2.10.3 | A/B testing visualization |
| State | TanStack Query 5.14.2 | Server state management |

### Database

| Type | Technology | Purpose |
|------|------------|---------|
| Relational | PostgreSQL | Resume versions, metadata |
| Cache | Redis | Analysis results (24h TTL) |
| Object Storage | AWS S3 | Resume PDF/DOCX files |

### ML/NLP

| Model | Details |
|-------|---------|
| BERT NER | `yashpwr/resume-ner-bert-v2` |
| F1 Score | 90.87% |
| Entities | 25 types (SKILL, COMPANY, TITLE, etc.) |
| Size | ~500MB |
| Source | Hugging Face Hub |

---

## Database Schema

### resume_versions Table

```sql
CREATE TABLE resume_versions (
    id VARCHAR PRIMARY KEY,
    student_id VARCHAR NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    version_name VARCHAR(100) NOT NULL,
    version_type VARCHAR(50) NOT NULL,
    resume_url VARCHAR(500) NOT NULL,
    resume_filename VARCHAR(255) NOT NULL,
    file_format VARCHAR(20) NOT NULL,
    is_primary BOOLEAN DEFAULT FALSE,
    ats_score INTEGER,
    quality_score INTEGER,
    parsed_data JSONB,
    applications_count INTEGER DEFAULT 0,
    response_count INTEGER DEFAULT 0,
    interview_count INTEGER DEFAULT 0,
    success_rate FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX ix_resume_versions_student ON resume_versions(student_id);
CREATE INDEX ix_resume_versions_primary ON resume_versions(is_primary);
CREATE INDEX ix_resume_versions_student_type ON resume_versions(student_id, version_type);
```

### parsed_data JSONB Structure

```json
{
  "skills": [
    {"skill_name": "Python", "category": "programming_languages", "proficiency": 4}
  ],
  "experience_timeline": [
    {"company": "Tech Corp", "title": "Engineer", "duration_months": 12}
  ],
  "total_experience_months": 24,
  "education": [{...}],
  "certifications": [{...}],
  "projects": [{...}]
}
```

---

## Integration Points

### 1. With Student Profile

**Auto-populate Resume Builder:**
```python
student_data = {
  "skills": student.skills → grouped by category
  "projects": student.projects → formatted as experience
  "education": student.college, branch, cgpa, year
  "certifications": student.certifications
}
```

### 2. With Applications

**Link Resume Version to Application:**
```python
application.resume_version = version.version_name
application.resume_version_id = version.id  # future enhancement
```

**Track Performance:**
```python
# On application status update
if status == "shortlisted":
    version.response_count += 1
    version.success_rate = version.response_count / version.applications_count
```

### 3. With CRS System

**Resume Upload Triggers CRS Recalculation:**
- Profile quality component updated
- CRS cache invalidated
- New skills extracted → added to student profile (optional)

### 4. With Job Matching

**Future Enhancement:**
- Use resume quality and ATS scores in match algorithm
- Factor in version performance for job recommendations
- Suggest optimal version for specific job types

---

## Performance & Scalability

### Performance Metrics

| Operation | Latency | Notes |
|-----------|---------|-------|
| BERT NER Parsing | 2-5s | One-time per upload |
| ATS Scoring | <1s | Rule-based, fast |
| Quality Analysis | <1s | Regex + spaCy |
| Resume Builder | 2-3s | Template + PDF generation |
| Analysis (cached) | <50ms | Redis retrieval |

### Caching Strategy

```python
# Analysis results: 24-hour TTL
cache_key = f"resume_analysis:{version_id}"
ttl = 24 * 60 * 60  # 24 hours

# Invalidation triggers:
- Resume version deleted
- Manual re-analysis requested
```

### Scalability Considerations

1. **BERT Model Loading:**
   - Lazy loading (on first use)
   - Model cached in memory after first load
   - Consider model serving for high scale (TensorFlow Serving)

2. **S3 Storage:**
   - Presigned URLs for direct upload (future)
   - CloudFront CDN for resume downloads
   - Lifecycle policies for old versions

3. **Database:**
   - Indexes on student_id, is_primary, (student_id, version_type)
   - JSONB for flexible parsed_data
   - Partitioning by created_at if millions of versions

4. **Async Processing:**
   - Celery tasks for BERT parsing (future)
   - Background jobs for batch scoring
   - Queue-based resume generation for load balancing

---

## Security Considerations

### 1. File Upload Security

```python
# Validation
- File type: Only PDF, DOCX
- File size: Max 5MB
- MIME type verification
- Virus scanning (future: ClamAV integration)
```

### 2. Data Privacy

```python
# PII in parsed_data
- JSONB contains extracted skills, companies, dates
- Access controlled by student_id foreign key
- CASCADE delete on student account deletion
```

### 3. S3 Security

```python
# Private buckets
- No public read access
- Presigned URLs for downloads (time-limited)
- Server-side encryption (SSE-S3)
- Bucket policies restrict access to backend service
```

### 4. API Security

```python
# Authentication & Authorization
- JWT tokens required for all endpoints
- Student can only access own resume versions
- Rate limiting: 10 uploads/hour, 20 analyses/hour
```

---

## Future Enhancements

1. **Collaborative Editing**
   - Share resume with mentors for feedback
   - Track suggestions and changes
   - Version comparison (diff view)

2. **Advanced A/B Testing**
   - Statistical significance testing
   - Multivariate testing (template + content)
   - Industry-specific success metrics

3. **AI-Powered Recommendations**
   - GPT-based content improvement suggestions
   - Industry-specific keyword optimization
   - Auto-fix grammar and formatting issues

4. **Integration Enhancements**
   - LinkedIn import for auto-population
   - Direct apply with version selection
   - Email version to employers

5. **Analytics Dashboard**
   - Version performance over time
   - Success rate trends
   - Industry benchmarks

---

## Monitoring & Observability

### Key Metrics to Track

```python
# Application Metrics
- Resume uploads per day
- Parse success/failure rate
- Average ATS score
- Average quality score
- Builder usage rate

# Performance Metrics
- BERT inference latency (p50, p95, p99)
- S3 upload/download latency
- Cache hit rate
- API endpoint latency

# Business Metrics
- Versions per student (avg)
- A/B testing adoption rate
- Success rate improvement (before/after optimization)
```

### Error Handling

```python
# Graceful Degradation
- BERT fails → fallback to keyword matching
- WeasyPrint fails → return error, suggest manual creation
- S3 unavailable → queue for retry

# Logging
- All NLP operations logged
- File operations logged with S3 event IDs
- User actions tracked for analytics
```

---

For API documentation, see [resume-intelligence.md](../api/resume-intelligence.md).

