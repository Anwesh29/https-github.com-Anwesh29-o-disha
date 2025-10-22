# ML Services - O-Disha

Machine Learning services for the O-Disha career recommendation platform.

## Overview

This directory contains all machine learning components including:
- **Data Pipelines**: Data loading and feature engineering
- **ML Models**: Career recommendation models (K-means, collaborative filtering, content-based)
- **Training Scripts**: Model training with MLflow tracking
- **Utilities**: Helper functions for model management and evaluation
- **Notebooks**: Exploratory data analysis and experimentation

## Setup

### 1. Install Dependencies

```bash
cd ml-services
pip install -r requirements.txt
```

### 2. Seed Career Paths Data

Populate the database with initial career path catalog:

```bash
python data/seed_career_paths.py
```

This creates 20+ career paths covering various domains (Software Development, Data Science, Infrastructure, etc.)

### 3. Seed Learning Resources

Populate the database with curated learning resources for the roadmap system:

```bash
python data/seed_learning_resources.py
```

This populates the `learning_resources` table with 100+ curated courses and tutorials across all major skills:
- **Programming Languages**: Python, JavaScript, Java, C++, TypeScript, Go, Rust, etc.
- **Web Development**: React, Node.js, Django, Flask, Spring Boot, Angular, Vue.js, Next.js
- **Databases**: SQL, MongoDB, PostgreSQL, MySQL, Redis, Elasticsearch
- **Cloud & DevOps**: Docker, Kubernetes, AWS, Azure, GCP, CI/CD, Terraform, Ansible
- **Data Science & ML**: Machine Learning, Deep Learning, NLP, Computer Vision, TensorFlow, PyTorch
- **Mobile Development**: React Native, Flutter, Android, iOS

**Resource Platforms**:
- Free: YouTube, FreeCodeCamp, NPTEL, Official Documentation
- Paid: Coursera, Udemy (with pricing in INR)

Resources are prioritized by: is_free → rating → duration, ensuring students get the best learning paths.

**Important**: Run this after the database migration `005_learning_resources_roadmaps` is applied.

### 4. Seed Interview Question Bank

Populate the database with curated interview questions for the Mock Interview Bot:

```bash
python data/seed_interview_questions.py
```

This populates the `interview_questions` table with 200+ curated interview questions organized by:

**Question Types:**
- **Technical (80+ questions):** Coding, algorithms, system design, databases, web development
- **HR (60+ questions):** Behavioral, situational, company fit, career goals
- **Behavioral (60+ questions):** Leadership, teamwork, problem-solving, communication

**Difficulty Levels:**
- **Easy:** Foundational concepts, basic questions (40+ questions)
- **Medium:** Intermediate complexity, practical scenarios (100+ questions)
- **Hard:** Advanced topics, complex problem-solving (60+ questions)

**Categories Covered:**
- Coding, System Design, Databases, Web Development
- Leadership, Teamwork, Problem Solving, Communication
- Behavioral, Situational, Career Goals

**Question Metadata:**
Each question includes:
- `target_roles`: Array of job roles the question is relevant for
- `skills_tested`: Array of skills evaluated by this question
- `sample_answer`: Reference answer for quality control
- `evaluation_criteria`: Key points to look for in responses
- `follow_up_questions`: Potential follow-ups for deeper probing

**Usage Analytics:**
- `usage_count`: Tracks how many times each question is asked
- `avg_score`: Average student score on each question
- Used by the interview bot to select varied, effective questions

**Important**: Run this after the database migration `010_add_interview_models` is applied.

### 5. Seed Project Templates

Populate the database with curated project templates for the Project Idea Generator:

```bash
python data/seed_project_templates.py
```

This populates the `project_templates` table with 50+ curated project ideas organized by:

