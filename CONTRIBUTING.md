# Contributing to O-Disha

Thank you for your interest in contributing to O-Disha! We welcome contributions from the community and are excited to work with you to build an amazing AI-powered career recommendation platform.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment. We expect all contributors to:

- Be respectful and considerate of others
- Accept constructive criticism gracefully
- Focus on what is best for the community and project
- Show empathy towards other community members

## How to Contribute

### Reporting Bugs

Before creating a bug report:
1. **Search existing issues** to avoid duplicates
2. **Check if the issue has been fixed** in the latest version
3. **Collect relevant information** (logs, screenshots, environment details)

When creating a bug report:
- Use the bug report template
- Provide a clear, descriptive title
- Include detailed reproduction steps
- Describe the expected vs. actual behavior
- Include screenshots if applicable
- Provide environment details (OS, browser, versions)

### Suggesting Features

Before suggesting a feature:
1. **Search existing issues** to see if it's already proposed
2. **Consider the scope** - does it fit the project's goals?
3. **Think about use cases** - who will benefit from this?

When suggesting a feature:
- Use the feature request template
- Explain the problem it solves
- Describe the proposed solution
- Consider alternative approaches
- Provide user stories and acceptance criteria

### Code Contributions

## Setup Development Environment

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Git

### Initial Setup

1. **Fork the repository** on GitHub
2. **Clone your fork:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/O_Disha.git
   cd O_Disha
   ```

3. **Add upstream remote:**
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/O_Disha.git
   ```

4. **Start infrastructure services:**
   ```bash
   docker-compose up -d
   ```

5. **Set up backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your configuration
   ```

6. **Set up frontend:**
   ```bash
   cd frontend
   npm install
   cp .env.local.example .env.local
   # Edit .env.local with your configuration
   ```

7. **Run tests to verify setup:**
   ```bash
   # Backend tests
   cd backend
   pytest

   # Frontend tests (when available)
   cd frontend
   npm test
   ```

## Branching Strategy

We use Git Flow branching model:

- `main` - Production-ready code, always stable
- `develop` - Integration branch for features, staging-ready
- `feature/feature-name` - New features
- `bugfix/bug-name` - Bug fixes for develop
- `hotfix/issue-name` - Urgent production fixes
- `release/version` - Release preparation

### Creating a Branch

```bash
# Update your local develop branch
git checkout develop
git pull upstream develop

# Create a feature branch
git checkout -b feature/your-feature-name

