# Predictive Analytics Architecture

## Overview

The Predictive Analytics system in O-Disha provides AI-powered insights to help students make informed career decisions. It uses machine learning models to predict placement probabilities and expected salaries based on student profiles and historical placement data.

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  Dashboard   │  │  What-If     │  │  Predictions │         │
│  │  Widget      │  │  Analyzer    │  │  Detail View │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ REST API
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend API Layer                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           Prediction Endpoints (FastAPI)                  │  │
│  │  • POST /api/predictions/salary                          │  │
│  │  • POST /api/predictions/placement-probability           │  │
│  │  • POST /api/predictions/salary/what-if                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         │                                        │
│                         ▼                                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              PredictionService                            │  │
│  │  • Feature extraction from student profiles              │  │
│  │  • Model loading (S3 / local fallback)                   │  │
│  │  • Prediction orchestration                              │  │
│  │  • Redis caching (1-hour TTL)                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ML Models Layer                            │
│  ┌─────────────────────┐     ┌─────────────────────┐          │
│  │  SalaryPredictor    │     │ PlacementPredictor  │          │
│  │  (Random Forest)    │     │ (Logistic Regression)│         │
│  └─────────────────────┘     └─────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Data Layer                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐   │
│  │  Student        │  │  PlacementOutcome│  │  Skills &    │   │
│  │  Profiles       │  │  (Training Data) │  │  Certs       │   │
│  └─────────────────┘  └─────────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Models

#### Salary Predictor
- **Algorithm**: Random Forest Regressor
- **Purpose**: Predict expected placement salary (in LPA)
- **Features**:
  - CGPA (0-10 scale)
  - Skill count
  - Average skill proficiency
  - Certification count
  - Project count
  - Career Readiness Score (CRS)
  - College tier (encoded)
  - Branch (one-hot encoded)

- **Output**:
  - Predicted salary (LPA)
  - 95% confidence interval (optional)
  - Feature importance rankings

- **Hyperparameters**:
  - `n_estimators`: 100
  - `max_depth`: 10
  - `min_samples_split`: 5
  - `min_samples_leaf`: 2

#### Placement Predictor
- **Algorithm**: Logistic Regression
- **Purpose**: Predict probability of placement (0-1)
- **Features**: Same as Salary Predictor
- **Output**:
  - Placement probability (0-1)
  - Confidence score
  - Prediction category (Likely/Uncertain/Unlikely)
  - Positive and negative influencing factors

- **Hyperparameters**:
  - `max_iter`: 1000
  - `solver`: 'lbfgs'
  - `class_weight`: 'balanced'
  - `threshold`: 0.5 (adjustable)

### 2. Feature Engineering

#### Input Features
1. **Academic Features**
   - `cgpa`: Current CGPA (0-10)
   - `branch`: Engineering branch (one-hot encoded)

2. **Skill Features**
   - `skill_count`: Total number of skills
   - `avg_skill_proficiency`: Average proficiency (1-5)

3. **Credential Features**
   - `certification_count`: Number of certifications
   - `project_count`: Number of projects

4. **Composite Features**
   - `career_readiness_score`: CRS (0-100)
   - `college_tier_encoded`: College tier (1=basic, 2=professional, 3=enterprise)

#### Feature Extraction Pipeline
```python
def extract_student_features(student: Student) -> dict:
    features = {
        'cgpa': student.cgpa or 0,
        'skill_count': len(student.skills) or 0,
        'avg_skill_proficiency': calculate_avg_proficiency(student.skills),
        'certification_count': len(student.certifications) or 0,
        'project_count': len(student.projects) or 0,
        'career_readiness_score': student.career_readiness_score or 0,
        'college_tier_encoded': encode_college_tier(student.college),
        'branch': student.branch
    }
    return features
```

### 3. Training Pipeline

#### Data Source
- **Primary**: `placement_outcomes` table
- **Joined with**: Student profiles, skills, certifications, projects
- **Minimum samples**: 10 for salary, 10 for placement

#### Training Process
1. Load placement outcome data with student features
2. Feature engineering (encoding, aggregation)
3. Train-test split (80-20)
4. Model training with cross-validation
5. Evaluation on test set
6. Model serialization (joblib)
7. Upload to S3 (versioned + latest)
8. MLflow tracking and model registry

#### Model Versioning
- **Storage**: S3 bucket (`s3://o-disha-models/models/`)
- **Naming**:
  - Versioned: `salary_predictor_v1_YYYYMMDD_HHMMSS.pkl`
  - Latest: `salary_predictor_latest.pkl`
- **MLflow**: Registered in model registry with Production/Staging stages

### 4. Prediction Service

#### Model Loading Strategy
1. **Environment Variable**: Check `SALARY_MODEL_PATH` / `PLACEMENT_MODEL_PATH`
2. **Local Paths**: Try well-known local paths:
   - `../ml-services/models/{model}_latest.pkl`
   - `models/{model}_latest.pkl`
   - `{model}_v1.pkl`
3. **S3 Download**: Download from S3 bucket to temp file
4. **Error Handling**: Log warnings and return service unavailable

#### Caching Strategy
- **Technology**: Redis
- **TTL**: 1 hour (3600 seconds)
- **Cache Keys**:
  - Salary: `prediction:salary:{student_id}`
  - Placement: `prediction:placement:{student_id}`
- **Invalidation**: Automatic expiry (no manual invalidation for what-if)

#### Response Time Optimization
- Models pre-loaded on app startup
- Features extracted synchronously
- Predictions run in thread pool for non-blocking
- Redis cache for repeated requests

## Data Flow

