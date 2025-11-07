"""
Theme definitions for Luna UI.

Provides consistent styling across light and dark modes.
"""

from dataclasses import dataclass
from typing import Literal


@dataclass
class ColorPalette:
    """Color palette for a theme."""

    # Background colors
    background_primary: str
    background_secondary: str
    background_overlay: str

    # Text colors
    text_primary: str
    text_secondary: str
    text_accent: str

    # Border and divider
    border: str
    divider: str

    # Status colors
    success: str
    warning: str
    error: str
    info: str

    # Special
    accent: str
    highlight: str


class LunaTheme:
    """Luna theme manager with dark and light mode support."""

    DARK = ColorPalette(
        background_primary="#1a1a1a",
        background_secondary="#2a2a2a",
        background_overlay="#1a1a1aee",
        text_primary="#ffffff",
        text_secondary="#b0b0b0",
        text_accent="#4a9eff",
        border="#3a3a3a",
        divider="#2a2a2a",
        success="#4caf50",
        warning="#ff9800",
        error="#f44336",
        info="#2196f3",
        accent="#4a9eff",
        highlight="#4a9eff22",
    )

    LIGHT = ColorPalette(
        background_primary="#ffffff",
        background_secondary="#f5f5f5",
        background_overlay="#ffffffee",
        text_primary="#1a1a1a",
        text_secondary="#666666",
        text_accent="#1976d2",
        border="#e0e0e0",
        divider="#eeeeee",
        success="#4caf50",
        warning="#ff9800",
        error="#f44336",
        info="#2196f3",
        accent="#1976d2",
        highlight="#1976d222",
    )

    @staticmethod
    def get_palette(theme: Literal["dark", "light", "auto"]) -> ColorPalette:
        """
        Get color palette for theme.

        Args:
            theme: Theme name

        Returns:
            Color palette
        """
        if theme == "light":
            return LunaTheme.LIGHT
        elif theme == "auto":
            # TODO: Detect system theme
            return LunaTheme.DARK
        else:
            return LunaTheme.DARK

    @staticmethod
    def get_stylesheet(theme: Literal["dark", "light", "auto"]) -> str:
        """
        Get Qt stylesheet for theme.

        Args:
            theme: Theme name

        Returns:
            Qt stylesheet string
        """
        palette = LunaTheme.get_palette(theme)

        return f"""
            QWidget {{
                background-color: {palette.background_primary};
                color: {palette.text_primary};
                font-family: "Segoe UI", "San Francisco", "Helvetica Neue", Arial, sans-serif;
                font-size: 14px;
            }}

            QMainWindow {{
                background-color: {palette.background_overlay};
                border: 1px solid {palette.border};
                border-radius: 12px;
            }}

            QTextEdit {{
                background-color: {palette.background_secondary};
                color: {palette.text_primary};
                border: 1px solid {palette.border};
                border-radius: 8px;
                padding: 12px;
                selection-background-color: {palette.highlight};
            }}

            QLineEdit {{
                background-color: {palette.background_secondary};
                color: {palette.text_primary};
                border: 2px solid {palette.border};
                border-radius: 8px;
                padding: 10px;
                selection-background-color: {palette.highlight};
            }}

            QLineEdit:focus {{
                border-color: {palette.accent};
            }}

            QPushButton {{
                background-color: {palette.accent};
                color: {palette.text_primary};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
            }}

            QPushButton:hover {{
                background-color: {palette.highlight};
            }}

            QPushButton:pressed {{
                background-color: {palette.accent};
            }}

            QLabel {{
                color: {palette.text_primary};
                background-color: transparent;
            }}

            QScrollBar:vertical {{
                background-color: {palette.background_secondary};
                width: 12px;
                border-radius: 6px;
            }}

            QScrollBar::handle:vertical {{
                background-color: {palette.border};
                border-radius: 6px;
                min-height: 20px;
            }}

            QScrollBar::handle:vertical:hover {{
                background-color: {palette.accent};
            }}

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """

