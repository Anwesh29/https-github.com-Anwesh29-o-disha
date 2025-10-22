# O-Disha Deployment & Hosting Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Hosting Options](#hosting-options)
3. [Environment Setup](#environment-setup)
4. [Database Configuration](#database-configuration)
5. [Deployment Steps](#deployment-steps)
6. [Post-Deployment Configuration](#post-deployment-configuration)
7. [Monitoring & Scaling](#monitoring--scaling)
8. [Cost Estimates](#cost-estimates)

---

## Prerequisites

Before deploying, ensure you have:

### Required Accounts
- [ ] **AWS Account** (for S3 storage, optional EC2/RDS)
- [ ] **Domain Name** (e.g., odisha.com from Namecheap, GoDaddy)
- [ ] **OpenAI API Key** (for GPT-4 features)
- [ ] **SendGrid Account** (for transactional emails)
- [ ] **GitHub Account** (for code deployment)

### Development Environment
- [ ] Docker & Docker Compose installed
- [ ] Node.js 18+ installed
- [ ] Python 3.11+ installed
- [ ] Git installed

---

## Hosting Options

### Option 1: **AWS (Recommended for Production)**
**Best for:** Scalable production deployment with full control

**Infrastructure:**
- **Backend:** AWS EC2 (t3.medium or larger)
- **Frontend:** Vercel or AWS Amplify
- **Databases:** 
  - AWS RDS (PostgreSQL)
  - MongoDB Atlas
  - AWS ElastiCache (Redis)
- **Message Queue:** AWS MQ (RabbitMQ) or Amazon SQS
- **Storage:** AWS S3
- **Vector DB:** Self-hosted Weaviate on EC2 or Weaviate Cloud

**Estimated Cost:** $150-300/month

---

### Option 2: **DigitalOcean (Recommended for MVP/Testing)**
**Best for:** Cost-effective deployment with simpler setup

**Infrastructure:**
- **App Platform:** Deploy backend + frontend
- **Managed PostgreSQL:** Database cluster
- **Managed Redis:** Cache cluster
- **Spaces:** Object storage (S3-compatible)
- **MongoDB:** MongoDB Atlas (free tier available)

**Estimated Cost:** $50-100/month

---

### Option 3: **Railway/Render (Easiest for Quick Deployment)**
**Best for:** Quick deployment, prototypes, demos

**Infrastructure:**
- **Railway/Render:** All-in-one platform
- **Databases:** Built-in PostgreSQL, Redis
- **MongoDB:** MongoDB Atlas
- **Storage:** AWS S3 or Cloudinary

**Estimated Cost:** $20-60/month

---

## Environment Setup

### 1. Backend Environment Variables

Create `backend/.env` file:

```bash
# Database URLs
DATABASE_URL=postgresql://username:password@host:5432/odisha_db
MONGODB_URL=mongodb://username:password@host:27017/odisha_db
REDIS_URL=redis://:password@host:6379/0
RABBITMQ_URL=amqp://username:password@host:5672/

# Database Connection Pool (Production)
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=30
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30
ENABLE_QUERY_LOGGING=false

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# External API Keys
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4  # or gpt-3.5-turbo for cost savings
OPENAI_MAX_TOKENS=500

# AWS Configuration
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_REGION=ap-south-1
AWS_S3_BUCKET=odisha-resumes
AWS_S3_MODELS_BUCKET=odisha-ml-models

# SendGrid Email
SENDGRID_API_KEY=SG.your-sendgrid-api-key-here
SENDGRID_FROM_EMAIL=noreply@yourdomain.com
SENDGRID_FROM_NAME=O-Disha Platform

# Socket.io Configuration
SOCKETIO_CORS_ORIGINS=https://yourdomain.com
SOCKETIO_PING_TIMEOUT=60
SOCKETIO_PING_INTERVAL=25

# Frontend URL
FRONTEND_BASE_URL=https://yourdomain.com

# MLflow Configuration
MLFLOW_TRACKING_URI=http://mlflow-host:5000
MLFLOW_ARTIFACT_ROOT=s3://odisha-ml-models/mlflow-artifacts
MLFLOW_MODEL_NAME=CareerRecommender
MLFLOW_MODEL_STAGE=Production

# Weaviate Configuration
WEAVIATE_URL=http://weaviate-host:8080
WEAVIATE_STUDENT_INDEX=StudentProfiles
WEAVIATE_JOB_INDEX=JobPostings
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
EMBEDDING_DIMENSION=768

# GitHub API (Optional)
GITHUB_ACCESS_TOKEN=ghp_your-github-token-here
GITHUB_API_RATE_LIMIT=5000

# Application Settings
ENVIRONMENT=production
DEBUG=false
CORS_ORIGINS=https://yourdomain.com
API_PREFIX=/api

# CDN Configuration (Optional)
CDN_URL=https://cdn.yourdomain.com
CDN_ENABLED=true
```

---

### 2. Frontend Environment Variables

Create `frontend/.env.local`:

```bash
# Backend API URL
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api

# Socket.io URL
NEXT_PUBLIC_SOCKET_URL=https://api.yourdomain.com

# Environment
NEXT_PUBLIC_ENVIRONMENT=production
```

---

## Database Configuration

### 1. PostgreSQL Setup

**Option A: AWS RDS**
```bash
# Create RDS PostgreSQL instance
- Instance type: db.t3.medium or larger
- Storage: 50GB GP2 (auto-scaling enabled)
- PostgreSQL version: 15
- Multi-AZ: Yes (for production)
- Backup retention: 7 days
```

**Option B: DigitalOcean Managed Database**
```bash
# Create PostgreSQL cluster
- Plan: Basic (2GB RAM, 1 vCPU) or higher
- Region: Choose closest to users
- Version: PostgreSQL 15
```

**Initialize Database:**
```bash
# SSH into your backend server
cd backend
alembic upgrade head  # Run all migrations
```

---

### 2. MongoDB Setup

**Use MongoDB Atlas (Free Tier Available):**
1. Create account at https://www.mongodb.com/cloud/atlas
2. Create free M0 cluster (512MB storage)
3. Configure network access (allow from backend IP)
4. Create database user
5. Get connection string

```bash
# MongoDB connection string format
MONGODB_URL=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/odisha_db?retryWrites=true&w=majority
```

---

### 3. Redis Setup

**Option A: AWS ElastiCache**
```bash
# Create ElastiCache Redis cluster
- Node type: cache.t3.micro or larger
- Number of replicas: 1-2
- Redis version: 7.x
```

**Option B: Upstash (Serverless Redis)**
```bash
# Free tier available, no server management
# Connection string provided in dashboard
```

---

### 4. Weaviate Setup

**Option A: Self-hosted on EC2**
```bash
# Launch EC2 instance (t3.medium)
# Install Docker
sudo docker run -d \
  -p 8080:8080 \
  -v /var/lib/weaviate:/var/lib/weaviate \
  semitechnologies/weaviate:1.24.1 \
  --host 0.0.0.0 \
  --port 8080
```

**Option B: Weaviate Cloud**
- Visit https://console.weaviate.cloud
- Create free sandbox cluster
- Get API endpoint

---

## Deployment Steps

### Step 1: Deploy Backend (AWS EC2 Example)

#### A. Launch EC2 Instance
```bash
# Instance specs
- AMI: Ubuntu 22.04 LTS
- Instance type: t3.medium (2 vCPU, 4GB RAM)
- Storage: 30GB GP3
- Security Group: Allow ports 22 (SSH), 8000 (API), 80, 443
```

#### B. Connect & Setup Server
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip git nginx certbot python3-certbot-nginx

# Install Docker (for Redis, RabbitMQ, MLflow)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo apt install docker-compose-plugin
```

#### C. Clone Repository
```bash
# Clone your repo
git clone https://github.com/yourusername/O_Disha.git
cd O_Disha
```

#### D. Setup Python Environment
```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install system dependencies for WeasyPrint
sudo apt install -y python3-dev libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info

# Install spaCy model
python -m spacy download en_core_web_sm
```

#### E. Configure Environment
```bash
# Create .env file (use template from above)
nano .env

# Verify configuration
python -c "from config import settings; print(settings.DATABASE_URL)"
```

#### F. Run Database Migrations
```bash
# Ensure PostgreSQL is accessible
alembic upgrade head
```

#### G. Seed Initial Data
```bash
cd ../ml-services

# Seed career paths
python data/seed_career_paths.py

# Seed learning resources
python data/seed_learning_resources.py

# Seed interview questions
python data/seed_interview_questions.py

# Seed project templates
python data/seed_project_templates.py

# Optional: Generate demo data
python data/seed_demo_database.py --env=production
```

#### H. Setup Systemd Services

**Create FastAPI service:**
```bash
sudo nano /etc/systemd/system/odisha-api.service
```

```ini
[Unit]
Description=O-Disha FastAPI Application
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/O_Disha/backend
Environment="PATH=/home/ubuntu/O_Disha/backend/venv/bin"
ExecStart=/home/ubuntu/O_Disha/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Create Celery Worker service:**
```bash
sudo nano /etc/systemd/system/odisha-celery.service
```

```ini
[Unit]
Description=O-Disha Celery Worker
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/O_Disha/backend
Environment="PATH=/home/ubuntu/O_Disha/backend/venv/bin"
ExecStart=/home/ubuntu/O_Disha/backend/venv/bin/celery -A worker worker --loglevel=info --concurrency=4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Create Celery Beat service:**
```bash
sudo nano /etc/systemd/system/odisha-celery-beat.service
```

```ini
[Unit]
Description=O-Disha Celery Beat Scheduler
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/O_Disha/backend
Environment="PATH=/home/ubuntu/O_Disha/backend/venv/bin"
ExecStart=/home/ubuntu/O_Disha/backend/venv/bin/celery -A celery_app beat --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start services:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable odisha-api odisha-celery odisha-celery-beat
sudo systemctl start odisha-api odisha-celery odisha-celery-beat

# Check status
sudo systemctl status odisha-api
sudo systemctl status odisha-celery
sudo systemctl status odisha-celery-beat
```

#### I. Setup Nginx Reverse Proxy
```bash
sudo nano /etc/nginx/sites-available/odisha
```

```nginx
upstream odisha_backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://odisha_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support for Socket.io
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/odisha /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### J. Setup SSL with Let's Encrypt
```bash
sudo certbot --nginx -d api.yourdomain.com

# Auto-renewal is configured by default
# Test renewal
sudo certbot renew --dry-run
```

---

### Step 2: Deploy Frontend (Vercel - Recommended)

**Vercel is the easiest and best option for Next.js:**

#### A. Push Code to GitHub
```bash
git add .
git commit -m "Prepare for deployment"
git push origin main
```

#### B. Deploy to Vercel
1. Go to https://vercel.com
2. Sign in with GitHub
3. Click "New Project"
4. Import your `O_Disha` repository
5. Configure:
   - **Framework Preset:** Next.js
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `.next`

6. Add Environment Variables:
   ```
   NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
   NEXT_PUBLIC_SOCKET_URL=https://api.yourdomain.com
   NEXT_PUBLIC_ENVIRONMENT=production
   ```

7. Click "Deploy"

#### C. Configure Custom Domain
1. In Vercel dashboard, go to Settings → Domains
2. Add your domain (e.g., yourdomain.com)
3. Update DNS records as instructed by Vercel
4. SSL is automatically configured

**Alternative: Deploy Frontend to EC2 (Not Recommended)**
```bash
# SSH into EC2
cd /home/ubuntu/O_Disha/frontend

# Install Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install dependencies
npm install

# Build
npm run build

# Start with PM2
sudo npm install -g pm2
pm2 start npm --name "odisha-frontend" -- start
pm2 save
pm2 startup
```

---

### Step 3: Deploy Supporting Services

#### A. Start Infrastructure Services with Docker
```bash
# On EC2 instance
cd /home/ubuntu/O_Disha

# Start services
docker compose up -d

# Verify services
docker compose ps
```

#### B. Setup MLflow
```bash
# MLflow is included in docker-compose
# Access at http://your-ec2-ip:5000

# Train initial recommendation model
cd ml-services
source ../backend/venv/bin/activate
python scripts/train_recommender.py --n-clusters 10
```

---

## Post-Deployment Configuration

### 1. DNS Configuration

**A. Point Domain to Servers:**
```
# Example DNS records (use your DNS provider)
Type    Name    Value                   TTL
A       @       your-vercel-ip          300
A       api     your-ec2-ip             300
CNAME   www     yourdomain.com          300
```

### 2. AWS S3 Bucket Setup

**A. Create S3 Buckets:**
```bash
# Bucket 1: odisha-resumes (for resumes)
# Bucket 2: odisha-ml-models (for ML models)

# Configure CORS for resume bucket
{
  "CORSRules": [
    {
      "AllowedOrigins": ["https://yourdomain.com"],
      "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
      "AllowedHeaders": ["*"],
      "MaxAgeSeconds": 3000
    }
  ]
}
```

**B. Create IAM User with S3 Access:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::odisha-resumes/*",
        "arn:aws:s3:::odisha-ml-models/*",
        "arn:aws:s3:::odisha-resumes",
        "arn:aws:s3:::odisha-ml-models"
      ]
    }
  ]
}
```

### 3. SendGrid Configuration

1. Create SendGrid account: https://sendgrid.com
2. Verify sender domain (yourdomain.com)
3. Create API key with "Mail Send" permissions
4. Add to backend `.env`: `SENDGRID_API_KEY=SG.xxx`

### 4. OpenAI API Setup

1. Get API key from https://platform.openai.com/api-keys
2. Add to backend `.env`: `OPENAI_API_KEY=sk-xxx`
3. Monitor usage and set billing limits

### 5. Initial Data Indexing

**Index students and jobs in Weaviate:**
```bash
# SSH into backend server
cd /home/ubuntu/O_Disha/backend
source venv/bin/activate

# Trigger indexing via Python
python -c "
from tasks.vector_tasks import batch_index_all_students_task, batch_index_all_jobs_task
batch_index_all_students_task.delay()
batch_index_all_jobs_task.delay()
"

# Check Celery logs
sudo journalctl -u odisha-celery -f
```

---

## Monitoring & Scaling

### 1. Monitoring Setup

**A. Application Logs:**
```bash
# Backend API logs
sudo journalctl -u odisha-api -f

# Celery worker logs
sudo journalctl -u odisha-celery -f

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

**B. Resource Monitoring:**
```bash
# Install monitoring tools
sudo apt install -y htop iotop nethogs

# Monitor system resources
htop

# Monitor disk usage
df -h

# Monitor network
sudo nethogs
```

**C. Application Monitoring (Recommended):**
- **Sentry:** Error tracking (https://sentry.io)
- **New Relic:** APM (https://newrelic.com)
- **Datadog:** Infrastructure monitoring (https://www.datadoghq.com)

### 2. Database Backups

**PostgreSQL:**
```bash
# Automated backup script
sudo nano /home/ubuntu/backup-db.sh
```

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/ubuntu/backups"
mkdir -p $BACKUP_DIR

# Backup PostgreSQL
pg_dump $DATABASE_URL > $BACKUP_DIR/postgres_$DATE.sql

# Upload to S3
aws s3 cp $BACKUP_DIR/postgres_$DATE.sql s3://odisha-backups/postgres/

# Keep only last 7 days locally
find $BACKUP_DIR -name "postgres_*.sql" -mtime +7 -delete
```

```bash
# Make executable
chmod +x /home/ubuntu/backup-db.sh

# Add to crontab (daily at 2 AM)
crontab -e
0 2 * * * /home/ubuntu/backup-db.sh
```

**MongoDB:**
```bash
# MongoDB Atlas has automatic backups
# Or use mongodump for manual backups
mongodump --uri="$MONGODB_URL" --out=/home/ubuntu/backups/mongo_$(date +%Y%m%d)
```

### 3. Scaling Strategies

**A. Horizontal Scaling (Backend):**
```bash
# Add more EC2 instances behind a load balancer
# Use AWS Application Load Balancer (ALB)

# Increase Celery workers
sudo systemctl edit odisha-celery
# Change: --concurrency=8 (from 4)
sudo systemctl restart odisha-celery
```

**B. Database Scaling:**
- **PostgreSQL:** Upgrade RDS instance class or enable read replicas
- **MongoDB:** Upgrade cluster tier in Atlas
- **Redis:** Add replicas or upgrade instance

**C. Caching Optimization:**
```bash
# Monitor Redis memory usage
redis-cli INFO memory

# If needed, upgrade Redis instance or implement cache eviction policies
```

### 4. Performance Optimization

**A. Enable Gzip Compression (Nginx):**
```nginx
# Already configured in FastAPI, but can also add to Nginx
gzip on;
gzip_vary on;
gzip_proxied any;
gzip_comp_level 6;
gzip_types text/plain text/css text/xml text/javascript application/json application/javascript application/xml+rss;
```

**B. Optimize Database:**
```sql
-- Create indexes if missing (should be done via migrations)
-- Monitor slow queries
SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;
```

**C. CDN Setup (Optional but Recommended):**
- Use Cloudflare for frontend static assets
- Configure in `frontend/next.config.js`:
```javascript
assetPrefix: process.env.CDN_ENABLED === 'true' ? process.env.CDN_URL : '',
```

---

## Cost Estimates

### Small Scale (MVP/Testing)
**~500 users, 10K requests/month**

| Service | Provider | Cost/Month |
|---------|----------|------------|
| Backend EC2 | AWS t3.medium | $30 |
| PostgreSQL | DigitalOcean Managed | $15 |
| MongoDB | MongoDB Atlas (M0) | $0 (free) |
| Redis | Upstash (free tier) | $0 |
| Frontend | Vercel | $0 (free) |
| S3 Storage | AWS (10GB) | $3 |
| SendGrid | Free tier (100/day) | $0 |
| OpenAI | GPT-3.5 (moderate usage) | $10 |
| Domain | Namecheap | $12/year |
| **Total** | | **~$60/month** |

---

### Medium Scale (Production)
**~5,000 users, 100K requests/month**

| Service | Provider | Cost/Month |
|---------|----------|------------|
| Backend EC2 | AWS t3.large | $60 |
| PostgreSQL | AWS RDS (db.t3.medium) | $50 |
| MongoDB | MongoDB Atlas (M10) | $57 |
| Redis | AWS ElastiCache (cache.t3.micro) | $15 |
| Frontend | Vercel Pro | $20 |
| S3 Storage | AWS (50GB) | $12 |
| SendGrid | Essentials (50K/month) | $20 |
| OpenAI | GPT-4 (moderate usage) | $50 |
| Weaviate | Self-hosted on EC2 | Included |
| Domain + SSL | | $12/year |
| **Total** | | **~$285/month** |

---

### Large Scale (High Traffic)
**~50,000 users, 1M requests/month**

| Service | Provider | Cost/Month |
|---------|----------|------------|
| Backend EC2 | AWS (3x t3.xlarge + ALB) | $350 |
| PostgreSQL | AWS RDS (db.r5.large) | $200 |
| MongoDB | MongoDB Atlas (M30) | $250 |
| Redis | AWS ElastiCache (3-node cluster) | $120 |
| Frontend | Vercel Enterprise | $150 |
| S3 Storage | AWS (500GB) | $115 |
| SendGrid | Pro (1M/month) | $90 |
| OpenAI | GPT-4 (high usage) | $200 |
| Weaviate Cloud | Standard tier | $100 |
| CDN | Cloudflare Pro | $20 |
| Monitoring | Datadog | $150 |
| **Total** | | **~$1,745/month** |

---

## Troubleshooting

### Common Issues

**1. Database Connection Errors:**
```bash
# Check if PostgreSQL is accessible
pg_isready -h your-db-host -p 5432

# Test connection
psql $DATABASE_URL

# Check security group/firewall rules
```

**2. Redis Connection Errors:**
```bash
# Test Redis connection
redis-cli -h your-redis-host ping

# Check Redis logs
docker logs odisha-redis
```

**3. Celery Tasks Not Running:**
```bash
# Check Celery worker status
sudo systemctl status odisha-celery

# Check RabbitMQ
docker logs odisha-rabbitmq

# View Celery logs
sudo journalctl -u odisha-celery -f
```

**4. Frontend Can't Connect to Backend:**
```bash
# Check CORS configuration
# Verify NEXT_PUBLIC_API_URL matches backend URL
# Check browser console for errors
```

**5. ML Model Loading Errors:**
```bash
# Verify S3 credentials
aws s3 ls s3://odisha-ml-models/

# Check backend logs
sudo journalctl -u odisha-api -f | grep "model"

# Retrain model
cd /home/ubuntu/O_Disha/ml-services
python scripts/train_recommender.py --n-clusters 10
```

---

## Security Checklist

- [ ] Change all default passwords (PostgreSQL, MongoDB, RabbitMQ, Redis)
- [ ] Use strong JWT_SECRET_KEY (min 32 characters)
- [ ] Enable HTTPS/SSL on all domains
- [ ] Configure firewall (only allow necessary ports)
- [ ] Enable AWS S3 bucket encryption
- [ ] Implement rate limiting (already in code)
- [ ] Regular security updates (`sudo apt update && sudo apt upgrade`)
- [ ] Backup databases daily
- [ ] Monitor access logs for suspicious activity
- [ ] Use environment-specific .env files (never commit secrets)
- [ ] Enable MFA on AWS, SendGrid, MongoDB Atlas

---

## Next Steps After Deployment

1. **Test All Features:**
   - User registration and login
   - Job posting and applications
   - Resume upload and parsing
   - Career recommendations
   - Interview bot
   - University analytics

2. **Monitor Performance:**
   - Check API response times
   - Monitor database query performance
   - Review Celery task processing times
   - Test under load (use tools like Apache JMeter)

3. **Setup Analytics:**
   - Google Analytics for frontend
   - Application analytics (user behavior)
   - Monitor ML model performance

4. **Plan for Growth:**
   - Set up auto-scaling (AWS Auto Scaling Groups)
   - Implement caching optimizations
   - Add read replicas for databases
   - Consider microservices architecture for future

5. **User Feedback:**
   - Implement feedback mechanism
   - Monitor Sentry for errors
   - Collect user testimonials
   - Iterate based on usage patterns

---

## Support & Resources

- **Project Documentation:** `docs/` directory
- **Backend API Docs:** `https://api.yourdomain.com/api/docs` (Swagger UI)
- **AWS Documentation:** https://docs.aws.amazon.com
- **Vercel Documentation:** https://vercel.com/docs
- **FastAPI Documentation:** https://fastapi.tiangolo.com
- **Next.js Documentation:** https://nextjs.org/docs

---

## Conclusion

This deployment guide covers a production-ready deployment of O-Disha. The platform is designed to scale with your user base, and the architecture supports horizontal scaling for both backend and databases.

**Recommended Deployment Path:**
1. **MVP:** Start with DigitalOcean/Railway (~$50/month)
2. **Production:** Move to AWS when scaling (~$300/month)
3. **Enterprise:** Scale horizontally with load balancers and auto-scaling (~$1500+/month)

Good luck with your deployment! 🚀

