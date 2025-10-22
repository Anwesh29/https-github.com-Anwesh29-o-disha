# MLflow Integration Guide

## Overview

The career recommendation model is now properly integrated with MLflow using the PyFunc flavor, enabling proper model versioning, registry, and deployment capabilities.

## Architecture

### Components

1. **CareerRecommenderPyfunc** (`ml-services/models/mlflow_pyfunc.py`)
   - MLflow PyFunc wrapper that wraps the CareerRecommender model
   - Loads the Joblib bundle including kmeans, cf_model, cluster_mapping, and feature_engineer
   - Exposes a `predict()` API compatible with MLflow serving

2. **Training Script** (`ml-services/scripts/train_recommender.py`)
   - Uses `mlflow.pyfunc.log_model()` to log the model as a PyFunc
   - Registers the model in MLflow Model Registry as "CareerRecommender"
   - Automatically transitions new versions to Production stage
   - Maintains S3 upload for backward compatibility with FastAPI service

3. **Configuration** (`backend/config.py`)
   - Added `MLFLOW_MODEL_NAME` and `MLFLOW_MODEL_STAGE` settings
   - Added `get_mlflow_model_uri()` helper method for loading models

## How It Works

### Model Logging Flow

1. **Train Model**: The training script trains the recommendation model components:
   - K-means clustering on student features
   - Collaborative filtering (if interaction data available)
   - Cluster-to-career mapping

2. **Save Joblib Bundle**: The complete model is saved to `career_recommender_v1.pkl`:
   ```python
   {
       'kmeans': kmeans_model,
       'cf_model': cf_model,
       'cluster_mapping': cluster_career_mapping,
       'student_ids': student_ids,
       'interaction_matrix': interaction_matrix,
       'interaction_student_ids': interaction_student_ids,
       'interaction_career_ids': interaction_career_ids,
       'feature_engineer': feature_engineer  # Includes fitted transformers
   }
   ```

3. **Log as PyFunc**: The model is logged to MLflow with:
   ```python
   mlflow.pyfunc.log_model(
       artifact_path="model",
       python_model=CareerRecommenderPyfunc(),
       artifacts={"model_file": model_path},
       pip_requirements=[...],
       signature=signature
   )
   ```

4. **Register in Registry**: The logged model is registered:
   ```python
   model_uri = f"runs:/{run_id}/model"
   mlflow.register_model(model_uri=model_uri, name="CareerRecommender")
   ```

5. **Transition to Production**: New versions are automatically moved to Production stage

### Model Loading Flow

1. **From Registry (Recommended)**:
   ```python
   import mlflow.pyfunc
   from config import settings
   
   mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
   model_uri = settings.get_mlflow_model_uri()  # "models:/CareerRecommender/Production"
   model = mlflow.pyfunc.load_model(model_uri)
   ```

2. **From Specific Version**:
   ```python
   model_uri = settings.get_mlflow_model_uri(version="2")
   model = mlflow.pyfunc.load_model(model_uri)
   ```

3. **From Run ID (Direct)**:
   ```python
   model_uri = f"runs:/{run_id}/model"
   model = mlflow.pyfunc.load_model(model_uri)
   ```

### Making Predictions

The PyFunc wrapper accepts input as a dictionary:

```python
model_input = {
    'student_id': 'STU001',
    'student_data': {
        'student_id': 'STU001',
        'name': 'John Doe',
        'branch': 'Computer Science',
        'cgpa': 8.5,
        'skills_list': 'Python,Machine Learning,Data Analysis',
        'certifications': ['AWS Certified'],
        'projects_count': 3,
        'internships_count': 1
    },
    'career_paths_df': career_paths_dataframe,
    'top_k': 3
}

predictions = model.predict(model_input)
```

**Output Format**:
```python
[
    {
        'career_path_id': 'CP001',
        'name': 'Data Scientist',
        'match_score': 85,
        'rank': 1,
        'explanation': {
            'matching_skills': ['Python', 'Machine Learning'],
            'missing_skills': ['Statistics'],
            'skill_match': 80.0
        }
    },
    # ... more recommendations
]
```

## Usage

### Training and Registration

```bash
cd ml-services
python scripts/train_recommender.py --n-clusters 10 --experiment-name career_recommendation
```

This will:
- Train the model
- Log metrics and parameters to MLflow
- Log the model as PyFunc
- Register in Model Registry as "CareerRecommender"
- Transition to Production stage
- Upload Joblib bundle to S3 (for backward compatibility)

