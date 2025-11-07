"""
Command-line interface for Luna.

Provides commands for running, managing, and testing Luna.
"""

import argparse
import sys
from pathlib import Path

import structlog

from luna.config import get_settings, reload_settings
from luna.logging import setup_logging


def cmd_run(args: argparse.Namespace) -> int:
    """
    Run Luna in interactive mode.

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    from luna.app import LunaApp

    settings = get_settings()
    setup_logging(settings)
    logger = structlog.get_logger(__name__)

    logger.info("luna_run_command")

    try:
        app = LunaApp(settings)
        app.run_interactive()
        return 0
    except KeyboardInterrupt:
        logger.info("interrupted_by_user")
        return 130
    except Exception as e:
        logger.error("run_command_failed", error=str(e), exc_info=True)
        return 1


def cmd_daemon(args: argparse.Namespace) -> int:
    """
    Run Luna as a background daemon.

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    from luna.app import LunaApp

    settings = get_settings()
    setup_logging(settings)
    logger = structlog.get_logger(__name__)

    logger.info("luna_daemon_command")

    try:
        app = LunaApp(settings)
        app.run_daemon()
        return 0
    except KeyboardInterrupt:
        logger.info("interrupted_by_user")
        return 130
    except Exception as e:
        logger.error("daemon_command_failed", error=str(e), exc_info=True)
        return 1


def cmd_summon(args: argparse.Namespace) -> int:
    """
    Summon Luna overlay (requires daemon to be running).

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    settings = get_settings()
    logger = structlog.get_logger(__name__)

    logger.info("luna_summon_command")

    # TODO: Implement IPC to summon running daemon's overlay
    # For now, just start interactive mode
    print("Note: This will start Luna in interactive mode.")
    print("To summon a running daemon, use the configured hotkey or hotword.")

    from luna.app import LunaApp

    try:
        app = LunaApp(settings)
        app.run_interactive()
        return 0
    except Exception as e:
        logger.error("summon_command_failed", error=str(e), exc_info=True)
        return 1


def cmd_test_action(args: argparse.Namespace) -> int:
    """
    Test an action by name.

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    import asyncio

    from luna.actions.registry import get_registry

    settings = get_settings()
    setup_logging(settings)
    logger = structlog.get_logger(__name__)

    # Import actions to register them
    from luna.actions import email_actions, file_actions, os_actions, web_actions

    registry = get_registry(settings)

    # List actions if no action specified
    if not args.action:
        print("\nAvailable actions:")
        for action in registry.list_actions():
            print(f"  - {action.name}: {action.description}")
        return 0

    # Get action
    action = registry.get_action(args.action)
    if not action:
        print(f"Error: Action '{args.action}' not found")
        return 1

    # Parse parameters
    params = {}
    if args.params:
        for param_str in args.params:
            try:
                key, value = param_str.split("=", 1)
                params[key] = value
            except ValueError:
                print(f"Error: Invalid parameter format: {param_str}")
                print("Expected: key=value")
                return 1

    # Execute action
    print(f"\nExecuting action: {args.action}")
    print(f"Parameters: {params}")
    print()

    try:
        result = asyncio.run(registry.execute(args.action, params))

        if result.success:
            print(f"✓ Success: {result.result}")
            return 0
        else:
            print(f"✗ Failed: {result.error}")
            return 1

    except Exception as e:
        logger.error("test_action_failed", error=str(e), exc_info=True)
        print(f"✗ Error: {str(e)}")
        return 1


