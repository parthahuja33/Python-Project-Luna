"""Pytest configuration and fixtures."""

import os
from pathlib import Path
from typing import Generator

import pytest

from luna.config import Settings


@pytest.fixture
def test_settings() -> Settings:
    """
    Create test settings with safe defaults.

    Returns:
        Test settings instance
    """
    return Settings(
        env="testing",
        log_level="DEBUG",
        data_dir=Path("/tmp/luna_test_data"),
        log_dir=Path("/tmp/luna_test_logs"),
        cache_dir=Path("/tmp/luna_test_cache"),
        # Disable external services
        hotword_enabled=False,
        hotkey_enabled=False,
        telemetry_enabled=False,
        # Mock providers
        mock_stt=True,
        mock_tts=True,
        # Safe permissions
        allow_file_read=True,
        allow_file_write=False,
        allow_file_delete=False,
        allow_system_commands=False,
        allow_network_requests=False,
        allow_email_send=False,
        # LAM settings
        lam_provider="anthropic",
        lam_api_key="test-key",
    )


@pytest.fixture
def temp_dir(tmp_path: Path) -> Generator[Path, None, None]:
    """
    Create temporary directory for tests.

    Args:
        tmp_path: Pytest tmp_path fixture

    Yields:
        Temporary directory path
    """
    yield tmp_path
    # Cleanup happens automatically


@pytest.fixture(autouse=True)
def reset_environment() -> Generator[None, None, None]:
    """Reset environment variables between tests."""
    original_env = os.environ.copy()
    yield
    os.environ.clear()
    os.environ.update(original_env)

