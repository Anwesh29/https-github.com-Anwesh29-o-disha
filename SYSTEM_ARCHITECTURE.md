# O-Disha System Architecture

## Overview

O-Disha is a microservices-based AI-powered career recommendation platform built with modern web technologies and scalable architecture.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                  USERS                                       │
│                                                                              │
│    👨‍🎓 Students    │    🏢 Employers    │    🏫 University Admins          │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTPS
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND LAYER (Vercel)                            │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────┐     │
│  │  Next.js 14 (React 18 + TypeScript)                               │     │
│  │  • Server-Side Rendering (SSR)                                    │     │
│  │  • Static Site Generation (SSG)                                   │     │
│  │  • App Router                                                     │     │
│  │  • Tailwind CSS + Shadcn UI                                       │     │
│  │  • React Query (server state)                                     │     │
│  │  • Zustand (client state)                                         │     │
│  │  • Socket.io Client (real-time)                                   │     │
│  └───────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ REST API + WebSocket
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       API GATEWAY / LOAD BALANCER                            │
│                          (AWS ALB / Nginx)                                   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        BACKEND LAYER (FastAPI)                               │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────┐        │
│  │  FastAPI Application (Python 3.11)                             │        │
│  │                                                                 │        │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐│        │
│  │  │   Auth     │  │  Students  │  │ Employers  │  │University││        │
│  │  │  Routers   │  │  Routers   │  │  Routers   │  │ Routers  ││        │
│  │  └────────────┘  └────────────┘  └────────────┘  └──────────┘│        │
│  │                                                                 │        │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐│        │
│  │  │    Jobs    │  │   Career   │  │ Interview  │  │ Projects ││        │
│  │  │  Routers   │  │  Rec API   │  │   Bot API  │  │   API    ││        │
│  │  └────────────┘  └────────────┘  └────────────┘  └──────────┘│        │
│  │                                                                 │        │
│  │  ┌────────────────────────────────────────────────────────────┐│        │
│  │  │                Business Logic Layer                         ││        │
│  │  │  • CRS Calculator    • Matching Service                    ││        │
│  │  │  • Resume Parser     • Skill Gap Analyzer                  ││        │
│  │  │  • Interview Bot     • Content Recommender                 ││        │
│  │  │  • Project Suggester • University Analytics                ││        │
│  │  └────────────────────────────────────────────────────────────┘│        │
│  │                                                                 │        │
│  │  ┌────────────────────────────────────────────────────────────┐│        │
│  │  │                Middleware Layer                             ││        │
│  │  │  • CORS          • Rate Limiting     • Security Headers    ││        │
│  │  │  • Authentication • CSRF Protection  • Gzip Compression    ││        │
│  │  └────────────────────────────────────────────────────────────┘│        │
│  └────────────────────────────────────────────────────────────────┘        │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────┐        │
│  │  Socket.io Server (python-socketio)                            │        │
│  │  • Real-time notifications                                     │        │
│  │  • Application status updates                                  │        │
│  │  • Room-based messaging                                        │        │
│  └────────────────────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼────────────────────────────┐
        │                           │                            │
        ▼                           ▼                            ▼
┌──────────────────┐    ┌──────────────────────┐    ┌──────────────────┐
│  Task Queue      │    │   ML Services        │    │  External APIs   │
│  (Celery)        │    │                      │    │                  │
│                  │    │  ┌────────────────┐  │    │  ┌────────────┐  │
│  Background:     │    │  │ Recommender    │  │    │  │  OpenAI    │  │
│  • CRS Calc      │◄───┤  │ Models         │  │    │  │  GPT-4     │  │
│  • Matching      │    │  │ (scikit-learn) │  │    │  └────────────┘  │
│  • Emails        │    │  └────────────────┘  │    │                  │
│  • Indexing      │    │  ┌────────────────┐  │    │  ┌────────────┐  │
│  • RSS Scraping  │    │  │ BERT NER       │  │    │  │ SendGrid   │  │
│  • Model Training│    │  │ Resume Parser  │  │    │  │ Email API  │  │
│                  │    │  └────────────────┘  │    │  └────────────┘  │
│  Workers: 4+     │    │  ┌────────────────┐  │    │                  │
│  Beat Scheduler  │    │  │ sentence-      │  │    │  ┌────────────┐  │
│                  │    │  │ transformers   │  │    │  │ AWS S3     │  │
└──────────────────┘    │  │ (BERT-768d)    │  │    │  │ Storage    │  │
                        │  └────────────────┘  │    │  └────────────┘  │
                        │                      │    │                  │
                        │  ┌────────────────┐  │    │  ┌────────────┐  │
                        │  │ MLflow         │  │    │  │ GitHub API │  │
                        │  │ Experiment     │  │    │  │            │  │
                        │  │ Tracking       │  │    │  └────────────┘  │
                        │  └────────────────┘  │    └──────────────────┘
                        └──────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            DATA LAYER                                        │
