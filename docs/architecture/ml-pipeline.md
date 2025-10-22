# Machine Learning Pipeline Architecture

## Overview

The O-Disha career recommendation system uses a modular ML pipeline architecture that combines multiple recommendation strategies for accurate and personalized career suggestions.

## Architecture Diagram

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│ PostgreSQL  │────▶│ DataLoader   │────▶│   Feature   │
│             │     │              │     │  Engineer   │
└─────────────┘     └──────────────┘     └─────────────┘
                                                │
                                                ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   MLflow    │◀────│    Model     │◀────│   Training  │
│             │     │   Training   │     │  Pipeline   │
└─────────────┘     └──────────────┘     └─────────────┘
      │                                          │
      │ Model                                    │ Metrics
      ▼                                          ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│     S3      │────▶│ Recommenda-  │────▶│   FastAPI   │
│             │     │ tion Service │     │   Router    │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │    Redis    │
                    │   (Cache)   │
                    └─────────────┘
```

## Components

### 1. Data Pipeline

#### DataLoader (`ml-services/pipelines/data_loader.py`)
Fetches student data from PostgreSQL using async SQLAlchemy.

**Responsibilities:**
- Load student profiles with all relationships (skills, certifications, projects)
- Load active career paths from catalog
- Load student-career interaction history for collaborative filtering
- Return structured pandas DataFrames for ML processing

**Key Methods:**
- `load_students_data()`: Returns DataFrame with student features
- `load_career_paths()`: Returns DataFrame with career path data
- `load_student_career_interactions()`: Returns interaction matrix

#### FeatureEngineer (`ml-services/pipelines/feature_engineering.py`)
Transforms raw student data into ML-ready features.

**Features Extracted:**
- **Numerical**: CGPA, skill counts, proficiency averages, CRS, profile completeness
- **Categorical**: Branch (label encoded), college city (label encoded)
- **Binary**: Has GitHub, LinkedIn, resume
- **Multi-hot**: Skills (binarized using MultiLabelBinarizer)

**Key Methods:**
- `fit_transform()`: Fit on training data and transform
- `transform()`: Transform new data using fitted parameters
- `get_feature_names()`: Return list of feature column names

### 2. ML Models

#### CareerRecommender (`ml-services/models/career_recommender.py`)
Hybrid recommendation system combining three approaches:

##### A. K-means Clustering (30% weight)
- Groups students into clusters based on feature similarity
- Maps each cluster to top career paths
- Provides "students like you" recommendations

**Parameters:**
- `n_clusters`: 10 (default, determined via elbow method)
- `random_state`: 42 (for reproducibility)

##### B. Content-Based Filtering (50% weight)
- Calculates similarity between student skills and career requirements
- Uses Jaccard similarity for skill matching
- Considers CGPA thresholds and branch relevance

**Scoring:**
- Required skill match: 70% weight
- Preferred skill match: 30% weight
- CGPA threshold: Pass/fail gate
- Branch relevance: Bonus factor

##### C. Collaborative Filtering (20% weight)
- Finds similar students using NearestNeighbors (cosine similarity)
- Recommends careers that similar students showed interest in
- Uses k=20 neighbors by default

**User-Item Matrix:**
- Rows: Students
- Columns: Career paths
- Values: Interest level (1-5 scale)

##### Hybrid Ensemble
Combines all three approaches with weighted voting:
```python
final_score = (content * 0.5) + (cluster * 0.3) + (collaborative * 0.2)
```

**Key Methods:**
- `train_clustering()`: Train K-means model
- `train_collaborative_filtering()`: Train CF model
- `map_clusters_to_careers()`: Create cluster-career mapping
- `predict_hybrid()`: Generate final recommendations

### 3. Model Training

#### Training Script (`ml-services/scripts/train_recommender.py`)
End-to-end model training with MLflow tracking.

**Training Flow:**
1. Load data from database (students, career paths, interactions)
2. Engineer features using FeatureEngineer
3. Train K-means clustering model
4. Train collaborative filtering model (if interaction data available)
5. Map clusters to career paths
6. Evaluate model (coverage, diversity, personalization)
7. Save model using joblib
8. Upload to S3
9. Log to MLflow registry

**Evaluation Metrics:**
- **Coverage**: % of career paths recommended at least once
- **Diversity**: Variety of recommendations across users
- **Personalization**: How different recommendations are per user

**Command:**
```bash
python scripts/train_recommender.py --n-clusters 10 --experiment-name career_recommendation
```

### 4. MLflow Integration

**Tracking:**
- All training runs logged with parameters, metrics, and artifacts
- Experiment name: "career_recommendation"
- Run names: Timestamped (e.g., "training_20251019_120000")

**Model Registry:**
- Production models registered as "CareerRecommender"
- Versioned automatically (v1, v2, v3, etc.)
- Stage transitions (Staging → Production)

**Artifact Storage:**
- Local: SQLite database (`mlruns.db`)
- Remote: S3 bucket for model files
- Path: `s3://odisha-ml-models/mlflow-artifacts/`

