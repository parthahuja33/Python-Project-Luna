# Contributing to Luna

Thank you for your interest in contributing to Luna! This document provides guidelines and instructions for contributing.

## 🌟 Ways to Contribute

- 🐛 Report bugs
- 💡 Suggest new features or actions
- 📝 Improve documentation
- 🧪 Write tests
- 🔧 Fix issues
- 🎨 Improve UI/UX
- 🌐 Add translations

## 🚀 Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/Python-Project-Luna.git
cd Python-Project-Luna
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Set up pre-commit hooks
pre-commit install

# Copy environment template
cp .env.example .env
# Edit .env with your settings
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

## 📋 Development Guidelines

### Code Style

We follow strict code quality standards:

- **Formatter**: Black (line length: 100)
- **Linter**: Ruff
- **Type Checker**: MyPy (strict mode)
- **Docstrings**: Google style

```python
def my_function(param: str) -> str:
    """
    Short description.

    Longer description if needed.

    Args:
        param: Parameter description

    Returns:
        Return value description

    Raises:
        ValueError: When something goes wrong
    """
    return f"Result: {param}"
```

### Type Hints

All functions must have type hints:

```python
# ✓ Good
def process_data(data: list[str]) -> dict[str, int]:
    return {item: len(item) for item in data}

# ✗ Bad
def process_data(data):
    return {item: len(item) for item in data}
```

### Testing

- Write tests for all new features
- Maintain >85% code coverage
- Test both success and failure cases

```python
# tests/unit/test_my_feature.py
import pytest

def test_my_feature_success():
    """Test successful execution."""
    result = my_feature("input")
    assert result == "expected"

def test_my_feature_failure():
    """Test error handling."""
    with pytest.raises(ValueError):
        my_feature("invalid")
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=luna --cov-report=html

# Run specific test
pytest tests/unit/test_config.py -v

# Run only unit tests
pytest tests/unit/
```

### Code Quality Checks

Before committing, run:

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/ --fix

# Type check
mypy src/luna --strict

# Or run all checks
./scripts/run_checks.sh  # Linux/Mac
scripts\run_checks.bat   # Windows
```

## 🎯 Adding New Actions

Actions are the core of Luna's functionality. Here's how to add one:

### 1. Create Action Module

```python
# src/luna/actions/my_actions.py
import structlog
from luna.actions.registry import register_action
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel

logger = structlog.get_logger(__name__)

@register_action(
    name="my_action",
    description="Clear description of what this action does",
    parameters=[
        ToolParameter(
            name="input_param",
            type=ToolParameterType.STRING,
            description="Description of parameter",
            required=True,
        )
    ],
    permission=Permission.NETWORK_REQUEST,  # Choose appropriate permission
    risk_level=RiskLevel.SAFE,  # Choose appropriate risk level
)
def my_action(input_param: str) -> str:
    """
    Execute my action.

    Args:
        input_param: Input parameter

    Returns:
        Result string

    Raises:
        ValueError: If input is invalid
    """
    logger.info("my_action_executing", input=input_param)
    
    try:
        # Your implementation here
        result = f"Processed: {input_param}"
        return result
    except Exception as e:
        logger.error("my_action_failed", error=str(e))
        raise
```

### 2. Import in App

Add import to `src/luna/app.py`:

```python
def _register_actions(self) -> None:
    """Register all available actions."""
    from luna.actions import (
        email_actions,
        file_actions,
        os_actions,
        web_actions,
        my_actions,  # Add your module
    )
```

### 3. Write Tests

```python
# tests/unit/test_my_actions.py
import pytest
from luna.actions.my_actions import my_action

def test_my_action_success():
    """Test successful execution."""
    result = my_action("test input")
    assert "Processed" in result

def test_my_action_invalid_input():
    """Test error handling."""
    with pytest.raises(ValueError):
        my_action("")
```

### 4. Test Integration

```bash
# Test your action
luna test-action my_action input_param="test"

# Run all tests
pytest tests/unit/test_my_actions.py
```

### 5. Document

Add your action to README.md in the "Available Actions" table.

## 🐛 Reporting Bugs

### Before Reporting

1. Check [existing issues](https://github.com/yourusername/Python-Project-Luna/issues)
2. Run `luna doctor` to check your setup
3. Try with latest version

### Bug Report Template

```markdown
**Describe the bug**
Clear description of what went wrong.

