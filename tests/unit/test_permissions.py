"""Tests for permission system."""

import pytest

from luna.config import Settings
from luna.service.permissions import Permission, PermissionChecker, RiskLevel


@pytest.fixture
def checker() -> PermissionChecker:
    """Create permission checker with test settings."""
    settings = Settings(
        allow_file_read=True,
        allow_file_write=False,
        allow_file_delete=False,
        allow_system_commands=False,
        require_confirmation_high_risk=True,
    )
    return PermissionChecker(settings)


def test_safe_action_allowed(checker: PermissionChecker) -> None:
    """Test that safe actions are allowed."""
    allowed, reason = checker.check_permission(
        permission=Permission.FILE_READ,
        risk_level=RiskLevel.SAFE,
        action_name="read_file",
    )

    assert allowed is True
    assert reason is None


def test_disabled_permission_denied(checker: PermissionChecker) -> None:
    """Test that disabled permissions are denied."""
    allowed, reason = checker.check_permission(
        permission=Permission.FILE_WRITE,
        risk_level=RiskLevel.MEDIUM,
        action_name="write_file",
    )

    assert allowed is False
    assert "disabled" in reason.lower()


def test_high_risk_requires_confirmation(checker: PermissionChecker) -> None:
    """Test that high-risk actions require confirmation."""
    allowed, reason = checker.check_permission(
        permission=Permission.FILE_DELETE,
        risk_level=RiskLevel.HIGH,
        action_name="delete_file",
    )

    assert allowed is False
    assert "confirmation" in reason.lower()


def test_critical_always_requires_confirmation(checker: PermissionChecker) -> None:
    """Test that critical actions always require confirmation."""
    # Even if the permission is enabled
    settings = Settings(allow_system_commands=True)
    checker = PermissionChecker(settings)

    allowed, reason = checker.check_permission(
        permission=Permission.SYSTEM_COMMAND,
        risk_level=RiskLevel.CRITICAL,
        action_name="execute_command",
    )

    assert allowed is False
    assert "confirmation" in reason.lower()


def test_sandbox_requirement() -> None:
    """Test sandbox requirement logic."""
    settings = Settings(sandbox_enabled=True)
    checker = PermissionChecker(settings)

    assert checker.is_sandboxed_execution_required(RiskLevel.SAFE) is False
    assert checker.is_sandboxed_execution_required(RiskLevel.LOW) is False
    assert checker.is_sandboxed_execution_required(RiskLevel.HIGH) is True
    assert checker.is_sandboxed_execution_required(RiskLevel.CRITICAL) is True


def test_sandbox_disabled() -> None:
    """Test that sandbox can be disabled."""
    settings = Settings(sandbox_enabled=False)
    checker = PermissionChecker(settings)

    assert checker.is_sandboxed_execution_required(RiskLevel.CRITICAL) is False

