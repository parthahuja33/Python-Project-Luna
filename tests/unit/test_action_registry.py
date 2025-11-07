"""Tests for action registry."""

import pytest

from luna.actions.registry import Action, ActionRegistry
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel


@pytest.fixture
def registry(test_settings) -> ActionRegistry:
    """Create action registry with test settings."""
    return ActionRegistry(test_settings)


def test_register_action(registry: ActionRegistry) -> None:
    """Test action registration."""
    def test_handler(param: str) -> str:
        return f"Result: {param}"

    action = Action(
        name="test_action",
        description="A test action",
        handler=test_handler,
        parameters=[
            ToolParameter(
                name="param",
                type=ToolParameterType.STRING,
                description="A parameter",
                required=True,
            )
        ],
        risk_level=RiskLevel.SAFE,
    )

    registry.register(action)

    assert registry.get_action("test_action") is not None
    assert len(registry.list_actions()) > 0


def test_get_action(registry: ActionRegistry) -> None:
    """Test retrieving actions."""
    def handler() -> str:
        return "test"

    action = Action(
        name="my_action",
        description="Test",
        handler=handler,
    )

    registry.register(action)

    retrieved = registry.get_action("my_action")
    assert retrieved is not None
    assert retrieved.name == "my_action"

    missing = registry.get_action("nonexistent")
    assert missing is None


def test_get_tools(registry: ActionRegistry) -> None:
    """Test converting actions to tools."""
    def handler() -> str:
        return "test"

    action = Action(
        name="test_tool",
        description="A test tool",
        handler=handler,
    )

    registry.register(action)

    tools = registry.get_tools()
    assert len(tools) > 0

    tool = next(t for t in tools if t.name == "test_tool")
    assert tool.description == "A test tool"


@pytest.mark.asyncio
async def test_execute_action_success(registry: ActionRegistry) -> None:
    """Test successful action execution."""
    def handler(name: str) -> str:
        return f"Hello, {name}!"

    action = Action(
        name="greet",
        description="Greet someone",
        handler=handler,
        permission=Permission.NETWORK_REQUEST,
        risk_level=RiskLevel.SAFE,
    )

    registry.register(action)

    result = await registry.execute("greet", {"name": "World"})

    assert result.success is True
    assert result.result == "Hello, World!"


@pytest.mark.asyncio
async def test_execute_action_permission_denied(test_settings) -> None:
    """Test action execution with denied permission."""
    test_settings.allow_file_write = False
    registry = ActionRegistry(test_settings)

    def handler() -> str:
        return "Should not execute"

    action = Action(
        name="write_file",
        description="Write a file",
        handler=handler,
        permission=Permission.FILE_WRITE,
        risk_level=RiskLevel.MEDIUM,
    )

    registry.register(action)

    result = await registry.execute("write_file", {})

    assert result.success is False
    assert "denied" in result.error.lower()


@pytest.mark.asyncio
async def test_execute_nonexistent_action(registry: ActionRegistry) -> None:
    """Test executing non-existent action."""
    result = await registry.execute("nonexistent", {})

    assert result.success is False
    assert "not found" in result.error.lower()


@pytest.mark.asyncio
async def test_execute_action_error(registry: ActionRegistry) -> None:
    """Test action execution with error."""
    def handler() -> str:
        raise ValueError("Test error")

    action = Action(
        name="failing_action",
        description="An action that fails",
        handler=handler,
        risk_level=RiskLevel.SAFE,
    )

    registry.register(action)

    result = await registry.execute("failing_action", {})

    assert result.success is False
    assert "Test error" in result.error

