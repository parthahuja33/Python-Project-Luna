"""Tests for configuration management."""

import os
from pathlib import Path

import pytest

from luna.config import Settings, get_settings, reload_settings


def test_settings_default_values() -> None:
    """Test that settings have sensible defaults."""
    settings = Settings()

    assert settings.env == "development"
    assert settings.log_level == "INFO"
    assert settings.hotword_enabled is True
    assert settings.hotkey_enabled is True
    assert settings.ui_theme == "dark"


def test_settings_from_env_vars() -> None:
    """Test loading settings from environment variables."""
    os.environ["LUNA_ENV"] = "production"
    os.environ["LUNA_LOG_LEVEL"] = "ERROR"
    os.environ["LUNA_HOTKEY_COMBINATION"] = "ctrl+alt+l"

    settings = Settings()

    assert settings.env == "production"
    assert settings.log_level == "ERROR"
    assert settings.hotkey_combination == "ctrl+alt+l"


def test_settings_path_expansion(tmp_path: Path) -> None:
    """Test that paths are expanded correctly."""
    os.environ["LUNA_DATA_DIR"] = "~/test_luna_data"

    settings = Settings()

    assert settings.data_dir == Path.home() / "test_luna_data"
    assert "~" not in str(settings.data_dir)


def test_settings_validation() -> None:
    """Test settings validation."""
    # Valid settings
    settings = Settings(ui_opacity=0.9, ui_animation_duration=300)
    assert settings.ui_opacity == 0.9

    # Invalid opacity (should be clamped or raise error)
    with pytest.raises(Exception):
        Settings(ui_opacity=1.5)


def test_ensure_directories(tmp_path: Path) -> None:
    """Test directory creation."""
    settings = Settings(
        data_dir=tmp_path / "data",
        log_dir=tmp_path / "logs",
        cache_dir=tmp_path / "cache",
    )

    # Directories don't exist yet
    assert not settings.data_dir.exists()
    assert not settings.log_dir.exists()

    # Create directories
    settings.ensure_directories()

    # Now they should exist
    assert settings.data_dir.exists()
    assert settings.log_dir.exists()
    assert settings.cache_dir.exists()


def test_sensitive_field_detection() -> None:
    """Test detection of sensitive fields."""
    settings = Settings()

    assert settings.is_sensitive_field("password")
    assert settings.is_sensitive_field("api_key")
    assert settings.is_sensitive_field("lam_api_key")
    assert not settings.is_sensitive_field("log_level")


def test_redact_sensitive() -> None:
    """Test sensitive data redaction."""
    settings = Settings(
        lam_api_key="secret-key-123",
        email_password="my-password",
    )

    redacted = settings.redact_sensitive()

    assert redacted["lam_api_key"] == "***REDACTED***"
    assert redacted["email_password"] == "***REDACTED***"
    assert redacted["log_level"] == "INFO"  # Not redacted


def test_get_settings_caching() -> None:
    """Test that get_settings returns cached instance."""
    settings1 = get_settings()
    settings2 = get_settings()

    assert settings1 is settings2


def test_reload_settings() -> None:
    """Test settings reload."""
    settings1 = get_settings()
    os.environ["LUNA_ENV"] = "testing"
    settings2 = reload_settings()

    assert settings1 is not settings2
    assert settings2.env == "testing"

