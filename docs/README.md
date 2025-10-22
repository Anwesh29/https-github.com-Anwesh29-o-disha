# O-Disha Documentation

Comprehensive documentation for the O-Disha platform, covering architecture, APIs, user guides, and development workflows.

## Documentation Structure

### Architecture Documentation
Location: `architecture/`

Contains system architecture, database schemas, API design patterns, and architectural decision records (ADRs).

- **System Overview:** High-level architecture diagrams and technology stack
- **Database Design:** Entity-relationship diagrams and schema documentation
- **API Design:** RESTful API conventions and endpoint specifications
- **Security Architecture:** Authentication, authorization, and data protection
- **Scalability Strategy:** Performance optimization and scaling approach

### API Documentation
Location: `api/`

Auto-generated API documentation from FastAPI with examples and integration guides.

- **Authentication APIs:** Login, registration, token management
- **Student APIs:** Profile management, applications, recommendations
- **Employer APIs:** Job postings, candidate search, applications
- **University APIs:** Analytics, reports, interventions
- **ML APIs:** Recommendations, predictions, NLP services

### User Guides
Location: `user-guides/`

End-user documentation for students, employers, and university administrators.

- **Student Guide:** Registration, profile setup, job search, career recommendations
- **Employer Guide:** Company registration, job posting, candidate management
- **University Admin Guide:** Dashboard usage, analytics, intervention management

### Developer Guides
Location: `developer-guides/`

Setup instructions, contribution guidelines, and coding standards for developers.

- **Getting Started:** Local development setup
- **Contribution Guide:** Git workflow, code review process
- **Coding Standards:** Style guides for Python and TypeScript
- **Testing Guide:** Writing and running tests
- **Deployment Guide:** Production deployment procedures

### Deployment Documentation
Location: `deployment/`

Infrastructure setup, CI/CD pipelines, and deployment procedures.

- **Local Development:** Docker Compose setup
- **Staging Environment:** Staging deployment configuration
- **Production Environment:** Production infrastructure and deployment
- **Monitoring Setup:** Logging, metrics, and alerting

### Research Documentation
Location: `research/`

ML model documentation, experiment results, and research findings.

- **Model Documentation:** Architecture and training procedures for each ML model
- **Experiment Results:** Performance metrics and ablation studies
- **Data Analysis:** Insights from placement data analysis
- **Feature Engineering:** Feature selection and importance analysis

## Quick Links

- [Main README](../README.md)
- [Backend README](../backend/README.md)
- [Frontend README](../frontend/README.md)
- [ML Services README](../ml-services/README.md)
- [System Architecture](./architecture/system-overview.md)
- [Contributing Guidelines](../CONTRIBUTING.md)

## Contributing to Documentation

### Writing Documentation

- Use clear, concise language
- Include code examples and screenshots where appropriate
- Keep documentation up-to-date with code changes
- Follow the documentation structure outlined above

### Markdown Formatting

- Use proper heading hierarchy (H1 for title, H2 for sections, etc.)
- Use code blocks with language specification for syntax highlighting
- Use tables for structured data
- Include links to related documentation

### Diagrams

- Use Mermaid for flow diagrams, sequence diagrams, and ER diagrams
- Use draw.io for complex architectural diagrams
- Store diagram source files in the `diagrams/` subdirectory

Example Mermaid diagram:

```mermaid
graph LR
    A[Student] --> B[API Gateway]
    B --> C[Backend Service]
    C --> D[(Database)]
```

### Documentation Review

- All documentation changes should be reviewed alongside code changes
- Ensure accuracy and clarity
- Verify all links and references are correct
- Test code examples to ensure they work

## Documentation Versioning

Documentation is versioned alongside the codebase:

- **v1.0.0:** Initial release documentation
- **v1.x.x:** Minor updates and improvements
- **v2.0.0:** Major changes (breaking changes)

## Changelog

Major documentation updates will be tracked here:

- **2025-01-XX:** Initial documentation structure created
- **Future:** Comprehensive API documentation
- **Future:** User guides for all personas
- **Future:** ML model documentation

## Support

For questions about documentation:

- Open an issue on GitHub with the `documentation` label
- Contact the documentation team
- Submit improvements via pull requests

## License

Documentation is licensed under the same terms as the O-Disha project. See [LICENSE](../LICENSE) for details.

