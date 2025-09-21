# Contributing to Blood Test Management System

Thank you for your interest in contributing to the Blood Test Management System! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites
- Node.js (v18 or higher)
- Python (v3.8 or higher)
- Git
- Basic knowledge of React/Next.js and Django

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/blood-test-management-system.git
   cd blood-test-management-system
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   python manage.py migrate --settings=blood_test_system.settings_simple
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

4. **Start Development Servers**
   ```bash
   # Backend (Terminal 1)
   cd backend
   python manage.py runserver --settings=blood_test_system.settings_simple
   
   # Frontend (Terminal 2)
   cd frontend
   npm run dev
   ```

## 📋 How to Contribute

### 🐛 Reporting Bugs

1. **Check existing issues** to avoid duplicates
2. **Use the bug report template** when creating new issues
3. **Provide detailed information**:
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, browser, versions)

### 💡 Suggesting Features

1. **Check existing feature requests**
2. **Use the feature request template**
3. **Provide clear description**:
   - Problem the feature solves
   - Proposed solution
   - Alternative solutions considered
   - Additional context

### 🔧 Code Contributions

#### Branch Naming Convention
- `feature/feature-name` - New features
- `bugfix/bug-description` - Bug fixes
- `hotfix/critical-fix` - Critical fixes
- `docs/documentation-update` - Documentation updates

#### Commit Message Format
```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(auth): add password reset functionality
fix(payments): resolve payment processing error
docs(readme): update installation instructions
```

#### Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow coding standards
   - Add tests for new functionality
   - Update documentation if needed

3. **Test your changes**
   ```bash
   # Frontend tests
   cd frontend && npm run test
   
   # Backend tests
   cd backend && python manage.py test
   ```

4. **Commit and push**
   ```bash
   git add .
   git commit -m "feat(scope): your descriptive message"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request**
   - Use the PR template
   - Link related issues
   - Provide clear description of changes
   - Add screenshots for UI changes

## 📝 Coding Standards

### Frontend (React/TypeScript)

#### File Structure
```
src/
├── app/                 # Next.js app router pages
├── components/          # Reusable components
│   ├── ui/             # Basic UI components
│   └── pages/          # Page-specific components
├── hooks/              # Custom React hooks
├── lib/                # Utility functions
└── types/              # TypeScript definitions
```

#### Naming Conventions
- **Components**: PascalCase (`UserProfile.tsx`)
- **Hooks**: camelCase starting with 'use' (`useAuth.ts`)
- **Utilities**: camelCase (`formatDate.ts`)
- **Types**: PascalCase (`User`, `ApiResponse`)

#### Code Style
```typescript
// ✅ Good
interface User {
  id: number;
  email: string;
  firstName: string;
}

const UserCard: React.FC<{ user: User }> = ({ user }) => {
  return (
    <div className="p-4 border rounded-lg">
      <h3 className="font-semibold">{user.firstName}</h3>
      <p className="text-gray-600">{user.email}</p>
    </div>
  );
};

// ❌ Avoid
const usercard = (props) => {
  return <div style={{padding: '16px'}}>{props.user.firstName}</div>
}
```

### Backend (Django/Python)

#### File Structure
```
apps/
├── authentication/      # User auth app
├── tests/              # Blood tests app
├── reports/            # Reports app
└── payments/           # Payments app
```

#### Naming Conventions
- **Models**: PascalCase (`User`, `BloodTest`)
- **Views**: snake_case (`user_profile_view`)
- **URLs**: kebab-case (`/api/blood-tests/`)
- **Files**: snake_case (`user_serializers.py`)

#### Code Style
```python
# ✅ Good
class BloodTestSerializer(serializers.ModelSerializer):
    """Serializer for BloodTest model."""
    
    class Meta:
        model = BloodTest
        fields = ['id', 'name', 'description', 'price']
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be positive")
        return value

# ❌ Avoid
class bloodtestserializer(serializers.ModelSerializer):
    class Meta:
        model = BloodTest
        fields = '__all__'
```

## 🧪 Testing Guidelines

### Frontend Testing
- **Unit Tests**: Test individual components and functions
- **Integration Tests**: Test component interactions
- **E2E Tests**: Test complete user workflows

```typescript
// Example component test
import { render, screen } from '@testing-library/react';
import { UserCard } from './UserCard';

test('displays user information', () => {
  const user = { id: 1, email: 'test@example.com', firstName: 'John' };
  render(<UserCard user={user} />);
  
  expect(screen.getByText('John')).toBeInTheDocument();
  expect(screen.getByText('test@example.com')).toBeInTheDocument();
});
```

### Backend Testing
- **Unit Tests**: Test models, serializers, and utilities
- **API Tests**: Test API endpoints
- **Integration Tests**: Test complete workflows

```python
# Example API test
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth.models import User

class BloodTestAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_get_blood_tests(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/tests/')
        self.assertEqual(response.status_code, 200)
```

## 📚 Documentation

### Code Documentation
- **Functions**: Document parameters, return values, and purpose
- **Components**: Document props and usage examples
- **APIs**: Document endpoints, parameters, and responses

### README Updates
- Update installation instructions for new dependencies
- Add new feature descriptions
- Update API documentation for new endpoints

## 🔍 Code Review Process

### For Contributors
- Ensure all tests pass
- Follow coding standards
- Update documentation
- Respond to feedback promptly

### For Reviewers
- Check functionality and code quality
- Verify tests are adequate
- Ensure documentation is updated
- Provide constructive feedback

## 🏷️ Release Process

### Version Numbering
We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist
- [ ] All tests passing
- [ ] Documentation updated
- [ ] Version numbers updated
- [ ] Changelog updated
- [ ] Security review completed

## 📞 Getting Help

- **Discord**: Join our community server
- **Issues**: Create an issue for bugs or questions
- **Discussions**: Use GitHub Discussions for general questions
- **Email**: Contact maintainers directly for sensitive issues

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Annual contributor highlights

Thank you for contributing to the Blood Test Management System! 🩸✨