# Create a bugfix branch
git checkout -b bugfix/your-bug-name
```

## Commit Message Convention

We follow Conventional Commits specification:

**Format:** `<type>(<scope>): <subject>`

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, semicolons, etc.)
- `refactor`: Code refactoring without behavior changes
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `build`: Build system or dependency changes
- `ci`: CI/CD configuration changes
- `chore`: Other changes (maintenance, tooling)

**Examples:**
```bash
feat(backend): add career recommendation API endpoint
fix(frontend): resolve authentication token expiry issue
docs(readme): update setup instructions for Windows
style(backend): format code with Black
refactor(frontend): simplify dashboard component logic
test(backend): add tests for student profile API
chore(deps): update fastapi to 0.104.1
```

**Commit Message Best Practices:**
- Use imperative mood ("add" not "added")
- Don't capitalize first letter
- No period at the end
- Limit subject line to 50 characters
- Add body for complex changes (wrap at 72 characters)

## Pull Request Process

### Before Creating a PR

1. **Sync with upstream:**
   ```bash
   git checkout develop
   git pull upstream develop
   git checkout your-branch
   git rebase develop
   ```

2. **Make atomic commits:**
   - Each commit should be a logical unit
   - Commit messages should be clear and descriptive

3. **Run tests:**
   ```bash
   # Backend
   cd backend
   pytest
   black .
   pylint **/*.py

   # Frontend
   cd frontend
   npm test
   npm run lint
   npm run type-check
   ```

4. **Update documentation:**
   - Update README if needed
   - Add/update code comments
   - Update API documentation

### Creating the PR

1. **Push to your fork:**
   ```bash
   git push origin your-branch
   ```

2. **Open PR on GitHub:**
   - Target the `develop` branch (not `main`)
   - Fill out the PR template completely
   - Add relevant labels
   - Link related issues

3. **PR Title Format:**
   - `[Feature] Brief description`
   - `[Bugfix] Brief description`
   - `[Refactor] Brief description`
   - `[Docs] Brief description`

### PR Guidelines

- **Keep PRs focused:** One feature or fix per PR
- **Keep PRs small:** Aim for <500 lines of changes
- **Add tests:** Include tests for new features and bug fixes
- **Update documentation:** Reflect changes in relevant docs
- **Self-review:** Review your own code before requesting review
- **Be responsive:** Address review comments promptly

### Review Process

1. At least one approval required before merging
2. All CI checks must pass
3. No merge conflicts
4. Maintainer will merge using "Squash and merge"

## Code Style Guidelines

### Python (Backend)

**General Rules:**
- Follow PEP 8 style guide
- Use Black for code formatting (line length: 100)
- Use type hints for all function parameters and return values
- Write docstrings for all public functions (Google style)

**Example:**
```python
from typing import List, Optional

def get_student_recommendations(
    student_id: int,
    limit: int = 10,
    category: Optional[str] = None
) -> List[dict]:
    """
    Get career recommendations for a student.
    
    Args:
        student_id: Unique identifier for the student
        limit: Maximum number of recommendations to return
        category: Optional category filter (e.g., "IT", "Core")
    
    Returns:
        List of recommendation dictionaries with career details
    
    Raises:
        ValueError: If student_id is invalid
        HTTPException: If student not found
    """
    # Implementation
    pass
```

**Best Practices:**
- Maximum function length: 50 lines
- Maximum file length: 500 lines
- Use list comprehensions for simple transformations
- Avoid nested loops >2 levels deep
- Use context managers for resource management
- Handle exceptions appropriately

**Naming Conventions:**
- Classes: `PascalCase` (e.g., `StudentProfile`)
- Functions: `snake_case` (e.g., `get_student_by_id`)
- Constants: `UPPER_CASE` (e.g., `MAX_RETRIES`)
- Private methods: `_leading_underscore` (e.g., `_internal_method`)

### TypeScript (Frontend)

**General Rules:**
- Follow Airbnb TypeScript style guide
- Use Prettier for code formatting
- Use TypeScript strict mode
- Prefer functional components with hooks
- Use meaningful, descriptive variable names

**Example:**
```typescript
import { useState, useEffect } from 'react';

interface StudentProfile {
  id: number;
  name: string;
  branch: string;
  cgpa: number;
}

export function StudentDashboard() {
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchProfile() {
      try {
        const response = await api.get<StudentProfile>('/api/students/profile');
        setProfile(response.data);
      } catch (error) {
        console.error('Failed to fetch profile:', error);
      } finally {
        setLoading(false);
      }
    }

    fetchProfile();
  }, []);

  if (loading) return <div>Loading...</div>;
  if (!profile) return <div>Profile not found</div>;

  return (
    <div>
      <h1>{profile.name}</h1>
      <p>CGPA: {profile.cgpa}</p>
    </div>
  );
}
```

**Best Practices:**
- Extract complex logic into custom hooks
- Use TypeScript interfaces for props
- Avoid inline styles (use Tailwind classes)
- Keep components focused and single-purpose
- Use React Query for data fetching
- Memoize expensive computations

**Naming Conventions:**
- Components: `PascalCase` (e.g., `StudentCard`)
- Hooks: `camelCase` with `use` prefix (e.g., `useStudentData`)
- Utilities: `camelCase` (e.g., `formatDate`)
- Constants: `UPPER_CASE` (e.g., `API_BASE_URL`)

## Testing Guidelines

### Backend Tests

**Test Structure:**
```python
def test_get_student_profile_success():
    """Test successful retrieval of student profile"""
    # Arrange
    student_id = 1
    
    # Act
    response = client.get(f"/api/students/{student_id}")
    
    # Assert
    assert response.status_code == 200
    assert response.json()["id"] == student_id
```

**Best Practices:**
- Write tests for all business logic
- Aim for >80% code coverage
- Test happy paths and edge cases
- Test error handling
- Use descriptive test names
- Use fixtures for test data
- Mock external dependencies

### Frontend Tests

**Test Structure:**
```typescript
describe('StudentDashboard', () => {
  it('displays student profile when loaded', async () => {
    // Arrange
    const mockProfile = { id: 1, name: 'John Doe', cgpa: 8.5 };
    jest.spyOn(api, 'get').mockResolvedValue({ data: mockProfile });
    
    // Act
    render(<StudentDashboard />);
    
    // Assert
    await waitFor(() => {
      expect(screen.getByText('John Doe')).toBeInTheDocument();
    });
  });
});
```

**Best Practices:**
- Test component behavior, not implementation
- Use React Testing Library
- Test user interactions
- Mock API calls
- Test loading and error states

## Documentation

### Code Documentation

- Add comments for complex logic
- Explain "why" not "what" in comments
- Keep comments up-to-date with code changes
- Use JSDoc/docstring format for functions

### README Updates

Update READMEs when:
- Adding new features
- Changing setup process
- Adding new dependencies
- Changing configuration

### API Documentation

- FastAPI auto-generates OpenAPI docs
- Add clear descriptions to endpoints
- Document request/response schemas
- Include example requests

## Review Guidelines

### As a Reviewer

- Be respectful and constructive
- Ask questions to understand intent
- Suggest improvements, don't demand
- Approve when satisfied with quality
- Check for:
  - Correctness
  - Code quality
  - Test coverage
  - Documentation
  - Performance
  - Security

### Responding to Reviews

- Thank reviewers for their time
- Respond to all comments
- Ask for clarification if needed
- Make requested changes or explain why not
- Re-request review after changes

## Database Migrations

### Creating Migrations

```bash
cd backend
alembic revision --autogenerate -m "Add student skills table"
```

### Testing Migrations

```bash
# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Migration Best Practices

- Review auto-generated migrations
- Test both upgrade and downgrade
- Don't mix schema and data changes
- Document breaking changes

## Questions?

If you have questions:
- Open a GitHub Discussion
- Ask in PR comments
- Contact maintainers

Thank you for contributing to O-Disha! 🚀

