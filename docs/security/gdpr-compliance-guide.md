# GDPR Compliance Guide

## Overview

This guide documents O-Disha's GDPR compliance implementation, covering data export, deletion, consent management, and user rights.

## GDPR Principles

### 1. Lawfulness, Fairness, and Transparency
- **Implementation**: Clear privacy policy, transparent data processing notices
- **Status**: ✅ Implemented

### 2. Purpose Limitation
- **Implementation**: Data collected only for specified purposes (career recommendations, placement analytics, communication)
- **Status**: ✅ Implemented

### 3. Data Minimization
- **Implementation**: Collect only necessary data for core functionality
- **Status**: ✅ Implemented

### 4. Accuracy
- **Implementation**: Users can update profile data anytime via `/api/students/me/profile`
- **Status**: ✅ Implemented

### 5. Storage Limitation
- **Implementation**: Data retention policies (active accounts indefinite, inactive 2 years, audit logs 1 year)
- **Status**: ✅ Implemented

### 6. Integrity and Confidentiality
- **Implementation**: Encryption (bcrypt passwords, HTTPS), access controls, audit logging
- **Status**: ✅ Implemented

### 7. Accountability
- **Implementation**: Audit logs, GDPR service for data processing documentation
- **Status**: ✅ Implemented

## User Rights Implementation

### Right to Data Portability (Article 20)

**Endpoint**: `GET /api/gdpr/export`

**Implementation**:
- Exports all user data in JSON format
- Includes: profile, skills, certifications, projects, resumes, applications, interviews, placements
- Rate limited: 1 export per hour per user
- Logged in audit trail

**User Procedure**:
1. Login to account
2. Navigate to Settings > Privacy
3. Click "Export My Data"
4. Download JSON file

### Right to Erasure (Article 17)

**Endpoint**: `POST /api/gdpr/delete-account`

**Implementation**:
- Two deletion types: soft (anonymization) and hard (complete deletion)
- Soft delete (recommended): Anonymizes PII while preserving aggregated data for college analytics
- Hard delete: Removes all user data (CASCADE deletes related records)
- Requires password confirmation
- Checks deletion eligibility (no pending obligations)
- Logged in audit trail before deletion

**User Procedure**:
1. Login to account
2. Navigate to Settings > Privacy
3. Click "Delete My Account"
4. Confirm password
5. Review summary of data to be deleted
6. Click "Confirm Deletion"

**Deletion Eligibility Checks**:
- **Students**: No active applications or scheduled interviews
- **Employers**: No active job postings with pending applications

### Right to Access (Article 15)

**Endpoint**: `GET /api/gdpr/data-summary`

**Implementation**:
- Shows count of records in each data category
- Faster alternative to full export
- No rate limiting

### Right to Rectification (Article 16)

**Endpoints**: Profile update endpoints (`PUT /api/students/me/profile`, etc.)

**Implementation**:
- Users can update all profile data anytime
- Changes logged in audit trail

## Data Processing Activities

### Personal Data Collected

**Identity Data**:
- Name, email, phone
- College ID, branch, year
- CGPA

**Professional Data**:
- Skills, certifications, projects
- Resumes, cover letters
- Work experience

**Behavioral Data**:
- Application history
- Interview sessions
- Content engagement
- CRS history

**Technical Data**:
- IP addresses (audit logs only)
- User agent (audit logs only)
- Session tokens (temporary)

### Processing Purposes

1. **Account Management**: Registration, authentication, profile management
2. **Career Recommendations**: Skill analysis, job matching, learning roadmaps
3. **Placement Analytics**: University analytics, at-risk student identification
4. **Communication**: Application notifications, interview scheduling

### Data Retention Policies

- **Active accounts**: Data retained indefinitely while account is active
- **Inactive accounts**: Soft deleted after 2 years of inactivity
- **Audit logs**: Retained for 1 year for compliance
- **Analytics data**: Aggregated data retained indefinitely (anonymized)

### Consent Management

**Current Implementation**: Basic consent via account registration

**Future Enhancements**:
- Granular consent for different data processing activities
- Consent tracking in database
- Consent withdrawal mechanism

## Compliance Checklist

### Lawful Basis
- [x] Consent obtained during registration
- [x] Legitimate interest documented (career guidance, placement services)
- [x] Contract performance (providing agreed services)

### Transparency
- [ ] Privacy policy published (TODO: Create privacy policy)
- [ ] Cookie notice (TODO: If cookies used beyond session management)
- [x] Data processing notices in UI

### Data Minimization
- [x] Collect only necessary data
- [x] Optional fields clearly marked
- [x] No excessive data collection

### Purpose Limitation
- [x] Data used only for stated purposes
- [x] No unexpected data sharing
- [x] Clear purpose documentation

### Data Portability
- [x] Export endpoint implemented
- [x] JSON format (machine-readable)
- [x] All user data included

### Right to Erasure
- [x] Deletion endpoint implemented
- [x] Soft and hard deletion options
- [x] Eligibility checks
- [x] Password confirmation required

### Data Security
- [x] Passwords hashed (bcrypt 12 rounds)
- [x] HTTPS enforced (production)
- [x] Access controls (authentication, authorization)
- [x] Audit logging

### Breach Notification
- [ ] Breach detection procedure (TODO: Implement monitoring)
- [ ] Notification process (TODO: Document process)
- [ ] 72-hour reporting commitment

## Testing

### Export Testing
```bash
curl -X GET http://localhost:8000/api/gdpr/export \
  -H "Authorization: Bearer YOUR_TOKEN" \
  --output data_export.json
```

### Deletion Testing
```bash
curl -X POST http://localhost:8000/api/gdpr/delete-account \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "password": "user_password",
    "deletion_type": "soft",
    "confirmation": true
  }'
```

## Production Deployment

### Pre-Deployment Checklist
- [x] Migrations run (`alembic upgrade head`)
- [ ] Privacy policy published
- [ ] HTTPS configured
- [ ] Backup procedures tested
- [ ] Audit log monitoring configured

### Monitoring
- Track data export requests
- Track account deletions
- Monitor audit log for compliance
- Alert on suspicious data access patterns

## Contact

**Data Protection Officer**: [TODO: Designate DPO]
**Privacy Inquiries**: privacy@o-disha.example.com (TODO: Setup email)
**Security Incidents**: security@o-disha.example.com (TODO: Setup email)

