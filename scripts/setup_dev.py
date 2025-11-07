#!/usr/bin/env python3
"""Setup script for Luna development environment."""

import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str) -> bool:
    """
    Run a command and report status.

    Args:
        cmd: Command to run
        description: Description of the command

    Returns:
        Success status
    """
    print(f"➤ {description}...")
    try:
        subprocess.run(cmd, check=True)
        print(f"  ✓ {description} complete")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ {description} failed: {e}")
        return False


def main() -> int:
    """Main setup function."""
    print("\n🌙 Luna Development Environment Setup\n")
    print("=" * 60)

    # Check Python version
    if sys.version_info < (3, 11):
        print("✗ Python 3.11+ is required")
        return 1

    print(f"✓ Python {sys.version.split()[0]} detected")

    # Get project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)

    # Install package in development mode
    if not run_command(
        [sys.executable, "-m", "pip", "install", "-e", ".[dev]"],
        "Installing Luna in development mode"
    ):
        return 1

    # Set up pre-commit hooks
    if not run_command(
        [sys.executable, "-m", "pre_commit", "install"],
        "Setting up pre-commit hooks"
    ):
        print("  ⚠️ Pre-commit setup failed (optional)")

    # Create .env file if it doesn't exist
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"

    if not env_file.exists() and env_example.exists():
        print("➤ Creating .env file from template...")
        env_file.write_text(env_example.read_text())
        print("  ✓ .env file created (please edit with your settings)")
    elif env_file.exists():
        print("  ℹ️ .env file already exists")

    # Run doctor check
    print("\n" + "=" * 60)
    print("Running Luna doctor check...\n")
    subprocess.run([sys.executable, "-m", "luna.cli", "doctor"])

    print("\n" + "=" * 60)
    print("\n✅ Development environment setup complete!\n")
    print("Next steps:")
    print("  1. Edit .env with your API keys and preferences")
    print("  2. Run: luna doctor")
    print("  3. Run: luna run")
    print("\nHappy coding! 🚀\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())

