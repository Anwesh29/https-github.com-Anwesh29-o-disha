# Security Checklist

## Pre-Deployment Security Review

Use this checklist before each production deployment to ensure all security controls are in place.

## Authentication & Authorization

- [x] **Password Hashing**: Bcrypt with 12 rounds
- [x] **JWT Tokens**: Access tokens (30 min), refresh tokens (7 days with rotation)
- [x] **Password Strength**: Min 8 chars, complexity requirements, common password check
- [x] **Password History**: Last 3 passwords tracked, reuse prevented
- [x] **Authorization Checks**: All protected endpoints check user permissions
- [x] **Role-Based Access Control**: Student, Employer, University Admin roles enforced
- [x] **Failed Login Tracking**: Failed attempts logged for brute force detection
- [ ] **Account Lockout**: After 10 failed attempts (TODO: Implement)
- [ ] **Two-Factor Authentication**: Optional 2FA support (TODO: Future enhancement)

## Input Validation & Sanitization

- [x] **Pydantic Validation**: All request bodies validated with Pydantic schemas
- [x] **HTML Sanitization**: bleach library strips dangerous HTML/scripts
- [x] **URL Validation**: URLs checked for valid format and allowed domains
- [x] **Filename Sanitization**: Path traversal characters removed, length limited
- [x] **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- [x] **XSS Prevention**: HTML sanitization, CSP headers, output encoding

## Rate Limiting

- [x] **Per-User Limits**: 100 requests/minute
- [x] **Per-IP Limits**: 1000 requests/hour
- [x] **Rate Limit Headers**: X-RateLimit-* headers in responses
- [x] **Exemptions**: Health checks and static files exempted
- [x] **Violation Logging**: Rate limit violations logged for monitoring

## CSRF Protection

- [x] **CSRF Tokens**: Generated on login, stored in Redis
- [x] **Token Validation**: POST/PUT/DELETE requests require valid token
- [x] **Safe Method Exemption**: GET/HEAD/OPTIONS exempt from CSRF check
- [x] **Token Rotation**: Tokens rotated on logout and login
- [x] **Frontend Integration**: Frontend must send X-CSRF-Token header

## File Upload Security

- [x] **Type Validation**: Magic number checking (not trusting Content-Type)
- [x] **Size Limits**: Resume 5MB, Logo 2MB, Images 5MB
- [x] **Filename Sanitization**: Special characters removed, UUID prefix added
- [x] **Structure Validation**: PDF and image structure validated
- [ ] **Virus Scanning**: ClamAV integration (TODO: Future enhancement)

## HTTPS & Transport Security

