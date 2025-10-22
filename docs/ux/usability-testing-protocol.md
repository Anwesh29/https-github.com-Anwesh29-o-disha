# Usability Testing Protocol

## Testing Objectives

1. **Validate user flows** - Registration, job application, analytics viewing
2. **Identify usability issues** - Confusing UI, unclear labels, navigation problems
3. **Gather feedback on features** - CRS, recommendations, matching, interview bot
4. **Assess accessibility** - Keyboard navigation, screen reader compatibility
5. **Measure task completion rates and time-on-task**

---

## Participant Recruitment

### Target Participants (5-8 users)

| User Type | Count | Criteria |
|-----------|-------|----------|
| **Students** | 2 | 3rd/4th year engineering students from BPUT colleges, actively looking for jobs/internships |
| **Employer** | 1 | HR/recruiter from IT company with campus recruitment experience |
| **Placement Officer** | 1 | From BPUT affiliated college, manages college placements |
| **Developer** | 1 | Frontend development experience for technical feedback |

### Compensation

₹500 gift card or course voucher per participant

---

## Testing Environment

### Setup

- Laptop with demo database populated
- Stable internet connection
- Screen recording software (OBS, Loom)
- Location: In-person (preferred) or remote (Zoom, Google Meet)
- Duration: 45-60 minutes per session

### Materials

- Task list
- Consent form
- Feedback questionnaire
- System Usability Scale (SUS) survey

---

## Test Scenarios

### Student Tasks

1. Register and complete profile (add skills, certifications, projects)
2. View Career Readiness Score and understand breakdown
3. Explore career recommendations and view learning roadmap
4. Browse jobs and apply to a matching job
5. Practice mock interview and view feedback
6. Track application status

### Employer Tasks

1. Register and complete company profile
2. Post a new job (test AI skill extraction)
3. View candidate applications ranked by match score
4. Understand match score explanation
5. Shortlist candidates using drag-and-drop
6. Use semantic search to find candidates

### University Admin Tasks

1. Login and view analytics dashboard
2. Compare department performance
3. Identify at-risk students
4. View intervention recommendations
5. Generate and download PDF report

---

## Testing Methodology

### Think-Aloud Protocol

- Ask participants to verbalize thoughts while completing tasks
- Note where users hesitate, get confused, or make errors
- Probing questions:
  - "What do you expect to happen?"
  - "Why did you click that?"
  - "What does this mean to you?"

### Observation

- Observe natural behavior without leading
- Don't guide users unless completely stuck
- Record screen and audio for later analysis

### No Leading

- Avoid providing hints or solutions
- Observe how users naturally navigate the interface
- Intervene only if participant is completely stuck

---

## Metrics to Track

| Metric | Target | Description |
|--------|--------|-------------|
| **Task Completion Rate** | >80% | % of tasks completed successfully |
| **Time on Task** | Within expected range | How long each task takes |
| **Error Rate** | <3 per task | Number of errors or wrong clicks per task |
| **Satisfaction** | 4-5 (out of 5) | Post-task rating |
| **System Usability Scale (SUS)** | >68 | 10-question standardized survey (68 = "good" usability) |

---

## Data Collection

### During Session

- Observation notes
- Screen recording
- Think-aloud transcripts

### After Session

- Feedback questionnaire
- SUS survey
- Feature ratings (1-5 scale)

### Questions to Ask

1. What did you like most?
2. What was most confusing?
3. What features would you use most?
4. What would you change?
5. Would you recommend this to peers?

---

## Analysis & Reporting

### Identify Patterns

- Issues reported by **3+ participants** are high priority
- Categorize issues by severity

### Issue Categories

| Category | Description | Action |
|----------|-------------|--------|
| **Critical** | Blocks task completion | Fix immediately |
| **High** | Causes frustration | Fix before launch |
| **Medium** | Minor inconvenience | Fix in iteration |
| **Low** | Nice-to-have | Future enhancement |

### Prioritization

**Priority = Impact × Severity**

- **Impact:** How many users are affected?
- **Severity:** How bad is the issue?

### Report Structure

1. Executive summary
2. Key findings
3. Prioritized issue list
4. Recommended fixes
5. User quotes
6. Video highlights

---

## Iteration

### Fix Critical Issues

- Blocking bugs
- Major usability problems

### Implement High-Priority Improvements

- Confusing labels
- Unclear navigation
- Missing features

### Retest

- Conduct follow-up sessions with 2-3 users
- Validate that fixes address the issues

### Continuous Improvement

- Repeat testing quarterly or after major feature releases
- Build testing into the development cycle

---

## Success Criteria

| Criterion | Target | Measurement |
|-----------|--------|-------------|
| **Task Completion Rate** | >80% | % of critical tasks completed successfully |
| **Average Time on Task** | Within expected range | e.g., job application <5 minutes |
| **SUS Score** | >68 | "Good" usability (target >80 for "excellent") |
| **Accessibility** | 0 critical violations | axe-core scan |
| **Recommendation Rate** | >70% | % of participants who would recommend to peers |

---

## Sample Test Script

### Introduction (5 minutes)

"Thank you for participating in this usability test. We're testing the O-Disha platform to make it better for users like you. There are no right or wrong answers - we're testing the product, not you. Please think aloud as you complete the tasks and let me know if anything is confusing."

### Task 1: Student Registration (10 minutes)

"Imagine you're a student looking for job opportunities. Register for the platform and complete your profile with your skills and projects."

**Observations:**
- Did they find the registration form easily?
- Were any fields confusing?
- How long did it take?

### Task 2: Browse and Apply to a Job (10 minutes)

"Find a job that matches your skills and apply to it."

**Observations:**
- Could they find relevant jobs?
- Did they understand match scores?
- Was the application process clear?

### Debrief (10 minutes)

"What did you think overall? What would you change? Would you use this platform?"

---

## Tools & Resources

- **Screen Recording:** OBS Studio, Loom
- **Video Conferencing:** Zoom, Google Meet
- **Survey Tool:** Google Forms, Typeform
- **Analysis:** Excel, Notion
- **Consent Form:** GDPR-compliant template

---

This protocol provides a structured approach to usability testing for identifying and fixing UX issues before launch.