**Domains:**
- **Web Development (15 templates):** Todo apps, blogs, e-commerce, chat apps, social media clones
- **Machine Learning (8 templates):** Sentiment analysis, image classification, recommendation systems, chatbots
- **Mobile Development (6 templates):** Weather apps, task managers, fitness trackers, food delivery apps
- **Data Science (7 templates):** Sales forecasting, COVID dashboards, stock predictors, A/B testing
- **DevOps (5 templates):** Docker microservices, CI/CD pipelines, Kubernetes, Terraform, monitoring
- **IoT (4 templates):** Smart home automation, weather stations, plant watering, security cameras

**Difficulty Levels:**
- **Beginner (20 templates):** 12-25 hours, foundational concepts
- **Intermediate (20 templates):** 28-50 hours, practical applications
- **Advanced (10 templates):** 50-80 hours, complex systems

**Template Metadata:**
Each template includes:
- `skills_required`: Prerequisites for the project
- `skills_learned`: Skills student will learn/practice
- `learning_outcomes`: Specific learning goals
- `example_features`: Suggested features to implement
- `tech_stack`: Recommended technologies
- `resource_links`: Tutorial and documentation links
- `github_examples`: Example repository URLs

**Usage:**
Templates are used by the ProjectSuggestionService to generate personalized project ideas based on:
- Student's skill gaps (from SkillGapAnalyzer)
- Target career path
- Current skill level and project experience
- Difficulty progression (beginner → intermediate → advanced)

**Project Suggestion Algorithm:**
1. Identify skill gaps needing practical demonstration
2. Query templates where `skills_learned` addresses gaps
3. Score by: gap coverage (40%), difficulty match (30%), role relevance (20%), popularity (10%)
4. Return top 3-5 suggestions with difficulty progression

**Important**: Run this after the database migration `013_add_project_templates_and_collaboration` is applied.

## Demo Data Generation

### Overview

Generate comprehensive demo database with realistic data for presentations and testing:
- **1000+ students** with diverse skills, CGPAs, branches, and colleges
- **200+ jobs** from 100+ companies (TCS, Infosys, startups, local Odisha companies, remote)
- **500+ applications** with realistic status distribution (applied → offered funnel)
- **50 alumni** success stories with career progression timelines
- **5 demo personas** with specific characteristics for different demo scenarios
- **Pre-computed caches** for instant demo performance (<100ms response times)

### Quick Start (One Command)

```bash
python data/seed_demo_database.py --env=demo --clean
```

**Duration**: ~5-10 minutes  
**Result**: Fully populated demo database ready for presentations

### What It Does

1. ✓ Cleans database (if `--clean` flag used)
2. ✓ Runs database migrations
3. ✓ Seeds reference data (career paths, resources, questions, templates)
4. ✓ Generates 1000 students with realistic profiles
5. ✓ Generates 200 jobs from 100+ companies
6. ✓ Generates 50 alumni success stories
7. ✓ Generates 500 applications with realistic status distribution
8. ✓ Creates 5 demo personas (Star Student, Average Student, Struggling Student, Placement Officer, Recruiter)
9. ✓ Pre-computes caches for instant demo performance

### Individual Scripts (Advanced)

**1. Generate Students:**
```bash
python data/generate_demo_students.py --count=1000
```

Creates 1000 students with:
- Diverse skills (3-15 skills per student, power law distribution)
- Realistic CGPAs (normal distribution μ=7.2, σ=1.0)
- Branch distribution (CSE/IT 40%, ECE 20%, Mechanical 15%, others 25%)
- College tier distribution (20% tier-1, 50% tier-2, 30% tier-3)
- Certifications (0-5 per student, weighted distribution)
- Projects (0-5 per student, weighted distribution)
- Calculated CRS scores (based on actual profile data)

**2. Generate Jobs:**
```bash
python data/generate_demo_jobs.py --count=200
```

