"""
Utility functions for evaluating recommendation models.
"""

import numpy as np
import pandas as pd
from typing import List, Dict


def calculate_coverage(recommendations: List[List[str]], all_items: List[str]) -> float:
    """
    Calculate coverage - percentage of all items recommended at least once.
    
    Args:
        recommendations: List of recommendation lists (one per user)
        all_items: List of all available items
        
    Returns:
        Coverage score (0-1)
    """
    recommended_items = set()
    for rec_list in recommendations:
        recommended_items.update(rec_list)
    
    coverage = len(recommended_items) / len(all_items) if all_items else 0
    return coverage


def calculate_diversity(recommendations: List[List[str]], item_features: pd.DataFrame = None) -> float:
    """
    Calculate diversity - average pairwise dissimilarity between recommended items.
    
    Args:
        recommendations: List of recommendation lists (one per user)
        item_features: Optional DataFrame with item features for similarity calculation
        
    Returns:
        Diversity score (0-1)
    """
    if not recommendations:
        return 0.0
    
    # Simple diversity: count unique items across all recommendations
    all_recommended = []
    for rec_list in recommendations:
        all_recommended.extend(rec_list)
    
    if not all_recommended:
        return 0.0
    
    unique_items = len(set(all_recommended))
    total_items = len(all_recommended)
    
    diversity = unique_items / total_items if total_items > 0 else 0
    return diversity


def calculate_personalization(recommendations: List[List[str]]) -> float:
    """
    Calculate personalization - how different recommendations are across users.
    
    Args:
        recommendations: List of recommendation lists (one per user)
        
    Returns:
        Personalization score (0-1)
    """
    if len(recommendations) < 2:
        return 0.0
    
    # Calculate pairwise Jaccard similarity
    similarities = []
    for i in range(len(recommendations)):
        for j in range(i + 1, len(recommendations)):
            set_i = set(recommendations[i])
            set_j = set(recommendations[j])
            
            if not set_i or not set_j:
                continue
            
            intersection = len(set_i & set_j)
            union = len(set_i | set_j)
            
            similarity = intersection / union if union > 0 else 0
            similarities.append(similarity)
    
    # Personalization is 1 - average similarity
    avg_similarity = np.mean(similarities) if similarities else 0
    personalization = 1 - avg_similarity
    
    return personalization


def calculate_precision_at_k(recommended: List[str], relevant: List[str], k: int) -> float:
    """
    Calculate precision@k.
    
    Args:
        recommended: List of recommended items
        relevant: List of relevant items (ground truth)
        k: Number of top recommendations to consider
        
    Returns:
        Precision@k score (0-1)
    """
    if k == 0:
        return 0.0
    
    recommended_at_k = recommended[:k]
    relevant_set = set(relevant)
    
    relevant_count = sum(1 for item in recommended_at_k if item in relevant_set)
    precision = relevant_count / k
    
    return precision


def calculate_recommendation_metrics(
    all_recommendations: List[List[str]],
    all_items: List[str],
    item_features: pd.DataFrame = None
) -> Dict[str, float]:
    """
    Calculate all recommendation metrics.
    
    Args:
        all_recommendations: List of recommendation lists (one per user)
        all_items: List of all available items
        item_features: Optional DataFrame with item features
        
    Returns:
        Dictionary with all metrics
    """
    metrics = {
        'coverage': calculate_coverage(all_recommendations, all_items),
        'diversity': calculate_diversity(all_recommendations, item_features),
        'personalization': calculate_personalization(all_recommendations)
    }
    
    return metrics

