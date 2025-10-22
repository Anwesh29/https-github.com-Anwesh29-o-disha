"""
Configuration file for ML services.
"""

import os
import sys

# Add backend to path for accessing backend settings
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from config import settings as backend_settings


class MLConfig:
    """ML-specific configuration"""
    
    # Import backend settings
    BACKEND_SETTINGS = backend_settings
    
    # ML paths
    MODEL_SAVE_PATH = "models/"
    DATA_PATH = "data/"
    NOTEBOOK_PATH = "notebooks/"
    
    # Model hyperparameters
    DEFAULT_N_CLUSTERS = 10
    DEFAULT_CF_NEIGHBORS = 20
    
    # Ensemble weights
    CONTENT_WEIGHT = 0.5
    CLUSTER_WEIGHT = 0.3
    COLLABORATIVE_WEIGHT = 0.2
    
    # Random state for reproducibility
    RANDOM_STATE = 42


# Export singleton
ml_config = MLConfig()

