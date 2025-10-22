"""
Tests for salary prediction model and service.
"""

import pytest
import numpy as np
import pandas as pd
import tempfile
import os
import sys

# Add ml-services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ml-services'))

from models.salary_predictor import SalaryPredictor


class TestSalaryPredictor:
    """Test suite for SalaryPredictor class"""
    
    @pytest.fixture
    def sample_training_data(self):
        """Create synthetic training data for testing"""
        np.random.seed(42)
        n_samples = 100
        
        # Generate features
        data = {
            'cgpa': np.random.uniform(6.0, 9.5, n_samples),
            'skill_count': np.random.randint(3, 15, n_samples),
            'avg_skill_proficiency': np.random.uniform(3, 5, n_samples),
            'certification_count': np.random.randint(0, 5, n_samples),
            'project_count': np.random.randint(1, 8, n_samples),
            'career_readiness_score': np.random.randint(40, 95, n_samples),
            'college_tier_encoded': np.random.randint(1, 4, n_samples)
        }
        
        X = pd.DataFrame(data)
        
        # Generate target (salary) based on features with some noise
        y = (
            2.0 +  # Base salary
            0.5 * X['cgpa'] +
            0.1 * X['skill_count'] +
            0.2 * X['avg_skill_proficiency'] +
            0.15 * X['certification_count'] +
            0.1 * X['project_count'] +
            0.02 * X['career_readiness_score'] +
            0.3 * X['college_tier_encoded'] +
            np.random.normal(0, 0.5, n_samples)  # noise
        )
        
        return X, y
    
    def test_predictor_initialization(self):
        """Test that predictor initializes correctly"""
        predictor = SalaryPredictor(n_estimators=50, max_depth=5, random_state=42)
        
        assert predictor.n_estimators == 50
        assert predictor.max_depth == 5
        assert predictor.random_state == 42
        assert not predictor.trained
        assert predictor.model is not None
    
    def test_model_training(self, sample_training_data):
        """Test that model trains successfully and returns metrics"""
        X, y = sample_training_data
        
        predictor = SalaryPredictor(n_estimators=50, max_depth=5, random_state=42)
        metrics = predictor.train(X, y)
        
        # Check that training succeeded
        assert predictor.trained
        assert predictor.feature_names == list(X.columns)
        
        # Check that metrics are returned
        assert 'mae' in metrics
        assert 'r2_score' in metrics
        assert 'rmse' in metrics
        
        # Check that metrics are reasonable (not NaN or infinite)
        assert not np.isnan(metrics['mae'])
        assert not np.isnan(metrics['r2_score'])
        assert not np.isinf(metrics['mae'])
        
        # MAE should be positive
        assert metrics['mae'] >= 0
        
        # R² should be reasonable for synthetic data (> 0)
        assert metrics['r2_score'] > 0
    
    def test_model_prediction(self, sample_training_data):
        """Test that model makes predictions after training"""
        X_train, y_train = sample_training_data
        
        predictor = SalaryPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Create test data
        X_test = X_train.iloc[:10]
        
        # Make predictions
        predictions = predictor.predict(X_test)
        
        # Check predictions
        assert len(predictions) == 10
        assert all(predictions > 0)  # Salaries should be positive
        assert all(predictions < 100)  # Salaries should be reasonable (< 100 LPA)
    
    def test_prediction_with_confidence(self, sample_training_data):
        """Test that model provides confidence intervals"""
        X_train, y_train = sample_training_data
        
        predictor = SalaryPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        X_test = X_train.iloc[:10]
        
        # Get predictions with confidence
        mean_pred, lower, upper = predictor.predict_with_confidence(X_test, confidence=0.95)
        
        # Check outputs
        assert len(mean_pred) == 10
        assert len(lower) == 10
        assert len(upper) == 10
        
        # Check that intervals make sense
        assert all(lower < mean_pred)
        assert all(upper > mean_pred)
        assert all(upper > lower)
    
    def test_feature_importance(self, sample_training_data):
        """Test that feature importance extraction works"""
        X_train, y_train = sample_training_data
        
        predictor = SalaryPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Get top features
        top_features = predictor.get_feature_importance(top_k=5)
        
        # Check that we get exactly 5 features
        assert len(top_features) == 5
        
        # Check format
        for feature, importance in top_features:
            assert isinstance(feature, str)
            assert isinstance(importance, (float, np.floating))
            assert importance >= 0
            assert importance <= 1
        
        # Check that importances are sorted descending
        importances = [imp for _, imp in top_features]
        assert importances == sorted(importances, reverse=True)
    
    def test_model_save_and_load(self, sample_training_data, tmp_path):
        """Test that model can be saved and loaded"""
        X_train, y_train = sample_training_data
        
        # Train model
        predictor1 = SalaryPredictor(random_state=42)
        predictor1.train(X_train, y_train)
        
        # Save model
        model_path = tmp_path / "test_salary_model.pkl"
        predictor1.save_model(str(model_path))
        
        # Check that file was created
        assert model_path.exists()
        
        # Load model
        predictor2 = SalaryPredictor()
        predictor2.load_model(str(model_path))
        
        # Check that model is trained
        assert predictor2.trained
        assert predictor2.feature_names == predictor1.feature_names
        
        # Check that predictions are the same
        X_test = X_train.iloc[:5]
        pred1 = predictor1.predict(X_test)
        pred2 = predictor2.predict(X_test)
        
        np.testing.assert_array_almost_equal(pred1, pred2)
    
    def test_prediction_without_training(self):
        """Test that prediction fails if model not trained"""
        predictor = SalaryPredictor()
        
        X_test = pd.DataFrame({
            'cgpa': [7.5],
            'skill_count': [10]
        })
        
        with pytest.raises(ValueError, match="not trained"):
            predictor.predict(X_test)
    
    def test_evaluate_model(self, sample_training_data):
        """Test model evaluation on test set"""
        X_train, y_train = sample_training_data
        
        # Split data
        split_idx = int(len(X_train) * 0.8)
        X_test = X_train.iloc[split_idx:]
        y_test = y_train.iloc[split_idx:]
        X_train = X_train.iloc[:split_idx]
        y_train = y_train.iloc[:split_idx]
        
        # Train model
        predictor = SalaryPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Evaluate
        eval_metrics = predictor.evaluate(X_test, y_test)
        
        # Check metrics
        assert 'mae' in eval_metrics
        assert 'r2_score' in eval_metrics
        assert 'rmse' in eval_metrics
        
        # Metrics should be reasonable
        assert eval_metrics['mae'] > 0
        assert not np.isnan(eval_metrics['r2_score'])
    
    def test_predict_with_missing_features(self, sample_training_data):
        """Test that prediction handles missing features gracefully"""
        X_train, y_train = sample_training_data
        
        predictor = SalaryPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Create test data with subset of features
        X_test = pd.DataFrame({
            'cgpa': [7.5],
            'skill_count': [10],
            'career_readiness_score': [75]
        })
        
        # This should raise an error or handle it gracefully
        # depending on implementation
        try:
            predictions = predictor.predict(X_test)
            # If it doesn't raise, predictions should still be valid
            assert len(predictions) > 0
        except (ValueError, KeyError):
            # Expected if model requires all features
            pass

