"""
Structured logging setup using structlog.

Provides:
- Structured JSON logging for production
- Human-readable console output for development
- Rotating file handlers
- Sensitive data redaction
- Performance tracking
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Any

import structlog
from structlog.typing import EventDict, Processor

from luna.config import Settings


def add_app_context(logger: logging.Logger, method_name: str, event_dict: EventDict) -> EventDict:
    """Add application context to log events."""
    event_dict["app"] = "luna"
    event_dict["version"] = "2.0.0"
    return event_dict


def redact_sensitive_data(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Redact sensitive information from logs."""
    sensitive_keys = {
        "password",
        "api_key",
        "token",
        "secret",
        "auth",
        "credential",
        "private_key",
    }

    def _redact_dict(d: dict[str, Any]) -> dict[str, Any]:
        """Recursively redact sensitive keys in dictionaries."""
        redacted = {}
        for key, value in d.items():
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                redacted[key] = "***REDACTED***"
            elif isinstance(value, dict):
                redacted[key] = _redact_dict(value)
            else:
                redacted[key] = value
        return redacted

    return _redact_dict(event_dict)


def setup_logging(settings: Settings) -> None:
    """
    Configure structured logging for Luna.

    Args:
        settings: Application settings
    """
    # Ensure log directory exists
    settings.log_dir.mkdir(parents=True, exist_ok=True)

    # Configure log level
    log_level = getattr(logging, settings.log_level.upper())

    # Shared processors for all configurations
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        add_app_context,
        redact_sensitive_data,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    # Configure processors based on environment
    if settings.env == "development" or settings.debug:
        # Development: human-readable console output
        processors: list[Processor] = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True)
        ]
        renderer: Processor = structlog.dev.ConsoleRenderer(colors=True)
    else:
        # Production: JSON output for log aggregation
        processors = shared_processors + [
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ]
        renderer = structlog.processors.JSONRenderer()

    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        level=log_level,
        stream=sys.stdout,
    )

    # Set up rotating file handler for application logs
    app_log_path = settings.log_dir / "luna.log"
    file_handler = logging.handlers.RotatingFileHandler(
        app_log_path,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)

    # Add file handler to root logger
    root_logger = logging.getLogger()
    root_logger.addHandler(file_handler)

    # Set up separate rotating handler for audit logs if enabled
    if settings.audit_log_enabled:
        audit_handler = logging.handlers.RotatingFileHandler(
            settings.audit_log_path,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=10,
            encoding="utf-8",
        )
        audit_handler.setLevel(logging.INFO)

        # Create audit logger
        audit_logger = logging.getLogger("luna.audit")
        audit_logger.addHandler(audit_handler)
        audit_logger.setLevel(logging.INFO)

    # Silence noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)


def get_logger(name: str | None = None) -> structlog.BoundLogger:
    """
    Get a logger instance.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Configured logger instance
    """
    return structlog.get_logger(name)


def audit_log(
    action: str,
    user: str = "system",
    resource: str | None = None,
    result: str = "success",
    details: dict[str, Any] | None = None,
) -> None:
    """
    Log an audit event.

    Args:
        action: Action performed (e.g., "file_write", "email_send")
        user: User or component performing action
        resource: Resource affected (e.g., file path, email address)
        result: Result of action ("success", "failure", "denied")
        details: Additional context
    """
    audit_logger = logging.getLogger("luna.audit")
    audit_logger.info(
        "audit_event",
        extra={
            "action": action,
            "user": user,
            "resource": resource,
            "result": result,
            "details": details or {},
        },
    )

