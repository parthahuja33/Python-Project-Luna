"""Integration tests for action execution flow."""

import pytest

from luna.actions.registry import ActionRegistry, get_registry
from luna.config import Settings


@pytest.mark.asyncio
async def test_web_search_action_flow(test_settings: Settings) -> None:
    """Test complete web search action flow."""
    # Enable network requests for this test
    test_settings.allow_network_requests = True

    # Import to register actions
    from luna.actions import web_actions

    registry = get_registry(test_settings)

    # Execute web search action
    result = await registry.execute(
        "web_search",
        {"query": "Python programming"},
    )

    assert result.success is True
    assert "Python programming" in str(result.result)


@pytest.mark.asyncio
async def test_file_read_action_flow(test_settings: Settings, temp_dir) -> None:
    """Test file reading action flow."""
    # Create a test file
    test_file = temp_dir / "test.txt"
    test_file.write_text("Hello from Luna!")

    # Enable file reading
    test_settings.allow_file_read = True

    from luna.actions import file_actions

    registry = get_registry(test_settings)

    # Execute read action
    result = await registry.execute(
        "read_file",
        {"file_path": str(test_file)},
    )

    assert result.success is True
    assert "Hello from Luna!" in result.result


@pytest.mark.asyncio
async def test_permission_denial_flow(test_settings: Settings) -> None:
    """Test that permission denials work correctly."""
    # Disable file writing
    test_settings.allow_file_write = False

    from luna.actions import file_actions

    registry = get_registry(test_settings)

    # Try to create a file (should be denied)
    result = await registry.execute(
        "create_file",
        {"file_path": "/tmp/test.txt", "content": "test"},
    )

    assert result.success is False
    assert "denied" in result.error.lower()


@pytest.mark.asyncio
async def test_multiple_actions_in_sequence(test_settings: Settings, temp_dir) -> None:
    """Test executing multiple actions in sequence."""
    test_settings.allow_file_read = True

    from luna.actions import file_actions, os_actions

    registry = get_registry(test_settings)

    # Action 1: Get time
    result1 = await registry.execute("get_current_time", {})
    assert result1.success is True

    # Action 2: Get system info
    result2 = await registry.execute("get_system_info", {})
    assert result2.success is True

    # Both should succeed independently
    assert "time" in result1.result.lower() or "date" in result1.result.lower()
    assert "Platform" in result2.result or "Python" in result2.result

