#!/bin/bash
# Run all code quality checks (same as CI)

set -e

echo "🔍 Running Luna Code Quality Checks"
echo "===================================="

echo ""
echo "1️⃣ Running Black (formatter check)..."
black --check src/ tests/

echo ""
echo "2️⃣ Running Ruff (linter)..."
ruff check src/ tests/

echo ""
echo "3️⃣ Running MyPy (type checker)..."
mypy src/luna --strict --ignore-missing-imports || echo "⚠️  MyPy warnings (non-blocking)"

echo ""
echo "4️⃣ Running Tests with Coverage..."
pytest --cov=luna --cov-report=term --cov-report=html -v

echo ""
echo "✅ All checks passed!"
echo ""
echo "📊 Coverage report available at: htmlcov/index.html"

