"""
Luna - A Professional AI Desktop Assistant

Luna is a background service that wakes on hotword/hotkey and provides
intelligent task execution via Large Action Models (LAM).
"""

__version__ = "2.0.0"
__author__ = "Luna Development Team"

from luna.config import Settings, get_settings

__all__ = ["Settings", "get_settings", "__version__"]