│                                                                              │
│  ┌───────────────────┐  ┌───────────────────┐  ┌─────────────────────┐    │
│  │   PostgreSQL      │  │     MongoDB        │  │      Redis          │    │
│  │   (Relational)    │  │   (Documents)      │  │    (Cache/Queue)    │    │
│  │                   │  │                    │  │                     │    │
│  │ • Users           │  │ • Interview        │  │ • Session Store     │    │
│  │ • Jobs            │  │   Transcripts      │  │ • CRS Cache         │    │
│  │ • Applications    │  │ • Content Articles │  │ • Match Cache       │    │
│  │ • Skills          │  │ • Analytics Events │  │ • Recommendations   │    │
│  │ • Projects        │  │                    │  │ • Rate Limiting     │    │
│  │ • Certifications  │  │                    │  │                     │    │
│  │ • CRS History     │  │                    │  │ TTL: 1h-24h         │    │
│  │ • Career Paths    │  │                    │  │ Hit Rate: >75%      │    │
│  │                   │  │                    │  │                     │    │
│  │ Connection Pool:  │  │ Connection Pool:   │  │ Connection Pool:    │    │
│  │ 20 + 30 overflow  │  │ Default            │  │ Default             │    │
│  └───────────────────┘  └───────────────────┘  └─────────────────────┘    │
│                                                                              │
│  ┌───────────────────┐  ┌───────────────────┐  ┌─────────────────────┐    │
│  │    Weaviate       │  │    RabbitMQ        │  │     AWS S3          │    │
│  │  (Vector DB)      │  │  (Message Broker)  │  │  (Object Storage)   │    │
│  │                   │  │                    │  │                     │    │
│  │ • Student Vectors │  │ • Task Queue       │  │ • Resumes (PDF)     │    │
│  │ • Job Vectors     │  │ • Celery Backend   │  │ • ML Models (.pkl)  │    │
│  │ • BERT Embeddings │  │ • Message Routing  │  │ • Generated Reports │    │
│  │   (768-dim)       │  │                    │  │ • Company Logos     │    │
│  │                   │  │ Exchanges:         │  │                     │    │
│  │ HNSW Index        │  │ • celery           │  │ Buckets:            │    │
│  │ ~50-100ms search  │  │ • celery.backend   │  │ • odisha-resumes    │    │
│  │                   │  │                    │  │ • odisha-ml-models  │    │
│  └───────────────────┘  └───────────────────┘  └─────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Frontend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | Next.js 14 | React framework with SSR/SSG |
| Language | TypeScript | Type-safe JavaScript |
| UI Library | React 18 | Component-based UI |
| Styling | Tailwind CSS | Utility-first CSS |
| Components | Shadcn UI | Accessible React components |
| State Management | React Query + Zustand | Server state + client state |
| Forms | React Hook Form + Zod | Form handling + validation |
| Charts | Recharts + D3.js | Data visualization |
| Real-time | Socket.io Client | WebSocket connections |
| Icons | Lucide React | Icon library |

### Backend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI | High-performance Python API |
| Language | Python 3.11+ | Backend language |
| ORM | SQLAlchemy 2.0 | Database ORM (async) |
| Migrations | Alembic | Database versioning |
| Validation | Pydantic 2.0 | Request/response validation |
| Authentication | JWT + bcrypt | Secure auth tokens |
| Real-time | python-socketio | WebSocket server |
| Task Queue | Celery | Background task processing |
| API Docs | Swagger/ReDoc | Auto-generated API docs |

### Databases
| Database | Use Case | Technology |
|----------|----------|-----------|
| PostgreSQL 15 | Relational data | Users, jobs, applications, skills |
| MongoDB 6 | Document storage | Interview transcripts, analytics |
| Redis 7 | Caching & sessions | Multi-tier caching (1h-24h TTL) |
| Weaviate | Vector database | BERT embeddings, semantic search |

