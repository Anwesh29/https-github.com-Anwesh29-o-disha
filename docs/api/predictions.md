# Predictive Analytics API Documentation

## Overview

The Predictive Analytics system provides forward-looking insights into student placement outcomes using machine learning models. It predicts:

1. **Expected Salary** - Predicted annual package with confidence intervals
2. **Placement Probability** - Likelihood of getting placed with actionable recommendations

Base URL: `http://localhost:8000/api/predictions`

**Authentication:** Required for all endpoints (Student only)

## ML Models

### Salary Prediction Model

- **Algorithm:** Random Forest Regressor (100 trees)
- **Features:** Skills count, CGPA, branch, college tier, certifications, projects, CRS
- **Output:** Predicted annual salary in LPA with 95% confidence interval
- **Accuracy:** R² > 0.65 on test data (explains 65%+ of variance)
- **Training Data:** 500+ historical placement records

### Placement Probability Model

- **Algorithm:** Logistic Regression with balanced class weights
- **Features:** Same as salary model
- **Output:** Probability of placement (0-1) with confidence score
- **Accuracy:** 75%+ accuracy, ROC-AUC > 0.80
- **Training Data:** Historical placement outcomes (placed + not placed students)

## Endpoints

### POST /api/predictions/salary

Predict expected salary for the authenticated student based on their current profile.

**Authentication:** Required (Student)

**Request Body:**
```json
{
  "include_confidence": true
}
```

**Response (200 OK):**
```json
{
  "predicted_salary": 5.2,
  "confidence_lower": 4.5,
  "confidence_upper": 5.9,
  "confidence_interval": "4.5-5.9 LPA",
  "factors": {
    "cgpa": 7.8,
    "skill_count": 10,
    "career_readiness_score": 75,
    "certification_count": 2,
    "project_count": 3
  },
  "top_influencing_features": [
    {"feature": "career_readiness_score", "importance": 0.25},
    {"feature": "skill_count", "importance": 0.20},
    {"feature": "cgpa", "importance": 0.15}
  ],
  "generated_at": "2025-10-20T10:30:00"
}
```

**Caching:** Results cached for 1 hour, invalidated on profile updates

**Use Case:** Student views dashboard → Sees expected salary range → Understands market value

---

### POST /api/predictions/placement-probability

Predict probability of getting placed for the authenticated student.

**Authentication:** Required (Student)

**Request Body:** `{}` (empty or minimal)

**Response (200 OK):**
```json
{
  "placement_probability": 0.73,
  "placement_percentage": 73,
  "confidence": 0.46,
  "prediction": "Likely",
  "factors": {
    "cgpa": 7.8,
    "skill_count": 10,
    "career_readiness_score": 75,
    "certification_count": 2,
    "project_count": 3
  },
  "top_positive_factors": [
    "High career readiness score (75)",
    "Good CGPA (7.8)",
    "Strong skill set (10 skills)"
  ],
  "top_negative_factors": [
    "Limited projects (3)",
    "Few certifications (2)"
  ],
  "recommendations": [
    "Add 1-2 more projects to increase probability by 10-15%",
    "Complete 1-2 certifications to boost chances"
  ],
  "generated_at": "2025-10-20T10:30:00"
}
```

**Prediction Categories:**
- **Likely:** Probability ≥ 70% - Strong profile, continue efforts
- **Uncertain:** 50-70% - Moderate profile, focus on recommendations
- **Unlikely:** < 50% - Significant gaps, urgent action needed

**Caching:** Results cached for 1 hour

**Use Case:** Student assesses readiness → Gets actionable recommendations → Improves profile

---

### POST /api/predictions/salary/what-if

Perform what-if analysis on salary prediction. Shows marginal impact of adding specific skills.

**Authentication:** Required (Student)

**Request Body:**
```json
{
  "skill_additions": ["Docker", "AWS", "Kubernetes"]
}
```

**Validation:**
- `skill_additions`: 1-10 skills required

**Response (200 OK):**
```json
{
  "base_salary": 4.5,
  "predicted_salary": 5.8,
  "salary_increase": 1.3,
  "percentage_increase": 28.9,
  "skills_added": ["Docker", "AWS", "Kubernetes"],
  "recommendation": "Adding these skills could significantly boost your salary by ₹1.3 LPA (29%)",
  "generated_at": "2025-10-20T10:30:00"
}
```

**Not Cached:** Dynamic scenario analysis (no caching)

**Use Case:** Student explores skill options → Sees impact → Makes data-driven learning decisions

---

## Understanding Predictions

### Confidence Intervals

95% confidence interval means: **"We are 95% confident the actual salary will fall within this range"**