Creates 200 jobs from 100+ companies:
- Company categories: Top MNCs (25%), Mid-tier startups (35%), Local Odisha (25%), Remote (15%)
- Salary ranges: ₹3-15 LPA based on company tier and role
- Job types: Full-time (60%), Internship (30%), Contract (10%)
- Locations: Bhubaneswar, Bangalore, Hyderabad, Pune, Remote
- Required skills: 5-10 skills per job, relevant to role

**3. Generate Alumni:**
```bash
python data/generate_demo_alumni.py --count=50
```

Creates 50 alumni success stories with career progression:
- Shows growth from college to current role (3-5 year timelines)
- Salary progression: Starting ₹4-6 LPA → Current ₹10-25 LPA
- Career paths: Software Engineer, Data Scientist, Product Manager, DevOps, Entrepreneur, Researcher

**4. Generate Applications:**
```bash
python data/generate_demo_applications.py --count=500
```

Creates 500 applications with realistic status funnel:
- Status distribution: Applied (40%), Screening (25%), Shortlisted (15%), Interviewed (10%), Offered (5%), Rejected (5%)
- Match scores correlated with outcomes (high match → offers, low match → rejections)
- AI cover letter usage: 70% AI-generated, 30% custom

**5. Create Demo Personas:**
```bash
python data/create_demo_personas.py
```

Creates 5 specific demo accounts with exact characteristics:
- **Star Student (CRS 92)**: priya.star@demo.odisha.edu / Demo@123
- **Average Student (CRS 68)**: raj.average@demo.odisha.edu / Demo@123
- **Struggling Student (CRS 45)**: anita.struggling@demo.odisha.edu / Demo@123
- **Placement Officer**: dr.mishra@demo.college.edu / Demo@123
- **Recruiter (TCS)**: rahul.recruiter@tcs.com / Demo@123

**6. Pre-compute Caches:**
```bash
python data/precompute_demo_caches.py
```

Warms Redis caches for demo personas:
- CRS scores, career recommendations, job matches, predictions
- Skill gaps, learning roadmaps, university analytics
- Ensures <100ms response times during demo

### Demo Credentials

All demo accounts use password: **Demo@123**

**Student Accounts:**
- Star Student: `priya.star@demo.odisha.edu`
- Average Student: `raj.average@demo.odisha.edu`
- Struggling Student: `anita.struggling@demo.odisha.edu`

**Staff Accounts:**
- Placement Officer: `dr.mishra@demo.college.edu`

**Employer Accounts:**
- Recruiter (TCS): `rahul.recruiter@tcs.com`

### Data Statistics

**Students (1000+):**
- CGPA: Normal distribution (μ=7.2, σ=1.0, range 5.0-10.0)
- CRS: Calculated from profiles (range 20-95, average ~65)
- Skills: Power law distribution (3-15 skills, average ~7)
- Branches: CSE/IT 40%, ECE 20%, Mechanical 15%, others 25%

**Jobs (200+):**
- Top companies (TCS, Infosys, Amazon): 25%
- Mid-tier startups: 35%
- Local Odisha companies: 25%
- Remote opportunities: 15%
- Salary range: ₹3-15 LPA

**Applications (500+):**
- Status funnel: Applied 40% → Screening 25% → Shortlisted 15% → Interviewed 10% → Offered 5%
- Match scores correlated with outcomes (high match → offers)

**Alumni (50):**
- Career progression: 3-5 year timelines
- Salary growth: Starting ₹4-6 LPA → Current ₹10-25 LPA

### Troubleshooting

**Problem**: No students/jobs appearing
- Check seeding logs for errors
- Verify database connection
- Run seeders again: `python seed_demo_database.py --env=demo`

**Problem**: Login fails for demo personas
- Verify personas were created: `python create_demo_personas.py`
- Check email exactly matches (case-sensitive)
- Verify password is `Demo@123` (case-sensitive)

**Problem**: Slow performance during demo
- Ensure Redis is running: `redis-cli ping`
- Run cache warming: `python precompute_demo_caches.py`
- Check backend logs for errors

