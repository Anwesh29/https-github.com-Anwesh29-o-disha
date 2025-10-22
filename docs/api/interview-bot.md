# Mock Interview Bot API Documentation

## Overview

The AI-powered Mock Interview Bot provides intelligent interview practice with GPT-4 question generation and response evaluation. This text-based MVP focuses on delivering high-quality feedback to help students improve their interview skills.

**Base URL:** `http://localhost:8000/api/interview-bot`

**Authentication:** Required for all endpoints (Student JWT token)

## System Features

### Question Generation
- **Hybrid Approach:** 70% curated question bank + 30% GPT-4 generated questions
- **200+ Curated Questions:** Pre-seeded questions across technical, HR, and behavioral categories
- **Intelligent Selection:** Questions matched to student profile, skills, and target role
- **Variety:** Rotation system prevents repetition

### Response Evaluation
- **GPT-4 Analysis:** Detailed evaluation with specific feedback
- **Multi-dimensional Scoring:** Completeness, accuracy, clarity, confidence (0-10 scale)
- **Actionable Feedback:** Specific strengths and improvements identified
- **Real-time Processing:** Typical evaluation time 2-5 seconds

### Performance Tracking
- **Session History:** Track all completed interviews
- **Trend Analysis:** Improving, stable, or declining performance
- **Component Scores:** Technical, communication, and confidence breakdowns
- **MongoDB Transcripts:** Full Q&A history for future analysis

## Interview Types

| Type | Description | Focus Areas |
|------|-------------|-------------|
| **Technical** | Software engineering questions | Coding, algorithms, system design, databases, web development |
| **HR** | Company fit and career questions | Behavioral, situational, career goals, motivation |
| **Behavioral** | Past experience and soft skills | Leadership, teamwork, problem-solving, communication |
| **Mixed** | Combination of all types | Comprehensive interview preparation |

## Difficulty Levels

- **Easy:** Foundational concepts, basic questions
- **Medium:** Intermediate complexity, practical scenarios
- **Hard:** Advanced topics, complex problem-solving

## API Endpoints

### POST /api/interview-bot/start-session

Start a new mock interview session.

**Authentication:** Required (Student)

**Request Body:**
```json
{
  "interview_type": "technical",
  "difficulty": "medium",
  "target_role": "Full Stack Developer",
  "question_count": 5
}
```

**Request Schema:**
- `interview_type` (required): `"technical" | "hr" | "behavioral" | "mixed"`
- `difficulty` (required): `"easy" | "medium" | "hard"`
- `target_role` (optional): String, max 255 characters
- `question_count` (optional): Integer, 3-15, default 5

**Response (200 OK):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "interview_type": "technical",
  "difficulty": "medium",
  "target_role": "Full Stack Developer",
  "first_question": {
    "question_id": "123e4567-e89b-12d3-a456-426614174000",
    "question_text": "Explain the difference between an array and a linked list. When would you use each?",
    "question_number": 1,
    "difficulty": "medium",
    "category": "coding",
    "source": "question_bank"
  },
  "total_questions": 5,
  "started_at": "2025-10-20T10:30:00Z"
}
```

**Side Effects:**
- Creates `InterviewSession` record in PostgreSQL
- Creates transcript document in MongoDB
- First question generated/selected
- Session status set to "in_progress"

**Use Case:** Student clicks "Start Interview" → Session created → First question displayed

---

### POST /api/interview-bot/process-response

Submit answer to current question and get evaluation + next question.

**Authentication:** Required (Student, must own session)

**Request Body:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "response_text": "Arrays store elements in contiguous memory with O(1) access time, but have fixed size. Linked lists use nodes with pointers, allowing dynamic size but requiring O(n) access time. Use arrays when you need fast random access and know the size beforehand. Use linked lists when you need frequent insertions/deletions and don't know the size in advance."
}
```

**Request Schema:**
- `session_id` (required): UUID string
- `question_id` (optional): UUID string
- `response_text` (required): String, minimum 10 characters

**Response (200 OK) - More Questions Remaining:**
```json
{
  "evaluation": {
    "score": 8.5,
    "feedback": "Excellent answer covering both data structures comprehensively. You correctly identified the key trade-offs between memory layout and access patterns.",
    "strengths": [
      "Clear explanation of memory layout differences",
      "Accurate time complexity analysis",
      "Practical use case examples provided"
    ],
    "improvements": [
      "Could mention cache locality advantages of arrays",
      "Consider discussing memory overhead of linked lists"
    ],
    "evaluated_at": "2025-10-20T10:35:00Z"
  },
  "next_question": {
    "question_id": "223e4567-e89b-12d3-a456-426614174001",
    "question_text": "Implement binary search algorithm and explain its time complexity.",
    "question_number": 2,
    "difficulty": "medium",
    "category": "coding",
    "source": "question_bank"
  },
  "session_complete": false,
  "questions_remaining": 3
}
```

**Response (200 OK) - Session Complete:**
```json
{
  "evaluation": {
    "score": 7.5,
    "feedback": "Good final answer. You demonstrated solid understanding throughout the interview.",
    "strengths": ["Consistent communication", "Technical accuracy"],
    "improvements": ["Add more specific examples"],
    "evaluated_at": "2025-10-20T10:50:00Z"
  },
  "next_question": null,
  "session_complete": true,
  "questions_remaining": 0
}
```