### ML/AI
| Component | Technology | Purpose |
|-----------|-----------|---------|
| ML Framework | scikit-learn | K-means clustering, collaborative filtering |
| Deep Learning | PyTorch | Neural networks (future) |
| NLP | spaCy, Transformers | Text processing, BERT models |
| Embeddings | sentence-transformers | 768-dim BERT embeddings (all-mpnet-base-v2) |
| Resume Parsing | BERT NER | Named entity recognition (yashpwr/resume-ner-bert-v2) |
| Cover Letters | OpenAI GPT-4 | AI-generated cover letters |
| Interview Bot | OpenAI GPT-4 | Question generation, response evaluation |
| ML Ops | MLflow | Experiment tracking, model registry |

### Infrastructure
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | Docker | Service isolation |
| Orchestration | Docker Compose | Multi-container management |
| Reverse Proxy | Nginx | Load balancing, SSL termination |
| Message Queue | RabbitMQ | Task queue broker |
| Object Storage | AWS S3 | Resumes, ML models, reports |
| Email | SendGrid | Transactional emails |
| SSL/TLS | Let's Encrypt (Certbot) | Free SSL certificates |

---

## Data Flow

### 1. User Authentication Flow
```
User → Frontend (Login) → Backend API (JWT) → PostgreSQL (Verify) 
     → Redis (Session) → JWT Token → Frontend → LocalStorage
```

### 2. Job Application Flow
```
Student → Browse Jobs → Apply → Backend API 
       → Calculate Match Score (Hybrid Algorithm)
       → Generate AI Cover Letter (OpenAI GPT-4)
       → Save Application (PostgreSQL)
       → Send Email (SendGrid via Celery)
       → Real-time Notification (Socket.io)
       → Employer Dashboard
```

### 3. Career Recommendation Flow
```
Student Profile → Backend API → Check Redis Cache
                              → Cache Miss → Load ML Model (S3/MLflow)
                              → Feature Engineering
                              → Hybrid Recommender (3 algorithms)
                              → Top-K Recommendations
                              → Cache Results (Redis, 24h TTL)
                              → Return to Frontend
```

### 4. Resume Intelligence Flow
```
Student → Upload Resume (PDF) → Backend API 
       → S3 Upload → BERT NER Extraction
       → spaCy Linguistic Analysis
       → ATS Scoring (4 components)
       → Quality Analysis
       → Save to PostgreSQL + Redis Cache
       → Return Analysis + Recommendations
```

### 5. Interview Bot Flow
```
Student → Start Session → Backend API → Create Session (PostgreSQL)
       → Question Selection (70% Bank + 30% GPT-4)
       → Submit Answer → GPT-4 Evaluation (2-5s)
       → Save Q&A (MongoDB Transcript)
       → Update Scores (PostgreSQL)
       → Next Question or Finish
       → Comprehensive Feedback → Cache (Redis, 24h)
```

### 6. Semantic Search Flow
```
Employer → Natural Language Query → Backend API
        → Generate BERT Embedding (768-dim)
        → Weaviate Vector Search (HNSW index)
        → Retrieve Top-K Similar Students (~50-100ms)
        → Enrich with Full Match Scores (Hybrid Algorithm)
        → Cache Results (Redis, 1h TTL)
        → Return Ranked Candidates
```

---

## Scalability & Performance

### Caching Strategy
| Data Type | TTL | Invalidation |
|-----------|-----|--------------|
| CRS Scores | 1 hour | Profile update |
| Career Recommendations | 24 hours | Profile/skills update |
| Job Matches | 1 hour | Job/profile update |
| Semantic Search | 1 hour | Profile update |
| Learning Roadmaps | 24 hours | Skills update |
| University Analytics | 24 hours | Manual/scheduled |
| Resume Analysis | 24 hours | Resume upload |

**Cache Hit Rate:** >75% average

### Database Optimization
- **Connection Pooling:** 20 connections + 30 overflow (production)
- **Indexes:** Comprehensive indexes on foreign keys, status fields, composite indexes
- **Eager Loading:** `selectinload()` to avoid N+1 queries
- **Async Queries:** All database operations use async SQLAlchemy