**Problem**: Empty dashboards
- Ensure applications were generated
- Verify jobs are active
- Run application generator: `python generate_demo_applications.py`

### Performance

- Student generation: ~2-3 minutes for 1000 students
- Job generation: ~1 minute for 200 jobs
- Application generation: ~1-2 minutes for 500 applications
- Cache warming: ~2-3 minutes for all personas
- **Total**: ~5-10 minutes for complete demo database

### Complete Demo Guide

For detailed demo scenarios and presentation tips, see: [docs/demo/demo-data-guide.md](../docs/demo/demo-data-guide.md)

### 6. Start MLflow UI

```bash
mlflow ui --backend-store-uri sqlite:///mlruns.db --port 5000
```

Access the UI at `http://localhost:5000` to view experiments and models.

### 6. MLflow Integration

The recommendation model now uses **MLflow PyFunc** for proper model versioning and registry. See:
- **Quick Start**: [MLFLOW_QUICKSTART.md](./MLFLOW_QUICKSTART.md) - Get started in 5 minutes
- **Full Guide**: [MLFLOW_INTEGRATION_GUIDE.md](./MLFLOW_INTEGRATION_GUIDE.md) - Complete documentation

## Training the Recommendation Model

### Basic Training

```bash
python scripts/train_recommender.py --n-clusters 10
```

### With Custom Parameters

```bash
python scripts/train_recommender.py \
  --n-clusters 15 \
  --experiment-name "career_recommendation_v2"
```

### What Happens During Training

1. **Data Loading**: Fetches all student profiles, career paths, and interaction history from PostgreSQL
2. **Feature Engineering**: Transforms raw data into ML-ready features (numerical, categorical, multi-hot skills)
3. **Model Training**:
   - K-means clustering (groups similar students)
   - Collaborative filtering (finds similar student preferences)
   - Cluster-to-career mapping (identifies popular careers per cluster)
4. **Evaluation**: Calculates coverage, diversity, and personalization metrics
5. **Model Saving**: Saves model locally and uploads to S3
6. **MLflow Logging**: Logs all parameters, metrics, and artifacts to MLflow

### Training Output

```
Starting model training...
Loading data from database...
Loaded 150 students
Loaded 25 career paths
Loaded 45 student-career interactions
Engineering features...
Generated 87 features
Training K-means with 10 clusters...
Cluster 0: 18 students
Cluster 1: 12 students
...
Training collaborative filtering...
Collaborative filtering trained on 150 students and 25 careers
Mapping clusters to career paths...
Evaluating model...
Coverage: 84.00%
Diversity: 76.50%
Saving model to career_recommender_v1.pkl...
Uploading model to S3...
Model uploaded to s3://odisha-ml-models/ml-models/career_recommender_v1.pkl
Model training completed successfully!
```

## Exploratory Data Analysis

Jupyter notebooks are provided for data exploration:

```bash
jupyter notebook notebooks/01_exploratory_data_analysis.ipynb
```

### Available Notebooks

1. **01_exploratory_data_analysis.ipynb**: Analyze student data distributions, skill patterns, correlations
2. **02_recommendation_model_experiments.ipynb**: Experiment with different recommendation approaches

## Model Architecture

### Hybrid Recommender

The recommendation system combines three approaches:

1. **Content-Based Filtering (50% weight)**
   - Matches student skills with career requirements
   - Uses Jaccard similarity for skill overlap
   - Considers CGPA thresholds and branch relevance

2. **K-means Clustering (30% weight)**
   - Groups students by feature similarity
   - Recommends careers popular in student's cluster
   - Provides "students like you" insights

3. **Collaborative Filtering (20% weight)**
   - Finds similar students using cosine similarity
   - Recommends careers that similar students showed interest in
   - Uses k-NN with k=20 neighbors

### Feature Engineering

