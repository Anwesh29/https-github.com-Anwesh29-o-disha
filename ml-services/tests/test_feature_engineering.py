"""
Tests for FeatureEngineer.
"""

import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipelines.feature_engineering import FeatureEngineer


@pytest.fixture
def sample_students_df():
    """Create sample DataFrame with student data"""
    return pd.DataFrame([
        {
            'student_id': 'student1',
            'cgpa': 8.5,
            'branch': 'CSE',
            'college_city': 'Mumbai',
            'skill_count': 5,
            'avg_skill_proficiency': 4.0,
            'verified_skill_count': 3,
            'certification_count': 2,
            'project_count': 3,
            'career_readiness_score': 75,
            'profile_completeness': 80,
            'has_github': True,
            'has_linkedin': True,
            'has_resume': True,
            'skills_list': 'Python,JavaScript,React'
        },
        {
            'student_id': 'student2',
            'cgpa': 7.0,
            'branch': 'IT',
            'college_city': 'Delhi',
            'skill_count': 3,
            'avg_skill_proficiency': 3.5,
            'verified_skill_count': 1,
            'certification_count': 1,
            'project_count': 2,
            'career_readiness_score': 60,
            'profile_completeness': 65,
            'has_github': False,
            'has_linkedin': True,
            'has_resume': False,
            'skills_list': 'Java,SQL'
        }
    ])


def test_fit_transform(sample_students_df):
    """Test fit_transform returns correct DataFrame"""
    feature_engineer = FeatureEngineer()
    result = feature_engineer.fit_transform(sample_students_df)
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2  # Same number of rows
    assert 'student_id' in result.columns
    assert feature_engineer.fitted is True
    assert len(feature_engineer.get_feature_names()) > 0
    
    # Check no NaN values
    assert not result.drop('student_id', axis=1).isna().any().any()


def test_transform_after_fit(sample_students_df):
    """Test transform works after fitting"""
    feature_engineer = FeatureEngineer()
    
    # Fit on sample data
    feature_engineer.fit_transform(sample_students_df)
    
    # Create new student data
    new_data = pd.DataFrame([{
        'student_id': 'student3',
        'cgpa': 8.0,
        'branch': 'CSE',
        'college_city': 'Mumbai',
        'skill_count': 4,
        'avg_skill_proficiency': 4.5,
        'verified_skill_count': 2,
        'certification_count': 1,
        'project_count': 2,
        'career_readiness_score': 70,
        'profile_completeness': 75,
        'has_github': True,
        'has_linkedin': True,
        'has_resume': True,
        'skills_list': 'Python,React'
    }])
    
    # Transform new data
    result = feature_engineer.transform(new_data)
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 1


def test_transform_before_fit_raises_error():
    """Test transform before fit raises error"""
    feature_engineer = FeatureEngineer()
    
    sample_data = pd.DataFrame([{
        'student_id': 'test',
        'cgpa': 8.0,
        'branch': 'CSE',
        'college_city': 'Mumbai',
        'skill_count': 5,
        'avg_skill_proficiency': 4.0,
        'verified_skill_count': 3,
        'certification_count': 2,
        'project_count': 3,
        'career_readiness_score': 75,
        'profile_completeness': 80,
        'has_github': True,
        'has_linkedin': True,
        'has_resume': True,
        'skills_list': 'Python'
    }])
    
    with pytest.raises(ValueError, match="must be fitted"):
        feature_engineer.transform(sample_data)


def test_get_feature_names(sample_students_df):
    """Test get_feature_names returns list of strings"""
    feature_engineer = FeatureEngineer()
    feature_engineer.fit_transform(sample_students_df)
    
    feature_names = feature_engineer.get_feature_names()
    
    assert isinstance(feature_names, list)
    assert len(feature_names) > 0
    assert all(isinstance(name, str) for name in feature_names)


def test_handles_missing_values():
    """Test that missing values are handled correctly"""
    data_with_missing = pd.DataFrame([{
        'student_id': 'test',
        'cgpa': None,  # Missing
        'branch': 'CSE',
        'college_city': None,  # Missing
        'skill_count': 0,
        'avg_skill_proficiency': 0,
        'verified_skill_count': 0,
        'certification_count': 0,
        'project_count': 0,
        'career_readiness_score': 0,
        'profile_completeness': 0,
        'has_github': False,
        'has_linkedin': False,
        'has_resume': False,
        'skills_list': ''  # Empty
    }])
    
    feature_engineer = FeatureEngineer()
    result = feature_engineer.fit_transform(data_with_missing)
    
    # Should not have any NaN values after transformation
    assert not result.drop('student_id', axis=1).isna().any().any()

