# O-Disha - Quick Start Hosting Guide

This is a **simplified guide** for quickly deploying O-Disha to production. For detailed documentation, see [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

---

## 🚀 Fastest Deployment Option (Railway)

**Time to deploy: ~30 minutes**

### Step 1: Prepare Accounts (10 min)
1. [ ] Create account at https://railway.app (use GitHub login)
2. [ ] Create MongoDB Atlas account: https://www.mongodb.com/cloud/atlas (Free M0 tier)
3. [ ] Get OpenAI API key: https://platform.openai.com/api-keys
4. [ ] Get SendGrid API key: https://app.sendgrid.com/settings/api_keys
5. [ ] Create AWS account and S3 buckets: `odisha-resumes` and `odisha-ml-models`

### Step 2: Deploy Backend (15 min)
1. Push code to GitHub
2. Go to Railway dashboard → New Project → Deploy from GitHub
3. Select `O_Disha` repository
4. Add New Service → Select `backend` folder
5. Add environment variables (click "Variables" tab):
   ```
   DATABASE_URL=(provided by Railway PostgreSQL)
   MONGODB_URL=(from Atlas)
   REDIS_URL=(provided by Railway Redis)
   JWT_SECRET_KEY=your-super-secret-key-min-32-chars
   OPENAI_API_KEY=sk-xxx
   AWS_ACCESS_KEY_ID=xxx
   AWS_SECRET_ACCESS_KEY=xxx
   SENDGRID_API_KEY=SG.xxx
   ```
6. Add PostgreSQL and Redis services from Railway
7. Deploy

### Step 3: Deploy Frontend (5 min)
1. Go to https://vercel.com
2. Import GitHub repository
3. Set root directory to `frontend`
4. Add environment variables:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend.railway.app/api
   NEXT_PUBLIC_SOCKET_URL=https://your-backend.railway.app
   ```
5. Deploy

### Step 4: Initialize Database
```bash
# Connect to Railway shell (click on backend service → "Shell" button)
alembic upgrade head
python ../ml-services/data/seed_career_paths.py
python ../ml-services/data/seed_learning_resources.py
python ../ml-services/data/seed_interview_questions.py
```

**✅ Done! Your app is live.**

---

## 🏢 Production Deployment (AWS + Vercel)

**Time to deploy: ~2-3 hours**

### Part A: AWS Setup (90 min)

#### 1. Launch EC2 Instance (20 min)
```bash
# Instance specs
- AMI: Ubuntu 22.04 LTS
- Type: t3.medium
- Storage: 30GB
- Security Group: Allow 22, 80, 443, 8000
```

#### 2. Install Dependencies (15 min)
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Run setup script
curl -fsSL https://raw.githubusercontent.com/yourusername/O_Disha/main/scripts/setup-server.sh | bash
```

If setup script doesn't exist, run manually:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.11 python3.11-venv python3-pip git nginx certbot python3-certbot-nginx

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repo
git clone https://github.com/yourusername/O_Disha.git
cd O_Disha
```

#### 3. Setup Backend (30 min)
```bash
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install system deps for WeasyPrint
sudo apt install -y libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0

# Create .env (use template from DEPLOYMENT_GUIDE.md)
nano .env

# Run migrations
alembic upgrade head

# Seed data
cd ../ml-services
python data/seed_career_paths.py
python data/seed_learning_resources.py
python data/seed_interview_questions.py
python data/seed_project_templates.py
```

#### 4. Start Services (15 min)
```bash
# Start Docker services
cd /home/ubuntu/O_Disha
docker compose up -d

# Create systemd services (see DEPLOYMENT_GUIDE.md)
# Or use PM2 for quick setup
sudo npm install -g pm2
cd backend
pm2 start "uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4" --name odisha-api
pm2 start "celery -A worker worker --loglevel=info" --name odisha-celery
pm2 save
pm2 startup
```

#### 5. Configure Nginx + SSL (10 min)
```bash
# Create Nginx config (see DEPLOYMENT_GUIDE.md for full config)
sudo nano /etc/nginx/sites-available/odisha

# Enable site
sudo ln -s /etc/nginx/sites-available/odisha /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate
sudo certbot --nginx -d api.yourdomain.com
```

### Part B: Database Setup (30 min)

#### 1. PostgreSQL (AWS RDS)
```bash
# Create RDS instance via AWS Console
- Engine: PostgreSQL 15
- Instance: db.t3.medium
- Storage: 50GB
- Multi-AZ: No (for dev), Yes (for production)
- Public access: No
- VPC Security Group: Allow from EC2 security group

# Update backend/.env with RDS endpoint
DATABASE_URL=postgresql://username:password@your-rds-endpoint.rds.amazonaws.com:5432/odisha_db
```

#### 2. MongoDB (Atlas)
```bash
# Create cluster at https://cloud.mongodb.com
- Tier: M0 (free) or M10 ($57/month for production)
- Region: Same as EC2
- Add IP: EC2 public IP to whitelist
- Create database user

# Update backend/.env
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/odisha_db
```

#### 3. Redis (AWS ElastiCache)
```bash
# Create ElastiCache cluster via AWS Console
- Engine: Redis 7
- Node type: cache.t3.micro
- Number of replicas: 1
- VPC Security Group: Allow from EC2

# Update backend/.env
REDIS_URL=redis://your-elasticache-endpoint:6379/0
```

### Part C: Frontend Deployment (Vercel) (10 min)
```bash
# Same as Railway option above
1. Go to https://vercel.com
2. Import GitHub repo
3. Root directory: frontend
4. Environment variables:
   NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
   NEXT_PUBLIC_SOCKET_URL=https://api.yourdomain.com
5. Deploy
```

### Part D: DNS Configuration (10 min)
```bash
# Add DNS records at your domain registrar
Type    Name    Value                       TTL
A       api     your-ec2-ip                 300
A       @       vercel-deployment-ip        300
CNAME   www     cname.vercel-dns.com        300
```

**✅ Production deployment complete!**

---

## 📦 What Gets Deployed

### Backend Services
- **FastAPI API** (port 8000)
- **Celery Worker** (background tasks)
- **Celery Beat** (scheduled tasks)

### Infrastructure (Docker)
- **PostgreSQL** (relational DB)
- **MongoDB** (documents)
- **Redis** (cache)
- **RabbitMQ** (message queue)
- **Weaviate** (vector search)
- **MLflow** (ML tracking)

### Frontend
- **Next.js** (React app)

---

## 🔧 Post-Deployment Tasks

### 1. Verify Deployment
```bash
# Test backend API
curl https://api.yourdomain.com/api/docs

# Test frontend
open https://yourdomain.com

# Check all services
docker compose ps
pm2 status
```

### 2. Create First User
```bash
# Go to frontend
https://yourdomain.com/signup

# Create student account
# Create university admin account: https://yourdomain.com/signup-university
```

### 3. Train ML Model
```bash
cd /home/ubuntu/O_Disha/ml-services
source ../backend/venv/bin/activate
python scripts/train_recommender.py --n-clusters 10
```

### 4. Setup Backups
```bash
# PostgreSQL backup script
crontab -e

# Add: Daily backup at 2 AM
0 2 * * * pg_dump $DATABASE_URL > /home/ubuntu/backups/db_$(date +\%Y\%m\%d).sql
```

### 5. Monitor Logs
```bash
# API logs
pm2 logs odisha-api

# Celery logs
pm2 logs odisha-celery

# Nginx logs
sudo tail -f /var/log/nginx/error.log
```

---

## 💰 Cost Breakdown

### Option 1: Railway (Easiest)
| Service | Cost |
|---------|------|
| Railway Pro | $20/month |
| MongoDB Atlas M0 | Free |
| Vercel Free | Free |
| AWS S3 | $3/month |
| SendGrid | Free tier |
| OpenAI | ~$10/month |
| **Total** | **~$35/month** |

### Option 2: AWS + Vercel (Scalable)
| Service | Cost |
|---------|------|
| EC2 t3.medium | $30/month |
| RDS db.t3.medium | $50/month |
| MongoDB Atlas M10 | $57/month |
| ElastiCache | $15/month |
| Vercel | Free |
| AWS S3 | $10/month |
| SendGrid | $20/month |
| OpenAI | ~$50/month |
| **Total** | **~$230/month** |

---

## ⚠️ Important Security Notes

### Before Going Live:
1. **Change all default passwords**
   ```bash
   # PostgreSQL, MongoDB, RabbitMQ, Redis
   # Use strong passwords (20+ chars, mixed case, numbers, symbols)
   ```

2. **Set strong JWT secret**
   ```bash
   # Generate secure key
   openssl rand -base64 32
   # Add to .env: JWT_SECRET_KEY=<generated-key>
   ```

3. **Configure firewall**
   ```bash
   # AWS Security Groups: Only allow necessary ports
   # EC2: 22 (from your IP only), 80, 443, 8000
   # RDS: 5432 (from EC2 security group only)
   ```

4. **Enable HTTPS/SSL**
   ```bash
   # Certbot automatically configures SSL
   sudo certbot --nginx -d api.yourdomain.com
   ```

5. **Regular updates**
   ```bash
   # Weekly security updates
   sudo apt update && sudo apt upgrade -y
   ```

---

## 🆘 Troubleshooting

### Backend won't start
```bash
# Check logs
pm2 logs odisha-api

# Common issues:
1. Database connection error → Check DATABASE_URL
2. Missing dependencies → pip install -r requirements.txt
3. Port in use → sudo lsof -i :8000 (kill process)
```

### Frontend can't connect to backend
```bash
# Check CORS settings in backend/.env
CORS_ORIGINS=https://yourdomain.com

# Verify API URL in frontend/.env.local
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
```

### Celery tasks not running
```bash
# Check Celery worker
pm2 logs odisha-celery

# Check RabbitMQ
docker logs odisha-rabbitmq

# Restart Celery
pm2 restart odisha-celery
```

### Database migration errors
```bash
# Check if PostgreSQL is accessible
psql $DATABASE_URL

# Re-run migrations
cd backend
alembic upgrade head

# If still failing, check alembic/versions/ for conflicts
```

---

## 📚 Additional Resources

- **Full Deployment Guide:** [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)
- **Backend Documentation:** [backend/README.md](./backend/README.md)
- **Frontend Documentation:** [frontend/README.md](./frontend/README.md)
- **ML Services:** [ml-services/README.md](./ml-services/README.md)

---

## 🎯 Next Steps

After successful deployment:

1. **Test all features** (signup, login, job posting, applications)
2. **Monitor performance** (API response times, database queries)
3. **Setup monitoring** (Sentry for errors, Google Analytics)
4. **Plan for scaling** (auto-scaling, read replicas)
5. **Collect user feedback** and iterate

---

**Need help?** Open an issue on GitHub or consult the [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for detailed instructions.

Good luck! 🚀

