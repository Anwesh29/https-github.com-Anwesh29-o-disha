"""
Training script for placement probability model with MLflow tracking.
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
from models.placement_predictor import PlacementPredictor
from config import settings
import boto3


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def train_placement_model(experiment_name: str = "placement_probability"):
    """
    Train the placement probability model with MLflow tracking.
    
    Args:
        experiment_name: MLflow experiment name
    """
    logger.info("Starting placement predictor training...")
    
    # Setup MLflow
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(experiment_name)
    
    with mlflow.start_run(run_name=f"placement_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        mlflow.log_param("model_type", "LogisticRegression")
        mlflow.log_param("max_iter", 1000)
        mlflow.log_param("solver", "lbfgs")
        mlflow.log_param("class_weight", "balanced")
        
        # Initialize data loader
        logger.info("Loading placement outcome data from database...")
        data_loader = DataLoader()
        
        # Load placement outcomes with student features (both placed and not placed)
        placement_df = await data_loader.load_placement_outcomes()
        logger.info(f"Loaded {len(placement_df)} placement records")
        
        if len(placement_df) < 10:
            logger.error("Insufficient training data. Need at least 10 placement records.")
            return
        
        mlflow.log_param("num_samples", len(placement_df))
        
        # Log class distribution
        class_distribution = placement_df['placed'].value_counts()
        placed_count = int(class_distribution.get(True, 0))
        not_placed_count = int(class_distribution.get(False, 0))
        
        logger.info(f"Class distribution: Placed={placed_count}, Not Placed={not_placed_count}")
        mlflow.log_metric("data_placed_count", placed_count)
        mlflow.log_metric("data_not_placed_count", not_placed_count)
        mlflow.log_metric("data_placement_rate", placed_count / len(placement_df))
        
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
        y = placement_df['placed'].astype(int)  # Convert boolean to int
        
        logger.info(f"Feature matrix shape: {X.shape}")
        logger.info(f"Target shape: {y.shape}")
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        logger.info(f"Train set: {len(X_train)} samples, Test set: {len(X_test)} samples")
        mlflow.log_param("train_samples", len(X_train))
        mlflow.log_param("test_samples", len(X_test))
        
        # Initialize and train model
        logger.info("Training Logistic Regression model...")
        predictor = PlacementPredictor(
            max_iter=1000,
            random_state=42,
            class_weight="balanced",
            solver="lbfgs"
        )
        
        train_metrics = predictor.train(X_train, y_train)
        
        # Log training metrics
        mlflow.log_metric("train_accuracy", train_metrics['accuracy'])
        mlflow.log_metric("train_precision", train_metrics['precision'])
        mlflow.log_metric("train_recall", train_metrics['recall'])
        mlflow.log_metric("train_roc_auc", train_metrics['roc_auc'])
        
        logger.info(f"Training metrics: Accuracy={train_metrics['accuracy']:.3f}, "
                   f"ROC-AUC={train_metrics['roc_auc']:.3f}")
        
        # Evaluate on test set
        logger.info("Evaluating on test set...")
        y_pred_test = predictor.predict(X_test)
        y_prob_test = predictor.predict_probability(X_test)
        
        from sklearn.metrics import (
            accuracy_score, precision_score, recall_score,
            roc_auc_score, confusion_matrix, classification_report
        )
        
        test_accuracy = accuracy_score(y_test, y_pred_test)
        test_precision = precision_score(y_test, y_pred_test, zero_division=0)
        test_recall = recall_score(y_test, y_pred_test, zero_division=0)
        test_roc_auc = roc_auc_score(y_test, y_prob_test)
        
        mlflow.log_metric("test_accuracy", test_accuracy)
        mlflow.log_metric("test_precision", test_precision)
        mlflow.log_metric("test_recall", test_recall)
        mlflow.log_metric("test_roc_auc", test_roc_auc)
        
        logger.info(f"Test metrics: Accuracy={test_accuracy:.3f}, ROC-AUC={test_roc_auc:.3f}, "
                   f"Precision={test_precision:.3f}, Recall={test_recall:.3f}")
        
        # Confusion matrix
        conf_matrix = confusion_matrix(y_test, y_pred_test)
        logger.info(f"Confusion Matrix:\n{conf_matrix}")
        
        # Create confusion matrix plot
        try:
            plt.figure(figsize=(8, 6))
            sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues',
                       xticklabels=['Not Placed', 'Placed'],
                       yticklabels=['Not Placed', 'Placed'])
            plt.ylabel('Actual')
            plt.xlabel('Predicted')
            plt.title('Confusion Matrix - Placement Prediction')
            plt.tight_layout()
            plt.savefig('/tmp/confusion_matrix.png')
            mlflow.log_artifact('/tmp/confusion_matrix.png')
            plt.close()
        except Exception as e:
            logger.warning(f"Could not create confusion matrix plot: {e}")
        
        # ROC curve
        try:
            from sklearn.metrics import roc_curve
            fpr, tpr, thresholds = roc_curve(y_test, y_prob_test)
            
            plt.figure(figsize=(8, 6))
            plt.plot(fpr, tpr, label=f'ROC Curve (AUC={test_roc_auc:.3f})')
            plt.plot([0, 1], [0, 1], 'k--', label='Random')
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title('ROC Curve - Placement Prediction')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig('/tmp/roc_curve.png')
            mlflow.log_artifact('/tmp/roc_curve.png')
            plt.close()
        except Exception as e:
            logger.warning(f"Could not create ROC curve: {e}")
        
        # Feature coefficients analysis
        logger.info("Analyzing feature coefficients...")
        coefficients = predictor.get_feature_coefficients(top_k=10)
        
        logger.info("Top positive factors (increase placement probability):")
        for i, (feature, coef) in enumerate(coefficients['positive_factors'][:5], 1):
            logger.info(f"  {i}. {feature}: {coef:.4f}")
            mlflow.log_metric(f"coef_positive_{feature}", coef)
        
        logger.info("Top negative factors (decrease placement probability):")
        for i, (feature, coef) in enumerate(coefficients['negative_factors'][:5], 1):
            logger.info(f"  {i}. {feature}: {coef:.4f}")
            mlflow.log_metric(f"coef_negative_{feature}", coef)
        
        # Create feature coefficient plot
        try:
            top_features = coefficients['top_features']
            features, coefs = zip(*top_features)
            
            plt.figure(figsize=(10, 6))
            colors = ['green' if c > 0 else 'red' for c in coefs]
            plt.barh(features, coefs, color=colors)
            plt.xlabel('Coefficient')
            plt.title('Top 10 Feature Coefficients - Placement Prediction')
            plt.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
            plt.tight_layout()
            plt.savefig('/tmp/feature_coefficients.png')
            mlflow.log_artifact('/tmp/feature_coefficients.png')
            plt.close()
        except Exception as e:
            logger.warning(f"Could not create coefficient plot: {e}")
        
        # Save model locally
        model_path = "placement_predictor_v1.pkl"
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
                s3_key = f"models/placement_predictor_v1_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
                s3_client.upload_file(model_path, bucket_name, s3_key)
                logger.info(f"Uploaded to S3: s3://{bucket_name}/{s3_key}")
                
                # Upload as latest
                s3_client.upload_file(model_path, bucket_name, "models/placement_predictor_latest.pkl")
                logger.info(f"Uploaded to S3: s3://{bucket_name}/models/placement_predictor_latest.pkl")
        except Exception as e:
            logger.warning(f"Could not upload to S3: {e}")
        
        # Register model in MLflow registry
        try:
            model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
            model_version = mlflow.register_model(model_uri, "PlacementPredictor")
            logger.info(f"Model registered in MLflow registry: {model_version.name} v{model_version.version}")
            
            # Transition to Production if metrics are good
            if test_accuracy > 0.70:
                from mlflow.tracking import MlflowClient
                client = MlflowClient()
                client.transition_model_version_stage(
                    name="PlacementPredictor",
                    version=model_version.version,
                    stage="Production"
                )
                logger.info(f"Model transitioned to Production stage")
        except Exception as e:
            logger.warning(f"Could not register model in MLflow: {e}")
        
        logger.info("✓ Placement predictor training complete!")
        logger.info(f"✓ Test Accuracy: {test_accuracy:.3f}")
        logger.info(f"✓ Test ROC-AUC: {test_roc_auc:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train placement probability model")
    parser.add_argument(
        "--experiment-name",
        type=str,
        default="placement_probability",
        help="MLflow experiment name"
    )
    args = parser.parse_args()
    
    asyncio.run(train_placement_model(args.experiment_name))

