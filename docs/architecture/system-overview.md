# O-Disha System Architecture Overview

## High-Level Architecture

The O-Disha platform follows a modern microservices architecture with clear separation between frontend, backend, and ML services. The system is designed for scalability, maintainability, and extensibility.

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Application<br/>Next.js 14]
        B[Mobile App<br/>Future]
    end
    
    subgraph "API Gateway Layer"
        C[API Gateway<br/>FastAPI]
    end
    
    subgraph "Service Layer"
        D[Student Service]
        E[Employer Service]
        F[University Service]
        G[Authentication Service]
    end
    
    subgraph "AI/ML Layer"
        H[Career Recommender]
        I[Salary Predictor]
        J[Placement Predictor]
        K[NLP Service]
        L[Interview Bot]
    end
    
    subgraph "Data Layer"
        M[(PostgreSQL<br/>Relational Data)]
        N[(MongoDB<br/>Documents)]
        O[(Redis<br/>Cache)]
    end
    
    subgraph "Infrastructure Layer"
        P[RabbitMQ<br/>Message Queue]
        Q[Celery<br/>Task Queue]
        R[AWS S3<br/>File Storage]
        S[Elasticsearch<br/>Search]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    D --> I
    D --> J
    E --> K
    D --> L
    D --> M
    E --> M
    F --> M
    D --> N
    E --> N
    D --> O
    E --> O
    F --> O
    D --> P
    E --> P
    P --> Q
    D --> R
    E --> R
    E --> S
```

## Technology Stack

### Frontend Technologies

- **Framework:** Next.js 14 with App Router
- **UI Library:** React 18
- **Language:** TypeScript 5.3+
- **Styling:** Tailwind CSS with Shadcn UI
- **State Management:**
  - React Query (server state)
  - Zustand (client state)
- **Form Handling:** React Hook Form with Zod validation
- **HTTP Client:** Axios
- **Build Tool:** Webpack (via Next.js)

### Backend Technologies

- **Framework:** FastAPI (Python 3.11+)
- **ASGI Server:** Uvicorn
- **ORM:** SQLAlchemy 2.0 (async)
- **Validation:** Pydantic v2
- **Migration Tool:** Alembic
- **Authentication:** JWT with passlib
- **Task Queue:** Celery with RabbitMQ

### Database Technologies

- **Relational Database:** PostgreSQL 15
  - User profiles
  - Job postings
  - Applications
  - Transactional data
  
- **Document Database:** MongoDB 6
  - Resume documents
  - Activity logs
  - Analytics data
  - Unstructured data
  
- **Cache:** Redis 7
  - Session storage
  - API response caching
  - Real-time data
  - Rate limiting

### ML/AI Technologies

- **ML Framework:** scikit-learn, PyTorch
- **NLP:** spaCy, Hugging Face Transformers
- **Deep Learning:** PyTorch, TensorFlow (future)
- **Experiment Tracking:** MLflow
- **Model Serving:** FastAPI integration
- **LLM Integration:** OpenAI GPT-4

### Infrastructure Technologies

- **Containerization:** Docker, Docker Compose
- **Message Broker:** RabbitMQ 3
- **Search Engine:** Elasticsearch (future)
- **File Storage:** AWS S3
- **Email Service:** SendGrid
- **Monitoring:** Sentry, Prometheus (future)
- **CI/CD:** GitHub Actions

## Service Responsibilities

### Student Service

**Purpose:** Manage student profiles, applications, and career guidance.

**Key Features:**
- Student registration and authentication
- Profile management (education, skills, projects)
- Job search and applications
- Career recommendations
- Placement probability assessment
- Mock interview bot
- Skill gap analysis
- Learning path recommendations

**Database:**
- PostgreSQL: Student profiles, applications
- MongoDB: Resume documents, activity logs
- Redis: Session cache, recommendation cache

### Employer Service

**Purpose:** Enable employers to post jobs, search candidates, and manage applications.

**Key Features:**
- Employer registration and authentication
- Company profile management
- Job posting creation and management
- Candidate search with AI-powered matching
- Application review and shortlisting
- Interview scheduling
- Analytics dashboard
- Campus drive management

**Database:**
- PostgreSQL: Company profiles, job postings, applications
- MongoDB: Candidate resumes, search logs
- Redis: Search result cache

### University Service

**Purpose:** Provide university administrators with analytics, insights, and intervention tools.

**Key Features:**
- University administrator authentication
- Placement analytics dashboard
- Student performance tracking
- Branch-wise placement statistics
- Company engagement metrics
- Intervention management
- Report generation
- Trend analysis

**Database:**
- PostgreSQL: University data, analytics tables
- MongoDB: Aggregated reports
- Redis: Dashboard cache

### ML Services

**Purpose:** Provide AI-powered recommendations, predictions, and NLP capabilities.

**Models:**
1. **Career Recommender:** K-means + Collaborative Filtering
2. **Salary Predictor:** Random Forest Regressor
3. **Placement Predictor:** Gradient Boosting Classifier
4. **NLP Service:** spaCy + BERT for resume parsing
5. **Interview Bot:** GPT-4 integration

**Integration:** Models are served via FastAPI endpoints integrated with the backend.

## Data Flow Examples

### Student Gets Career Recommendation

```mermaid
sequenceDiagram
    participant S as Student
    participant FE as Frontend
    participant API as API Gateway
    participant BE as Backend Service
    participant ML as ML Service
    participant Cache as Redis
    participant DB as PostgreSQL
    
    S->>FE: Request career recommendations
    FE->>API: GET /api/recommendations
    API->>BE: Forward request
    BE->>Cache: Check cache
    Cache-->>BE: Cache miss
    BE->>DB: Fetch student profile
    DB-->>BE: Student data
    BE->>ML: POST /predict/career
    ML->>ML: Run recommendation model
    ML-->>BE: Recommendations
    BE->>Cache: Store results (TTL 1h)
    BE->>DB: Log recommendation event
    BE-->>API: Return recommendations
    API-->>FE: JSON response
    FE-->>S: Display recommendations
