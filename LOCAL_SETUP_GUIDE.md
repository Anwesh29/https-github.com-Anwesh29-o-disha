# O-Disha Local Setup Guide (Windows)

**Run your entire application locally in ~20 minutes!**

---

## Prerequisites

### 1. Install Required Software

**Check if you already have these:**
```powershell
# Check Node.js (need 18+)
node --version

# Check Python (need 3.11+)
python --version

# Check Docker
docker --version
```

**If missing, install:**
- [ ] **Node.js 18+**: https://nodejs.org (download LTS version)
- [ ] **Python 3.11**: https://www.python.org/downloads/
- [ ] **Docker Desktop**: https://www.docker.com/products/docker-desktop/
- [ ] **Git**: https://git-scm.com/downloads

---

## Quick Start (20 Minutes)

### Step 1: Start Infrastructure Services (5 min)

Open **PowerShell** or **Command Prompt** in your project folder:

```powershell
# Navigate to project
cd C:\Users\bikas\Documents\O_Disha

# Start all infrastructure (PostgreSQL, MongoDB, Redis, RabbitMQ, Weaviate, MLflow)
docker-compose up -d

# Verify all services started
docker-compose ps
```

**You should see 6 services running:**
- ✅ odisha-postgres (port 5432)
- ✅ odisha-mongodb (port 27017)
- ✅ odisha-redis (port 6379)
- ✅ odisha-rabbitmq (ports 5672, 15672)
- ✅ odisha-mlflow (port 5000)
- ✅ odisha-weaviate (port 8080)

**If any service fails to start:**
```powershell
# Check logs
docker-compose logs <service-name>

# Restart specific service
docker-compose restart <service-name>
```

---

### Step 2: Setup Backend (10 min)

**Open a NEW terminal** (keep Docker running in the first one):

```powershell
# Navigate to backend
cd C:\Users\bikas\Documents\O_Disha\backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies (this may take 2-3 minutes)
pip install -r requirements.txt

# Install spaCy language model
python -m spacy download en_core_web_sm
```

**Create environment file:**
```powershell
# Copy example file (if it exists) or create new .env
notepad .env
```

**Paste this into .env file (MINIMAL REQUIRED CONFIG FOR LOCAL):**
```bash
# Database URLs (using local Docker services)
DATABASE_URL=postgresql://odisha:odisha123@localhost:5432/odisha_db
MONGODB_URL=mongodb://localhost:27017/odisha_db
REDIS_URL=redis://localhost:6379/0
RABBITMQ_URL=amqp://odisha:odisha123@localhost:5672/

# Database Connection Pool (Development)
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30
ENABLE_QUERY_LOGGING=false

# JWT Configuration (use any random string for local testing)
JWT_SECRET_KEY=dev-local-secret-key-change-in-production-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# External API Keys (OPTIONAL for local testing - leave empty to skip AI features)
OPENAI_API_KEY=
OPENAI_MODEL=gpt-3.5-turbo
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=ap-south-1
AWS_S3_BUCKET=odisha-resumes
SENDGRID_API_KEY=

# Local URLs
FRONTEND_BASE_URL=http://localhost:3000
SOCKETIO_CORS_ORIGINS=http://localhost:3000

# MLflow Configuration
MLFLOW_TRACKING_URI=http://localhost:5000
MLFLOW_MODEL_NAME=CareerRecommender

# Weaviate Configuration
WEAVIATE_URL=http://localhost:8080
WEAVIATE_STUDENT_INDEX=StudentProfiles
WEAVIATE_JOB_INDEX=JobPostings
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
EMBEDDING_DIMENSION=768

# Application Settings
ENVIRONMENT=development
DEBUG=true
CORS_ORIGINS=http://localhost:3000
API_PREFIX=/api
```

**Save and close the file.**

**Run database migrations:**
```powershell
# Should still be in backend folder with venv activated
alembic upgrade head
```

**Seed initial data:**
```powershell
# Navigate to ml-services
cd ..\ml-services

# Seed career paths (required)
python data/seed_career_paths.py

# Seed learning resources
python data/seed_learning_resources.py

# Seed interview questions
python data/seed_interview_questions.py

# Seed project templates
python data/seed_project_templates.py

# Optional: Generate demo data for testing
# python data/seed_demo_database.py --env=demo --clean
```

**Start the backend server:**
```powershell
# Go back to backend folder
cd ..\backend

# Make sure venv is activated (you should see (venv) in prompt)
# If not: .\venv\Scripts\activate

# Start FastAPI server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**✅ Backend is running! Test it:**
- Open browser: http://localhost:8000/api/docs
- You should see Swagger UI with all API endpoints

**Keep this terminal running!**

---

### Step 3: Start Celery Worker (Optional but Recommended) (2 min)

**Open ANOTHER NEW terminal:**

```powershell
cd C:\Users\bikas\Documents\O_Disha\backend

# Activate virtual environment
.\venv\Scripts\activate

