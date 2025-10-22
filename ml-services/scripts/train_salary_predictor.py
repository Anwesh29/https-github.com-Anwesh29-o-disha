"""
Training script for salary prediction model with MLflow tracking.
"""

import asyncio
import mlflow
import mlflow.sklearn
import logging
import argparse
import sys
import os
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns

# Add parent directories to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from pipelines.data_loader import DataLoader
from models.salary_predictor import SalaryPredictor
from config import settings
import boto3


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def train_salary_model(experiment_name: str = "salary_prediction"):
    """
    Train the salary prediction model with MLflow tracking.
    
    Args:
        experiment_name: MLflow experiment name
    """
    logger.info("Starting salary predictor training...")
    
    # Setup MLflow
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(experiment_name)
    
    with mlflow.start_run(run_name=f"salary_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        mlflow.log_param("model_type", "RandomForest")
        mlflow.log_param("n_estimators", 100)
        mlflow.log_param("max_depth", 10)
        mlflow.log_param("min_samples_split", 5)
        mlflow.log_param("min_samples_leaf", 2)
        
        # Initialize data loader
        logger.info("Loading placement outcome data from database...")
        data_loader = DataLoader()
        
        # Load placement outcomes with student features
        placement_df = await data_loader.load_placement_outcomes()
        logger.info(f"Loaded {len(placement_df)} placement records")
        
        # Filter to only placed students (salary > 0)
        placement_df = placement_df[placement_df['placed'] == True]
        logger.info(f"Filtered to {len(placement_df)} placed students")
        
        if len(placement_df) < 10:
            logger.error("Insufficient training data. Need at least 10 placed students.")
            return
        
        mlflow.log_param("num_samples", len(placement_df))
        
        # Log salary statistics
        salary_stats = {
            "mean_salary": float(placement_df['salary_lpa'].mean()),
            "median_salary": float(placement_df['salary_lpa'].median()),
            "min_salary": float(placement_df['salary_lpa'].min()),
            "max_salary": float(placement_df['salary_lpa'].max()),
            "std_salary": float(placement_df['salary_lpa'].std())
        }
        for key, value in salary_stats.items():
            mlflow.log_metric(f"data_{key}", value)
        logger.info(f"Salary statistics: {salary_stats}")
        
        # Feature engineering
        logger.info("Preparing features...")
        
        # Select features for training
        feature_columns = [
            'cgpa', 'skill_count', 'avg_skill_proficiency',
            'certification_count', 'project_count', 'career_readiness_score'
        ]
        
        # Add branch encoding (if available)
        if 'branch' in placement_df.columns:
            # One-hot encode branch
            branch_dummies = pd.get_dummies(placement_df['branch'], prefix='branch')
            placement_df = pd.concat([placement_df, branch_dummies], axis=1)
            feature_columns.extend(branch_dummies.columns.tolist())
        
        # Add college tier encoding
        if 'college_tier' in placement_df.columns:
            # Map tier to numeric: basic=1, professional=2, enterprise=3
            tier_mapping = {'basic': 1, 'professional': 2, 'enterprise': 3}
            placement_df['college_tier_encoded'] = placement_df['college_tier'].map(tier_mapping).fillna(1)
            feature_columns.append('college_tier_encoded')
        
        # Filter to available features
        available_features = [col for col in feature_columns if col in placement_df.columns]
        logger.info(f"Using {len(available_features)} features: {available_features}")
        mlflow.log_param("num_features", len(available_features))
        
        # Create feature matrix and target
        X = placement_df[available_features].fillna(0)
        y = placement_df['salary_lpa']
        
        logger.info(f"Feature matrix shape: {X.shape}")
        logger.info(f"Target shape: {y.shape}")
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        logger.info(f"Train set: {len(X_train)} samples, Test set: {len(X_test)} samples")
        mlflow.log_param("train_samples", len(X_train))
        mlflow.log_param("test_samples", len(X_test))
        
        # Initialize and train model
        logger.info("Training Random Forest model...")
        predictor = SalaryPredictor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        )
        
        train_metrics = predictor.train(X_train, y_train)
        
        # Log training metrics
        mlflow.log_metric("train_mae", train_metrics['mae'])
        mlflow.log_metric("train_r2", train_metrics['r2_score'])
        mlflow.log_metric("train_rmse", train_metrics['rmse'])
        
        logger.info(f"Training metrics: MAE={train_metrics['mae']:.3f}, R²={train_metrics['r2_score']:.3f}")
        
        # Evaluate on test set
        logger.info("Evaluating on test set...")
        y_pred_test = predictor.predict(X_test)
        
        from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
        test_mae = mean_absolute_error(y_test, y_pred_test)
        test_r2 = r2_score(y_test, y_pred_test)
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
        
        mlflow.log_metric("test_mae", test_mae)
        mlflow.log_metric("test_r2", test_r2)
        mlflow.log_metric("test_rmse", test_rmse)
        
        logger.info(f"Test metrics: MAE={test_mae:.3f}, R²={test_r2:.3f}, RMSE={test_rmse:.3f}")
        
        # Feature importance analysis
        logger.info("Analyzing feature importance...")
        top_features = predictor.get_feature_importance(top_k=10)
        
        logger.info("Top 10 important features:")
        for i, (feature, importance) in enumerate(top_features, 1):
            logger.info(f"  {i}. {feature}: {importance:.4f}")
            mlflow.log_metric(f"importance_{feature}", importance)
        
        # Create feature importance plot
        try:
            plt.figure(figsize=(10, 6))
            features, importances = zip(*top_features)
            plt.barh(features, importances)
            plt.xlabel('Importance')
            plt.title('Top 10 Feature Importances - Salary Prediction')
            plt.tight_layout()
            plt.savefig('/tmp/feature_importance.png')
            mlflow.log_artifact('/tmp/feature_importance.png')
            plt.close()
        except Exception as e:
            logger.warning(f"Could not create feature importance plot: {e}")
        
        # Create residual plot
        try:
            plt.figure(figsize=(10, 6))
            residuals = y_test - y_pred_test
            plt.scatter(y_pred_test, residuals, alpha=0.5)
            plt.axhline(y=0, color='r', linestyle='--')
            plt.xlabel('Predicted Salary (LPA)')
            plt.ylabel('Residuals')
            plt.title('Residual Plot - Salary Prediction')
            plt.tight_layout()
            plt.savefig('/tmp/residual_plot.png')
            mlflow.log_artifact('/tmp/residual_plot.png')
            plt.close()
        except Exception as e:
            logger.warning(f"Could not create residual plot: {e}")
        
        # Save model locally
        model_path = "salary_predictor_v1.pkl"
        predictor.save_model(model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Log model to MLflow
        mlflow.sklearn.log_model(predictor.model, "model")
        
        # Upload to S3 if credentials available
        try:
            if hasattr(settings, 'AWS_ACCESS_KEY_ID') and settings.AWS_ACCESS_KEY_ID:
                logger.info("Uploading model to S3...")
                s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
                
                bucket_name = settings.S3_BUCKET_NAME
                
                # Upload versioned model
                s3_key = f"models/salary_predictor_v1_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
                s3_client.upload_file(model_path, bucket_name, s3_key)
                logger.info(f"Uploaded to S3: s3://{bucket_name}/{s3_key}")
                
                # Upload as latest
                s3_client.upload_file(model_path, bucket_name, "models/salary_predictor_latest.pkl")
                logger.info(f"Uploaded to S3: s3://{bucket_name}/models/salary_predictor_latest.pkl")
        except Exception as e:
            logger.warning(f"Could not upload to S3: {e}")
        
        # Register model in MLflow registry
        try:
            model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
            model_version = mlflow.register_model(model_uri, "SalaryPredictor")
            logger.info(f"Model registered in MLflow registry: {model_version.name} v{model_version.version}")
            
            # Transition to Production if metrics are good
            if test_r2 > 0.6:
                from mlflow.tracking import MlflowClient
                client = MlflowClient()
                client.transition_model_version_stage(
                    name="SalaryPredictor",
                    version=model_version.version,
                    stage="Production"
                )
                logger.info(f"Model transitioned to Production stage")
        except Exception as e:
            logger.warning(f"Could not register model in MLflow: {e}")
        
        logger.info("✓ Salary predictor training complete!")
        logger.info(f"✓ Test R² Score: {test_r2:.3f}")
        logger.info(f"✓ Test MAE: {test_mae:.3f} LPA")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train salary prediction model")
    parser.add_argument(
        "--experiment-name",
        type=str,
        default="salary_prediction",
        help="MLflow experiment name"
    )
    args = parser.parse_args()
    
    asyncio.run(train_salary_model(args.experiment_name))

