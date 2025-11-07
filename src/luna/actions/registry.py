"""
Action registry for Luna.

Manages discovery, registration, and execution of actions/tools.
"""

import asyncio
from typing import Any, Callable

import structlog

from luna.config import Settings, get_settings
from luna.lam_client.schema import Tool, ToolParameter, ToolResult
from luna.logging import audit_log
from luna.service.permissions import Permission, PermissionChecker, RiskLevel


class Action:
    """Represents an executable action."""

    def __init__(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        parameters: list[ToolParameter] | None = None,
        permission: Permission | None = None,
        risk_level: RiskLevel = RiskLevel.SAFE,
    ) -> None:
        """
        Initialize action.

        Args:
            name: Action identifier
            description: Human-readable description
            handler: Function to execute action
            parameters: Action parameters
            permission: Required permission
            risk_level: Risk level
        """
        self.name = name
        self.description = description
        self.handler = handler
        self.parameters = parameters or []
        self.permission = permission
        self.risk_level = risk_level

    def to_tool(self) -> Tool:
        """
        Convert action to LAM tool schema.

        Returns:
            Tool schema
        """
        return Tool(
            name=self.name,
            description=self.description,
            parameters=self.parameters,
            risk_level=self.risk_level.value,
            permission=self.permission.value if self.permission else None,
        )


class ActionRegistry:
    """
    Registry for Luna actions.

    Manages action discovery, permission checking, and execution.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize action registry.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)
        self.permission_checker = PermissionChecker(self.settings)
        self._actions: dict[str, Action] = {}

    def register(self, action: Action) -> None:
        """
        Register an action.

        Args:
            action: Action to register
        """
        if action.name in self._actions:
            self.logger.warning("action_already_registered", name=action.name)
            return

        self._actions[action.name] = action
        self.logger.info("action_registered", name=action.name, risk_level=action.risk_level.value)

    def get_action(self, name: str) -> Action | None:
        """
        Get action by name.

        Args:
            name: Action name

        Returns:
            Action or None if not found
        """
        return self._actions.get(name)

    def list_actions(self) -> list[Action]:
        """
        List all registered actions.

        Returns:
            List of actions
        """
        return list(self._actions.values())

    def get_tools(self) -> list[Tool]:
        """
        Get all actions as LAM tools.

        Returns:
            List of tool schemas
        """
        return [action.to_tool() for action in self._actions.values()]

    async def execute(
        self,
        action_name: str,
        parameters: dict[str, Any],
    ) -> ToolResult:
        """
        Execute an action with permission checking.

        Args:
            action_name: Name of action to execute
            parameters: Action parameters

        Returns:
            Tool execution result
        """
        # Get action
        action = self.get_action(action_name)
        if not action:
            error_msg = f"Action not found: {action_name}"
            self.logger.error("action_not_found", name=action_name)
            return ToolResult(
                call_id="",
                success=False,
                error=error_msg,
            )

        # Check permissions
        if action.permission:
            allowed, reason = self.permission_checker.check_permission(
                permission=action.permission,
                risk_level=action.risk_level,
                action_name=action_name,
                resource=str(parameters),
                details={"parameters": parameters},
            )

            if not allowed:
                self.logger.warning(
                    "action_denied",
                    name=action_name,
                    reason=reason,
                )
                return ToolResult(
                    call_id="",
                    success=False,
                    error=f"Permission denied: {reason}",
                )

        # Execute action
        self.logger.info("action_executing", name=action_name, parameters=parameters)

        try:
            # Handle async and sync handlers
            if asyncio.iscoroutinefunction(action.handler):
                result = await action.handler(**parameters)
            else:
                result = action.handler(**parameters)

            self.logger.info("action_completed", name=action_name)

            # Audit log for non-safe actions
            if action.risk_level != RiskLevel.SAFE:
                audit_log(
                    action=action_name,
                    user="luna",
                    resource=str(parameters),
                    result="success",
                    details={"parameters": parameters, "result": str(result)[:200]},
                )

            return ToolResult(
                call_id="",
                success=True,
                result=result,
            )

        except Exception as e:
            self.logger.error(
                "action_execution_failed",
                name=action_name,
                error=str(e),
                exc_info=True,
            )

            audit_log(
                action=action_name,
                user="luna",
                resource=str(parameters),
                result="failure",
                details={"parameters": parameters, "error": str(e)},
            )

            return ToolResult(
                call_id="",
                success=False,
                error=str(e),
            )


# Global registry instance
_global_registry: ActionRegistry | None = None


def get_registry(settings: Settings | None = None) -> ActionRegistry:
    """
    Get global action registry.

    Args:
        settings: Application settings

    Returns:
        Global registry instance
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = ActionRegistry(settings)
    return _global_registry


def register_action(
    name: str,
    description: str,
    parameters: list[ToolParameter] | None = None,
    permission: Permission | None = None,
    risk_level: RiskLevel = RiskLevel.SAFE,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Decorator to register an action.

    Args:
        name: Action name
        description: Action description
        parameters: Action parameters
        permission: Required permission
        risk_level: Risk level

    Returns:
        Decorator function
    """
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        action = Action(
            name=name,
            description=description,
            handler=func,
            parameters=parameters,
            permission=permission,
            risk_level=risk_level,
        )
        get_registry().register(action)
        return func

    return decorator

