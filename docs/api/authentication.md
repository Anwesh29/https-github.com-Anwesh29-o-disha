# Authentication API Documentation

## Overview

The O-Disha platform uses JWT (JSON Web Token) based authentication with refresh token rotation for secure, stateless authentication. The system supports two user types: **Students** and **Employers**.

**Base URL:** `http://localhost:8000/api/auth`

**Response Format:** All endpoints return JSON

## Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant DB
    
    Note over Client,DB: Registration/Login
    Client->>API: POST /register or /login
    API->>DB: Verify credentials / Create user
    DB-->>API: User record
    API->>API: Generate access token (30min)
    API->>API: Generate refresh token (7days)
    API->>DB: Store refresh token
    API-->>Client: {access_token, refresh_token, user_id}
    
    Note over Client,DB: Protected Request
    Client->>API: GET /me (Authorization: Bearer <access_token>)
    API->>API: Verify access token
    API->>DB: Fetch user data
    API-->>Client: User information
    
    Note over Client,DB: Token Refresh
    Client->>API: POST /refresh {refresh_token}
    API->>DB: Verify refresh token
    DB-->>API: Token valid
    API->>DB: Mark old token as used
    API->>API: Generate new tokens
    API->>DB: Store new refresh token
    API-->>Client: {new_access_token, new_refresh_token}
```

## Token Lifecycle

### Access Tokens
- **Expiration:** 30 minutes
- **Purpose:** Authenticate API requests
- **Usage:** Include in Authorization header: `Bearer <access_token>`
- **Claims:** `sub` (user_id), `user_type` (student/employer), `type` (access), `exp`, `iat`

### Refresh Tokens
- **Expiration:** 7 days
- **Purpose:** Obtain new access tokens without re-authentication
- **Security:** Single-use with automatic rotation
- **Storage:** Server-side in database with SHA256 hash
- **Reuse Detection:** If reused, entire token family is invalidated

## Endpoints

---

### POST /api/auth/register/student

Register a new student account.

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "college_id": "550e8400-e29b-41d4-a716-446655440000",
  "branch": "Computer Science and Engineering",
  "year": 3,
  "phone": "+91-9876543210"
}
```

**Field Requirements:**
- `email`: Valid email address (EmailStr)
- `password`: Minimum 8 characters with uppercase, lowercase, digit, and special character
- `first_name`, `last_name`: 1-100 characters
- `college_id`: Valid UUID of existing college
- `branch`: 2-100 characters
- `year`: Integer 1-4
- `phone`: Optional, max 20 characters

**Success Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "def502004f3a7b2c...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_type": "student",
  "user_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Error Responses:**

| Code | Reason | Response |
|------|--------|----------|
| 400 | Email already registered | `{"detail": "Email already registered"}` |
| 404 | College not found | `{"detail": "College not found"}` |
| 422 | Validation error | `{"detail": [...validation errors]}` |

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/auth/register/student \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "college_id": "550e8400-e29b-41d4-a716-446655440000",
    "branch": "Computer Science and Engineering",
    "year": 3
  }'
```

---

### POST /api/auth/register/employer

Register a new employer account.

**Request Body:**
```json
{
  "email": "hr@techcorp.com",
  "password": "SecurePass123!",
  "company_name": "TechCorp Solutions",
  "industry": "Information Technology",
  "company_size": "medium",
  "website": "https://techcorp.com",
  "contact_person_name": "Jane Smith"
}
```

**Field Requirements:**
- `email`: Valid email address
- `password`: Minimum 8 characters with complexity requirements
- `company_name`: 2-255 characters
- `industry`: Optional, max 100 characters
- `company_size`: Optional (startup, small, medium, large, enterprise)
- `website`: Optional, valid URL
- `contact_person_name`: Optional, max 200 characters

**Success Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "def502004f3a7b2c...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_type": "employer",
  "user_id": "987e6543-e21b-43d9-b789-426614174000"
}
```

**Error Responses:**

| Code | Reason | Response |
|------|--------|----------|
| 400 | Email already registered | `{"detail": "Email already registered"}` |
| 422 | Validation error | `{"detail": [...validation errors]}` |

---

### POST /api/auth/login

Login with email and password.

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "SecurePass123!",
  "user_type": "student"
}
```

**Field Requirements:**
- `email`: Valid email address
- `password`: User's password
- `user_type`: Must be "student" or "employer"

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "def502004f3a7b2c...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_type": "student",
  "user_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Error Responses:**

| Code | Reason | Response |
|------|--------|----------|
| 401 | Invalid credentials | `{"detail": "Incorrect email or password"}` |
| 403 | Account inactive | `{"detail": "Account is inactive"}` |
| 422 | Invalid user_type | `{"detail": [...validation errors]}` |

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123!",
    "user_type": "student"
  }'
```

