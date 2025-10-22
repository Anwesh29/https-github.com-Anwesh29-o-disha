# O-Disha Hosting Checklist

Quick reference checklist for deploying O-Disha to production.

---

## Pre-Deployment Checklist

### Accounts & Services
- [ ] Domain name purchased (e.g., from Namecheap, GoDaddy)
- [ ] AWS account created
- [ ] OpenAI API key obtained
- [ ] SendGrid account created
- [ ] GitHub repository created (if deploying from GitHub)

### Cloud Provider Selection
Choose ONE deployment option:
- [ ] **Option 1:** Railway (easiest, $35/month)
- [ ] **Option 2:** AWS + Vercel (scalable, $230/month)
- [ ] **Option 3:** DigitalOcean (balanced, $100/month)

---

## AWS S3 Setup (Required for all options)

- [ ] Create AWS account
- [ ] Create S3 bucket: `odisha-resumes`
- [ ] Create S3 bucket: `odisha-ml-models`
- [ ] Configure bucket CORS for resume uploads
- [ ] Create IAM user with S3 access
- [ ] Save AWS access keys securely

**IAM Policy:**
```json
{
  "Effect": "Allow",
  "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"],
  "Resource": ["arn:aws:s3:::odisha-resumes/*", "arn:aws:s3:::odisha-ml-models/*"]
}
```

---

## MongoDB Setup (Required)

- [ ] Create MongoDB Atlas account: https://www.mongodb.com/cloud/atlas
- [ ] Create cluster (M0 free tier or M10 for production)
- [ ] Create database: `odisha_db`
- [ ] Create database user with password
- [ ] Configure network access (allow from backend IP)
- [ ] Get connection string

**Connection string format:**
```
mongodb+srv://username:password@cluster.mongodb.net/odisha_db?retryWrites=true&w=majority
```

---

## Option 1: Railway Deployment (Recommended for Quick Start)

### Step 1: Setup Railway
- [ ] Sign up at https://railway.app
- [ ] Connect GitHub account
- [ ] Create new project from GitHub repo

### Step 2: Add Backend Service
- [ ] Create new service
- [ ] Select `backend` directory as root
- [ ] Add PostgreSQL database (from Railway)
- [ ] Add Redis database (from Railway)
- [ ] Configure environment variables (see below)
- [ ] Deploy