**Input Features:**
- Numerical: CGPA, skill counts, proficiency averages, CRS, profile completeness
- Categorical: Branch (label encoded), college city (label encoded)
- Binary: Has GitHub, LinkedIn, resume
- Multi-hot: Skills (binarized with 100+ unique skills)

**Total Features:** ~120 (varies based on unique skills in dataset)

### Model Files

Trained models are saved in multiple locations:
- **Local**: `career_recommender_v1.pkl` (joblib format)
- **S3**: `s3://odisha-ml-models/career_recommender_latest.pkl` (backward compatibility)
- **MLflow Registry**: Registered as PyFunc model "CareerRecommender" (recommended)

**New: MLflow PyFunc Integration**
- Models are now properly logged using `mlflow.pyfunc.log_model()`
- Includes `FeatureEngineer` in the model bundle for feature parity
- Registered in MLflow Model Registry with automatic versioning
- Supports loading via `mlflow.pyfunc.load_model("models:/CareerRecommender/Production")`

## Model Serving

### Current: Loading from S3

Models are loaded by the backend on application startup:

```python
# In backend/main.py
from services.recommendation_service import RecommendationService

recommendation_service = RecommendationService()
await recommendation_service.load_model()  # Downloads from S3 and loads
```

### Future: Loading from MLflow Registry (Recommended)

```python
import mlflow.pyfunc
from config import settings

mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
model = mlflow.pyfunc.load_model(settings.get_mlflow_model_uri())
predictions = model.predict(model_input)
```

**Benefits**: Automatic versioning, easy rollback, centralized model management. See [MLFLOW_INTEGRATION_GUIDE.md](./MLFLOW_INTEGRATION_GUIDE.md) for migration details.

## Model Retraining

### Scheduled Retraining (Weekly)

Configure Celery beat to retrain models weekly:

```python
# In celery beat configuration
from tasks import train_model_task

celery.conf.beat_schedule = {
    'train-weekly': {
        'task': 'tasks.train_recommendation_model',
        'schedule': crontab(day_of_week=0, hour=2, minute=0),  # Sunday 2 AM
        'args': (10,)  # n_clusters
    }
}
```

### Manual Retraining

Trigger retraining from Python:

```python
from tasks import train_model_task
train_model_task.delay(n_clusters=10)
```

### When to Retrain

- **Scheduled**: Weekly (recommended)
- **Data Growth**: When student count increases by >10%
- **New Career Paths**: When new careers are added to catalog
- **Poor Performance**: When recommendation quality degrades
- **User Feedback**: Based on feedback indicating poor matches

## Evaluation Metrics

### Coverage
Percentage of career paths recommended at least once across all users.
- **Target**: >80%
- **Interpretation**: Higher coverage = more diverse recommendations

### Diversity
Variety of recommendations across different users.
- **Target**: >70%
- **Interpretation**: Higher diversity = less repetitive recommendations

### Personalization
How different recommendations are between users.
- **Target**: >60%
- **Interpretation**: Higher personalization = more tailored to individuals

### Viewing Metrics

```bash
# In MLflow UI (http://localhost:5000)
1. Navigate to "career_recommendation" experiment
2. Select a run
3. View metrics in the "Metrics" tab
4. Compare runs side-by-side
```

## API Integration

The backend automatically loads the latest model and serves recommendations via:

**Endpoint:** `POST /api/recommendations/career-paths`

**Request:**
```json
{
  "top_k": 3
}
```

**Response:**
```json
{
  "recommendations": [
    {
      "career_path": {
        "id": "uuid",
        "name": "Full Stack Developer",
        "match_score": 87
      },
      "explanation": {
        "matching_skills": ["JavaScript", "React"],
        "skill_gaps": ["Docker", "AWS"],
        "estimated_time_to_ready": "1-2 months"
      }
    }
  ],
  "cached": false,
  "model_version": "v1.0"
}
```

## Troubleshooting

### Model Not Loading

**Error:** "Recommendation model not available"