**Processing:**
1. Load session and verify ownership
2. Retrieve current question from MongoDB transcript
3. **GPT-4 Evaluation** (~2-5 seconds):
   - Analyze response completeness, accuracy, clarity
   - Generate specific feedback
   - Identify strengths and improvements
   - Assign score (0-10)
4. Append response to MongoDB transcript
5. If more questions needed:
   - Generate/select next question
   - Append to transcript
   - Return evaluation + next question
6. If session complete:
   - Calculate overall score (avg of all scores, 0-100)
   - Generate comprehensive feedback with GPT-4
   - Update session status to "completed"
   - Return final evaluation

**Error Responses:**
- `403 Forbidden`: Not authorized to access this session
- `400 Bad Request`: Session already completed
- `404 Not Found`: Session not found
- `500 Internal Server Error`: GPT-4 API unavailable or MongoDB error

**Use Case:** Student answers question → Submit → Receive feedback → Next question displayed

---

### GET /api/interview-bot/session/{session_id}/feedback

Get comprehensive feedback for a completed interview session.

**Authentication:** Required (Student, must own session)

**Path Parameters:**
- `session_id`: UUID of the interview session

**Response (200 OK):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "interview_type": "technical",
  "difficulty": "medium",
  "duration_minutes": 18,
  "feedback": {
    "overall_score": 76,
    "technical_score": 7.6,
    "communication_score": 7.8,
    "confidence_score": 7.4,
    "questions_asked": 5,
    "questions_answered": 5,
    "summary": "Overall strong performance with good technical knowledge and clear communication. You demonstrated solid understanding of fundamental concepts and provided practical examples. Areas for improvement include providing more depth in system design discussions and practicing edge case analysis.",
    "strengths": [
      "Clear and structured answers using STAR method",
      "Strong grasp of data structures and algorithms",
      "Excellent communication of technical concepts"
    ],
    "weaknesses": [
      "Could provide more detailed system design analysis",
      "Practice identifying edge cases earlier",
      "Add more quantitative examples when discussing trade-offs"
    ],
    "recommendations": [
      "Practice system design questions with focus on scalability",
      "Review edge case handling patterns",
      "Prepare specific project examples with metrics"
    ],
    "improvement_areas": [
      "System Design",
      "Edge Case Analysis",
      "Quantitative Analysis"
    ]
  },
  "transcript_available": true,
  "completed_at": "2025-10-20T10:48:00Z"
}
```

**Caching:** Results cached in Redis for 24 hours (feedback doesn't change)

**Error Responses:**
- `400 Bad Request`: Session not completed yet
- `403 Forbidden`: Not authorized to access this session
- `404 Not Found`: Session not found

**Use Case:** After session completion → View comprehensive feedback → Identify improvement areas

---

### GET /api/interview-bot/sessions/history

Get interview session history with performance trends.

**Authentication:** Required (Student)

**Query Parameters:** None

**Response (200 OK):**
```json
{
  "sessions": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "interview_type": "technical",
      "difficulty": "medium",
      "overall_score": 76,
      "questions_asked": 5,
      "duration_minutes": 18,
      "completed_at": "2025-10-20T10:48:00Z"
    },
    {
      "session_id": "660e8400-e29b-41d4-a716-446655440001",
      "interview_type": "behavioral",
      "difficulty": "easy",
      "overall_score": 82,
      "questions_asked": 5,
      "duration_minutes": 15,
      "completed_at": "2025-10-18T14:20:00Z"
    }
  ],
  "total_sessions": 8,
  "avg_score": 78.5,
  "score_trend": "improving"
}
```

**Trend Calculation:**
- Compare average score of first 5 sessions vs last 5 sessions
- **Improving:** Recent avg > Earlier avg + 5 points
- **Declining:** Recent avg < Earlier avg - 5 points  
- **Stable:** Within ±5 points

**Use Case:** Track progress over time → See improvement trends → Identify patterns

---

## Question Bank Analytics

The system tracks question usage and effectiveness:

| Metric | Purpose |
|--------|---------|
| `usage_count` | How many times question has been asked |
| `avg_score` | Average student score on this question |
| **Selection Algorithm** | Prefer less-used questions for variety |
| **Future Enhancements** | Retire ineffective questions, add new ones based on trends |

---

## Performance Metrics

### Response Times
- **Question generation:** <2 seconds (from bank) or 2-4 seconds (GPT-4)
- **Response evaluation:** 2-5 seconds (GPT-4 processing)
- **Total per question:** ~3-6 seconds (dominated by GPT-4)
- **Session duration:** 15-20 minutes for 5 questions (typical)

### Scalability Considerations
- MongoDB for transcript storage (handles high write load)
- Redis caching for completed session feedback
- Async processing throughout
- Consider Celery for GPT-4 evaluation if latency becomes an issue

---

## MongoDB Transcript Structure

```json
{
  "_id": "mongodb-object-id",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "student_id": "770e8400-e29b-41d4-a716-446655440002",
  "interview_type": "technical",
  "difficulty": "medium",
  "target_role": "Full Stack Developer",
  "questions": [
    {
      "question_id": "123e4567-e89b-12d3-a456-426614174000",
      "question_text": "Explain array vs linked list...",
      "question_number": 1,
      "difficulty": "medium",
      "category": "coding",
      "source": "question_bank",
      "asked_at": "2025-10-20T10:30:00Z"
    }
  ],
  "responses": [
    {
      "question_id": "123e4567-e89b-12d3-a456-426614174000",
      "response_text": "Arrays store elements in contiguous memory...",
      "score": 8.5,
      "feedback": "Excellent answer...",
      "strengths": ["Clear explanation", "Accurate analysis"],
      "improvements": ["Mention cache locality"],
      "responded_at": "2025-10-20T10:35:00Z"
    }
  ],
  "metadata": {
    "started_at": "2025-10-20T10:30:00Z",
    "completed_at": "2025-10-20T10:48:00Z",
    "duration_minutes": 18,
    "overall_score": 76
  },
  "created_at": "2025-10-20T10:30:00Z"
}
```

**Advantages:**
- Flexible schema for future enhancements (voice, video)
- Efficient append operations
- Easy querying for analysis

---

## Future Enhancements

**Note:** These are NOT implemented in current MVP (text-based only):

1. **Voice-based Interviews** (Priority 3 - Post-MVP)
   - Speech-to-text with Whisper API
   - Voice evaluation for fluency and pace

2. **Video Interviews** (Future)
   - Emotion detection
   - Body language analysis
   - Eye contact tracking

3. **Adaptive Difficulty**
   - Increase/decrease difficulty mid-session based on performance

4. **Company-Specific Prep**
   - Question banks for specific companies (Google, Amazon, etc.)

5. **Peer Mock Interviews**
   - Student-to-student practice with AI moderation

---

## Usage Examples

### cURL Example - Start Session

```bash
curl -X POST http://localhost:8000/api/interview-bot/start-session \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "interview_type": "technical",
    "difficulty": "medium",
    "target_role": "Backend Developer",
    "question_count": 5
  }'
