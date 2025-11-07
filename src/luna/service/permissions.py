"""
Permission and security model for Luna actions.

Implements:
- Risk level classification
- Permission checking
- User confirmation flow
- Audit logging
"""

from enum import Enum
from typing import Any

import structlog

from luna.config import Settings, get_settings
from luna.logging import audit_log


class RiskLevel(Enum):
    """Risk levels for actions."""

    SAFE = "safe"  # No confirmation needed
    LOW = "low"  # Log but allow
    MEDIUM = "medium"  # Confirm if setting enabled
    HIGH = "high"  # Always confirm
    CRITICAL = "critical"  # Confirm + audit trail


class Permission(Enum):
    """Action permissions that can be granted or denied."""

    FILE_READ = "file_read"
    FILE_WRITE = "file_write"
    FILE_DELETE = "file_delete"
    NETWORK_REQUEST = "network_request"
    SYSTEM_COMMAND = "system_command"
    EMAIL_SEND = "email_send"
    BROWSER_CONTROL = "browser_control"


class PermissionChecker:
    """
    Check permissions and manage confirmations for actions.

    This class enforces Luna's security model.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize permission checker.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)

    def _get_permission_setting(self, permission: Permission) -> bool:
        """
        Get the configured setting for a permission.

        Args:
            permission: Permission to check

        Returns:
            Whether permission is allowed by configuration
        """
        permission_map = {
            Permission.FILE_READ: self.settings.allow_file_read,
            Permission.FILE_WRITE: self.settings.allow_file_write,
            Permission.FILE_DELETE: self.settings.allow_file_delete,
            Permission.NETWORK_REQUEST: self.settings.allow_network_requests,
            Permission.SYSTEM_COMMAND: self.settings.allow_system_commands,
            Permission.EMAIL_SEND: self.settings.allow_email_send,
            Permission.BROWSER_CONTROL: self.settings.allow_browser_control,
        }
        return permission_map.get(permission, False)

    def _requires_confirmation(self, risk_level: RiskLevel) -> bool:
        """
        Determine if an action requires user confirmation.

        Args:
            risk_level: Risk level of the action

        Returns:
            Whether confirmation is required
        """
        if risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            return True

        if risk_level == RiskLevel.MEDIUM and self.settings.require_confirmation_high_risk:
            return True

        return False

    def check_permission(
        self,
        permission: Permission,
        risk_level: RiskLevel,
        action_name: str,
        resource: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> tuple[bool, str | None]:
        """
        Check if an action is permitted.

        Args:
            permission: Required permission
            risk_level: Risk level of the action
            action_name: Human-readable action name
            resource: Resource being acted upon
            details: Additional context

        Returns:
            Tuple of (is_allowed, denial_reason)
        """
        # Check if permission is enabled in settings
        if not self._get_permission_setting(permission):
            reason = f"Permission {permission.value} is disabled in configuration"
            self.logger.warning(
                "permission_denied",
                permission=permission.value,
                action=action_name,
                reason=reason,
            )
            audit_log(
                action=action_name,
                user="luna",
                resource=resource,
                result="denied",
                details={"reason": reason, "permission": permission.value, **(details or {})},
            )
            return False, reason

        # Check if confirmation is required
        if self._requires_confirmation(risk_level):
            self.logger.info(
                "confirmation_required",
                permission=permission.value,
                action=action_name,
                risk_level=risk_level.value,
            )
            # TODO: Implement actual user confirmation UI
            # For now, we'll deny high-risk actions if confirmation is required
            # This will be replaced with actual UI confirmation
            if risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
                reason = f"Action requires user confirmation (risk level: {risk_level.value})"
                audit_log(
                    action=action_name,
                    user="luna",
                    resource=resource,
                    result="pending_confirmation",
                    details={
                        "risk_level": risk_level.value,
                        "permission": permission.value,
                        **(details or {}),
                    },
                )
                return False, reason

        # Permission granted
        self.logger.info(
            "permission_granted",
            permission=permission.value,
            action=action_name,
            risk_level=risk_level.value,
        )

        if risk_level != RiskLevel.SAFE:
            audit_log(
                action=action_name,
                user="luna",
                resource=resource,
                result="allowed",
                details={
                    "risk_level": risk_level.value,
                    "permission": permission.value,
                    **(details or {}),
                },
            )

        return True, None

    def is_sandboxed_execution_required(self, risk_level: RiskLevel) -> bool:
        """
        Determine if action should run in sandbox.

        Args:
            risk_level: Risk level of the action

        Returns:
            Whether sandboxing is required
        """
        if not self.settings.sandbox_enabled:
            return False

        return risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)

