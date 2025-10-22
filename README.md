# O-Disha: AI-Powered Career Recommendation Platform

**AI-driven career intelligence platform for BPUT students**

## Overview

O-Disha is a comprehensive career recommendation and placement management platform designed specifically for BPUT (Biju Patnaik University of Technology) students. The platform leverages artificial intelligence and machine learning to provide personalized career guidance, job matching, and placement analytics.

## Technology Stack

- **Backend:** FastAPI (Python 3.11+)
- **Frontend:** Next.js 14 with React 18 and TypeScript
- **UI/Visualization:** Tailwind CSS, Shadcn UI, Recharts, D3.js
- **ML Services:** Python with scikit-learn, PyTorch, spaCy, Transformers
- **ML Operations:** MLflow for experiment tracking and model versioning
- **Databases:** PostgreSQL (relational data), MongoDB (documents), Redis (caching)
- **Vector Database:** Weaviate for semantic search
- **Message Queue:** RabbitMQ with Celery
- **AI/NLP:** sentence-transformers (all-mpnet-base-v2) for 768-dimensional BERT embeddings
- **Infrastructure:** Docker, Docker Compose

## Performance & Scalability

O-Disha is optimized for production-grade performance with comprehensive caching, database optimization, and frontend optimizations:

- **Caching:** Multi-tier Redis caching with intelligent TTL (1h-24h), >75% hit rate
- **Database:** Connection pooling (20+30), comprehensive indexing, async queries, <50ms query time
- **API:** Gzip compression (70-80% reduction), pagination, <100ms cached response time
- **Frontend:** Code splitting, lazy loading, image optimization, CDN integration
- **Monitoring:** Cache hit rates, slow query logging, response time tracking
- **Targets:** Lighthouse >90, API <500ms (uncached), 100+ concurrent users

### Optimization Highlights

- ✅ Redis caching across 15+ features with appropriate TTL patterns
- ✅ Comprehensive database indexes on all frequently queried columns
- ✅ Async SQLAlchemy with eager loading to prevent N+1 queries
- ✅ Next.js 14 automatic optimizations (code splitting, image optimization)
- ✅ Background task processing with Celery (non-blocking operations)
- ✅ Gzip compression for API responses (reduces size by 70-80%)
- ✅ CDN integration with Cloudflare for global static asset delivery
- ✅ Bundle analysis and optimization (target: <200KB first load)

### Performance Metrics

- **Cache hit rate:** >75% average
- **API response time (cached):** <100ms
- **API response time (uncached):** <500ms
- **Database query time:** <50ms (indexed queries)
- **Lighthouse performance score:** >90 (target: 95+)
- **Concurrent users:** 100+ without degradation

## UI/UX & Accessibility

O-Disha implements comprehensive UI/UX enhancements and WCAG 2.1 AA accessibility compliance for an inclusive, polished user experience.

### UX Highlights

- ✅ Comprehensive design system with 14 base components + 30+ feature components
- ✅ Dark mode with next-themes (light, dark, system preference)
- ✅ WCAG 2.1 AA compliant (keyboard navigation, screen reader support, color contrast ≥4.5:1)
- ✅ Micro-interactions with framer-motion (hover effects, page transitions, stagger animations)
- ✅ Consistent loading skeletons with shimmer effect (matches component shapes)
- ✅ Empty states with icons and CTAs (guides users to next action)
- ✅ Error states with retry functionality (reduces user frustration)
- ✅ Guided onboarding tours with react-joyride (8-10 steps per user type)
- ✅ Mobile-first responsive design (tested on iPhone, Android, iPad)
- ✅ Touch-friendly interactions (44x44px targets, swipe gestures with alternatives)

### Accessibility Features

- **Keyboard navigation** for all interactive elements (Tab, Enter, Escape, Arrow keys)
- **Screen reader support** with ARIA labels, roles, and live regions
- **Color contrast** ≥4.5:1 for text, ≥3:1 for UI components (WCAG 2.1 AA)
- **Focus management** with visible indicators and focus trapping in modals
- **Alt text** for all images (descriptive for content, empty for decorative)
- **Semantic HTML** with proper heading hierarchy (h1 > h2 > h3)
- **Reduced motion support** (disables animations if user prefers)

### Design System

