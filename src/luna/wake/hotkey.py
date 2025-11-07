"""
Hotkey detection for Luna.

Registers global keyboard shortcuts to summon Luna.
"""

import threading
from typing import Callable

import keyboard
import structlog

from luna.config import Settings, get_settings


class HotkeyDetector:
    """
    Global hotkey detector for summoning Luna.

    Uses the keyboard library to register system-wide hotkeys.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize hotkey detector.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)
        self._callbacks: list[Callable[[], None]] = []
        self._registered = False
        self._lock = threading.Lock()

    def register_callback(self, callback: Callable[[], None]) -> None:
        """
        Register a callback for hotkey activation.

        Args:
            callback: Function to call when hotkey is pressed
        """
        self._callbacks.append(callback)

    def _on_hotkey_pressed(self) -> None:
        """Internal callback when hotkey is pressed."""
        self.logger.info("hotkey_activated", combination=self.settings.hotkey_combination)

        for callback in self._callbacks:
            try:
                callback()
            except Exception as e:
                self.logger.error(
                    "hotkey_callback_error",
                    callback=callback.__name__,
                    error=str(e),
                    exc_info=True,
                )

    def start(self) -> None:
        """Start listening for hotkey."""
        if not self.settings.hotkey_enabled:
            self.logger.info("hotkey_detection_disabled")
            return

        with self._lock:
            if self._registered:
                self.logger.warning("hotkey_already_registered")
                return

            try:
                # Register hotkey
                keyboard.add_hotkey(
                    self.settings.hotkey_combination,
                    self._on_hotkey_pressed,
                    suppress=False,
                )
                self._registered = True
                self.logger.info(
                    "hotkey_registered",
                    combination=self.settings.hotkey_combination
                )

            except Exception as e:
                self.logger.error(
                    "hotkey_registration_failed",
                    combination=self.settings.hotkey_combination,
                    error=str(e),
                    exc_info=True,
                )
                raise

    def stop(self) -> None:
        """Stop listening for hotkey."""
        with self._lock:
            if not self._registered:
                return

            try:
                keyboard.remove_hotkey(self.settings.hotkey_combination)
                self._registered = False
                self.logger.info("hotkey_unregistered")

            except Exception as e:
                self.logger.error("hotkey_unregister_failed", error=str(e), exc_info=True)

    def is_registered(self) -> bool:
        """
        Check if hotkey is registered.

        Returns:
            Whether hotkey is currently active
        """
        return self._registered