**Solutions:**
1. Check S3 credentials in `.env`
2. Verify model exists: `aws s3 ls s3://odisha-ml-models/ml-models/`
3. Run training script to create initial model
4. Check backend startup logs for detailed error

### Poor Recommendations

**Issue:** Recommendations don't match student profile

**Solutions:**
1. Verify student profile is complete (skills, CGPA, projects)
2. Check career paths catalog is up to date
3. Review model metrics in MLflow (coverage, diversity)
4. Retrain model with latest data
5. Increase feature weights for specific components

### Training Failures

**Error:** "Failed to load data from database"

**Solutions:**
1. Verify database connection in `.env`
2. Ensure backend migrations have been run: `alembic upgrade head`
3. Check if career paths have been seeded: `python data/seed_career_paths.py`
4. Verify student data exists in database

## Testing

Run ML tests:

```bash
pytest tests/ -v
```

Run specific test file:

```bash
pytest tests/test_feature_engineering.py -v
```

## File Structure

```
ml-services/
├── data/
│   ├── seed_career_paths.py    # Career path seed data
│   ├── seed_learning_resources.py  # Learning resources seed data
│   ├── seed_interview_questions.py # Interview questions seed data
│   └── .gitkeep
├── models/
│   ├── career_recommender.py   # Hybrid recommendation model
│   ├── mlflow_pyfunc.py        # MLflow PyFunc wrapper
│   └── .gitkeep
├── notebooks/
│   ├── 01_exploratory_data_analysis.ipynb
│   └── 02_recommendation_model_experiments.ipynb
├── pipelines/
│   ├── data_loader.py          # PostgreSQL data loading
│   ├── feature_engineering.py  # Feature transformation
│   └── __init__.py
├── scripts/
│   ├── train_recommender.py    # Training script with MLflow
│   └── verify_mlflow_model.py  # Verify MLflow integration
├── tests/
│   ├── test_feature_engineering.py
│   └── __init__.py
├── utils/
│   ├── model_utils.py          # S3 model loading/saving
│   ├── evaluation.py           # Evaluation metrics
│   └── __init__.py
├── config.py                   # ML configuration
├── requirements.txt            # ML dependencies
├── pytest.ini                  # Pytest configuration
├── MLFLOW_QUICKSTART.md        # MLflow quick start guide
├── MLFLOW_INTEGRATION_GUIDE.md # Complete MLflow documentation
└── README.md                   # This file
```

## Best Practices

1. **Version Control**: Always tag model versions in MLflow
2. **A/B Testing**: Compare model versions before production deployment
3. **Monitoring**: Track recommendation click-through rates and user feedback
4. **Feature Updates**: Keep feature engineering logic in sync with backend models
5. **Data Quality**: Validate data quality before training (no missing critical fields)
6. **Regular Retraining**: Retrain at least weekly to capture new student data

## Future Enhancements

- **Deep Learning**: Neural collaborative filtering for improved accuracy
- **Contextual Recommendations**: Internship vs full-time job recommendations
- **Real-time Learning**: Online learning from user feedback
- **Graph Neural Networks**: Model student-career-skill relationships as graphs
- **A/B Testing Framework**: Automated model comparison and deployment
- **Feature Importance**: SHAP values for explainability

## Documentation

- **MLflow Integration**:
  - [Quick Start Guide](./MLFLOW_QUICKSTART.md) - Get started with MLflow in 5 minutes
  - [Integration Guide](./MLFLOW_INTEGRATION_GUIDE.md) - Complete MLflow documentation
- **API & Architecture**:
  - [API Documentation](../docs/api/recommendations.md)
  - [ML Pipeline Architecture](../docs/architecture/ml-pipeline.md)
  - [Backend README](../backend/README.md)

## Support

For ML-specific questions or issues, please:
1. Check MLflow logs: `http://localhost:5000`
2. Review training script output
3. Open an issue on GitHub with "ML" label