- **Wider intervals** = More uncertainty (less historical data or high variance)
- **Narrower intervals** = More certainty (consistent patterns in data)

**Example:** Predicted salary of ₹5.2 LPA with interval ₹4.5-5.9 LPA means:
- Most likely outcome: ₹5.2 LPA
- Best case (within 95%): ₹5.9 LPA
- Worst case (within 95%): ₹4.5 LPA

### Placement Probability Interpretation

| Probability | Meaning | Action Required |
|------------|---------|----------------|
| 70-100% | **Likely** | Strong profile, maintain momentum |
| 50-70% | **Uncertain** | Moderate profile, focus on recommendations |
| 0-50% | **Unlikely** | Significant gaps, urgent improvement needed |

**Confidence Score:**
- Measures how certain the model is about the prediction
- Based on distance from decision boundary (0.5)
- High confidence (>0.7) = Model is very certain
- Low confidence (<0.5) = Prediction is less reliable

### What-If Analysis

Shows **marginal impact** of adding specific skills to your profile.

**Example:**
- Current profile: 8 skills → ₹4.5 LPA predicted
- Add Docker, AWS, Kubernetes → 11 skills → ₹5.8 LPA predicted
- **Marginal impact:** +₹1.3 LPA (+29%)

**Use Cases:**
1. **Skill Prioritization:** Which skills add most value?
2. **Learning ROI:** Is this certification worth the time investment?
3. **Career Planning:** What skills to focus on for salary goals?

**Limitations:**
- Based on historical correlation (not causation)
- Assumes skills are properly utilized/demonstrated
- Market conditions may vary

---

## Model Updates & Versioning

### Retraining Schedule
- **Frequency:** Monthly or when new placement data available
- **Data Source:** Updated `placement_outcomes` table with actual results
- **Versioning:** MLflow tracks all model versions

### Model Monitoring
- Predictions logged for analysis
- Model performance tracked in MLflow
- A/B testing for model improvements

### Production Model
- Served from MLflow registry (Production stage)
- Loaded from S3 on backend startup
- Cached in memory for fast inference (<50ms)

---

## Error Handling

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```
**Fix:** Include valid JWT token in Authorization header

### 503 Service Unavailable
```json
{
  "detail": "Salary prediction service error: Model not available"
}
```
**Cause:** Models not loaded or S3/MLflow unavailable  
**Fix:** Wait for models to load or contact admin

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "skill_additions"],
      "msg": "ensure this value has at least 1 items",
      "type": "value_error"
    }
  ]
}
```
**Fix:** Ensure request body matches schema requirements

---

## Usage Examples

### cURL Examples

**Salary Prediction:**
```bash
curl -X POST "http://localhost:8000/api/predictions/salary" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"include_confidence": true}'
```

**Placement Probability:**
```bash
curl -X POST "http://localhost:8000/api/predictions/placement-probability" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**What-If Analysis:**
```bash
curl -X POST "http://localhost:8000/api/predictions/salary/what-if" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"skill_additions": ["Docker", "AWS"]}'
```

### JavaScript/TypeScript Example

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

// Get salary prediction
const salaryPrediction = await api.post('/api/predictions/salary', {
  include_confidence: true
});
console.log(`Predicted Salary: ₹${salaryPrediction.data.predicted_salary} LPA`);

// Get placement probability
const placementProb = await api.post('/api/predictions/placement-probability');
console.log(`Placement Probability: ${placementProb.data.placement_percentage}%`);

// What-if analysis
const whatIf = await api.post('/api/predictions/salary/what-if', {
  skill_additions: ['Docker', 'AWS', 'Kubernetes']
});
console.log(`Salary increase: +₹${whatIf.data.salary_increase} LPA`);
```

---

## Limitations & Disclaimers

1. **Historical Data Based:** Predictions based on past placements, not guarantees
2. **Market Dynamics:** Job market conditions change; model updated monthly
3. **Individual Variation:** Actual outcomes depend on interview performance, market timing, etc.
4. **Guidance Only:** Use as guidance for career planning, not absolute truth
5. **Profile Quality:** Prediction quality depends on profile completeness and accuracy

---

## Best Practices

1. **Complete Profile:** Ensure all skills, projects, certifications are updated
2. **Regular Checks:** Review predictions monthly to track progress
3. **Act on Recommendations:** Follow placement probability recommendations
4. **Use What-If:** Explore multiple skill scenarios before committing to learning
5. **Combine Insights:** Use with CRS, skill gaps, and learning roadmaps for holistic view

---

## Support

For issues or questions:
- Check MLflow UI for model status: http://localhost:5000
- Verify predictions in logs: `backend/logs/predictions.log`
- Contact: support@o-disha.com

