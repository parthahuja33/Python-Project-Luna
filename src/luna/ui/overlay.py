"""
Luna overlay UI window.

A beautiful, animated overlay that appears when Luna is summoned.
"""

import sys
from typing import Callable

import structlog
from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    Qt,
)
from PySide6.QtGui import QCloseEvent, QKeyEvent
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from luna.config import Settings, get_settings
from luna.ui.theme import LunaTheme


class LunaOverlay(QMainWindow):
    """
    Main Luna overlay window with animations.

    Features:
    - Fade in/out animations
    - Scale animations
    - Smooth transitions
    - Keyboard navigation
    - Auto-dismiss
    """

    def __init__(self, settings: Settings | None = None, parent: QWidget | None = None) -> None:
        """
        Initialize Luna overlay.

        Args:
            settings: Application settings
            parent: Parent widget
        """
        super().__init__(parent)
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)

        # Callbacks
        self._on_command_callback: Callable[[str], None] | None = None

        # Setup UI
        self._setup_window()
        self._setup_ui()
        self._setup_animations()
        self._apply_theme()

    def _setup_window(self) -> None:
        """Configure main window properties."""
        self.setWindowTitle("Luna")
        self.setFixedSize(self.settings.ui_width, self.settings.ui_height)

        # Make window frameless and stay on top
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        # Set window opacity
        self.setWindowOpacity(self.settings.ui_opacity)

        # Center on screen
        self._center_on_screen()

    def _center_on_screen(self) -> None:
        """Position window based on settings."""
        screen = QApplication.primaryScreen()
        if not screen:
            return

        screen_geometry = screen.availableGeometry()
        window_geometry = self.frameGeometry()

        if self.settings.ui_position == "center":
            center_point = screen_geometry.center()
            window_geometry.moveCenter(center_point)
        elif self.settings.ui_position == "top":
            window_geometry.moveCenter(screen_geometry.center())
            window_geometry.moveTop(50)
        elif self.settings.ui_position == "bottom":
            window_geometry.moveCenter(screen_geometry.center())
            window_geometry.moveBottom(screen_geometry.bottom() - 50)

        self.move(window_geometry.topLeft())

    def _setup_ui(self) -> None:
        """Create UI components."""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Luna")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Status label
        self.status_label = QLabel("Listening...")
        self.status_label.setStyleSheet("font-size: 12px; color: #888;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        # Input field
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("What can I help you with?")
        self.input_field.returnPressed.connect(self._on_submit)
        layout.addWidget(self.input_field)

        # Response area
        self.response_area = QTextEdit()
        self.response_area.setReadOnly(True)
        self.response_area.setPlaceholderText("Luna's responses will appear here...")
        layout.addWidget(self.response_area)

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Submit button
        self.submit_button = QPushButton("Submit")
        self.submit_button.clicked.connect(self._on_submit)
        button_layout.addWidget(self.submit_button)

        # Clear button
        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self._on_clear)
        button_layout.addWidget(clear_button)

        # Dismiss button
        dismiss_button = QPushButton("Dismiss")
        dismiss_button.clicked.connect(self.dismiss)
        button_layout.addWidget(dismiss_button)

        layout.addLayout(button_layout)

        # Focus input field
        self.input_field.setFocus()

    def _setup_animations(self) -> None:
        """Setup fade and scale animations."""
        # Opacity animation
        self.opacity_animation = QPropertyAnimation(self, b"windowOpacity")
        self.opacity_animation.setDuration(self.settings.ui_animation_duration)
        self.opacity_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Note: Qt doesn't directly support scale animations for windows
        # For a true scale effect, we'd need to use QGraphicsView or custom rendering
        # For now, we'll use opacity animation which is smooth and effective

    def _apply_theme(self) -> None:
        """Apply theme stylesheet."""
        stylesheet = LunaTheme.get_stylesheet(self.settings.ui_theme)
        self.setStyleSheet(stylesheet)

    def _on_submit(self) -> None:
        """Handle command submission."""
        command = self.input_field.text().strip()
        if not command:
            return

        self.logger.info("command_submitted", command=command)

        # Display command in response area
        self.response_area.append(f"<b>You:</b> {command}")

        # Clear input
        self.input_field.clear()

        # Call callback if registered
        if self._on_command_callback:
            try:
                self._on_command_callback(command)
            except Exception as e:
                self.logger.error("command_callback_error", error=str(e), exc_info=True)
                self.display_response(f"Error: {str(e)}", is_error=True)

    def _on_clear(self) -> None:
        """Clear the response area."""
        self.response_area.clear()
        self.input_field.clear()
        self.input_field.setFocus()

    def register_command_callback(self, callback: Callable[[str], None]) -> None:
        """
        Register callback for command submission.

        Args:
            callback: Function to call with user command
        """
        self._on_command_callback = callback

    def display_response(self, text: str, is_error: bool = False) -> None:
        """
        Display Luna's response.

        Args:
            text: Response text
            is_error: Whether this is an error message
        """
        color = "#f44336" if is_error else "#4a9eff"
        self.response_area.append(f'<b style="color: {color};">Luna:</b> {text}')

    def set_status(self, status: str) -> None:
        """
        Update status label.

        Args:
            status: Status text
        """
        self.status_label.setText(status)

    def summon(self) -> None:
        """Summon (show) the overlay with animation."""
        self.logger.info("overlay_summoning")

        # Start fully transparent
        self.setWindowOpacity(0.0)
        self.show()

        # Animate to target opacity
        self.opacity_animation.setStartValue(0.0)
        self.opacity_animation.setEndValue(self.settings.ui_opacity)
        self.opacity_animation.start()

        # Focus input field
        self.input_field.setFocus()

        self.logger.info("overlay_summoned")

    def dismiss(self) -> None:
        """Dismiss (hide) the overlay with animation."""
        self.logger.info("overlay_dismissing")

        # Animate to transparent
        self.opacity_animation.setStartValue(self.settings.ui_opacity)
        self.opacity_animation.setEndValue(0.0)
        self.opacity_animation.finished.connect(self.hide)
        self.opacity_animation.start()

        self.logger.info("overlay_dismissed")

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """
        Handle key press events.

        Args:
            event: Key event
        """
        # ESC to dismiss
        if event.key() == Qt.Key.Key_Escape:
            self.dismiss()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        """
        Handle close event.

        Args:
            event: Close event
        """
        # Hide instead of close to keep the window ready
        event.ignore()
        self.dismiss()


def create_qt_app() -> QApplication:
    """
    Create or get QApplication instance.

    Returns:
        QApplication instance
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
        app.setApplicationName("Luna")
        app.setApplicationDisplayName("Luna Assistant")
    return app