# Start Celery worker
celery -A worker worker --loglevel=info --pool=solo
```

**You should see:**
```
[tasks]
  . tasks.calculate_crs
  . tasks.calculate_job_matches
  ...

[2024-10-21 10:00:00,000: INFO/MainProcess] Connected to amqp://odisha:**@localhost:5672//
[2024-10-21 10:00:00,000: INFO/MainProcess] celery@DESKTOP ready.
```

**✅ Celery is running!**

**Keep this terminal running!**

---

### Step 4: Setup Frontend (3 min)

**Open ANOTHER NEW terminal:**

```powershell
cd C:\Users\bikas\Documents\O_Disha\frontend

# Install dependencies (this may take 2-3 minutes)
npm install
```

**Create environment file:**
```powershell
notepad .env.local
```

**Paste this:**
```bash
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# Socket.io URL
NEXT_PUBLIC_SOCKET_URL=http://localhost:8000

# Environment
NEXT_PUBLIC_ENVIRONMENT=development
```

**Save and close the file.**

**Start the frontend:**
```powershell
npm run dev
```

**You should see:**
```
- ready started server on 0.0.0.0:3000, url: http://localhost:3000
- event compiled client and server successfully
- wait compiling...
```

**✅ Frontend is running!**

---

## 🎉 Your Website is Live Locally!

### Access Your Application:

**Frontend (Main Website):**
- 🌐 http://localhost:3000

**Backend API Documentation:**
- 📚 http://localhost:8000/api/docs (Swagger UI)
- 📚 http://localhost:8000/api/redoc (ReDoc)

**Infrastructure Dashboards:**
- 🐰 **RabbitMQ Management:** http://localhost:15672 (login: odisha / odisha123)
- 🔬 **MLflow UI:** http://localhost:5000
- 🔍 **Weaviate:** http://localhost:8080/v1/.well-known/ready

---

## 🧪 Test Your Local Setup

### 1. Create Your First User

**Open browser:** http://localhost:3000

**Sign up as a student:**
1. Click "Sign Up" (or go to http://localhost:3000/signup)
2. Fill in details:
   - Email: test@student.com
   - Password: Test@123
   - First Name: Test
   - Last Name: Student
   - College: Select any
   - Branch: Computer Science
   - Year: 3
3. Click "Register"
4. Login with your credentials

**✅ You should see the student dashboard!**

### 2. Test Key Features

**Without OpenAI/AWS keys (local testing):**
- ✅ User registration and login
- ✅ Profile editing
- ✅ Skill management
- ✅ Project management
- ✅ Certifications
- ✅ Job browsing
- ✅ CRS calculation
- ✅ Career recommendations (basic)

**With OpenAI key (add to backend/.env):**
- ✅ AI-generated cover letters
- ✅ Mock interview bot
- ✅ Resume parsing (enhanced)

**With AWS S3 keys:**
- ✅ Resume upload and storage
- ✅ Company logo upload

---

## 🔧 Useful Commands

### Start Everything
```powershell
# Terminal 1: Infrastructure
docker-compose up -d

# Terminal 2: Backend
cd backend
.\venv\Scripts\activate
uvicorn main:app --reload

# Terminal 3: Celery (optional)
cd backend
.\venv\Scripts\activate
celery -A worker worker --loglevel=info --pool=solo

# Terminal 4: Frontend
cd frontend
npm run dev
```

### Stop Everything
```powershell
# Stop backend: Press Ctrl+C in backend terminal
# Stop Celery: Press Ctrl+C in Celery terminal
# Stop frontend: Press Ctrl+C in frontend terminal

# Stop Docker services
docker-compose down

# To also remove data (clean slate):
docker-compose down -v
```

### View Logs
```powershell
# Docker service logs
docker-compose logs -f <service-name>

# Examples:
docker-compose logs -f postgres
docker-compose logs -f rabbitmq
docker-compose logs -f redis
```

### Reset Database
```powershell
# Stop all services
docker-compose down -v

# Start fresh
docker-compose up -d

# Re-run migrations
cd backend
.\venv\Scripts\activate
alembic upgrade head

# Re-seed data
cd ..\ml-services
python data/seed_career_paths.py
```

---

## 🐛 Troubleshooting

### Backend won't start

**Error: "Database connection failed"**
```powershell
# Check if PostgreSQL is running
docker-compose ps

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

**Error: "Module not found"**
```powershell
# Reinstall dependencies
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

**Error: "Port 8000 is already in use"**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use a different port
uvicorn main:app --reload --port 8001
```

---

### Frontend won't start

**Error: "Port 3000 is already in use"**
```powershell
# Kill process on port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
$env:PORT=3001; npm run dev
```