### Step 3: Add Frontend Service
- [ ] Deploy to Vercel (https://vercel.com)
- [ ] Import GitHub repo
- [ ] Set root directory: `frontend`
- [ ] Add environment variables
- [ ] Deploy

### Step 4: Environment Variables

**Backend (.env):**
```bash
DATABASE_URL=<from-railway-postgres>
MONGODB_URL=<from-mongodb-atlas>
REDIS_URL=<from-railway-redis>
RABBITMQ_URL=<railway-will-provide-if-added>
JWT_SECRET_KEY=<generate-using-openssl-rand-base64-32>
OPENAI_API_KEY=<from-openai>
AWS_ACCESS_KEY_ID=<from-aws>
AWS_SECRET_ACCESS_KEY=<from-aws>
SENDGRID_API_KEY=<from-sendgrid>
```

**Frontend (.env.local):**
```bash
NEXT_PUBLIC_API_URL=https://your-backend.railway.app/api
NEXT_PUBLIC_SOCKET_URL=https://your-backend.railway.app
```

### Step 5: Initialize Database
- [ ] Connect to Railway shell (click "Shell" in backend service)
- [ ] Run migrations: `alembic upgrade head`
- [ ] Seed data: `python ../ml-services/data/seed_*.py`

---

## Option 2: AWS + Vercel Deployment (Production Ready)

### Step 1: Launch EC2 Instance
- [ ] Create EC2 instance (Ubuntu 22.04, t3.medium)
- [ ] Configure security group (ports: 22, 80, 443, 8000)
- [ ] Download key pair (.pem file)
- [ ] Assign Elastic IP (optional but recommended)

### Step 2: Connect & Setup Server
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

- [ ] Update system: `sudo apt update && sudo apt upgrade -y`
- [ ] Install Python 3.11: `sudo apt install python3.11 python3.11-venv`
- [ ] Install Git: `sudo apt install git`
- [ ] Install Docker: `curl -fsSL https://get.docker.com | sh`
- [ ] Install Nginx: `sudo apt install nginx`
- [ ] Install Certbot: `sudo apt install certbot python3-certbot-nginx`

### Step 3: Clone & Setup Backend
- [ ] Clone repository: `git clone <your-repo-url>`
- [ ] Create virtual environment: `python3.11 -m venv venv`
- [ ] Activate venv: `source venv/bin/activate`
- [ ] Install dependencies: `pip install -r backend/requirements.txt`
- [ ] Install WeasyPrint deps: `sudo apt install libcairo2 libpango-1.0-0`
- [ ] Create `.env` file in backend directory
- [ ] Configure environment variables

### Step 4: Setup Databases

**PostgreSQL (AWS RDS):**
- [ ] Create RDS instance (PostgreSQL 15, db.t3.medium)
- [ ] Configure security group (allow from EC2)
- [ ] Save endpoint and credentials
- [ ] Update `DATABASE_URL` in backend/.env

**Redis (AWS ElastiCache):**
- [ ] Create ElastiCache cluster (Redis 7, cache.t3.micro)
- [ ] Configure security group
- [ ] Save endpoint
- [ ] Update `REDIS_URL` in backend/.env

**RabbitMQ (Docker):**
- [ ] Start with docker-compose: `docker compose up -d rabbitmq`
- [ ] Verify running: `docker ps`

### Step 5: Run Migrations & Seed Data
```bash
cd backend
source venv/bin/activate
alembic upgrade head

cd ../ml-services
python data/seed_career_paths.py
python data/seed_learning_resources.py
python data/seed_interview_questions.py
python data/seed_project_templates.py
```

### Step 6: Setup Systemd Services
- [ ] Create service file: `/etc/systemd/system/odisha-api.service`
- [ ] Create service file: `/etc/systemd/system/odisha-celery.service`
- [ ] Create service file: `/etc/systemd/system/odisha-celery-beat.service`
- [ ] Enable services: `sudo systemctl enable odisha-*`
- [ ] Start services: `sudo systemctl start odisha-*`
- [ ] Check status: `sudo systemctl status odisha-*`

### Step 7: Configure Nginx
- [ ] Create Nginx config: `/etc/nginx/sites-available/odisha`
- [ ] Enable site: `sudo ln -s /etc/nginx/sites-available/odisha /etc/nginx/sites-enabled/`
- [ ] Test config: `sudo nginx -t`
- [ ] Restart Nginx: `sudo systemctl restart nginx`

### Step 8: Setup SSL
- [ ] Run Certbot: `sudo certbot --nginx -d api.yourdomain.com`
- [ ] Verify auto-renewal: `sudo certbot renew --dry-run`

### Step 9: Deploy Frontend (Vercel)
- [ ] Go to https://vercel.com
- [ ] Import GitHub repository
- [ ] Set root directory: `frontend`
- [ ] Add environment variables
- [ ] Deploy

### Step 10: Configure DNS
- [ ] Add A record: `api.yourdomain.com` → EC2 Elastic IP
- [ ] Add A record: `yourdomain.com` → Vercel IP (from Vercel dashboard)
- [ ] Wait for DNS propagation (5-30 minutes)

---

## Post-Deployment Tasks

### Verify Deployment
- [ ] Test backend API: `curl https://api.yourdomain.com/api/docs`
- [ ] Test frontend: Open `https://yourdomain.com` in browser
- [ ] Check all Docker services: `docker compose ps`
- [ ] Check systemd services: `sudo systemctl status odisha-*`

### Create First Users
- [ ] Create student account: `https://yourdomain.com/signup`
- [ ] Create university admin: `https://yourdomain.com/signup-university`
- [ ] Verify login works for both

### Train ML Model
```bash
cd /path/to/O_Disha/ml-services
source ../backend/venv/bin/activate
python scripts/train_recommender.py --n-clusters 10
```

### Setup Backups
**PostgreSQL Backup Script:**
```bash
# Create backup directory
mkdir -p /home/ubuntu/backups

# Create backup script
nano /home/ubuntu/backup-db.sh
```

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump $DATABASE_URL > /home/ubuntu/backups/postgres_$DATE.sql
aws s3 cp /home/ubuntu/backups/postgres_$DATE.sql s3://odisha-backups/
find /home/ubuntu/backups -name "postgres_*.sql" -mtime +7 -delete
```

- [ ] Make script executable: `chmod +x /home/ubuntu/backup-db.sh`
- [ ] Add to crontab: `crontab -e`
- [ ] Add line: `0 2 * * * /home/ubuntu/backup-db.sh`

### Setup Monitoring
- [ ] Configure application logging
- [ ] Setup error tracking (Sentry)
- [ ] Setup uptime monitoring (UptimeRobot, Pingdom)
- [ ] Monitor resource usage: `htop`

---

## Security Hardening

### SSH Security
- [ ] Disable root login: Edit `/etc/ssh/sshd_config`, set `PermitRootLogin no`
- [ ] Disable password auth: Set `PasswordAuthentication no`
- [ ] Restart SSH: `sudo systemctl restart ssh`

### Firewall Configuration
```bash
# Allow SSH, HTTP, HTTPS, API
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 8000
sudo ufw enable
sudo ufw status
```

### Update Secrets
- [ ] Generate strong JWT secret: `openssl rand -base64 32`
- [ ] Change default PostgreSQL password
- [ ] Change default MongoDB password
- [ ] Change default RabbitMQ password
- [ ] Change default Redis password (if set)

### Enable Auto-Updates
```bash
sudo apt install unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

---

## Testing Checklist

### Functional Testing
- [ ] User registration (student, employer, university admin)
- [ ] User login and authentication
- [ ] Student profile update
- [ ] Resume upload and parsing
- [ ] Job posting (employer)
- [ ] Job application (student)
- [ ] Career recommendations
- [ ] CRS calculation
- [ ] Interview bot
- [ ] University analytics dashboard
- [ ] Email notifications (SendGrid)
- [ ] Real-time notifications (Socket.io)

### Performance Testing
- [ ] API response times (<500ms uncached, <100ms cached)
- [ ] Page load times (<3s)
- [ ] Database query performance
- [ ] Cache hit rate (>75%)
- [ ] Concurrent users (100+)

### Security Testing
- [ ] HTTPS/SSL working
- [ ] CORS configured correctly
- [ ] Rate limiting working
- [ ] Input validation
- [ ] File upload security
- [ ] Authentication and authorization

---

## Monitoring & Maintenance

### Daily Tasks
- [ ] Check error logs: `sudo journalctl -u odisha-* --since today`
- [ ] Monitor resource usage: `htop`, `df -h`
- [ ] Check application health: `curl https://api.yourdomain.com/health`

### Weekly Tasks
- [ ] Review error tracking (Sentry)
- [ ] Check database performance
- [ ] Review cache hit rates
- [ ] Security updates: `sudo apt update && sudo apt upgrade`

### Monthly Tasks
- [ ] Database backup verification
- [ ] Performance review (Lighthouse, API benchmarks)
- [ ] Cost optimization review
- [ ] User feedback review
- [ ] ML model retraining (if needed beyond weekly)

---

## Rollback Plan

### If Deployment Fails

**Backend Rollback:**
```bash
cd /path/to/O_Disha
git checkout <previous-commit>
sudo systemctl restart odisha-api
sudo systemctl restart odisha-celery
```

**Database Rollback:**
```bash
# Restore from backup
psql $DATABASE_URL < /home/ubuntu/backups/postgres_<date>.sql

# Rollback migration
cd backend
alembic downgrade -1
```

**Frontend Rollback (Vercel):**
- Go to Vercel dashboard
- Click on previous deployment
- Click "Promote to Production"

---

## Common Issues & Solutions

### Backend won't start
```bash
# Check logs
sudo journalctl -u odisha-api -f

# Common fixes:
# 1. Check database connection
# 2. Verify .env variables
# 3. Check port availability
sudo lsof -i :8000
```

### Celery tasks not running
```bash
# Check Celery logs
sudo journalctl -u odisha-celery -f

# Check RabbitMQ
docker logs odisha-rabbitmq

# Restart services
sudo systemctl restart odisha-celery
sudo systemctl restart odisha-celery-beat
```

### Frontend can't connect to backend
- [ ] Verify CORS settings in backend/.env
- [ ] Check NEXT_PUBLIC_API_URL in frontend/.env.local
- [ ] Verify Nginx proxy configuration
- [ ] Check browser console for errors

### Database connection errors
```bash
# Test PostgreSQL connection
psql $DATABASE_URL

# Check security group rules (AWS)
# Check firewall rules
sudo ufw status
```

### SSL certificate issues
```bash
# Renew certificate manually
sudo certbot renew

# Check certificate status
sudo certbot certificates
```

---

## Cost Tracking

### Railway Option (~$35/month)
- [ ] Railway Pro: $20/month
- [ ] AWS S3: $3-5/month
- [ ] MongoDB Atlas M0: Free
- [ ] Vercel: Free
- [ ] SendGrid: Free tier
- [ ] OpenAI: ~$10/month (monitor usage)

### AWS + Vercel Option (~$230/month)
- [ ] EC2 t3.medium: $30/month
- [ ] RDS db.t3.medium: $50/month
- [ ] MongoDB Atlas M10: $57/month
- [ ] ElastiCache: $15/month
- [ ] AWS S3: $10/month
- [ ] Vercel: Free
- [ ] SendGrid: $20/month
- [ ] OpenAI: ~$50/month

**Tip:** Use AWS Cost Explorer and set billing alerts!

---

## Success Criteria

Your deployment is successful when:

- ✅ All services are running without errors
- ✅ Frontend loads correctly at your domain
- ✅ Backend API returns 200 status at `/api/docs`
- ✅ Users can register and login
- ✅ Database migrations are applied
- ✅ Celery workers are processing tasks
- ✅ SSL/HTTPS is working
- ✅ Email notifications are being sent
- ✅ Cache is working (check Redis keys)
- ✅ ML model is loaded and serving recommendations
- ✅ Backups are running automatically

---

## Support Resources

- **Detailed Deployment Guide:** [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)
- **Quick Start Guide:** [QUICK_START_HOSTING.md](./QUICK_START_HOSTING.md)
- **System Architecture:** [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)
- **Backend Docs:** [backend/README.md](./backend/README.md)
- **Frontend Docs:** [frontend/README.md](./frontend/README.md)

---

**Good luck with your deployment! 🚀**

