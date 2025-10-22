"""
Training script for career recommendation model with MLflow tracking.
"""

import asyncio
import mlflow
import logging
import argparse
import sys
import os
from datetime import datetime

# Add parent directories to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from pipelines.data_loader import DataLoader
from pipelines.feature_engineering import FeatureEngineer
from models.career_recommender import CareerRecommender
from config import settings
import boto3


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def train_recommendation_model(n_clusters: int = 10, experiment_name: str = "career_recommendation"):
    """
    Train the career recommendation model with MLflow tracking.
    
    Args:
        n_clusters: Number of clusters for K-means
        experiment_name: MLflow experiment name
    """
    logger.info("Starting model training...")
    
    # Setup MLflow
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment(experiment_name)
    
    with mlflow.start_run(run_name=f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        mlflow.log_param("n_clusters", n_clusters)
        mlflow.log_param("content_weight", 0.5)
        mlflow.log_param("cluster_weight", 0.3)
        mlflow.log_param("collaborative_weight", 0.2)
        
        # Initialize data loader
        logger.info("Loading data from database...")
        data_loader = DataLoader()
        
        # Load student data
        students_df = await data_loader.load_students_data()
        logger.info(f"Loaded {len(students_df)} students")
        mlflow.log_param("num_students", len(students_df))
        
        # Load career paths
        career_paths_df = await data_loader.load_career_paths()
        logger.info(f"Loaded {len(career_paths_df)} career paths")
        mlflow.log_param("num_career_paths", len(career_paths_df))
        
        # Load interactions (may be empty for initial training)
        interactions_df = await data_loader.load_student_career_interactions()
        logger.info(f"Loaded {len(interactions_df)} student-career interactions")
        mlflow.log_param("num_interactions", len(interactions_df))
        
        # Feature engineering
        logger.info("Engineering features...")
        feature_engineer = FeatureEngineer()
        student_features_df = feature_engineer.fit_transform(students_df)
        mlflow.log_param("num_features", len(feature_engineer.get_feature_names()))
        
        # Initialize recommender
        logger.info("Training recommendation model...")
        recommender = CareerRecommender()
        
        # Train clustering
        logger.info(f"Training K-means with {n_clusters} clusters...")
        recommender.train_clustering(student_features_df, n_clusters=n_clusters)
        
        # Train collaborative filtering (if we have interactions)
        if len(interactions_df) > 0:
            logger.info("Training collaborative filtering...")
            recommender.train_collaborative_filtering(interactions_df)
        else:
            logger.warning("No interaction data available, skipping collaborative filtering")
        
        # Map clusters to careers
        logger.info("Mapping clusters to career paths...")
        recommender.map_clusters_to_careers(student_features_df, career_paths_df)
        
        # Model evaluation
        logger.info("Evaluating model...")
        
        # Calculate coverage - what percentage of careers are recommended at least once
        all_recommended_careers = set()
        sample_size = min(10, len(students_df))
        
        for i in range(sample_size):
            student_data = students_df.iloc[i].to_dict()
            student_features = student_features_df[student_features_df['student_id'] == student_data['student_id']].drop('student_id', axis=1).values[0]
            
            recs = recommender.predict_hybrid(
                student_data['student_id'],
                student_features,
                student_data,
                career_paths_df,
                top_k=3
            )
            
            for rec in recs:
                all_recommended_careers.add(rec['career_path_id'])
        
        coverage = len(all_recommended_careers) / len(career_paths_df) * 100
        mlflow.log_metric("coverage", coverage)
        logger.info(f"Coverage: {coverage:.2f}%")
        
        # Calculate diversity (simplified)
        diversity = len(all_recommended_careers) / (sample_size * 3) * 100 if sample_size > 0 else 0
        mlflow.log_metric("diversity", diversity)
        logger.info(f"Diversity: {diversity:.2f}%")
        
        # Save model locally with feature engineer
        model_path = "career_recommender_v1.pkl"
        logger.info(f"Saving model to {model_path}...")
        recommender.save_model(model_path, feature_engineer=feature_engineer)
        
        # Log model to MLflow using PyFunc wrapper
        logger.info("Logging model to MLflow as PyFunc...")
        import mlflow.pyfunc
        from mlflow.models.signature import ModelSignature, infer_signature
        from mlflow.types.schema import Schema, ColSpec
        
        # Import the PyFunc wrapper
        sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models'))
        from mlflow_pyfunc import CareerRecommenderPyfunc
        
        # Define pip requirements for the model environment
        pip_requirements = [
            "scikit-learn==1.3.2",
            "pandas==2.1.4",
            "numpy==1.26.3",
            "joblib==1.3.2",
            "mlflow>=2.9.0"
        ]
        
        # Define model signature (documenting expected inputs/outputs)
        # Input: dict with student_id, student_data, career_paths_df, top_k
        # Output: list of recommendation dicts
        input_schema = Schema([
            ColSpec("string", "student_id"),
            ColSpec("string", "student_data"),  # JSON string representation
            ColSpec("string", "career_paths_df"),  # JSON string representation
            ColSpec("integer", "top_k")
        ])
        
        output_schema = Schema([
            ColSpec("string", "career_path_id"),
            ColSpec("string", "name"),
            ColSpec("integer", "match_score"),
            ColSpec("integer", "rank")
        ])
        
        signature = ModelSignature(inputs=input_schema, outputs=output_schema)
        
        # Log the model as PyFunc
        mlflow.pyfunc.log_model(
            artifact_path="model",
            python_model=CareerRecommenderPyfunc(),
            artifacts={"model_file": model_path},
            pip_requirements=pip_requirements,
            signature=signature
        )
        
        # Get the current run info for model registration
        run_id = mlflow.active_run().info.run_id
        logger.info(f"Model logged to MLflow run: {run_id}")
        
        # Register model in MLflow Model Registry
        try:
            # Correct model URI pointing to the logged PyFunc model
            model_uri = f"runs:/{run_id}/model"
            registered_model = mlflow.register_model(
                model_uri=model_uri,
                name="CareerRecommender"
            )
            logger.info(f"Model registered as CareerRecommender version {registered_model.version}")
            
            # Optionally transition to production stage
            from mlflow.tracking import MlflowClient
            client = MlflowClient()
            client.transition_model_version_stage(
                name="CareerRecommender",
                version=registered_model.version,
                stage="Production",
                archive_existing_versions=True
            )
            logger.info(f"Model version {registered_model.version} transitioned to Production")
            
        except Exception as e:
            logger.warning(f"Failed to register model in MLflow registry: {e}")
            logger.info("Model artifact logged but not registered")
        
        # Upload to S3 if credentials available
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            try:
                logger.info("Uploading model to S3...")
                s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
                
                # Use dedicated models bucket
                models_bucket = settings.AWS_S3_MODELS_BUCKET
                s3_key = model_path  # Store directly at root with version
                s3_client.upload_file(model_path, models_bucket, s3_key)
                
                # Also upload as "latest" version
                s3_latest_key = "career_recommender_latest.pkl"
                s3_client.upload_file(model_path, models_bucket, s3_latest_key)
                
                s3_path = f"s3://{models_bucket}/{s3_key}"
                mlflow.log_param("s3_model_path", s3_path)
                logger.info(f"Model uploaded to {s3_path}")
            except Exception as e:
                logger.error(f"Failed to upload model to S3: {e}")
        
        logger.info("Model training completed successfully!")
        
        return {
            "status": "success",
            "num_students": len(students_df),
            "num_career_paths": len(career_paths_df),
            "coverage": coverage,
            "diversity": diversity
        }


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Train career recommendation model")
    parser.add_argument("--n-clusters", type=int, default=10, help="Number of clusters for K-means")
    parser.add_argument("--experiment-name", type=str, default="career_recommendation", help="MLflow experiment name")
    
    args = parser.parse_args()
    
    # Run training
    result = asyncio.run(train_recommendation_model(args.n_clusters, args.experiment_name))
    
    logger.info(f"Training completed: {result}")


if __name__ == "__main__":
    main()