**Access:**
```bash
mlflow ui --backend-store-uri sqlite:///mlruns.db --port 5000
# Open http://localhost:5000
```

### 5. Model Serving

#### RecommendationService (`backend/services/recommendation_service.py`)
Production service for generating recommendations.

**Initialization:**
- Loads latest model from S3 on application startup
- Caches model in memory for fast inference
- Initializes FeatureEngineer for feature extraction

**Inference Flow:**
1. Extract features from student profile
2. Transform features using FeatureEngineer
3. Create career paths DataFrame
4. Call `recommender.predict_hybrid()`
5. Enrich recommendations with full career details
6. Generate explanations

**Caching Strategy:**
- Cache key: `recommendations:{student_id}:{top_k}`
- TTL: 24 hours
- Invalidation: On profile updates (skills, projects, CGPA)
- Storage: Redis

**Performance:**
- Model loading: ~2-5 seconds (one-time on startup)
- Inference: <100ms per student (with cached model)
- Feature extraction: <50ms (pandas vectorization)

### 6. Background Tasks

#### Celery Tasks (`backend/tasks/recommendation_tasks.py`)

##### train_model_task
- **Schedule**: Weekly (configurable)
- **Purpose**: Retrain model with latest student data
- **Retry**: 3 attempts with exponential backoff
- **Notification**: Logs completion status

##### generate_batch_recommendations_task
- **Schedule**: Nightly (optional)
- **Purpose**: Pre-compute recommendations for all students
- **Benefit**: Reduces first-request latency

**Configuration (celery beat):**
```python
celery.conf.beat_schedule = {
    'train-weekly': {
        'task': 'tasks.train_recommendation_model',
        'schedule': crontab(day_of_week=0, hour=2, minute=0),  # Sunday 2 AM
    }
}
```

## Data Flow

### Training Phase
```
PostgreSQL → DataLoader → FeatureEngineer → CareerRecommender.train()
                                                      ↓
                                              MLflow.log_model()
                                                      ↓
                                                     S3
```

### Inference Phase
```
Student Profile → RecommendationService.get_recommendations()
                         ↓
                  Check Redis Cache
                         ↓
              (Miss) → Extract Features
                         ↓
                  Transform Features
                         ↓
              CareerRecommender.predict_hybrid()
                         ↓
                  Enrich with Details
                         ↓
                  Cache in Redis → Return to API
```

## Model Retraining

### When to Retrain
- **Scheduled**: Weekly (recommended)
- **Triggered**: Manual via admin endpoint
- **Conditions**:
  - Significant new student data (>10% growth)
  - New career paths added to catalog
  - Model performance degradation
  - User feedback indicates poor recommendations

### Retraining Process
1. Load all student data (including new students)
2. Engineer features with updated distributions
3. Retrain all model components
4. Evaluate against held-out validation set
5. If metrics acceptable, deploy new version
6. Gradually roll out (A/B test if possible)

### Deployment
- Models saved with version numbers (v1, v2, v3)
- API loads "latest" version on startup
- Rolling restart required to load new model
- Zero downtime with health checks

## Performance Optimization

### Training
- Use incremental learning where possible
- Sample large datasets for faster iteration
- Parallelize feature engineering with Dask (future)
- Cache intermediate results

### Inference
- Model loaded once and cached in memory
- Feature extraction vectorized with pandas/numpy
- Redis caching reduces redundant computation
- Batch prediction support for multiple students

### Monitoring
- Track inference latency in application logs
- Monitor cache hit rates in Redis
- Log model version used for each request
- Alert on model loading failures

## Future Enhancements

### Short-term
1. **Online Learning**: Update model with user feedback
2. **A/B Testing**: Compare model versions
3. **Feature Importance**: Explain why recommendations made
4. **Deep Learning**: Neural collaborative filtering

### Long-term
1. **Contextual Bandits**: Optimize recommendations based on user actions
2. **Graph Neural Networks**: Model student-career-skill relationships
3. **Real-time Features**: Incorporate trending skills from job market
4. **Multi-armed Bandits**: Balance exploration vs exploitation

## Troubleshooting

### Model Not Loading
- Check S3 credentials in environment variables
- Verify model file exists at expected S3 path
- Check MLflow tracking server connection
- Review application startup logs

### Poor Recommendations
- Verify student profile completeness
- Check if career paths catalog is up to date
- Review model metrics in MLflow
- Consider retraining with recent data

### Slow Inference
- Check Redis cache hit rate
- Verify model is cached in memory
- Profile feature extraction code
- Consider reducing model complexity

## References

- [Scikit-learn K-means](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)
- [Scikit-learn NearestNeighbors](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.NearestNeighbors.html)
- [MLflow Documentation](https://mlflow.org/docs/latest/index.html)
- [Redis Caching Best Practices](https://redis.io/docs/manual/patterns/twitter-clone/)