- **Colors:** Semantic color system with CSS variables (primary, secondary, destructive, success, warning)
- **Typography:** Inter font, 7 size scales, 4 weight levels, proper line heights
- **Spacing:** Tailwind spacing scale (4px-64px), consistent component padding
- **Components:** Skeleton, EmptyState, ErrorState, ThemeToggle, and more
- **Documentation:** See [Design System Guide](docs/design/design-system.md)

### Mobile Optimization

- **Responsive design:** Mobile-first approach with Tailwind responsive utilities
- **Touch targets:** Minimum 44x44px (WCAG 2.5.5 requirement)
- **Performance:** Lighthouse mobile score >90
- **Testing:** Chrome DevTools device emulation + real device testing
- **Guide:** See [Mobile Optimization Guide](docs/ux/mobile-optimization-guide.md)

## Prerequisites

Before you begin, ensure you have the following installed:

- Docker & Docker Compose
- Node.js 18+ and npm
- Python 3.11+
- Git

## Quick Start

### 1. Clone the repository

```bash
git clone <repository-url>
cd O_Disha
```

### 2. Set up environment variables

```bash
# Backend
cp backend/.env.example backend/.env

# Frontend
cp frontend/.env.local.example frontend/.env.local
```

### 3. Start infrastructure services

```bash
docker-compose up -d
```

This will start PostgreSQL, MongoDB, Redis, RabbitMQ, Weaviate, and MLflow services.

**Services:**
- PostgreSQL: `http://localhost:5432`
- MongoDB: `http://localhost:27017`
- Redis: `http://localhost:6379`
- RabbitMQ Management: `http://localhost:15672` (user: odisha, password: odisha123)
- Weaviate (Vector DB): `http://localhost:8080`
- MLflow UI: `http://localhost:5000`

### 4. Start the backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

The backend API will be available at `http://localhost:8000`

### 5. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 6. Set up ML services (Optional)

```bash
cd ml-services

# Install ML dependencies
pip install -r requirements.txt

# Seed career paths
python data/seed_career_paths.py

# Train initial recommendation model (optional)
python scripts/train_recommender.py --n-clusters 10
```

**MLflow UI:** Access at `http://localhost:5000` to view experiments and models.

### 7. Create User Accounts

**Student Account:**
- Visit `http://localhost:3000/signup`
- Fill in student details (name, email, college, branch, year)
- Login and access student dashboard at `/student/dashboard`

**University Admin Account:**
- Visit `http://localhost:3000/signup-university`
- Fill in admin details (name, email, college, designation, role)
- Login as "University Admin" and access analytics dashboard at `/university/dashboard`

**Employer Account:**
- Create via API: `POST /api/auth/register/employer`
- Login and access employer dashboard at `/employer/dashboard`

### 8. Generate Demo Data (Optional - for presentations and testing)

```bash
cd ml-services
python data/seed_demo_database.py --env=demo --clean
```

This generates:
- **1000+ students** with realistic profiles (skills, certifications, projects, CRS scores)
- **200+ jobs** from 100+ companies (TCS, Infosys, startups, local Odisha companies, remote)
- **500+ applications** with realistic status distribution
- **50 alumni** success stories with career progression
- **5 demo personas** for presentations (Star Student, Average Student, Struggling Student, Placement Officer, Recruiter)
- **Pre-computed caches** for instant demo performance (<100ms response times)

**Duration:** ~5-10 minutes  
**Password for all demo accounts:** `Demo@123`

**Demo Personas:**
- **Star Student:** priya.star@demo.odisha.edu (CRS: 92, showcases high-performing student)
- **Average Student:** raj.average@demo.odisha.edu (CRS: 68, shows improvement opportunities)
- **Struggling Student:** anita.struggling@demo.odisha.edu (CRS: 45, demonstrates intervention system)
- **Placement Officer:** dr.mishra@demo.college.edu (800 students, analytics dashboard)
- **Recruiter (TCS):** rahul.recruiter@tcs.com (3 jobs, 50+ applications, matching system)