### API Performance
- **Compression:** Gzip middleware (70-80% size reduction)
- **Pagination:** Offset-based (job listings), cursor-based (feeds)
- **Response Times:**
  - Cached: <100ms (95th percentile)
  - Uncached: <500ms (95th percentile)
  - Aggregations: <200ms

### Background Processing
- **Celery Workers:** 4+ concurrent workers
- **Task Types:**
  - High priority: CRS calculation, match scoring
  - Medium priority: Email sending, indexing
  - Low priority: Content scraping, model training
- **Scheduled Tasks (Celery Beat):**
  - Content scraping: Every 6 hours
  - GitHub sync: Daily at 2 AM
  - Model retraining: Weekly (Sunday 2 AM)

---

## Security Architecture

### Authentication & Authorization
- **JWT Tokens:** Access (30 min) + Refresh (7 days)
- **Token Rotation:** Single-use refresh tokens with reuse detection
- **Password Hashing:** bcrypt with 12 rounds
- **Password Policy:** Min 8 chars, complexity requirements

### API Security
- **Rate Limiting:** 100 req/min per user, 1000 req/hour per IP
- **CSRF Protection:** Token-based for state-changing operations
- **Input Validation:** Pydantic schemas, HTML sanitization (bleach)
- **Security Headers:** CSP, HSTS, X-Content-Type-Options, X-Frame-Options

### Data Security
- **Encryption at Rest:** AWS S3 bucket encryption
- **Encryption in Transit:** HTTPS/TLS 1.3
- **Database Security:** Encrypted connections, network isolation
- **Audit Logging:** All sensitive operations logged to `analytics_events`

### GDPR Compliance
- **Data Portability:** JSON export of all user data
- **Right to Erasure:** Account deletion with data anonymization
- **Data Retention:** Active accounts indefinite, inactive 2 years, audit logs 1 year

---

## High Availability & Disaster Recovery

### Multi-Tier Architecture
- **Frontend:** CDN distribution (Vercel global network)
- **Backend:** Multi-instance deployment with load balancer
- **Databases:** Replication and automatic failover
  - PostgreSQL: Multi-AZ deployment (RDS)
  - MongoDB: Replica set (Atlas)
  - Redis: Primary-replica setup (ElastiCache)

### Backup Strategy
- **PostgreSQL:** Daily automated backups (7-day retention)
- **MongoDB:** Continuous backups (Atlas)
- **S3:** Versioning enabled
- **Application Code:** Git version control

### Monitoring
- **Application Logs:** Centralized logging (CloudWatch, Datadog)
- **Performance Metrics:** APM (New Relic, Datadog)
- **Error Tracking:** Sentry for runtime errors
- **Uptime Monitoring:** Pingdom, UptimeRobot

---

## Deployment Environments

### Development
- **Backend:** Local uvicorn server
- **Frontend:** Local Next.js dev server
- **Databases:** Docker Compose (local PostgreSQL, MongoDB, Redis, etc.)
- **Hot Reload:** Enabled for rapid iteration

### Staging
- **Backend:** AWS EC2 (t3.small)
- **Frontend:** Vercel preview deployments
- **Databases:** Separate staging databases
- **Purpose:** Pre-production testing, QA

### Production
- **Backend:** AWS EC2 (t3.medium+) with auto-scaling
- **Frontend:** Vercel (global CDN)
- **Databases:** Managed services (RDS, Atlas, ElastiCache)
- **Load Balancer:** AWS Application Load Balancer
- **SSL:** Let's Encrypt / AWS Certificate Manager

---

## API Architecture

### RESTful Endpoints

**Authentication:**
- `POST /api/auth/register/{user_type}` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user

**Students:**
- `GET /api/students/me` - Get student profile
- `PUT /api/students/me` - Update profile
- `POST /api/students/me/resume` - Upload resume
- `GET /api/students/me/career-readiness-score` - Get CRS

**Jobs:**
- `GET /api/jobs` - List jobs (paginated)
- `GET /api/jobs/{id}` - Get job details
- `POST /api/jobs` - Create job (employers only)
- `PUT /api/jobs/{id}` - Update job

**Applications:**
- `POST /api/applications` - Apply to job
- `GET /api/applications` - List applications
- `PUT /api/applications/{id}/status` - Update status (employers only)

**Recommendations:**
- `POST /api/recommendations/career-paths` - Get career recommendations
- `POST /api/recommendations/skill-gaps` - Analyze skill gaps
- `POST /api/recommendations/learning-roadmap` - Generate roadmap