**To Reproduce**
1. Run command: `luna ...`
2. Do action: ...
3. See error

**Expected behavior**
What you expected to happen.

**Environment**
- OS: [e.g., Windows 11, macOS 14, Ubuntu 22.04]
- Python version: [e.g., 3.11.5]
- Luna version: [e.g., 2.0.0]
- LAM provider: [e.g., Anthropic]

**Logs**
```
Paste relevant logs from ~/.luna/logs/luna.log
```

**Additional context**
Any other relevant information.
```

## 💡 Suggesting Features

### Feature Request Template

```markdown
**Feature Description**
Clear description of the feature.

**Use Case**
Why is this feature useful? What problem does it solve?

**Proposed Implementation**
(Optional) Ideas on how to implement it.

**Alternatives Considered**
Other ways to achieve the same goal.

**Additional Context**
Screenshots, mockups, examples, etc.
```

## 📝 Pull Request Process

### 1. Prepare Your PR

```bash
# Make sure you're on your branch
git checkout feature/your-feature

# Update from main
git fetch upstream
git rebase upstream/main

# Run all checks
./scripts/run_checks.sh

# Commit your changes
git add .
git commit -m "feat: add amazing feature"
```

### 2. Commit Message Format

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(actions): add calendar integration
fix(ui): resolve overlay positioning on multi-monitor setup
docs: update installation instructions for Windows
test(config): add tests for environment variable loading
```

### 3. Create Pull Request

1. Push to your fork:
   ```bash
   git push origin feature/your-feature
   ```

2. Go to GitHub and create a Pull Request

3. Fill out the PR template:
   ```markdown
   ## Description
   Brief description of changes.

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update

   ## Testing
   - [ ] Tests pass locally
   - [ ] Added new tests
   - [ ] Updated documentation

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-review completed
   - [ ] Comments added for complex code
   - [ ] Documentation updated
   - [ ] No new warnings
   - [ ] Tests added and passing
   ```

### 4. Review Process

- Maintainers will review your PR
- Address any feedback
- Once approved, your PR will be merged

## 🏗️ Architecture Guidelines

### Module Organization

```
src/luna/
├── app.py           # Orchestration (keep minimal)
├── config.py        # Configuration only
├── logging.py       # Logging setup only
├── service/         # Background service logic
├── wake/            # Wake detection (hotword/hotkey)
├── ui/              # UI components
├── lam_client/      # LAM integration
└── actions/         # Action implementations
    ├── registry.py  # Registration system
    └── *_actions.py # Action groups
```

### Design Principles

1. **Separation of Concerns**: Each module has one clear responsibility
2. **Dependency Injection**: Pass dependencies explicitly
3. **Configuration over Code**: Use settings for behavior
4. **Fail Gracefully**: Handle errors, don't crash
5. **Log Everything**: Structured logging for debugging
6. **Type Safety**: Comprehensive type hints

### Adding Dependencies

1. Add to `pyproject.toml` under `dependencies`
2. Document why it's needed
3. Check license compatibility (must be MIT-compatible)
4. Minimize dependencies (prefer stdlib when possible)

## 🔒 Security Guidelines

- Never commit API keys or secrets
- Use `.env` for sensitive configuration
- Validate all user inputs
- Sandbox risky operations
- Log security-relevant events
- Follow principle of least privilege

## 📚 Documentation

### Docstrings

Required for:
- All public functions/classes
- All modules (module-level docstring)

```python
"""Module description.

Longer description if needed.
"""

class MyClass:
    """Class description."""

    def my_method(self, param: str) -> bool:
        """
        Method description.

        Args:
            param: Parameter description

        Returns:
            Return description
        """
        pass
```

### README Updates

Update README.md when:
- Adding new actions
- Changing CLI commands
- Adding configuration options
- Changing architecture

## 🎨 UI/UX Contributions

- Follow existing design language
- Ensure accessibility (keyboard navigation)
- Test on multiple screen sizes
- Maintain animation performance
- Use theme colors from `theme.py`

## ❓ Questions?

- Open a [Discussion](https://github.com/yourusername/Python-Project-Luna/discussions)
- Ask in PR comments
- Check existing documentation

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Luna! 🌙

