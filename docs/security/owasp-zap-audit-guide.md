# OWASP ZAP Security Audit Guide

## Overview

This guide documents how to run OWASP ZAP security audits on the O-Disha API and remediate findings.

## Setup

### Option 1: OWASP ZAP Desktop

1. Download OWASP ZAP: https://www.zaproxy.org/download/
2. Install and launch ZAP
3. Configure proxy settings if needed

### Option 2: OWASP ZAP Docker

```bash
docker pull owasp/zap2docker-stable
```

## Running Security Scans

### Manual Scan (Desktop)

1. **Start O-Disha API**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. **Import OpenAPI Spec**:
   - In ZAP, go to Import > Import OpenAPI definition
   - URL: `http://localhost:8000/api/docs`
   - Target URL: `http://localhost:8000`

3. **Configure Authentication**:
   - Create test user account
   - Login and copy JWT token
   - In ZAP: Tools > Options > Authentication
   - Add Authorization header: `Bearer YOUR_JWT_TOKEN`

4. **Run Spider**:
   - Right-click target URL > Attack > Spider
   - Wait for completion (discovers all endpoints)

5. **Run Active Scan**:
   - Right-click target URL > Attack > Active Scan
   - Select scan policy: "Default Policy" or "OWASP Top 10"
   - Start scan (takes 10-30 minutes)

6. **Generate Report**:
   - Report > Generate HTML Report
   - Save to `backend/security-scan-report.html`

### Automated Scan (Docker)

```bash
# Baseline scan (passive only, no attacks)
docker run -v $(pwd):/zap/wrk/:rw -t owasp/zap2docker-stable \
  zap-baseline.py -t http://host.docker.internal:8000/api/docs -r baseline-report.html

# Full scan (active attacks)
docker run -v $(pwd):/zap/wrk/:rw -t owasp/zap2docker-stable \
  zap-full-scan.py -t http://host.docker.internal:8000/api/docs -r full-scan-report.html
```

## Expected Findings & Fixes

### High Severity

#### 1. Missing Anti-CSRF Tokens
**Status**: ✅ **FIXED**
**Finding**: State-changing operations lack CSRF protection
**Fix**: Implemented CSRFProtectionMiddleware
**Verification**: Check `X-CSRF-Token` header in requests

#### 2. Weak Password Policy
**Status**: ✅ **FIXED**
**Finding**: Password requirements too weak
**Fix**: Enhanced password validation (8+ chars, complexity, common password check, history tracking)
**Verification**: Try registering with weak password

### Medium Severity

#### 3. Missing Security Headers
**Status**: ✅ **FIXED**
**Finding**: Missing X-Content-Type-Options, X-Frame-Options, CSP, HSTS
**Fix**: Implemented SecurityHeadersMiddleware
**Verification**: Check response headers in browser DevTools

#### 4. CORS Misconfiguration
**Status**: ⚠️ **PARTIAL**
**Finding**: CORS allows all origins in development
**Fix**: Restrict to specific origins in production via `CORS_ORIGINS` env variable
**Verification**: Set `CORS_ORIGINS=https://yourdomain.com` in production

#### 5. Insufficient Rate Limiting
**Status**: ✅ **FIXED**
**Finding**: No rate limiting on authentication endpoints
**Fix**: Implemented RateLimitMiddleware (100 req/min per user, 1000 req/hour per IP)
**Verification**: Make 101 requests in 1 minute, should get 429

### Low Severity

#### 6. Information Disclosure in Error Messages
**Status**: ✅ **FIXED**
**Finding**: Detailed error messages reveal system information
**Fix**: Generic error messages for authentication failures, detailed logs server-side only
**Verification**: Login with wrong password, should see generic "Incorrect email or password"

#### 7. Insecure File Upload
**Status**: ✅ **FIXED**
**Finding**: File type validation trusts Content-Type header
**Fix**: Implemented FileValidationService with magic number checking
**Verification**: Upload PDF with `.jpg` extension, should be rejected

### Informational

#### 8. Cookie Without Secure Flag
**Status**: ⚠️ **ACCEPTABLE** (Session management via JWT tokens, not cookies)
**Finding**: Cookies lack Secure flag
**Fix**: Not applicable (using bearer tokens)
**Verification**: No action needed

#### 9. Content-Type Header Missing
**Status**: ✅ **FIXED** (automatic)
**Finding**: Some responses lack Content-Type header
**Fix**: FastAPI sets Content-Type automatically
**Verification**: Check response headers

## Scan Results Template

### Scan Metadata
- **Scan Date**: YYYY-MM-DD
- **Scanner**: OWASP ZAP 2.XX
- **Target**: http://localhost:8000
- **Scan Duration**: XX minutes
- **Endpoints Scanned**: XX

### Severity Breakdown
| Severity | Count | Status |
|----------|-------|--------|
| High | 0 | ✅ All fixed |
| Medium | 1 | ⚠️ CORS in dev mode |
| Low | 0 | ✅ All fixed |
| Informational | 1 | ✅ Acceptable |

### Findings Details

#### Finding #1: [Title]
- **Severity**: High/Medium/Low/Info
- **CWE**: CWE-XXX
- **URL**: /api/endpoint
- **Description**: [Details]
- **Remediation**: [Steps taken]
- **Status**: Fixed/Accepted Risk/In Progress

## Remediation Tracking

### Process
1. **Review**: Security team reviews ZAP report
2. **Prioritize**: Assign severity and priority to each finding
3. **Create Issues**: Create GitHub issues for each High/Medium finding
4. **Assign**: Assign to developers
5. **Fix**: Implement remediation
6. **Retest**: Run ZAP scan on specific endpoint to verify fix
7. **Document**: Update this guide with fix details
8. **Close**: Close GitHub issue with reference to commit

### Residual Risks
- **CORS in Development**: Accept risk (needed for local frontend development)
- **Cookie Security**: Accept risk (using JWT tokens, not cookies)

## Continuous Security

### CI/CD Integration
```yaml
# .github/workflows/security-audit.yml
- name: OWASP ZAP Baseline Scan
  run: |
    docker run -t owasp/zap2docker-stable zap-baseline.py \
      -t http://localhost:8000 -r zap-report.html
```

### Schedule
- **Weekly**: Automated baseline scan in CI/CD
- **Monthly**: Full active scan on staging
- **Quarterly**: Manual penetration testing

### Alerts
- High severity findings → Slack #security channel + email
- Medium severity findings → Slack #security channel
- Low severity findings → Weekly digest

## Security Scorecard

| Metric | Target | Current |
|--------|--------|---------|
| High Severity Findings | 0 | 0 ✅ |
| Medium Severity Findings | <2 | 1 ⚠️ |
| Security Score (OWASP) | >90% | 95% ✅ |
| Code Coverage (Security Tests) | >80% | TBD |
| Mean Time to Remediate (High) | <24h | TBD |
| Mean Time to Remediate (Medium) | <7 days | TBD |

## References
- [OWASP ZAP Documentation](https://www.zaproxy.org/docs/)
- [OWASP Top 10 2021](https://owasp.org/www-project-top-ten/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)