**Error: "Cannot connect to backend"**
- Check if backend is running (http://localhost:8000/api/docs)
- Verify `.env.local` has correct `NEXT_PUBLIC_API_URL`
- Check browser console for CORS errors

---

### Docker services won't start

**Error: "Port already in use"**
```powershell
# Check what's using the port
netstat -ano | findstr :5432  # PostgreSQL
netstat -ano | findstr :27017 # MongoDB
netstat -ano | findstr :6379  # Redis

# Stop the conflicting service or change port in docker-compose.yml
```

**Error: "Docker daemon not running"**
- Open Docker Desktop application
- Wait for it to fully start (whale icon in system tray should be stable)
- Try again: `docker-compose up -d`

---

### Celery won't start

**Error: "Connection to RabbitMQ failed"**
```powershell
# Check RabbitMQ is running
docker-compose ps

# Check RabbitMQ logs
docker-compose logs rabbitmq

# Restart RabbitMQ
docker-compose restart rabbitmq
```

**On Windows, use --pool=solo:**
```powershell
# This is required for Windows
celery -A worker worker --loglevel=info --pool=solo
```

---

## 📊 Generate Demo Data (Optional)

Want to see the platform with realistic data?

```powershell
cd C:\Users\bikas\Documents\O_Disha\ml-services

# Activate backend venv first
..\backend\venv\Scripts\activate

# Generate complete demo database
python data/seed_demo_database.py --env=demo --clean
```

**This creates:**
- 1000+ students with varied profiles
- 200+ jobs from different companies
- 500+ applications
- 50 alumni success stories
- 5 demo personas with specific characteristics

**Demo login credentials (password for all: `Demo@123`):**
- Star Student: priya.star@demo.odisha.edu
- Average Student: raj.average@demo.odisha.edu
- Struggling Student: anita.struggling@demo.odisha.edu
- Placement Officer: dr.mishra@demo.college.edu
- Recruiter (TCS): rahul.recruiter@tcs.com

---

## 🎯 Quick Feature Test Checklist

After starting everything locally, test these:

### Student Portal
- [ ] Sign up and login
- [ ] Edit profile (name, college, branch, year)
- [ ] Add skills with proficiency levels
- [ ] Add certifications (with dates)
- [ ] Add projects (title, description, tech stack)
- [ ] View Career Readiness Score (CRS)
- [ ] Get career recommendations
- [ ] Browse jobs
- [ ] Apply to a job

### Employer Portal
- [ ] Sign up as employer (use API: `POST /api/auth/register/employer`)
- [ ] Login as employer
- [ ] Post a job
- [ ] View applications
- [ ] Update application status

### University Admin Portal
- [ ] Sign up as university admin (http://localhost:3000/signup-university)
- [ ] Login as university admin
- [ ] View analytics dashboard
- [ ] See department comparison
- [ ] View at-risk students (if demo data generated)

---

## 🚀 What's Next?

Now that you have it running locally:

### 1. Explore the Platform
- Test all features
- Add your own data
- Customize for your needs

### 2. Add Optional API Keys

**For AI features:**
```bash
# In backend/.env, add:
OPENAI_API_KEY=sk-your-key-here
```

**For file storage:**
```bash
# In backend/.env, add:
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

**For email notifications:**
```bash
# In backend/.env, add:
SENDGRID_API_KEY=SG.your-key-here
SENDGRID_FROM_EMAIL=noreply@yourdomain.com
```

Restart backend after adding keys: `Ctrl+C` and `uvicorn main:app --reload`

### 3. Customize the Platform
- Modify frontend components
- Add new features
- Change styling/branding

### 4. When Ready to Deploy
- Follow [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for production deployment
- Or use [QUICK_START_HOSTING.md](./QUICK_START_HOSTING.md) for Railway quick deploy

---

## 💡 Development Tips

### Hot Reload is Enabled
- **Backend:** Changes to Python files automatically reload server
- **Frontend:** Changes to React/TypeScript files automatically refresh browser

### Code Formatting
```powershell
# Format backend code
cd backend
black .

# Format frontend code
cd frontend
npm run format
```

### Type Checking
```powershell
# Backend (if mypy installed)
cd backend
mypy .

# Frontend
cd frontend
npm run type-check
```

### Linting
```powershell
# Backend (if pylint installed)
cd backend
pylint **/*.py

# Frontend
cd frontend
npm run lint
```

---

## 📝 Summary

**You now have O-Disha running locally at:**
- 🌐 **Frontend:** http://localhost:3000
- 🔧 **Backend API:** http://localhost:8000/api/docs
- 🐰 **RabbitMQ:** http://localhost:15672
- 🔬 **MLflow:** http://localhost:5000

**Terminals you should have open:**
1. **Docker:** `docker-compose up -d` (or just run in background)
2. **Backend:** `uvicorn main:app --reload`
3. **Celery:** `celery -A worker worker --pool=solo` (optional)
4. **Frontend:** `npm run dev`

**To stop everything:**
- Press `Ctrl+C` in each terminal
- Run `docker-compose down` to stop Docker services

**To start again later:**
- Run `docker-compose up -d`
- Start backend, Celery, and frontend as shown above

---

**Enjoy exploring your O-Disha platform locally! 🎉**

When you're ready to deploy to production, check out the [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

