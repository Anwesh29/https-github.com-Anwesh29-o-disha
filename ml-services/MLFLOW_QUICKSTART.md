# MLflow Quick Start Guide

Quick reference for using the MLflow-integrated career recommender model.

## Setup

```bash
cd ml-services
pip install -r requirements.txt
```

## Train and Register Model

```bash
python scripts/train_recommender.py --n-clusters 10
```

This automatically:
- ✓ Trains the model
- ✓ Logs to MLflow
- ✓ Registers in Model Registry
- ✓ Transitions to Production
- ✓ Uploads to S3

## Verify Installation

```bash
python scripts/verify_mlflow_model.py
```

Expected output:
```
✓ Model loaded successfully from registry
✓ Prediction successful!
✓ ALL TESTS PASSED
```

## View MLflow UI

```bash
cd ../backend
mlflow ui --backend-store-uri sqlite:///mlruns.db
```

Open: http://localhost:5000

## Load Model in Python

```python
import mlflow.pyfunc
from config import settings

# Set tracking URI
mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)

# Load production model
model = mlflow.pyfunc.load_model("models:/CareerRecommender/Production")

# Make predictions
predictions = model.predict({
    'student_id': 'STU001',
    'student_data': {...},  # student dict
    'career_paths_df': df,  # pandas DataFrame
    'top_k': 3
})
```

## Common Commands

### List all registered models
```python
from mlflow.tracking import MlflowClient

client = MlflowClient()
models = client.search_registered_models()
for model in models:
    print(f"{model.name}: {len(model.latest_versions)} versions")
```

### Load specific version
```python
model = mlflow.pyfunc.load_model("models:/CareerRecommender/2")
```

### Transition model stage
```python
client = MlflowClient()
client.transition_model_version_stage(
    name="CareerRecommender",
    version="2",
    stage="Production"
)
```

### Search runs by metric
```python
client = MlflowClient()
experiment = client.get_experiment_by_name("career_recommendation")
runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="metrics.coverage > 80",
    order_by=["metrics.coverage DESC"]
)
```

## Environment Variables

Required in `.env`:
```bash
MLFLOW_TRACKING_URI=sqlite:///mlruns.db
MLFLOW_MODEL_NAME=CareerRecommender
MLFLOW_MODEL_STAGE=Production
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Model not found | Run `train_recommender.py` first |
| Import errors | Check `pip_requirements` in model |
| Feature mismatch | Verify `feature_engineer` is in bundle |
| S3 upload fails | Check AWS credentials (optional) |

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│ Training Pipeline                                       │
├─────────────────────────────────────────────────────────┤
│ train_recommender.py                                    │
│   ├─> Load data from PostgreSQL                        │
│   ├─> Train K-means, CF, cluster mapping               │
│   ├─> Save Joblib bundle with feature_engineer         │
│   ├─> mlflow.pyfunc.log_model(CareerRecommenderPyfunc)│
│   ├─> mlflow.register_model("CareerRecommender")      │
│   └─> Upload to S3 (backward compatibility)           │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│ MLflow Model Registry                                   │
├─────────────────────────────────────────────────────────┤
│ CareerRecommender                                       │
│   ├─> Version 1 (Production)                           │
│   ├─> Version 2 (Staging)                              │
│   └─> Version 3 (None)                                 │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│ Inference Service                                       │
├─────────────────────────────────────────────────────────┤
│ FastAPI / Recommendation Service                       │
│   ├─> mlflow.pyfunc.load_model(Production)            │
│   ├─> model.predict(student_data, career_paths)       │
│   └─> Return recommendations                           │
└─────────────────────────────────────────────────────────┘
```

## Next Steps

1. ✓ Train model: `python scripts/train_recommender.py`
2. ✓ Verify: `python scripts/verify_mlflow_model.py`
3. ✓ View UI: `mlflow ui`
4. ☐ Integrate with FastAPI service
5. ☐ Set up remote MLflow tracking server
6. ☐ Configure S3 artifact store

For detailed documentation, see [MLFLOW_INTEGRATION_GUIDE.md](./MLFLOW_INTEGRATION_GUIDE.md)


