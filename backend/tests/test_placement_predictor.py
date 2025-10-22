"""
Tests for placement probability prediction model and service.
"""

import pytest
import numpy as np
import pandas as pd
import sys
import os

# Add ml-services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ml-services'))

from models.placement_predictor import PlacementPredictor


class TestPlacementPredictor:
    """Test suite for PlacementPredictor class"""
    
    @pytest.fixture
    def sample_training_data(self):
        """Create synthetic training data for testing"""
        np.random.seed(42)
        n_samples = 200
        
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
        
        # Generate target (placement) based on features
        # Higher CGPA, skills, etc. increase placement probability
        placement_score = (
            0.15 * X['cgpa'] +
            0.1 * X['skill_count'] +
            0.1 * X['avg_skill_proficiency'] +
            0.1 * X['certification_count'] +
            0.1 * X['project_count'] +
            0.02 * X['career_readiness_score'] +
            0.2 * X['college_tier_encoded'] +
            np.random.normal(0, 1, n_samples)
        )
        
        # Convert to binary (placed or not)
        y = (placement_score > placement_score.median()).astype(int)
        
        return X, y
    
    def test_predictor_initialization(self):
        """Test that predictor initializes correctly"""
        predictor = PlacementPredictor(max_iter=500, random_state=42)
        
        assert predictor.max_iter == 500
        assert predictor.random_state == 42
        assert not predictor.trained
        assert predictor.model is not None
    
    def test_model_training(self, sample_training_data):
        """Test that model trains successfully and returns metrics"""
        X, y = sample_training_data
        
        predictor = PlacementPredictor(max_iter=1000, random_state=42)
        metrics = predictor.train(X, y)
        
        # Check that training succeeded
        assert predictor.trained
        assert predictor.feature_names == list(X.columns)
        
        # Check that metrics are returned
        assert 'accuracy' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'roc_auc' in metrics
        
        # Check that metrics are in valid ranges
        assert 0 <= metrics['accuracy'] <= 1
        assert 0 <= metrics['precision'] <= 1
        assert 0 <= metrics['recall'] <= 1
        assert 0 <= metrics['roc_auc'] <= 1
    
    def test_model_prediction(self, sample_training_data):
        """Test that model makes binary predictions after training"""
        X_train, y_train = sample_training_data
        
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Create test data
        X_test = X_train.iloc[:10]
        
        # Make predictions
        predictions = predictor.predict(X_test)
        
        # Check predictions
        assert len(predictions) == 10
        assert all(pred in [0, 1] for pred in predictions)
    
    def test_probability_prediction(self, sample_training_data):
        """Test that model provides probability scores"""
        X_train, y_train = sample_training_data
        
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        X_test = X_train.iloc[:10]
        
        # Get probability predictions
        probabilities = predictor.predict_probability(X_test)
        
        # Check outputs
        assert len(probabilities) == 10
        assert all(0 <= prob <= 1 for prob in probabilities)
    
    def test_prediction_with_confidence(self, sample_training_data):
        """Test that model provides confidence scores"""
        X_train, y_train = sample_training_data
        
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        X_test = X_train.iloc[:10]
        
        # Get predictions with confidence
        probabilities, confidences = predictor.predict_with_confidence(X_test)
        
        # Check outputs
        assert len(probabilities) == 10
        assert len(confidences) == 10
        
        # Check ranges
        assert all(0 <= prob <= 1 for prob in probabilities)
        assert all(0 <= conf <= 1 for conf in confidences)
    
    def test_feature_coefficients(self, sample_training_data):
        """Test that feature coefficient extraction works"""
        X_train, y_train = sample_training_data
        
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Get coefficients
        coefficients = predictor.get_feature_coefficients(top_k=5)
        
        # Check structure
        assert 'positive_factors' in coefficients
        assert 'negative_factors' in coefficients
        assert 'top_features' in coefficients
        
        # Check that we get features
        assert len(coefficients['top_features']) <= 5
        
        # Check format
        for feature, coef in coefficients['top_features']:
            assert isinstance(feature, str)
            assert isinstance(coef, (float, np.floating))
    
    def test_model_save_and_load(self, sample_training_data, tmp_path):
        """Test that model can be saved and loaded"""
        X_train, y_train = sample_training_data
        
        # Train model
        predictor1 = PlacementPredictor(random_state=42)
        predictor1.train(X_train, y_train)
        
        # Save model
        model_path = tmp_path / "test_placement_model.pkl"
        predictor1.save_model(str(model_path))
        
        # Check that file was created
        assert model_path.exists()
        
        # Load model
        predictor2 = PlacementPredictor()
        predictor2.load_model(str(model_path))
        
        # Check that model is trained
        assert predictor2.trained
        assert predictor2.feature_names == predictor1.feature_names
        
        # Check that predictions are the same
        X_test = X_train.iloc[:5]
        pred1 = predictor1.predict(X_test)
        pred2 = predictor2.predict(X_test)
        
        np.testing.assert_array_equal(pred1, pred2)
    
    def test_prediction_without_training(self):
        """Test that prediction fails if model not trained"""
        predictor = PlacementPredictor()
        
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
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        # Evaluate
        eval_metrics = predictor.evaluate(X_test, y_test)
        
        # Check metrics
        assert 'accuracy' in eval_metrics
        assert 'precision' in eval_metrics
        assert 'recall' in eval_metrics
        assert 'roc_auc' in eval_metrics
        
        # Metrics should be in valid ranges
        assert 0 <= eval_metrics['accuracy'] <= 1
    
    def test_threshold_adjustment(self, sample_training_data):
        """Test that probability threshold can be adjusted"""
        X_train, y_train = sample_training_data
        
        predictor = PlacementPredictor(random_state=42)
        predictor.train(X_train, y_train)
        
        X_test = X_train.iloc[:10]
        
        # Get predictions with default threshold (0.5)
        pred_default = predictor.predict(X_test)
        
        # Change threshold
        predictor.probability_threshold = 0.7
        pred_high = predictor.predict(X_test)
        
        # With higher threshold, should have fewer positive predictions
        assert sum(pred_high) <= sum(pred_default)
    
    def test_class_balance_handling(self):
        """Test that model handles imbalanced classes"""
        np.random.seed(42)
        
        # Create imbalanced dataset (90% class 0, 10% class 1)
        n_samples = 200
        X = pd.DataFrame({
            'cgpa': np.random.uniform(6.0, 9.5, n_samples),
            'skill_count': np.random.randint(3, 15, n_samples),
            'career_readiness_score': np.random.randint(40, 95, n_samples)
        })
        
        y = np.zeros(n_samples, dtype=int)
        y[:20] = 1  # Only 10% positive class
        
        # Train with class balancing
        predictor = PlacementPredictor(
            random_state=42,
            class_weight='balanced'
        )
        metrics = predictor.train(X, y)
        
        # Should still train successfully
        assert predictor.trained
        assert 0 <= metrics['accuracy'] <= 1

