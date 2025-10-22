# Security Architecture

## Overview

O-Disha implements a defense-in-depth security architecture with multiple layers of protection covering authentication, authorization, input validation, rate limiting, CSRF protection, file upload security, audit logging, and GDPR compliance.

## Security Layers

### Layer 1: Network Security
- **HTTPS**: TLS 1.2+ for all production traffic
- **CORS**: Configured origins, no wildcard in production
- **Security Headers**: CSP, HSTS, X-Frame-Options, X-Content-Type-Options

### Layer 2: Application Security
- **Rate Limiting**: 100 req/min per user, 1000 req/hour per IP
- **CSRF Protection**: Token-based validation for POST/PUT/DELETE
- **Input Validation**: Pydantic schemas, bleach sanitization, custom validators

### Layer 3: Authentication & Authorization
- **JWT Tokens**: Access tokens (30 min), refresh tokens (7 days with rotation)
- **Password Security**: Bcrypt (12 rounds), strength requirements, history tracking (last 3)
- **Role-Based Access Control**: Student, Employer, University Admin roles

### Layer 4: Data Security
- **File Upload Validation**: Magic number checking, size limits, structure validation
- **Audit Logging**: All sensitive operations tracked in PostgreSQL
- **Encryption**: Passwords (bcrypt), sensitive data at rest (database encryption)

### Layer 5: Compliance
- **GDPR**: Data export, deletion, consent management
- **Audit Trails**: 1-year retention for compliance
- **Data Retention**: Defined policies for all data types

## Authentication Flow

```
User → Login → Rate Limit Check → Credentials Validation → Password Verify (bcrypt)
                    ↓
              User Found? → Account Active? → Generate Tokens → Log Success → CSRF Token
                    ↓
              Log Failed Login → Increment Failed Count → Return 401
```

## Request Processing Pipeline

```
Request → Security Headers Middleware → Rate Limit Middleware → CSRF Middleware
            ↓
         CORS Middleware → GZip Middleware → Route Handler → Response
            ↓
         Response Headers (Security, Rate Limit, CSRF)
```

## Threat Model

### SQL Injection
- **Threat**: Malicious SQL in user inputs
- **Mitigation**: SQLAlchemy ORM (parameterized queries), input validation
- **Defense Depth**: Regex validation for suspicious patterns

### Cross-Site Scripting (XSS)
- **Threat**: Malicious scripts in user-generated content
- **Mitigation**: bleach HTML sanitization, CSP headers, escaping in templates
- **Defense Depth**: Input validation, output encoding

### Cross-Site Request Forgery (CSRF)
- **Threat**: Unauthorized actions via malicious sites
- **Mitigation**: CSRF tokens (Redis-stored), SameSite cookies
- **Defense Depth**: Referer validation, double-submit cookies

### Brute Force Attacks
- **Threat**: Password guessing attacks
- **Mitigation**: Rate limiting, account lockout (after 10 failed attempts per IP)
- **Defense Depth**: CAPTCHA (future), failed login monitoring

### DDoS
- **Threat**: Service disruption via excessive requests
- **Mitigation**: IP-based rate limiting (1000/hour), CDN (Cloudflare)
- **Defense Depth**: Auto-scaling, request throttling

### Session Hijacking
- **Threat**: Stolen tokens used for unauthorized access
- **Mitigation**: Short-lived access tokens, refresh token rotation, reuse detection
- **Defense Depth**: HTTPS only, secure cookie flags

### Insecure Direct Object References (IDOR)
- **Threat**: Unauthorized access to other users' data
- **Mitigation**: Authorization checks on all endpoints, user ID from JWT
- **Defense Depth**: Database-level RLS (future)

### Path Traversal
- **Threat**: Access to unauthorized files via manipulated paths
- **Mitigation**: Filename sanitization, whitelist validation
- **Defense Depth**: Sandboxed file storage (S3)

## Security Monitoring

### Metrics Tracked
- Failed login attempts per IP
- Rate limit violations per user/IP
- CSRF validation failures
- File upload rejections
- Password change events

### Alerting Rules
- >100 failed logins from single IP in 1 hour → Alert + IP block
- >1000 rate limit violations from single IP in 1 hour → Alert + investigate
- >10 CSRF failures for single user in 1 hour → Alert + possible session hijacking

### Log Analysis
- Daily review of audit logs for anomalies
- Weekly compliance report generation
- Monthly security metrics dashboard

## Security Headers Configuration

```python
# Production Configuration
{
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=(), payment=(), usb=()"
}
```

## Continuous Security

### Weekly
- OWASP ZAP automated scans
- Dependency vulnerability scans (`safety check`, `npm audit`)
- Review audit logs for anomalies

### Monthly
- Security metrics review
- Update common password list
- Review and update security policies

### Quarterly
- Security training for development team
- Third-party security audit
- Penetration testing (external)

### Annually
- Comprehensive security audit
- GDPR compliance review
- Disaster recovery drill

## Future Enhancements

### Short Term (Next Sprint)
- [ ] IP-based account lockout after 10 failed attempts
- [ ] Email notifications for security events (password change, new login)
- [ ] Two-factor authentication (2FA) support

### Medium Term (3-6 months)
- [ ] ClamAV integration for virus scanning
- [ ] Advanced bot detection
- [ ] Automated security testing in CI/CD
- [ ] Security metrics dashboard

### Long Term (6-12 months)
- [ ] Hardware security module (HSM) for key management
- [ ] Database encryption at rest
- [ ] Advanced threat detection with ML
- [ ] Bug bounty program

