@echo off
REM Run all code quality checks (Windows version)

echo Running Luna Code Quality Checks
echo ====================================

echo.
echo 1. Running Black (formatter check)...
python -m black --check src\ tests\

echo.
echo 2. Running Ruff (linter)...
python -m ruff check src\ tests\

echo.
echo 3. Running MyPy (type checker)...
python -m mypy src\luna --strict --ignore-missing-imports

echo.
echo 4. Running Tests with Coverage...
python -m pytest --cov=luna --cov-report=term --cov-report=html -v

echo.
echo All checks complete!
echo.
echo Coverage report available at: htmlcov\index.html
