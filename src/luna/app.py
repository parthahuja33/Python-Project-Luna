"""
Main application orchestration for Luna.

Coordinates all components: service, wake detection, UI, LAM, and actions.
"""

import asyncio
import sys

import structlog
from PySide6.QtWidgets import QApplication

from luna.actions.registry import ActionRegistry
from luna.config import Settings, get_settings
from luna.lam_client.client import LAMClient
from luna.lam_client.memory import ConversationMemory
from luna.lam_client.schema import Message
from luna.logging import get_logger, setup_logging
from luna.service.daemon import LunaDaemon
from luna.ui.overlay import LunaOverlay, create_qt_app
from luna.wake.hotkey import HotkeyDetector
from luna.wake.hotword import HotwordDetector


class LunaApp:
    """
    Main Luna application.

    Orchestrates all components and manages the application lifecycle.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize Luna application.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = get_logger(__name__)

        # Setup logging
        setup_logging(self.settings)

        # Components
        self.daemon: LunaDaemon | None = None
        self.hotword_detector: HotwordDetector | None = None
        self.hotkey_detector: HotkeyDetector | None = None
        self.overlay: LunaOverlay | None = None
        self.lam_client: LAMClient | None = None
        self.action_registry: ActionRegistry | None = None
        self.conversation_memory: ConversationMemory | None = None
        self.qt_app: QApplication | None = None

        self.logger.info("luna_app_initialized", version="2.0.0")

    def _initialize_components(self) -> None:
        """Initialize all application components."""
        self.logger.info("initializing_components")

        # Action registry (must be first to register actions)
        self.action_registry = ActionRegistry(self.settings)
        self._register_actions()

        # LAM client
        self.lam_client = LAMClient(self.settings)

        # Conversation memory
        self.conversation_memory = ConversationMemory(self.settings)

        # Qt application and overlay
        self.qt_app = create_qt_app()
        self.overlay = LunaOverlay(self.settings)
        self.overlay.register_command_callback(self._handle_user_command)

        # Wake detection
        if self.settings.hotword_enabled:
            self.hotword_detector = HotwordDetector(self.settings)
            self.hotword_detector.register_callback(self._on_wake_detected)

        if self.settings.hotkey_enabled:
            self.hotkey_detector = HotkeyDetector(self.settings)
            self.hotkey_detector.register_callback(self._on_wake_detected)

        self.logger.info("components_initialized")

    def _register_actions(self) -> None:
        """Register all available actions."""
        # Import action modules to trigger registration
        from luna.actions import email_actions, file_actions, os_actions, web_actions

        self.logger.info("actions_registered", count=len(self.action_registry.list_actions()))

    def _on_wake_detected(self, *args: str) -> None:
        """
        Handle wake signal.

        Args:
            *args: Optional wake phrase or details
        """
        self.logger.info("wake_detected", args=args)

        if self.overlay:
            self.overlay.summon()
            self.overlay.set_status("Ready to assist!")

    def _handle_user_command(self, command: str) -> None:
        """
        Handle user command from UI.

        Args:
            command: User's command
        """
        self.logger.info("user_command_received", command=command)

        if self.overlay:
            self.overlay.set_status("Processing...")

        # Process command asynchronously
        asyncio.create_task(self._process_command(command))

    async def _process_command(self, command: str) -> None:
        """
        Process user command with LAM.

        Args:
            command: User's command
        """
        try:
            # Get conversation history
            history = self.conversation_memory.get_context_window() if self.conversation_memory else []

            # Get available tools
            tools = self.action_registry.get_tools() if self.action_registry else []

            # Get system prompt
            system_prompt = self.lam_client.get_default_system_prompt() if self.lam_client else None

            # Call LAM
            response = await self.lam_client.chat(
                user_message=command,
                conversation_history=history,
                tools=tools,
                system_prompt=system_prompt,
            )

            # Add to conversation memory
            if self.conversation_memory:
                self.conversation_memory.add_message(Message(role="user", content=command))

            # Handle response
            if response.tool_calls:
                # Execute tool calls
                for tool_call in response.tool_calls:
                    self.logger.info("executing_tool", tool=tool_call.name)

                    if self.overlay:
                        self.overlay.set_status(f"Executing: {tool_call.name}...")

                    result = await self.action_registry.execute(
                        tool_call.name,
                        tool_call.parameters,
                    )

                    # Display result
                    if self.overlay:
                        if result.success:
                            self.overlay.display_response(str(result.result))
                        else:
                            self.overlay.display_response(
                                f"Error: {result.error}",
                                is_error=True
                            )

            if response.message:
                # Display text response
                if self.overlay:
                    self.overlay.display_response(response.message)

                # Add to conversation memory
                if self.conversation_memory:
                    self.conversation_memory.add_message(
                        Message(role="assistant", content=response.message)
                    )

            # Reset status
            if self.overlay:
                self.overlay.set_status("Ready")

        except Exception as e:
            self.logger.error("command_processing_failed", error=str(e), exc_info=True)
            if self.overlay:
                self.overlay.display_response(
                    f"Error processing command: {str(e)}",
                    is_error=True
                )
                self.overlay.set_status("Error")

    def run_interactive(self) -> None:
        """Run Luna in interactive mode (no daemon, just UI)."""
        self.logger.info("starting_interactive_mode")

        try:
            # Initialize components
            self._initialize_components()

            # Start wake detection
            if self.hotword_detector:
                self.hotword_detector.start()

            if self.hotkey_detector:
                self.hotkey_detector.start()

            # Show overlay immediately
            if self.overlay:
                self.overlay.summon()

            # Run Qt event loop
            if self.qt_app:
                self.logger.info("starting_qt_event_loop")
                sys.exit(self.qt_app.exec())

        except Exception as e:
            self.logger.error("interactive_mode_error", error=str(e), exc_info=True)
            raise
        finally:
            self._cleanup()

    def run_daemon(self) -> None:
        """Run Luna in background daemon mode."""
        self.logger.info("starting_daemon_mode")

        try:
            # Initialize components
            self._initialize_components()

            # Start wake detection
            if self.hotword_detector:
                self.hotword_detector.start()

            if self.hotkey_detector:
                self.hotkey_detector.start()

            # Create and run daemon
            self.daemon = LunaDaemon(self.settings)
            self.daemon.register_wake_callback(self._on_wake_detected)

            # Run daemon (blocking)
            self.daemon.run()

        except Exception as e:
            self.logger.error("daemon_mode_error", error=str(e), exc_info=True)
            raise
        finally:
            self._cleanup()

    def _cleanup(self) -> None:
        """Clean up resources."""
        self.logger.info("cleanup_started")

        if self.hotword_detector:
            self.hotword_detector.stop()

        if self.hotkey_detector:
            self.hotkey_detector.stop()

        self.logger.info("cleanup_complete")

