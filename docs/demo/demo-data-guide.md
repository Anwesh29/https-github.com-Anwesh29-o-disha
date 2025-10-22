# O_Disha Demo Data Generation Guide

Complete guide for generating realistic demo data for presentations, testing, and stakeholder demos.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Demo Personas](#demo-personas)
- [Data Statistics](#data-statistics)
- [Demo Scenarios](#demo-scenarios)
- [Presentation Tips](#presentation-tips)
- [Troubleshooting](#troubleshooting)

---

## Overview

### Purpose

Generate realistic demo data for:
- **Presentations**: Showcase platform capabilities with realistic data
- **Testing**: Validate features with comprehensive test data
- **Stakeholder Demos**: Demonstrate value proposition with compelling examples

### Scope

- **1000+ Students**: Diverse profiles with skills, certifications, projects, CRS scores
- **200+ Jobs**: From 100+ companies (top MNCs, startups, local, remote)
- **500+ Applications**: Realistic status distribution (applied → offered funnel)
- **50 Alumni**: Success stories with career progression timelines
- **5 Demo Personas**: Specific accounts for different demo scenarios

### Performance

- **Pre-computed Caches**: Ensure <100ms response times
- **Instant Dashboard Loading**: All metrics pre-calculated
- **Smooth Demo Experience**: No loading delays during presentations

---

## Quick Start

### One-Command Seeding

```bash
cd ml-services
python data/seed_demo_database.py --env=demo --clean
```

**Duration**: 5-10 minutes  
**Result**: Fully populated demo database ready for presentations

### What It Does

1. ✓ Cleans database (if `--clean` flag used)
2. ✓ Runs database migrations
3. ✓ Seeds reference data (career paths, resources, questions)
4. ✓ Generates 1000 students with realistic profiles
5. ✓ Generates 200 jobs from 100+ companies
6. ✓ Generates 50 alumni success stories
7. ✓ Generates 500 applications with realistic status distribution
8. ✓ Creates 5 demo personas with exact characteristics
9. ✓ Pre-computes caches for instant demo performance

---

## Demo Personas

### 1. Star Student - Priya Sharma

**Login Credentials:**
- Email: `priya.star@demo.odisha.edu`
- Password: `Demo@123`

**Profile:**
- **CRS Score**: 92/100
- **CGPA**: 8.9
- **Branch**: Computer Science & Engineering
- **Year**: 4th Year
- **Skills**: 15 skills (React, Node.js, Python, ML, Docker, AWS, etc.)
- **Certifications**: 5 (AWS Certified, Full Stack, ML Specialization)
- **Projects**: 5 featured projects with GitHub URLs
- **Applications**: 8 applications with 95%+ match scores, 3 offers

**Use Case**: Showcase high-performing student with excellent recommendations and job matches

**Demo Flow:**
1. Login → Dashboard (CRS 92, predictions, recommendations)
2. View CRS breakdown (technical skills: 35, academic: 18, soft skills: 14)
3. Career recommendations (3 paths with 90%+ match)
4. Job matches (20 jobs ranked by match score)
5. Apply to top job (AI cover letter generation)
6. View predictions (salary ₹6.5 LPA, 95% placement probability)

---

### 2. Average Student - Raj Patel

**Login Credentials:**
- Email: `raj.average@demo.odisha.edu`
- Password: `Demo@123`

**Profile:**
- **CRS Score**: 68/100
- **CGPA**: 7.2
- **Branch**: Information Technology
- **Year**: 3rd Year
- **Skills**: 8 skills (Java, SQL, HTML, CSS, JavaScript)
- **Certifications**: 2 (Java Basics, Web Fundamentals)
- **Projects**: 2 projects (academic and personal)
- **Applications**: 4 applications with 60-75% match scores, 1 shortlisted

**Use Case**: Show typical student journey with improvement opportunities

**Demo Flow:**
1. Login → Dashboard (CRS 68, moderate predictions)
2. View CRS breakdown (identify weak areas)
3. Skill gap analysis (shows missing in-demand skills)
4. Learning roadmap (12-week improvement plan)
5. Project suggestions (based on skill gaps)
6. Interview practice recommendations

---

### 3. Struggling Student - Anita Das

**Login Credentials:**
- Email: `anita.struggling@demo.odisha.edu`
- Password: `Demo@123`

**Profile:**
- **CRS Score**: 45/100
- **CGPA**: 6.5
- **Branch**: Mechanical Engineering
- **Year**: 4th Year
- **Skills**: 3 skills (AutoCAD, C, MS Office)
- **Certifications**: 0
- **Projects**: 1 academic project
- **Applications**: 2 applications, both rejected

**Use Case**: Demonstrate at-risk identification and intervention system

**Demo Flow:**
1. Login → Dashboard (low CRS, poor placement probability)
2. View at-risk warning banner
3. Intervention recommendations (upskilling, resume help)
4. Skill gap analysis (many critical gaps identified)
5. Learning roadmap (focused 12-week recovery plan)
6. Mentorship matching with successful alumni

---

### 4. Placement Officer - Dr. Rajesh Mishra

**Login Credentials:**
- Email: `dr.mishra@demo.college.edu`
- Password: `Demo@123`

**Profile:**
- **Role**: Placement Officer & Assistant Professor
- **College**: Mid-tier BPUT college
- **Access**: 800 students in college database
- **Department**: Computer Science

**Use Case**: Showcase university analytics dashboard and intervention system

**Demo Flow:**
1. Login → Dashboard overview
   - Placement rate: 60%
   - Average CTC: ₹4.8 LPA
   - Top recruiter: TCS (15 placements)
2. Department comparison
   - CSE: 75% placement rate
   - ECE: 65%
   - Mechanical: 45%
3. Skill gap heatmap
   - Docker needed by 60% of students
   - AWS needed by 55%
   - React needed by 50%
4. At-risk student list (45 students with CRS < 50)
5. Intervention recommendations (workshops, skill camps)
6. Generate placement report (PDF download)

---

### 5. Recruiter - Rahul (TCS)

**Login Credentials:**
- Email: `rahul.recruiter@tcs.com`
- Password: `Demo@123`

**Profile:**
- **Company**: TCS (Tata Consultancy Services)
- **Industry**: IT Services
- **Active Jobs**: 3 (Full Stack Developer, Backend Engineer, Data Analyst)
- **Applications**: 50+ across all jobs

**Use Case**: Demonstrate employer features and intelligent matching

**Demo Flow:**
1. Login → Employer dashboard
   - 3 active jobs
   - 50+ applications
   - 15 shortlisted candidates
2. Post new job
   - Auto skill extraction from job description
   - Suggested salary range based on market data
3. View candidates for "Full Stack Developer" role
   - Ranked by match score (95% to 45%)
   - Match explanations (5 components)
4. Shortlist top 5 matches
   - Drag-and-drop or swipe interface
5. Schedule interviews
6. View application pipeline analytics

---

## Data Statistics

### Students (1000+)

**CGPA Distribution:**
- Normal distribution: μ=7.2, σ=1.0
- Range: 5.0-10.0

**CRS Distribution:**
- Calculated from profiles
- Range: 20-95
- Average: ~65

**Skills Distribution:**
- Power law: 3-15 skills per student
- Average: ~7 skills
- High CRS students: 10-15 skills
- Low CRS students: 3-5 skills

**Branch Distribution:**
- CSE/IT: 40%
- ECE: 20%
- Mechanical: 15%
- Civil: 10%
- EEE: 8%
- Others: 7%

**Certifications:**
- 0 certs: 40%
- 1 cert: 30%
- 2 certs: 20%
- 3+ certs: 10%

---

### Jobs (200+)

**Company Categories:**
- Top MNCs (TCS, Infosys, Amazon): 25%
- Mid-tier startups: 35%
- Local Odisha companies: 25%
- Remote opportunities: 15%

**Salary Ranges:**
- Top companies: ₹6-15 LPA (freshers)
- Mid-tier: ₹4-10 LPA
- Local: ₹3-8 LPA
- Remote: ₹5-12 LPA
- Internships: ₹10-30k per month

**Job Types:**
- Full-time: 60%
- Internship: 30%
- Contract: 10%

**Locations:**
- Bangalore: 20%
- Hyderabad: 15%
- Pune: 12%
- Bhubaneswar: 25%
- Remote: 15%
- Others: 13%

---

### Applications (500+)

**Status Distribution (Realistic Funnel):**
- Applied: 40% (200)
- Screening: 25% (125)
- Shortlisted: 15% (75)
- Interviewed: 10% (50)
- Offered: 5% (25)
- Rejected: 5% (25)

**Match Score Correlation:**
- Offered applications: 80-95 match score
- Interviewed: 70-90
- Shortlisted: 65-85
- Screening: 55-75
- Applied: 40-70
- Rejected: 30-60

**AI Cover Letter Usage:**
- 70% use AI-generated cover letters
- 30% use custom cover letters

---

### Alumni (50)

**Career Paths:**
- Software Engineer → Tech Lead: ~20%
- Data Analyst → Senior Data Scientist: ~20%
- Associate PM → Senior PM: ~15%
- DevOps Junior → Senior: ~15%
- Engineer → Entrepreneur: ~10%
- MS Student → Research Scientist: ~10%
- Others: ~10%

**Salary Progression:**
- Starting salary: ₹4-6 LPA
- Current salary: ₹10-30 LPA
- Average growth: ₹12 LPA over 3-5 years

---

## Demo Scenarios

### 15-Minute Presentation Flow

#### Minutes 1-2: Problem Statement

**Slide 1: Current Challenges**
- Manual placement processes
- No personalized career guidance
- Poor job-student matching
- Low placement rates (45-60%)

**Slide 2: Market Opportunity**
- 100+ BPUT colleges
- 50,000+ students annually
- ₹10 lakh revenue potential (Year 1)
- ₹1 crore+ at scale

---

#### Minutes 3-6: Student Journey (Priya)

**Demo Scenario: Star Student Success Story**

1. **Login** (30 seconds)
   - Navigate to platform
   - Login as `priya.star@demo.odisha.edu`
   - Show instant dashboard loading (<100ms)

2. **Dashboard Overview** (1 minute)
   - CRS score: 92/100 (top 5%)
   - Predicted salary: ₹6.5 LPA
   - Placement probability: 95%
   - Top recommendation: Full Stack Developer

3. **CRS Breakdown** (1 minute)
   - Click "View Breakdown"
   - Technical skills: 35/40 (strength)
   - Academic: 18/20 (excellent CGPA)
   - Soft skills: 14/15 (verified communication)
   - Industry alignment: 14/15 (trending skills)
   - Profile quality: 15/15 (complete profile)
   - Show explainability: "Why this score?"

4. **Career Recommendations** (1.5 minutes)
   - View 3 recommended paths
   - Full Stack Developer: 92% match
   - ML Engineer: 88% match
   - Product Manager: 85% match
   - Click path to see roadmap

5. **Job Matching** (1 minute)
   - View 20 matched jobs
   - TCS Full Stack: 95% match
   - Amazon Backend: 93% match
   - Show match explanation (5 components)

6. **Apply to Job** (30 seconds)
   - Click "Apply" on top match
   - AI generates cover letter in 3 seconds
   - Submit application

**Key Highlights:**
- ✓ Personalized recommendations
- ✓ AI-powered features
- ✓ Instant performance (<100ms)
- ✓ Explainable AI (transparency)

---

#### Minutes 7-9: Employer Journey (Rahul)

**Demo Scenario: Recruiter Finding Perfect Candidates**

1. **Login** (20 seconds)
   - Login as `rahul.recruiter@tcs.com`
   - Show employer dashboard

2. **Dashboard Overview** (1 minute)
   - 3 active jobs
   - 50+ applications received
   - 15 shortlisted candidates
   - 5 interviews scheduled

3. **Post New Job** (1.5 minutes)
   - Click "Post Job"
   - Paste job description
   - AI extracts required skills automatically
   - AI suggests salary range (₹6-12 LPA)
   - Publish job

4. **View Candidates** (1 minute)
   - Click "Full Stack Developer" job
   - View 20 candidates ranked by match score
   - Priya Sharma: 95% match (just applied!)
   - Raj Patel: 72% match
   - Show match explanations

5. **Shortlist Candidates** (20 seconds)
   - Shortlist top 5 using drag-and-drop
   - Or swipe interface (mobile-like)

**Key Highlights:**
- ✓ 80% reduction in screening time
- ✓ Intelligent candidate ranking
- ✓ Quality over quantity
- ✓ Seamless workflow

---

#### Minutes 10-12: University Dashboard (Dr. Mishra)

**Demo Scenario: Data-Driven Placement Management**

1. **Login** (20 seconds)
   - Login as `dr.mishra@demo.college.edu`

2. **Overview Metrics** (1 minute)
   - Placement rate: 60%
   - Average CTC: ₹4.8 LPA
   - Top recruiter: TCS (15 placements)
   - Total students: 800

3. **Department Comparison** (1 minute)
   - CSE: 75% placement (strength)
   - ECE: 65%
   - Mechanical: 45% (needs attention)
   - Show department-wise CRS distribution

4. **Skill Gap Heatmap** (40 seconds)
   - Docker needed by 60% of students
   - AWS needed by 55%
   - React needed by 50%
   - Insight: Organize Docker workshop

5. **At-Risk Students** (40 seconds)
   - 45 students with CRS < 50
   - Show intervention recommendations
   - Click student to see personalized plan

6. **Generate Report** (20 seconds)
   - Click "Generate Report"
   - PDF downloads in 2 seconds
   - Show report preview

**Key Highlights:**
- ✓ Data-driven insights
- ✓ Proactive interventions
- ✓ Department accountability
- ✓ Actionable recommendations

---

#### Minutes 13-14: AI Innovation Highlights

**Showcase Platform Differentiators**

1. **CRS Explainability** (30 seconds)
   - Show "Why 92%?" breakdown
   - Component-wise contribution
   - Improvement suggestions

2. **Match Score Transparency** (30 seconds)
   - Show 5-component match breakdown
   - Skills match: 35%
   - Experience: 20%
   - Education: 15%
   - Cultural fit: 15%
   - Growth potential: 15%

3. **Predictive Analytics** (30 seconds)
   - Salary prediction with confidence interval
   - Placement probability with factors
   - Career trajectory forecast

4. **Semantic Search** (30 seconds)
   - Natural language candidate discovery
   - "Find students who know React and have ML projects"
   - Instant results with relevance ranking

**Key Highlights:**
- ✓ Explainable AI (not black box)
- ✓ Transparency builds trust
- ✓ Cutting-edge NLP/ML
- ✓ Innovation leadership

---

#### Minute 15: Business Model & Call to Action

**Slide 3: Revenue Model**
- Freemium: Students free forever
- College tier: ₹50k/year per college
- Employer tier: ₹1 lakh/year for top features
- **Year 1 Target**: 20 colleges = ₹10 lakh revenue
- **Break-even**: 12 colleges (achievable in 6 months)

**Slide 4: Scale Potential**
- 100+ BPUT colleges (immediate market)
- 500+ Odisha colleges (extended market)
- Pan-India expansion (10,000+ colleges)

**Slide 5: Social Impact**
- 25% improvement in placement rates
- Democratized career guidance (free for students)
- Economic upliftment of Odisha

**Call to Action:**
- Pilot with 5 BPUT colleges
- 3-month trial period
- Success metrics tracking
- Scale based on results

---

## Presentation Tips

### Before the Demo

1. **Practice 5+ Times**
   - Run through complete demo flow
   - Time each section (stay within limits)
   - Memorize login credentials
   - Know backup plans

2. **Technical Preparation**
   - Clear browser cache/cookies
   - Use incognito mode (avoid autofill interference)
   - Test all demo accounts work
   - Verify caches are warmed (fast loading)
   - Have offline demo video ready (backup)

3. **Environment Setup**
   - Close unnecessary browser tabs
   - Disable notifications
   - Set up screen mirroring early
   - Test audio/video before presentation
   - Have mobile hotspot ready (WiFi backup)

4. **Presentation Materials**
   - Printed slides (backup)
   - Screenshots of key screens (backup)
   - Demo credentials on paper (backup)
   - Business cards ready

### During the Demo

1. **Timing Management**
   - Aim for 12-13 minutes (leave 2-3 minute buffer)
   - Have watch/timer visible
   - Skip sections if running late
   - Don't rush important points

2. **Audience Engagement**
   - Make eye contact
   - Ask rhetorical questions
   - Pause for reactions
   - Show enthusiasm

3. **Handling Issues**
   - If WiFi fails → switch to mobile hotspot
   - If demo breaks → show offline video
   - If time runs out → skip to call to action
   - Stay calm and confident

4. **Emphasis Points**
   - Personalization (not one-size-fits-all)
   - AI/ML innovation (cutting-edge)
   - Instant performance (<100ms)
   - Explainability (transparency)
   - Social impact (free for students)

### After the Demo

1. **Q&A Preparation**
   - Technical questions: Architecture, security, scalability
   - Business questions: Pricing, ROI, implementation
   - Competition questions: Differentiation, moat
   - Impact questions: Metrics, success stories

2. **Follow-Up**
   - Collect contact information
   - Send demo link + credentials
   - Schedule follow-up meeting
   - Share business proposal

---

## Troubleshooting

### Demo Data Issues

**Problem**: No students/jobs appearing

**Solution**:
1. Check seeding logs for errors
2. Verify database connection
3. Run seeders again: `python seed_demo_database.py --env=demo`
4. Check SQL queries for data: `SELECT COUNT(*) FROM students`

---

**Problem**: Login fails for demo personas

**Solution**:
1. Verify personas were created: `python create_demo_personas.py`
2. Check email exactly matches (case-sensitive)
3. Verify password is `Demo@123` (case-sensitive)
4. Check password hashing is working

---

**Problem**: Slow performance during demo

**Solution**:
1. Ensure Redis is running: `redis-cli ping`
2. Run cache warming: `python precompute_demo_caches.py`
3. Check backend logs for errors
4. Clear browser cache
5. Restart backend server

---

**Problem**: Empty dashboards

**Solution**:
1. Ensure applications were generated
2. Check student has applications: `SELECT * FROM applications WHERE student_id = ?`
3. Verify jobs are active: `SELECT * FROM jobs WHERE status = 'active'`
4. Run application generator: `python generate_demo_applications.py`

---

### Performance Issues

**Problem**: CRS calculation taking too long

**Solution**:
- Pre-calculate CRS for demo personas
- Cache results in Redis
- Optimize SQL queries (add indexes)

---

**Problem**: Match score calculation slow

**Solution**:
- Pre-compute top 20 matches for demo jobs
- Cache in Redis with 1-hour TTL
- Use background tasks for real-time updates

---

## Data Refresh

### Regenerate All Demo Data

```bash
cd ml-services
python data/seed_demo_database.py --env=demo --clean
```

This will:
- Delete all existing data
- Regenerate fresh demo data
- Reset all personas
- Warm caches

**Duration**: 5-10 minutes

---

### Update Specific Data

**Regenerate Students Only:**
```bash
python data/generate_demo_students.py --count=1000
```

**Regenerate Jobs Only:**
```bash
python data/generate_demo_jobs.py --count=200
```

**Regenerate Applications Only:**
```bash
python data/generate_demo_applications.py --count=500
```

**Refresh Caches Only:**
```bash
python data/precompute_demo_caches.py
```

---

## Advanced Configuration

### Custom Data Counts

```bash
python data/seed_demo_database.py \
  --env=demo \
  --students=500 \
  --jobs=100 \
  --alumni=30 \
  --applications=300
```

### Incremental Seeding (Add Data)

```bash
# Don't use --clean flag to add to existing data
python data/seed_demo_database.py --env=demo --students=200
```

---

## Support

For issues or questions:
1. Check seeding logs: `demo_seed_*.log`
2. Check backend logs: `backend/logs/`
3. Verify service status: `docker-compose ps`
4. Contact development team

---

**Last Updated**: October 21, 2025  
**Version**: 1.0  
**Author**: O_Disha Development Team