```

### JavaScript/TypeScript Example

```typescript
import axios from 'axios';

// Start interview session
const startInterview = async () => {
  const response = await axios.post(
    '/api/interview-bot/start-session',
    {
      interview_type: 'technical',
      difficulty: 'medium',
      target_role: 'Full Stack Developer',
      question_count: 5
    },
    {
      headers: {
        Authorization: `Bearer ${token}`
      }
    }
  );
  
  return response.data;
};

// Submit response
const submitResponse = async (sessionId: string, answer: string) => {
  const response = await axios.post(
    '/api/interview-bot/process-response',
    {
      session_id: sessionId,
      response_text: answer
    },
    {
      headers: {
        Authorization: `Bearer ${token}`
      }
    }
  );
  
  return response.data;
};
```

---

## Complete Interview Flow Example

```
1. Student configures interview:
   - Type: Technical
   - Difficulty: Medium
   - Target Role: Full Stack Developer
   
2. POST /api/interview-bot/start-session
   → Session created
   → First question: "Explain the difference between an array and a linked list"
   
3. Student answers (types response)
   → POST /api/interview-bot/process-response
   → GPT-4 evaluates (~3 seconds)
   → Score: 8.5/10
   → Feedback: "Excellent answer covering both data structures..."
   → Next question: "Implement binary search algorithm"
   
4. Repeat for questions 2-4
   
5. Final question answered
   → POST /api/interview-bot/process-response
   → Session complete
   → Overall score calculated: 76/100
   → Comprehensive feedback generated
   → Redirect to feedback page
   
6. GET /api/interview-bot/session/{id}/feedback
   → View detailed performance analysis
   → Strengths, weaknesses, recommendations
   
7. GET /api/interview-bot/sessions/history
   → Track improvement over time
   → See "improving" trend
```

---

## Error Handling

All endpoints follow consistent error response format:

```json
{
  "detail": "Error message explaining what went wrong"
}
```

Common HTTP Status Codes:
- `200 OK`: Successful request
- `400 Bad Request`: Invalid input or session state
- `401 Unauthorized`: Missing or invalid authentication token
- `403 Forbidden`: Not authorized to access resource
- `404 Not Found`: Resource doesn't exist
- `500 Internal Server Error`: GPT-4 API error, MongoDB connection error
- `503 Service Unavailable`: GPT-4 API temporarily unavailable

---

## Best Practices

1. **Save session_id:** Store it to track the session across multiple API calls
2. **Handle evaluation latency:** Show loading indicator during GPT-4 processing (2-5 sec)
3. **Validate input:** Ensure responses are at least 10 characters
4. **Cache feedback:** Use cached feedback data instead of repeated API calls
5. **Error recovery:** Handle GPT-4 timeout gracefully, allow retry
6. **User experience:** Show partial feedback immediately, don't wait for all processing

---

*For architecture and implementation details, see [Interview Bot System Architecture](../architecture/interview-bot-system.md)*