---

### POST /api/auth/refresh

Refresh access token using refresh token. Implements automatic token rotation.

**Request Body:**
```json
{
  "refresh_token": "def502004f3a7b2c..."
}
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "abc123005g4b8d3e...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user_type": "student",
  "user_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Important Notes:**
- The old refresh token is marked as used and cannot be reused
- A new refresh token is returned and should replace the old one
- If an already-used token is submitted, the entire token family is invalidated (security breach detection)

**Error Responses:**

| Code | Reason | Response |
|------|--------|----------|
| 401 | Invalid token | `{"detail": "Invalid refresh token"}` |
| 401 | Expired token | `{"detail": "Refresh token expired"}` |
| 401 | Token reuse detected | `{"detail": "Token reuse detected. All tokens in family invalidated for security."}` |

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "def502004f3a7b2c..."
  }'
```

---

### GET /api/auth/me

Get current authenticated user information. **Protected endpoint - requires authentication.**

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK) - Student:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "john.doe@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "college_id": "550e8400-e29b-41d4-a716-446655440000",
  "branch": "Computer Science and Engineering",
  "year": 3,
  "cgpa": 8.5,
  "phone": "+91-9876543210",
  "github_url": "https://github.com/johndoe",
  "linkedin_url": "https://linkedin.com/in/johndoe",
  "career_readiness_score": 75,
  "profile_completeness": 80,
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T14:45:00Z"
}
```

**Success Response (200 OK) - Employer:**
```json
{
  "id": "987e6543-e21b-43d9-b789-426614174000",
  "email": "hr@techcorp.com",
  "company_name": "TechCorp Solutions",
  "industry": "Information Technology",
  "company_size": "medium",
  "website": "https://techcorp.com",
  "description": "Leading IT solutions provider",
  "logo_url": "https://s3.amazonaws.com/logos/techcorp.png",
  "contact_person_name": "Jane Smith",
  "contact_person_designation": "HR Manager",
  "verified": true,
  "is_active": true,
  "created_at": "2024-01-10T09:00:00Z",
  "updated_at": "2024-01-18T11:30:00Z"
}
```

**Error Responses:**

| Code | Reason | Response |
|------|--------|----------|
| 401 | Missing token | `{"detail": "Not authenticated"}` |
| 401 | Invalid token | `{"detail": "Invalid authentication credentials"}` |
| 404 | User not found | `{"detail": "Student not found"}` or `{"detail": "Employer not found"}` |

**cURL Example:**
```bash
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## Security Best Practices

### For Developers

1. **Store Tokens Securely**
   - Use HttpOnly cookies for web applications (not localStorage)
   - Use secure storage on mobile (Keychain/Keystore)
   - Never log tokens or include them in error messages

2. **Always Use HTTPS in Production**
   - Tokens transmitted over plain HTTP can be intercepted
   - Configure SSL/TLS certificates properly

3. **Handle Token Expiration Gracefully**
   - Implement automatic token refresh before expiration
   - Have a refresh retry mechanism with exponential backoff
   - Redirect to login if refresh fails

4. **Implement Proper Logout**
   - Clear tokens from client storage
   - (Future: Call logout endpoint to invalidate server-side)

5. **Password Requirements**
   - Minimum 8 characters
   - At least one uppercase letter
   - At least one lowercase letter
   - At least one digit
   - At least one special character (!@#$%^&*(),.?":{}|<>)

### For Users

1. **Use Strong Passwords**
   - Unique password for this platform
   - Consider using a password manager
   - Enable two-factor authentication (when available)

2. **Logout on Shared Devices**
   - Always logout when using public/shared computers
   - Clear browser data after use

3. **Monitor Account Activity**
   - Report suspicious activity immediately
   - Change password if you suspect compromise

---

## Rate Limiting

*Note: Rate limiting will be added in security hardening phase*

Recommended limits:
- Login attempts: 5 per 15 minutes per IP address
- Registration: 3 per hour per IP address
- Token refresh: 10 per minute per user

---

## Error Response Format

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

For validation errors (422):
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "Password must contain at least one uppercase letter",
      "type": "value_error"
    }
  ]
}
```

---

## Testing

Use the provided test credentials in development:

**Test Student:**
- Email: test.student@example.com
- Password: TestPass123!

**Test Employer:**
- Email: test.employer@example.com
- Password: TestPass123!

*Note: These are created by test fixtures and only exist during test runs*

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-10 | Initial authentication system with JWT and refresh tokens |

---

For implementation details and database schema, see:
- [Database Schema Documentation](../architecture/database-schema.md)
- [Backend README](../../backend/README.md)