def cmd_doctor(args: argparse.Namespace) -> int:
    """
    Run diagnostics on Luna configuration and environment.

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    settings = get_settings()
    setup_logging(settings)

    print("\n🔍 Luna Doctor - Diagnostic Report\n")
    print("=" * 60)

    issues = []

    # Check Python version
    print("\n📦 Python Environment:")
    print(f"  Python version: {sys.version.split()[0]}")
    if sys.version_info < (3, 11):
        issues.append("Python 3.11+ is recommended")
        print("  ⚠️  Python 3.11+ is recommended")
    else:
        print("  ✓ Python version OK")

    # Check directories
    print("\n📁 Directories:")
    for name, path in [
        ("Data directory", settings.data_dir),
        ("Log directory", settings.log_dir),
        ("Cache directory", settings.cache_dir),
    ]:
        if path.exists():
            print(f"  ✓ {name}: {path}")
        else:
            print(f"  ⚠️  {name} does not exist: {path}")
            print(f"     Will be created on first run")

    # Check configuration
    print("\n⚙️  Configuration:")
    print(f"  Environment: {settings.env}")
    print(f"  Log level: {settings.log_level}")
    print(f"  Hotword enabled: {settings.hotword_enabled}")
    print(f"  Hotkey enabled: {settings.hotkey_enabled}")
    print(f"  LAM provider: {settings.lam_provider}")

    # Check LAM API key
    if settings.lam_provider in ("anthropic", "openai"):
        if settings.lam_api_key:
            print(f"  ✓ LAM API key configured")
        else:
            issues.append("LAM API key not configured")
            print(f"  ✗ LAM API key not configured")
            print(f"     Set LUNA_LAM_API_KEY in .env file")

    # Check email configuration
    print("\n📧 Email Configuration:")
    if settings.email_enabled:
        if settings.email_username and settings.email_password:
            print("  ✓ Email credentials configured")
        else:
            issues.append("Email enabled but credentials missing")
            print("  ⚠️  Email enabled but credentials not configured")
    else:
        print("  ℹ️  Email disabled")

    # Check permissions
    print("\n🔐 Permissions:")
    print(f"  File read: {settings.allow_file_read}")
    print(f"  File write: {settings.allow_file_write}")
    print(f"  File delete: {settings.allow_file_delete}")
    print(f"  System commands: {settings.allow_system_commands}")
    print(f"  Network requests: {settings.allow_network_requests}")
    print(f"  Email send: {settings.allow_email_send}")

    # Check dependencies
    print("\n📚 Dependencies:")
    required_packages = [
        "pydantic",
        "structlog",
        "PySide6",
        "anthropic",
        "speech_recognition",
        "pyttsx3",
    ]

    for package in required_packages:
        try:
            __import__(package.replace("-", "_").split(".")[0])
            print(f"  ✓ {package}")
        except ImportError:
            issues.append(f"Missing package: {package}")
            print(f"  ✗ {package} not installed")

    # Summary
    print("\n" + "=" * 60)
    if issues:
        print(f"\n⚠️  Found {len(issues)} issue(s):")
        for issue in issues:
            print(f"  - {issue}")
        print("\nPlease address these issues before running Luna.")
        return 1
    else:
        print("\n✅ All checks passed! Luna is ready to run.")
        return 0


def cmd_config(args: argparse.Namespace) -> int:
    """
    Show or modify configuration.

    Args:
        args: Command arguments

    Returns:
        Exit code
    """
    settings = get_settings()

    if args.show:
        print("\n🔧 Luna Configuration:\n")
        config_dict = settings.redact_sensitive()
        for key, value in sorted(config_dict.items()):
            print(f"  {key}: {value}")
        return 0

    if args.reload:
        reload_settings()
        print("✓ Configuration reloaded")
        return 0

    print("Use --show to display configuration or --reload to reload from files")
    return 0


def main() -> int:
    """
    Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="luna",
        description="Luna - AI Desktop Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  luna run                    # Run Luna in interactive mode
  luna daemon                 # Run Luna as background daemon
  luna test-action web_search query="Python tutorial"
  luna doctor                 # Run diagnostics
  luna config --show          # Show configuration

For more information, visit: https://github.com/yourusername/Python-Project-Luna
        """,
    )

    parser.add_argument(
        "--version",
        action="version",
        version="Luna 2.0.0",
    )

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # run command
    parser_run = subparsers.add_parser(
        "run",
        help="Run Luna in interactive mode",
    )

    # daemon command
    parser_daemon = subparsers.add_parser(
        "daemon",
        help="Run Luna as background daemon",
    )

    # summon command
    parser_summon = subparsers.add_parser(
        "summon",
        help="Summon Luna overlay",
    )

    # test-action command
    parser_test = subparsers.add_parser(
        "test-action",
        help="Test an action",
    )
    parser_test.add_argument(
        "action",
        nargs="?",
        help="Action name (omit to list all actions)",
    )
    parser_test.add_argument(
        "params",
        nargs="*",
        help="Action parameters (key=value)",
    )

    # doctor command
    parser_doctor = subparsers.add_parser(
        "doctor",
        help="Run diagnostics",
    )

    # config command
    parser_config = subparsers.add_parser(
        "config",
        help="Manage configuration",
    )
    parser_config.add_argument(
        "--show",
        action="store_true",
        help="Show configuration",
    )
    parser_config.add_argument(
        "--reload",
        action="store_true",
        help="Reload configuration",
    )

    # Parse arguments
    args = parser.parse_args()

    # Dispatch to command handlers
    if args.command == "run":
        return cmd_run(args)
    elif args.command == "daemon":
        return cmd_daemon(args)
    elif args.command == "summon":
        return cmd_summon(args)
    elif args.command == "test-action":
        return cmd_test_action(args)
    elif args.command == "doctor":
        return cmd_doctor(args)
    elif args.command == "config":
        return cmd_config(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())