### Salary Prediction Flow
```
1. Student request (authenticated)
   ↓
2. Check Redis cache
   ↓ (cache miss)
3. Extract features from student profile
   ↓
4. Create feature DataFrame
   ↓
5. Align features with model's expected columns
   ↓
6. Predict salary (with confidence interval if requested)
   ↓
7. Get feature importance from model
   ↓
8. Build response object
   ↓
9. Cache in Redis (1 hour)
   ↓
10. Return JSON response
```

### Placement Probability Flow
```
1. Student request (authenticated, no body required)
   ↓
2. Check Redis cache
   ↓ (cache miss)
3. Extract features from student profile
   ↓
4. Create feature DataFrame
   ↓
5. Predict probability with confidence
   ↓
6. Get feature coefficients
   ↓
7. Generate positive/negative factors
   ↓
8. Generate recommendations based on probability
   ↓
9. Build response object
   ↓
10. Cache in Redis (1 hour)
   ↓
11. Return JSON response
```

### What-If Analysis Flow
```
1. Student request with skill_additions (1-10 skills)
   ↓
2. Validate input (min_items=1, max_items=10)
   ↓
3. Get base salary prediction
   ↓
4. Create modified features (increase skill_count)
   ↓
5. Predict new salary
   ↓
6. Calculate increase (absolute and percentage)
   ↓
7. Generate recommendation text
   ↓
8. Return comparison (NOT cached)
```

## API Endpoints

### 1. POST /api/predictions/salary
**Request:**
```json
{
  "include_confidence": true
}
```

**Response:**
```json
{
  "predicted_salary": 6.5,
  "confidence_lower": 5.8,
  "confidence_upper": 7.2,
  "confidence_interval": "5.8-7.2 LPA",
  "factors": {
    "cgpa": 8.5,
    "skill_count": 10,
    "career_readiness_score": 78,
    "certification_count": 2,
    "project_count": 3
  },
  "top_influencing_features": [
    {"feature": "career_readiness_score", "importance": 0.25},
    {"feature": "skill_count", "importance": 0.20},
    {"feature": "cgpa", "importance": 0.18}
  ],
  "generated_at": "2024-01-01T10:30:00"
}
```

### 2. POST /api/predictions/placement-probability
**Request:** (optional, can be empty)
```json
{}
```

**Response:**
```json
{
  "placement_probability": 0.78,
  "placement_percentage": 78,
  "confidence": 0.65,
  "prediction": "Likely",
  "factors": {
    "cgpa": 8.5,
    "skill_count": 10,
    "career_readiness_score": 78,
    "certification_count": 2,
    "project_count": 3
  },
  "top_positive_factors": [
    "High career readiness score (78)",
    "Good CGPA (8.5)",
    "Strong skill set (10 skills)"
  ],
  "top_negative_factors": [
    "Limited projects (3)"
  ],
  "recommendations": [
    "Add 1-2 more projects to increase probability by 10-15%"
  ],
  "generated_at": "2024-01-01T10:30:00"
}
```

### 3. POST /api/predictions/salary/what-if
**Request:**
```json
{
  "skill_additions": ["Docker", "AWS", "Kubernetes"]
}
```

**Response:**
```json
{
  "base_salary": 6.5,
  "predicted_salary": 7.2,
  "salary_increase": 0.7,
  "percentage_increase": 10.8,
  "skills_added": ["Docker", "AWS", "Kubernetes"],
  "recommendation": "Adding these skills could significantly boost your salary by ₹0.7 LPA (10.8%)",
  "generated_at": "2024-01-01T10:30:00"
}
```

## Error Handling

### Common Error Responses

1. **401 Unauthorized**: Missing or invalid authentication token
2. **422 Validation Error**: Invalid request body (e.g., skill_additions outside 1-10 range)
3. **503 Service Unavailable**: Prediction service or models not loaded

## Performance Considerations

### Latency Targets
- **First request (cache miss)**: < 500ms
- **Cached request**: < 50ms
- **What-if analysis**: < 300ms

### Optimization Techniques
1. **Model Pre-loading**: Load models on app startup, not on first request
2. **Feature Caching**: Cache extracted features for repeat predictions
3. **Async Execution**: Run predictions in thread pool to avoid blocking
4. **Response Compression**: gzip compression for large responses

## Model Monitoring

### Metrics Tracked (MLflow)
- **Training**: MAE, R², RMSE (salary), Accuracy, Precision, Recall, ROC-AUC (placement)
- **Inference**: Prediction latency, cache hit rate
- **Data**: Feature distributions, prediction distributions

### Model Retraining Triggers
- New placement outcome data (quarterly)
- Model performance degradation (R² < 0.6 for salary, Accuracy < 0.70 for placement)
- Feature drift detection

## Security & Privacy

### Data Protection
- All predictions require authentication
- Student data never logged in plain text
- Model files encrypted in S3
- Predictions cached with student-specific keys

### Access Control
- Students can only view their own predictions
- Employers cannot access individual student predictions
- Admin dashboard shows aggregate statistics only

## Future Enhancements

1. **Deep Learning Models**: Experiment with neural networks for better accuracy
2. **Feature Importance Personalization**: Show student-specific influential factors
3. **Skill Recommendation Engine**: Suggest high-value skills based on market demand
4. **Trend Analysis**: Show how predictions change over time
5. **A/B Testing**: Compare model variants in production
6. **Explainable AI**: SHAP values for better interpretability

## References

- [Salary Predictor Implementation](../../ml-services/models/salary_predictor.py)
- [Placement Predictor Implementation](../../ml-services/models/placement_predictor.py)
- [Training Scripts](../../ml-services/scripts/)
- [Prediction Endpoints](../../backend/routers/predictions.py)
- [Prediction Service](../../backend/services/prediction_service.py)