### Verification

Run the verification script to test the integration:

```bash
cd ml-services
python scripts/verify_mlflow_model.py
```

This will:
- Load the model from MLflow registry
- Make sample predictions
- Verify the model works correctly

### Viewing in MLflow UI

```bash
cd backend
mlflow ui --backend-store-uri sqlite:///mlruns.db
```

Navigate to `http://localhost:5000` to:
- View experiments and runs
- Compare model metrics
- Access the Model Registry
- View model lineage

## Integration with FastAPI Service

### Current: Loading from S3

The existing FastAPI service loads the Joblib bundle from S3:

```python
# backend/services/recommendation_service.py
from services.s3_service import download_model_from_s3

model_path = download_model_from_s3("career_recommender_latest.pkl")
model_data = joblib.load(model_path)
recommender = CareerRecommender()
recommender.load_model(model_path)
```

### Future: Loading from MLflow Registry

To migrate to MLflow registry:

```python
# backend/services/recommendation_service.py
import mlflow.pyfunc
from config import settings

class RecommendationService:
    def __init__(self):
        mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
        model_uri = settings.get_mlflow_model_uri()
        self.model = mlflow.pyfunc.load_model(model_uri)
    
    async def get_recommendations(self, student_id: str, student_data: dict, 
                                  career_paths_df: pd.DataFrame, top_k: int = 3):
        model_input = {
            'student_id': student_id,
            'student_data': student_data,
            'career_paths_df': career_paths_df,
            'top_k': top_k
        }
        return self.model.predict(model_input)
```

**Benefits**:
- Automatic model versioning
- Easy rollback to previous versions
- Model lineage tracking
- Centralized model management
- No manual S3 download logic needed

## Environment Variables

Add to your `.env` file:

```bash
# MLflow Configuration
MLFLOW_TRACKING_URI=sqlite:///mlruns.db  # or remote tracking server
MLFLOW_MODEL_NAME=CareerRecommender
MLFLOW_MODEL_STAGE=Production

# Optional: For S3 artifact store
MLFLOW_ARTIFACT_ROOT=s3://odisha-ml-models/mlflow-artifacts
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
```

## Model Signature

The model signature documents expected inputs and outputs:

**Input Schema**:
- `student_id` (string): Unique student identifier
- `student_data` (string): JSON representation of student data
- `career_paths_df` (string): JSON representation of career paths
- `top_k` (integer): Number of recommendations to return

**Output Schema**:
- `career_path_id` (string): Career path identifier
- `name` (string): Career path name
- `match_score` (integer): Match score (0-100)
- `rank` (integer): Recommendation rank

## Troubleshooting

### Model Not Found in Registry

**Problem**: `mlflow.pyfunc.load_model()` fails with model not found

**Solution**:
1. Verify model is registered: Check MLflow UI → Model Registry
2. Run training script to register the model
3. Check MLflow tracking URI is correct

### Import Errors in PyFunc Wrapper

**Problem**: `ModuleNotFoundError` when loading model

**Solution**:
- Ensure all dependencies are in `pip_requirements` list
- Verify Python paths are correct
- Check that `career_recommender.py` is accessible

### Feature Dimension Mismatch

**Problem**: Prediction fails due to feature shape mismatch

**Solution**:
- Ensure `feature_engineer` is included in the Joblib bundle
- Verify the same feature engineering pipeline is used in training and inference
- Check that student data contains all required fields

### S3 Upload Fails

**Problem**: Model trains but S3 upload fails

**Solution**:
- Model is still logged to MLflow (this is OK)
- Verify AWS credentials are correct
- Check S3 bucket name and permissions
- S3 upload is optional if using MLflow registry

## Best Practices

1. **Version Control**: Always increment model version in filename (e.g., `career_recommender_v2.pkl`)
2. **Experiment Tracking**: Use descriptive experiment and run names
3. **Parameter Logging**: Log all hyperparameters for reproducibility
4. **Metric Tracking**: Log evaluation metrics (coverage, diversity, etc.)
5. **Model Validation**: Run verification script after each training
6. **Stage Management**: Use Staging stage for testing before Production
7. **Artifact Storage**: Use S3 for artifact storage in production
8. **Documentation**: Update model cards with performance metrics

## References

- [MLflow PyFunc Documentation](https://mlflow.org/docs/latest/python_api/mlflow.pyfunc.html)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [Custom Python Models](https://mlflow.org/docs/latest/models.html#custom-python-models)


