"""
Configuration management for Luna using pydantic-settings.

Loads configuration from:
1. Environment variables (highest priority)
2. .env file
3. config.toml file (if exists)
4. Default values (lowest priority)
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Luna application settings with validation and defaults."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="LUNA_",
        case_sensitive=False,
        extra="ignore",
    )

    # ============================================
    # GENERAL SETTINGS
    # ============================================
    env: Literal["development", "production", "testing"] = Field(
        default="development",
        description="Application environment"
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level"
    )
    data_dir: Path = Field(
        default_factory=lambda: Path.home() / ".luna",
        description="Data directory for Luna"
    )
    log_dir: Path = Field(
        default_factory=lambda: Path.home() / ".luna" / "logs",
        description="Log directory"
    )

    # ============================================
    # WAKE DETECTION
    # ============================================
    hotword_enabled: bool = Field(default=True, description="Enable hotword detection")
    hotword_phrase: str = Field(default="luna", description="Wake word phrase")
    hotword_sensitivity: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Hotword detection sensitivity"
    )

    hotkey_enabled: bool = Field(default=True, description="Enable hotkey activation")
    hotkey_combination: str = Field(
        default="ctrl+shift+l",
        description="Hotkey combination"
    )

    # ============================================
    # UI SETTINGS
    # ============================================
    ui_theme: Literal["dark", "light", "auto"] = Field(
        default="dark",
        description="UI theme"
    )
    ui_animation_duration: int = Field(
        default=300,
        ge=0,
        le=2000,
        description="Animation duration in milliseconds"
    )
    ui_opacity: float = Field(
        default=0.95,
        ge=0.0,
        le=1.0,
        description="UI opacity"
    )
    ui_position: Literal["center", "top", "bottom"] = Field(
        default="center",
        description="UI position on screen"
    )
    ui_width: int = Field(default=600, ge=300, le=1920, description="UI width in pixels")
    ui_height: int = Field(default=400, ge=200, le=1080, description="UI height in pixels")

    # ============================================
    # SPEECH RECOGNITION
    # ============================================
    stt_provider: Literal["google", "whisper", "azure"] = Field(
        default="google",
        description="Speech-to-text provider"
    )
    stt_language: str = Field(default="en-US", description="STT language code")
    stt_timeout: int = Field(default=5, ge=1, le=30, description="STT timeout in seconds")
    google_speech_api_key: str | None = Field(default=None, description="Google Speech API key")

    # ============================================
    # TEXT-TO-SPEECH
    # ============================================
    tts_provider: Literal["pyttsx3", "azure", "elevenlabs"] = Field(
        default="pyttsx3",
        description="Text-to-speech provider"
    )
    tts_rate: int = Field(
        default=150,
        ge=50,
        le=300,
        description="TTS rate in words per minute"
    )
    tts_volume: float = Field(
        default=0.9,
        ge=0.0,
        le=1.0,
        description="TTS volume"
    )
    tts_voice_id: str | None = Field(default=None, description="TTS voice identifier")

    # ============================================
    # LARGE ACTION MODEL (LAM)
    # ============================================
    lam_provider: Literal["anthropic", "openai", "local"] = Field(
        default="anthropic",
        description="LAM provider"
    )
    lam_model: str = Field(
        default="claude-3-5-sonnet-20241022",
        description="LAM model identifier"
    )
    lam_api_key: str = Field(
        default="",
        description="LAM API key (REQUIRED for remote providers)"
    )
    lam_base_url: str = Field(
        default="https://api.anthropic.com",
        description="LAM API base URL"
    )
    lam_max_tokens: int = Field(
        default=4096,
        ge=256,
        le=200000,
        description="Maximum tokens for LAM response"
    )
    lam_temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="LAM temperature"
    )
    lam_timeout: int = Field(
        default=30,
        ge=5,
        le=300,
        description="LAM request timeout in seconds"
    )

    # OpenAI alternative
    openai_api_key: str | None = Field(default=None, description="OpenAI API key")

    # ============================================
    # EMAIL INTEGRATION
    # ============================================
    email_enabled: bool = Field(default=True, description="Enable email actions")
    email_smtp_server: str = Field(default="smtp.gmail.com", description="SMTP server")
    email_smtp_port: int = Field(default=587, ge=1, le=65535, description="SMTP port")
    email_username: str = Field(default="", description="Email username")
    email_password: str = Field(default="", description="Email password or app password")
    email_from_name: str = Field(default="Luna Assistant", description="Email sender name")

    # ============================================
    # WEB SEARCH
    # ============================================
    search_enabled: bool = Field(default=True, description="Enable web search")
    search_default_engine: Literal["google", "duckduckgo", "bing"] = Field(
        default="google",
        description="Default search engine"
    )

    # ============================================
    # ACTION PERMISSIONS
    # ============================================
    allow_file_read: bool = Field(default=True, description="Allow file reading")
    allow_file_write: bool = Field(default=False, description="Allow file writing")
    allow_file_delete: bool = Field(default=False, description="Allow file deletion")
    allow_system_commands: bool = Field(default=False, description="Allow system commands")
    allow_network_requests: bool = Field(default=True, description="Allow network requests")
    allow_email_send: bool = Field(default=False, description="Allow email sending")
    allow_browser_control: bool = Field(default=True, description="Allow browser control")

    # ============================================
    # SECURITY
    # ============================================
    require_confirmation_high_risk: bool = Field(
        default=True,
        description="Require confirmation for high-risk actions"
    )
    audit_log_enabled: bool = Field(default=True, description="Enable audit logging")
    audit_log_path: Path = Field(
        default_factory=lambda: Path.home() / ".luna" / "logs" / "audit.log",
        description="Audit log file path"
    )
    sandbox_enabled: bool = Field(default=True, description="Enable action sandboxing")

    # ============================================
    # PERFORMANCE
    # ============================================
    background_cpu_limit: int = Field(
        default=5,
        ge=1,
        le=100,
        description="Max CPU % when idle"
    )
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_dir: Path = Field(
        default_factory=lambda: Path.home() / ".luna" / "cache",
        description="Cache directory"
    )
    cache_ttl: int = Field(default=3600, ge=0, description="Cache TTL in seconds")

    # ============================================
    # TELEMETRY
    # ============================================
    telemetry_enabled: bool = Field(default=False, description="Enable telemetry")
    telemetry_endpoint: str = Field(
        default="https://telemetry.luna-assistant.example.com",
        description="Telemetry endpoint"
    )

    # ============================================
    # DEVELOPER SETTINGS
    # ============================================
    debug: bool = Field(default=False, description="Debug mode")
    profile_performance: bool = Field(default=False, description="Profile performance")
    mock_stt: bool = Field(default=False, description="Use mock STT for testing")
    mock_tts: bool = Field(default=False, description="Use mock TTS for testing")

    @field_validator("data_dir", "log_dir", "cache_dir", "audit_log_path")
    @classmethod
    def expand_path(cls, v: Path) -> Path:
        """Expand ~ and environment variables in paths."""
        return Path(os.path.expandvars(os.path.expanduser(str(v))))

    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

    def is_sensitive_field(self, field_name: str) -> bool:
        """Check if a field contains sensitive information."""
        sensitive_keywords = ["password", "api_key", "secret", "token"]
        return any(keyword in field_name.lower() for keyword in sensitive_keywords)

    def redact_sensitive(self) -> dict[str, str]:
        """Return config dict with sensitive fields redacted."""
        config_dict = self.model_dump()
        for key, value in config_dict.items():
            if self.is_sensitive_field(key) and value:
                config_dict[key] = "***REDACTED***"
        return config_dict


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Returns:
        Settings: Application configuration singleton
    """
    settings = Settings()
    settings.ensure_directories()
    return settings


# Convenience function to reload settings (e.g., after config change)
def reload_settings() -> Settings:
    """
    Clear cache and reload settings.

    Returns:
        Settings: Fresh settings instance
    """
    get_settings.cache_clear()
    return get_settings()

