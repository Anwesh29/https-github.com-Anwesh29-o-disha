"""
Verification script to test loading and predicting from MLflow Model Registry.

This script demonstrates how to:
1. Load a registered model from MLflow registry
2. Make predictions using the loaded model
3. Verify that the model works correctly
"""

import mlflow
import mlflow.pyfunc
import pandas as pd
import logging
import sys
import os

# Add parent directories to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from config import settings


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_load_from_registry():
    """Test loading model from MLflow registry"""
    logger.info("Testing MLflow model registry integration...")
    
    # Set MLflow tracking URI
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    logger.info(f"MLflow tracking URI: {settings.MLFLOW_TRACKING_URI}")
    
    try:
        # Load the production model from registry
        logger.info("Loading CareerRecommender from MLflow registry (Production stage)...")
        model_uri = "models:/CareerRecommender/Production"
        model = mlflow.pyfunc.load_model(model_uri)
        logger.info("✓ Model loaded successfully from registry")
        
        return model
        
    except Exception as e:
        logger.error(f"✗ Failed to load model from registry: {e}")
        logger.info("Trying to load latest version instead...")
        
        try:
            # Try loading by version
            model_uri = "models:/CareerRecommender/latest"
            model = mlflow.pyfunc.load_model(model_uri)
            logger.info("✓ Model loaded successfully (latest version)")
            return model
            
        except Exception as e2:
            logger.error(f"✗ Failed to load latest version: {e2}")
            logger.info("\nTroubleshooting tips:")
            logger.info("1. Ensure you've run train_recommender.py to register the model")
            logger.info("2. Check MLflow UI to verify model registration")
            logger.info("3. Verify MLflow tracking URI is correct")
            return None


def test_prediction(model):
    """Test making predictions with the loaded model"""
    if model is None:
        logger.error("Cannot test predictions without a loaded model")
        return False
    
    logger.info("\nTesting model prediction...")
    
    try:
        # Create sample input data
        sample_student_data = {
            'student_id': 'STU001',
            'name': 'Test Student',
            'email': 'test@example.com',
            'branch': 'Computer Science',
            'cgpa': 8.5,
            'skills_list': 'Python,Machine Learning,Data Analysis',
            'certifications': ['AWS Certified'],
            'projects_count': 3,
            'internships_count': 1
        }
        
        # Create sample career paths DataFrame
        sample_career_paths = pd.DataFrame([
            {
                'career_path_id': 'CP001',
                'name': 'Data Scientist',
                'description': 'Analyze data and build models',
                'required_skills': ['Python', 'Machine Learning'],
                'preferred_skills': ['Data Analysis', 'Statistics'],
                'min_cgpa': 7.0,
                'relevant_branches': ['Computer Science', 'Information Technology']
            },
            {
                'career_path_id': 'CP002',
                'name': 'Software Engineer',
                'description': 'Design and develop software',
                'required_skills': ['Python', 'Java'],
                'preferred_skills': ['AWS', 'Docker'],
                'min_cgpa': 7.5,
                'relevant_branches': ['Computer Science', 'Electronics']
            },
            {
                'career_path_id': 'CP003',
                'name': 'Machine Learning Engineer',
                'description': 'Build and deploy ML models',
                'required_skills': ['Python', 'Machine Learning'],
                'preferred_skills': ['TensorFlow', 'AWS'],
                'min_cgpa': 8.0,
                'relevant_branches': ['Computer Science', 'Mathematics']
            }
        ])
        
        # Prepare input for prediction
        model_input = {
            'student_id': sample_student_data['student_id'],
            'student_data': sample_student_data,
            'career_paths_df': sample_career_paths,
            'top_k': 3
        }
        
        logger.info("Making prediction...")
        predictions = model.predict(model_input)
        
        logger.info("✓ Prediction successful!")
        logger.info(f"\nRecommendations for {sample_student_data['name']}:")
        logger.info("-" * 80)
        
        if isinstance(predictions, list):
            for rec in predictions:
                logger.info(f"\n{rec['rank']}. {rec['name']} (ID: {rec['career_path_id']})")
                logger.info(f"   Match Score: {rec['match_score']}%")
                if rec.get('explanation'):
                    exp = rec['explanation']
                    logger.info(f"   Skill Match: {exp.get('skill_match', 0):.1f}%")
                    if exp.get('matching_skills'):
                        logger.info(f"   Matching Skills: {', '.join(exp['matching_skills'])}")
        else:
            logger.info(f"Predictions type: {type(predictions)}")
            logger.info(f"Predictions: {predictions}")
        
        logger.info("-" * 80)
        return True
        
    except Exception as e:
        logger.error(f"✗ Prediction failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_load_from_run():
    """Test loading model directly from a run"""
    logger.info("\nTesting direct load from MLflow run...")
    
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    
    try:
        # Get the latest run from the career_recommendation experiment
        client = mlflow.tracking.MlflowClient()
        experiment = client.get_experiment_by_name("career_recommendation")
        
        if experiment is None:
            logger.warning("Experiment 'career_recommendation' not found")
            return None
        
        runs = client.search_runs(
            experiment_ids=[experiment.experiment_id],
            order_by=["start_time DESC"],
            max_results=1
        )
        
        if not runs:
            logger.warning("No runs found in experiment")
            return None
        
        latest_run = runs[0]
        run_id = latest_run.info.run_id
        
        logger.info(f"Loading model from run: {run_id}")
        model_uri = f"runs:/{run_id}/model"
        model = mlflow.pyfunc.load_model(model_uri)
        logger.info("✓ Model loaded successfully from run")
        
        return model
        
    except Exception as e:
        logger.error(f"✗ Failed to load model from run: {e}")
        return None


def main():
    """Main verification function"""
    logger.info("=" * 80)
    logger.info("MLflow Model Registry Verification")
    logger.info("=" * 80)
    
    # Test 1: Load from registry
    model = test_load_from_registry()
    
    # Test 2: If registry load failed, try loading from latest run
    if model is None:
        logger.info("\nAttempting to load from latest run instead...")
        model = test_load_from_run()
    
    # Test 3: Make prediction
    if model is not None:
        success = test_prediction(model)
        
        if success:
            logger.info("\n" + "=" * 80)
            logger.info("✓ ALL TESTS PASSED")
            logger.info("=" * 80)
            logger.info("\nThe model is correctly logged and can be loaded from MLflow.")
            logger.info("You can now use it in production with:")
            logger.info("  model = mlflow.pyfunc.load_model('models:/CareerRecommender/Production')")
        else:
            logger.error("\n" + "=" * 80)
            logger.error("✗ PREDICTION TEST FAILED")
            logger.error("=" * 80)
    else:
        logger.error("\n" + "=" * 80)
        logger.error("✗ MODEL LOADING FAILED")
        logger.error("=" * 80)
        logger.info("\nPlease run train_recommender.py first to train and register the model.")


if __name__ == "__main__":
    main()