```

### Employer Posts Job and Gets Matched Candidates

```mermaid
sequenceDiagram
    participant E as Employer
    participant FE as Frontend
    participant API as API Gateway
    participant BE as Backend Service
    participant ML as ML Service
    participant DB as PostgreSQL
    participant Q as RabbitMQ
    
    E->>FE: Create job posting
    FE->>API: POST /api/jobs
    API->>BE: Forward request
    BE->>DB: Save job posting
    DB-->>BE: Job ID
    BE->>Q: Enqueue matching task
    BE-->>API: Job created response
    API-->>FE: Success + Job ID
    FE-->>E: Confirmation
    
    Note over Q: Async processing
    Q->>BE: Process matching task
    BE->>DB: Fetch job requirements
    BE->>ML: POST /match/candidates
    ML->>DB: Query candidate pool
    ML->>ML: Run matching algorithm
    ML-->>BE: Ranked candidates
    BE->>DB: Store match results
    BE->>E: Send email notification
```

### University Views Analytics Dashboard

```mermaid
sequenceDiagram
    participant U as University Admin
    participant FE as Frontend
    participant API as API Gateway
    participant BE as Backend Service
    participant Cache as Redis
    participant DB as PostgreSQL
    participant Mongo as MongoDB
    
    U->>FE: Open analytics dashboard
    FE->>API: GET /api/analytics/placement
    API->>BE: Forward request
    BE->>Cache: Check dashboard cache
    Cache-->>BE: Cache hit
    BE-->>API: Cached data
    API-->>FE: JSON response
    FE-->>U: Display dashboard
    
    Note over FE,U: On cache miss
    BE->>DB: Query placement data
    BE->>Mongo: Query aggregated stats
    DB-->>BE: Placement records
    Mongo-->>BE: Stats
    BE->>BE: Compute metrics
    BE->>Cache: Store results (TTL 15min)
    BE-->>API: Analytics data