**See also:**
- [Complete Demo Guide](docs/demo/demo-data-guide.md) - Detailed demo scenarios and presentation tips
- [ML Services README](ml-services/README.md#demo-data-generation) - Individual data generation scripts

## Key Features

### 🎯 Career Recommendation System
- **AI-Powered Recommendations**: Hybrid ML model combining K-means clustering, collaborative filtering, and content-based matching
- **Personalized Suggestions**: Top career paths based on student skills, CGPA, projects, and certifications
- **Skill Gap Analysis**: Identifies missing skills and estimated time to bridge gaps
- **Real-time Updates**: Recommendations automatically refresh when profile changes

### 📊 Career Readiness Score (CRS)
- Multi-dimensional scoring across technical skills, academics, soft skills, industry alignment, and profile quality
- Historical trend tracking
- Component-wise breakdown with actionable insights
- Background recalculation with Redis caching

### 👤 Student Profile Management
- Comprehensive profile with skills (proficiency levels, verification status)
- Projects with GitHub integration
- Certifications with expiry tracking
- Resume upload with AI-powered skill extraction

### 🔄 Background Processing
- Celery task queue for async operations
- Scheduled model retraining (weekly)
- Batch recommendation generation
- Cache invalidation strategies

### 🔍 Semantic Search
- **AI-Powered Natural Language Search**: Find candidates using queries like "students who know React and have built e-commerce projects"
- **BERT Embeddings**: 768-dimensional vectors using all-mpnet-base-v2 model for semantic understanding
- **Weaviate Vector Database**: Self-hosted for fast similarity search (~50-100ms on 1000 vectors)
- **Enhanced Matching**: Semantic similarity integrated into hybrid matching algorithm (20% weight)
- **Intelligent Results**: Understands synonyms and related concepts (e.g., "front-end developer" finds React, Angular, Vue)

### 🏫 University Analytics Dashboard
- **Real-time Placement Metrics**: Track total students, placement rates, average CTC, and at-risk students with trend indicators
- **Department Performance Comparison**: Compare departments across placement rates, CTC, and student count with interactive charts
- **CRS Distribution Analysis**: Visualize student readiness distribution across score ranges (Critical, Needs Work, Good, High Ready)
- **At-Risk Student Identification**: ML-powered predictions with placement probability <50% and personalized intervention recommendations
- **Skill Gap Heatmap**: Interactive D3.js visualization showing department-wise skill coverage with critical gaps highlighted
- **Year-over-Year Trends**: Historical comparison of placement rates, average CTC, and total placements with auto-generated insights
- **PDF and Excel Report Generation**: Export comprehensive reports (Overview, Department, At-Risk Students, Trends) with customizable filters
- **Bulk Actions**: Assign interventions, send email notifications, enroll students in workshops, and export data in CSV format
- **Intervention Recommendations**: AI-powered suggestions for improving student outcomes with estimated impact and priority levels

## User Roles

- **Students**: Access personalized dashboards, job listings, career recommendations, learning roadmaps, and resume builder
- **Employers**: Manage job postings, review applications, and communicate with candidates
- **University Admins (Placement Officers)**: Access analytics dashboard, view department performance, identify at-risk students, generate reports, and track interventions

## Project Structure

```
O_Disha/
├── backend/                 # FastAPI backend service
│   ├── routers/            # API route handlers
│   ├── models/             # Database models
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic
│   ├── tests/              # Test files
│   └── main.py             # Application entry point
├── frontend/               # Next.js frontend application
│   ├── src/
│   │   ├── app/           # Next.js App Router pages
│   │   ├── components/    # React components
│   │   └── lib/           # Utilities and API client
│   └── public/            # Static assets
├── ml-services/           # Machine learning services
│   ├── models/            # Trained models
│   ├── notebooks/         # Jupyter notebooks
│   └── pipelines/         # ML pipelines
├── docs/                  # Documentation
│   ├── architecture/      # System design docs
│   └── api/              # API documentation
├── .github/              # GitHub workflows and templates
└── docker-compose.yml    # Docker services configuration
```

## Service-Specific Documentation

- [Backend README](./backend/README.md)
- [Frontend README](./frontend/README.md)
- [ML Services README](./ml-services/README.md)

## Contributing

We welcome contributions! Please read our [Contributing Guidelines](./CONTRIBUTING.md) before submitting pull requests.

## License

See [LICENSE](./LICENSE) file for details.

## Support

For questions or support, please open an issue on GitHub.