**Matching:**
- `POST /api/matching/student-jobs` - Get job matches for student
- `POST /api/matching/job-candidates` - Get candidate matches for job
- `POST /api/matching/explain` - Explain match score

**Interview Bot:**
- `POST /api/interview-bot/start-session` - Start mock interview
- `POST /api/interview-bot/process-response` - Submit answer
- `GET /api/interview-bot/session/{id}/feedback` - Get feedback

**University Analytics:**
- `GET /api/universities/me/analytics/overview` - Overview analytics
- `GET /api/universities/me/analytics/department/{dept}` - Department analytics
- `GET /api/universities/me/analytics/at-risk-students` - At-risk students
- `POST /api/universities/me/reports/generate` - Generate PDF/Excel report

### WebSocket Events (Socket.io)

**Student Room:**
- `application_status_changed` - Application status updated
- `match_score_updated` - Match score recalculated
- `new_recommendation` - New career recommendation

**Employer Room:**
- `new_application_received` - New application submitted
- `candidate_match_updated` - Candidate match score updated

---

## Machine Learning Pipeline

### Model Training Pipeline
```
Data Collection (PostgreSQL)
    ↓
Feature Engineering (87 features)
    ↓
Model Training
    ├── K-means Clustering (30% weight)
    ├── Collaborative Filtering (20% weight)
    └── Content-Based Filtering (50% weight)
    ↓
Model Evaluation (Coverage, Diversity, Personalization)
    ↓
Model Registry (MLflow)
    ↓
Model Deployment (S3 + Backend Cache)
    ↓
Serving via API
```

### ML Models Overview
| Model | Purpose | Technology | Update Frequency |
|-------|---------|-----------|------------------|
| Career Recommender | Top-K career suggestions | Hybrid (K-means + CF + CB) | Weekly |
| Placement Predictor | Placement probability | Logistic Regression | Monthly |
| Salary Predictor | Salary range prediction | Random Forest Regression | Monthly |
| Resume NER | Skill extraction | BERT NER (fine-tuned) | Pre-trained |
| Semantic Search | Student-job matching | BERT Embeddings (768-dim) | Real-time |

---

## Cost Optimization

### Infrastructure Optimization
- **Right-sizing:** Use t3.medium instead of t3.large when possible
- **Reserved Instances:** 30-50% savings for stable workloads
- **Spot Instances:** 70-90% savings for Celery workers
- **Auto-scaling:** Scale down during low-traffic periods

### Database Optimization
- **Connection Pooling:** Reduce connection overhead
- **Read Replicas:** Offload read queries from primary
- **Archival:** Move old data to cheaper storage (S3 Glacier)

### API Optimization
- **Caching:** >75% cache hit rate reduces database load
- **Compression:** 70-80% bandwidth reduction
- **Lazy Loading:** Load data only when needed

### ML Optimization
- **Model Caching:** Load models once, serve many requests
- **Batch Inference:** Process multiple predictions together
- **Model Pruning:** Remove unnecessary features/parameters

---

## Future Enhancements

### Phase 1 (Short-term)
- [ ] GraphQL API for flexible queries
- [ ] Serverless functions for specific endpoints (AWS Lambda)
- [ ] Advanced analytics dashboard (Metabase/Superset)
- [ ] Mobile apps (React Native)

### Phase 2 (Medium-term)
- [ ] Microservices architecture (separate services for ML, notifications, etc.)
- [ ] Kubernetes orchestration for auto-scaling
- [ ] Multi-region deployment for global reach
- [ ] Advanced ML models (neural networks, graph neural networks)

### Phase 3 (Long-term)
- [ ] AI-powered video interviews (computer vision + NLP)
- [ ] Blockchain-based credential verification
- [ ] Federated learning for privacy-preserving ML
- [ ] Voice-based interview practice (Whisper API)

---

## Conclusion

O-Disha is built with a **scalable, secure, and performant architecture** that can grow from a small MVP to serving millions of users. The modular design allows for incremental improvements and easy maintenance.

**Key Strengths:**
- ✅ Microservices-ready architecture
- ✅ Multi-tier caching for performance
- ✅ Background task processing for scalability
- ✅ Comprehensive security controls
- ✅ ML/AI-powered features
- ✅ Real-time capabilities
- ✅ GDPR compliance

For deployment instructions, see [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