- [ ] **SSL Certificates**: Valid certificate installed (Let's Encrypt/Cloudflare)
- [x] **HSTS Header**: Strict-Transport-Security header in production
- [ ] **Secure Cookies**: SameSite=Strict, Secure flag (if using cookies)
- [x] **CORS Restrictions**: Production origins restricted (no wildcard)
- [ ] **Certificate Auto-Renewal**: Certbot/Cloudflare auto-renewal configured

## Security Headers

- [x] **X-Content-Type-Options**: nosniff
- [x] **X-Frame-Options**: DENY
- [x] **X-XSS-Protection**: 1; mode=block
- [x] **Content-Security-Policy**: Configured for production
- [x] **Strict-Transport-Security**: max-age=31536000; includeSubDomains (production only)
- [x] **Referrer-Policy**: strict-origin-when-cross-origin
- [x] **Permissions-Policy**: Restricts sensitive browser features

## Audit Logging

- [x] **Authentication Events**: Login, logout, failed login, password change logged
- [x] **Profile Changes**: All profile modifications logged with before/after values
- [x] **Application Events**: Application submissions and status changes logged
- [x] **Admin Actions**: All admin operations logged with details
- [x] **Data Export/Deletion**: GDPR operations logged
- [x] **Rate Limit Violations**: Violations logged for security monitoring
- [x] **Immutable Logs**: Audit logs stored in PostgreSQL, 1-year retention
- [ ] **Log Monitoring**: Automated log analysis and alerting (TODO: Implement)

## GDPR Compliance

- [x] **Data Export**: GET /api/gdpr/export endpoint implemented
- [x] **Data Deletion**: POST /api/gdpr/delete-account endpoint implemented
- [x] **Data Summary**: GET /api/gdpr/data-summary endpoint implemented
- [x] **Consent Management**: Basic consent via registration
- [x] **Privacy Policy**: Linked in UI (TODO: Publish policy)
- [x] **Data Processing Agreements**: Documented in GDPR service
- [x] **Retention Policies**: Active accounts indefinite, inactive 2 years, audit logs 1 year
- [ ] **Data Breach Notification**: 72-hour notification process documented (TODO)

## Dependency Security

- [ ] **Python Dependencies**: `safety check` run weekly in CI/CD
- [ ] **Node Dependencies**: `npm audit` run weekly in CI/CD
- [ ] **Automated Updates**: Dependabot configured for security patches
- [ ] **Patch Management**: Critical security patches applied within 48 hours

## Error Handling

- [x] **Generic Error Messages**: User-facing messages don't reveal system details
- [x] **Detailed Server Logs**: Full error details logged server-side
- [x] **No Sensitive Data Exposure**: Passwords, tokens never logged
- [x] **HTTP Status Codes**: Appropriate codes used (401, 403, 429, etc.)

## Database Security

- [x] **Connection Pooling**: SQLAlchemy connection pooling configured
- [x] **Parameterized Queries**: All queries use ORM or parameterized statements
- [x] **Credential Management**: Database credentials in .env (not committed)
- [ ] **Backup Encryption**: Database backups encrypted at rest (TODO: Configure)
- [ ] **Access Restrictions**: Database firewall rules limit access (TODO: Production)

## API Security

- [x] **Request Size Limits**: FastAPI default limits enforced
- [x] **Timeouts**: Request timeouts configured
- [x] **Compression**: GZip compression for large responses
- [ ] **API Versioning**: Version endpoints for breaking changes (TODO: Future)

## Monitoring & Alerting

- [x] **Failed Login Monitoring**: Failed logins logged per IP
- [x] **Rate Limit Violation Tracking**: Violations logged
- [x] **CSRF Failure Tracking**: CSRF failures logged
- [ ] **Alert Rules**: Automated alerts for suspicious patterns (TODO: Implement)
  - >100 failed logins from IP in 1 hour
  - >1000 rate limit violations from IP in 1 hour
  - >10 CSRF failures for user in 1 hour
- [ ] **Security Dashboard**: Real-time security metrics (TODO: Implement)

## Incident Response

- [ ] **Incident Response Plan**: Documented process for security incidents
- [ ] **Security Contact**: security@o-disha.example.com configured
- [ ] **Breach Notification**: 72-hour GDPR breach notification process
- [ ] **Backup Procedures**: Regular backups, tested restoration process
- [ ] **Disaster Recovery**: DR plan documented and tested

## Ongoing Security

### Weekly Tasks
- [ ] **OWASP ZAP Scan**: Automated security scan in CI/CD
- [ ] **Dependency Scan**: Check for vulnerable dependencies
- [ ] **Audit Log Review**: Review logs for anomalies

### Monthly Tasks
- [ ] **Security Metrics Review**: Review security dashboard
- [ ] **Failed Login Analysis**: Analyze failed login patterns
- [ ] **Common Password Update**: Update common password list
- [ ] **Security Policy Review**: Review and update security policies

### Quarterly Tasks
- [ ] **Security Training**: Team training on secure coding
- [ ] **Third-Party Audit**: External security assessment
- [ ] **Penetration Testing**: Simulated attacks to find vulnerabilities

### Annual Tasks
- [ ] **Comprehensive Security Audit**: Full security review
- [ ] **GDPR Compliance Review**: Verify all GDPR requirements met
- [ ] **Disaster Recovery Drill**: Test backup and recovery procedures
- [ ] **Security Roadmap**: Plan security enhancements for next year

## Production Deployment Checklist

Before deploying to production:

- [ ] All migrations run successfully (`alembic upgrade head`)
- [ ] Environment variables configured in production
- [ ] HTTPS certificate installed and auto-renewal configured
- [ ] CORS origins restricted to production domain
- [ ] Security headers middleware enabled
- [ ] Rate limiting middleware enabled
- [ ] CSRF protection middleware enabled
- [ ] Database backups configured and tested
- [ ] Monitoring and alerting configured
- [ ] Incident response plan documented
- [ ] Privacy policy published
- [ ] Security contact email configured
- [ ] OWASP ZAP scan completed with no High findings
- [ ] Dependency scan completed with no Critical vulnerabilities
- [ ] Code review completed with security focus
- [ ] Team briefed on security features and incident response

## Post-Deployment Verification

After deployment:

- [ ] Verify HTTPS works (check certificate)
- [ ] Test rate limiting (make 101 requests, should get 429)
- [ ] Test CSRF protection (send POST without token, should get 403)
- [ ] Verify security headers (check browser DevTools)
- [ ] Test authentication flow (login, logout, password change)
- [ ] Test GDPR endpoints (export, delete, summary)
- [ ] Verify audit logs are being written
- [ ] Check monitoring dashboards are updating
- [ ] Test incident response contact email