```

## Design Principles

### 1. Separation of Concerns

Each service has a single, well-defined responsibility. Frontend handles presentation, backend handles business logic, and ML services handle predictions.

### 2. API-First Design

All services communicate via well-documented REST APIs. OpenAPI specifications are auto-generated from FastAPI.

### 3. Async Processing

Long-running tasks (matching, report generation, email sending) are processed asynchronously using Celery and RabbitMQ.

### 4. Caching Strategy

Frequently accessed data is cached in Redis with appropriate TTL values to reduce database load and improve response times.

### 5. Type Safety

TypeScript on frontend and Pydantic on backend ensure type safety and reduce runtime errors.

### 6. Scalability

Stateless services enable horizontal scaling. Database read replicas can be added for read-heavy workloads.

### 7. Security

- JWT authentication for all API requests
- HTTPS in production
- SQL injection prevention via ORM
- XSS protection in frontend
- Rate limiting on API endpoints
- Sensitive data encryption at rest

### 8. Observability

- Structured logging (JSON format)
- Request tracing with correlation IDs
- Performance metrics collection
- Error tracking with Sentry
- Health check endpoints

## Security Architecture

### Authentication Flow

1. User submits credentials to `/api/auth/login`
2. Backend validates credentials against database
3. On success, JWT access token (30 min) and refresh token (7 days) are generated
4. Tokens are returned to client
5. Client stores tokens securely (httpOnly cookies or localStorage)
6. Subsequent requests include `Authorization: Bearer <token>` header
7. Backend validates token signature and expiry
8. On token expiry, client uses refresh token to get new access token

### Authorization

- Role-based access control (RBAC)
- Roles: Student, Employer, University Admin, System Admin
- Permissions checked at endpoint level via decorators
- Students can only access their own data
- Employers can only access their company's data
- University admins can access their institution's data

### Data Protection

- Passwords hashed with bcrypt (12 rounds)
- Sensitive fields encrypted in database
- PII (Personally Identifiable Information) access logged
- GDPR compliance for data export and deletion
- Rate limiting to prevent abuse

## Performance Optimizations

### Database

- Indexed columns for frequent queries
- Connection pooling
- Query optimization with EXPLAIN
- N+1 query prevention
- Read replicas for analytics

### Caching

- Redis for frequently accessed data
- Cache invalidation on updates
- Cache warming for predictable access patterns
- CDN for static assets (future)

### API

- Response pagination for large datasets
- Field selection (sparse fieldsets)
- Compression (gzip)
- HTTP/2 support

### Frontend

- Code splitting for faster initial load
- Image optimization with Next.js Image
- Lazy loading for below-the-fold content
- Service worker for offline support (future)

## Scalability Strategy

### Horizontal Scaling

- Stateless backend services can be scaled horizontally
- Load balancer distributes traffic across instances
- Session state stored in Redis (shared across instances)

### Database Scaling

- PostgreSQL read replicas for read-heavy workloads
- Sharding for very large tables (future)
- MongoDB sharding for document collections

### Async Task Processing

- Multiple Celery workers for parallel task execution
- Task prioritization for critical operations
- Auto-scaling workers based on queue depth

### Caching

- Redis cluster for high availability
- Cache stampede prevention with locking

## Disaster Recovery

- Daily database backups to S3
- Point-in-time recovery for PostgreSQL
- MongoDB replica set for high availability
- Automated health checks and alerts
- Documented recovery procedures

## Future Enhancements

1. **Microservices Split:** Separate Student, Employer, and University services into independent deployments
2. **GraphQL API:** Add GraphQL layer for flexible data fetching
3. **Real-time Updates:** WebSocket support for live notifications
4. **Mobile Apps:** Native iOS and Android applications
5. **Advanced Analytics:** Data warehouse with BigQuery
6. **Kubernetes:** Container orchestration for production
7. **Service Mesh:** Istio for inter-service communication
8. **Event Sourcing:** CQRS pattern for complex domains

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)

