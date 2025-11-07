"""
Background daemon service for Luna.

Runs an event loop that:
- Monitors for wake signals (hotword/hotkey)
- Maintains low idle CPU usage
- Handles graceful shutdown
- Manages UI lifecycle
"""

import asyncio
import signal
import sys
import time
from enum import Enum
from typing import Callable

import structlog

from luna.config import Settings, get_settings
from luna.logging import get_logger, setup_logging


class DaemonState(Enum):
    """Daemon lifecycle states."""

    STARTING = "starting"
    IDLE = "idle"
    ACTIVE = "active"
    STOPPING = "stopping"
    STOPPED = "stopped"


class LunaDaemon:
    """
    Background service that runs Luna in daemon mode.

    Responsibilities:
    - Event loop management
    - Wake signal coordination
    - Resource management
    - Graceful shutdown
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize Luna daemon.

        Args:
            settings: Application settings (uses defaults if not provided)
        """
        self.settings = settings or get_settings()
        self.logger = get_logger(__name__)
        self.state = DaemonState.STOPPED
        self._shutdown_event = asyncio.Event()
        self._wake_callbacks: list[Callable[[], None]] = []
        self._loop: asyncio.AbstractEventLoop | None = None

    def register_wake_callback(self, callback: Callable[[], None]) -> None:
        """
        Register a callback to be invoked when Luna wakes.

        Args:
            callback: Function to call on wake
        """
        self._wake_callbacks.append(callback)
        self.logger.info("wake_callback_registered", callback=callback.__name__)

    async def _handle_wake_signal(self) -> None:
        """Handle wake signal by invoking all registered callbacks."""
        self.logger.info("wake_signal_received")
        self.state = DaemonState.ACTIVE

        for callback in self._wake_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback()
                else:
                    callback()
            except Exception as e:
                self.logger.error(
                    "wake_callback_failed",
                    callback=callback.__name__,
                    error=str(e),
                    exc_info=True,
                )

        self.state = DaemonState.IDLE

    async def _monitor_performance(self) -> None:
        """Monitor daemon performance and resource usage."""
        while not self._shutdown_event.is_set():
            try:
                # TODO: Add actual CPU/memory monitoring
                # For now, just log heartbeat
                if self.settings.debug:
                    self.logger.debug("daemon_heartbeat", state=self.state.value)

                await asyncio.sleep(10)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error("performance_monitor_error", error=str(e), exc_info=True)

    async def _idle_loop(self) -> None:
        """Main idle loop - keeps daemon alive with minimal resource usage."""
        self.logger.info("daemon_idle_loop_started")

        try:
            while not self._shutdown_event.is_set():
                # Minimal sleep to maintain event loop
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            self.logger.info("idle_loop_cancelled")

    def _setup_signal_handlers(self) -> None:
        """Set up signal handlers for graceful shutdown."""
        if sys.platform == "win32":
            # Windows doesn't support SIGTERM in the same way
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGBREAK, self._signal_handler)  # type: ignore
        else:
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum: int, frame: object) -> None:
        """
        Handle shutdown signals.

        Args:
            signum: Signal number
            frame: Stack frame
        """
        self.logger.info("shutdown_signal_received", signal=signum)
        if self._loop:
            self._loop.call_soon_threadsafe(self._shutdown_event.set)

    async def start(self) -> None:
        """Start the daemon service."""
        self.state = DaemonState.STARTING
        self.logger.info("daemon_starting", settings=self.settings.redact_sensitive())

        try:
            # Setup signal handlers
            self._setup_signal_handlers()

            # Start performance monitoring if enabled
            monitor_task = None
            if self.settings.profile_performance:
                monitor_task = asyncio.create_task(self._monitor_performance())

            # Enter idle state
            self.state = DaemonState.IDLE
            self.logger.info("daemon_ready", state=self.state.value)

            # Run idle loop until shutdown
            await self._idle_loop()

        except Exception as e:
            self.logger.error("daemon_error", error=str(e), exc_info=True)
            raise
        finally:
            self.state = DaemonState.STOPPING
            self.logger.info("daemon_stopping")

            # Cancel monitoring task if running
            if monitor_task:
                monitor_task.cancel()
                try:
                    await monitor_task
                except asyncio.CancelledError:
                    pass

            self.state = DaemonState.STOPPED
            self.logger.info("daemon_stopped")

    def run(self) -> None:
        """
        Run the daemon (blocking call).

        This is the main entry point for daemon mode.
        """
        self.logger.info("luna_daemon_starting")

        try:
            # Setup logging
            setup_logging(self.settings)

            # Get or create event loop
            try:
                self._loop = asyncio.get_running_loop()
            except RuntimeError:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)

            # Run daemon
            self._loop.run_until_complete(self.start())

        except KeyboardInterrupt:
            self.logger.info("daemon_interrupted")
        except Exception as e:
            self.logger.error("daemon_run_error", error=str(e), exc_info=True)
            raise
        finally:
            # Cleanup
            if self._loop and not self._loop.is_closed():
                self._loop.close()
            self.logger.info("luna_daemon_shutdown_complete")

    def stop(self) -> None:
        """Request daemon shutdown."""
        self.logger.info("daemon_stop_requested")
        self._shutdown_event.set()

