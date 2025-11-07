"""File system actions for Luna."""

import os
import subprocess
import sys
from pathlib import Path

import structlog

from luna.actions.registry import register_action
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel

logger = structlog.get_logger(__name__)


@register_action(
    name="open_file_explorer",
    description="Open file explorer at a specific path",
    parameters=[
        ToolParameter(
            name="path",
            type=ToolParameterType.STRING,
            description="Directory path to open (default: user home)",
            required=False,
        )
    ],
    permission=Permission.FILE_READ,
    risk_level=RiskLevel.SAFE,
)
def open_file_explorer(path: str | None = None) -> str:
    """
    Open file explorer.

    Args:
        path: Directory path to open

    Returns:
        Success message
    """
    if not path:
        path = str(Path.home())

    logger.info("open_file_explorer", path=path)

    try:
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore
        elif sys.platform == "darwin":
            subprocess.run(["open", path], check=True)
        else:
            subprocess.run(["xdg-open", path], check=True)

        return f"Opened file explorer at: {path}"
    except Exception as e:
        logger.error("open_file_explorer_failed", error=str(e))
        raise


@register_action(
    name="list_directory",
    description="List contents of a directory",
    parameters=[
        ToolParameter(
            name="path",
            type=ToolParameterType.STRING,
            description="Directory path",
            required=True,
        )
    ],
    permission=Permission.FILE_READ,
    risk_level=RiskLevel.SAFE,
)
def list_directory(path: str) -> str:
    """
    List directory contents.

    Args:
        path: Directory path

    Returns:
        Directory listing
    """
    logger.info("list_directory", path=path)

    try:
        dir_path = Path(path)
        if not dir_path.exists():
            return f"Directory not found: {path}"

        if not dir_path.is_dir():
            return f"Not a directory: {path}"

        items = list(dir_path.iterdir())
        if not items:
            return f"Directory is empty: {path}"

        # Separate files and directories
        dirs = [item.name + "/" for item in items if item.is_dir()]
        files = [item.name for item in items if item.is_file()]

        result = f"Contents of {path}:\n\n"
        if dirs:
            result += "Directories:\n" + "\n".join(f"  📁 {d}" for d in sorted(dirs)) + "\n\n"
        if files:
            result += "Files:\n" + "\n".join(f"  📄 {f}" for f in sorted(files))

        return result
    except Exception as e:
        logger.error("list_directory_failed", error=str(e))
        raise


@register_action(
    name="read_file",
    description="Read contents of a text file",
    parameters=[
        ToolParameter(
            name="file_path",
            type=ToolParameterType.STRING,
            description="Path to file",
            required=True,
        ),
        ToolParameter(
            name="max_lines",
            type=ToolParameterType.INTEGER,
            description="Maximum number of lines to read",
            required=False,
            default=100,
        ),
    ],
    permission=Permission.FILE_READ,
    risk_level=RiskLevel.SAFE,
)
def read_file(file_path: str, max_lines: int = 100) -> str:
    """
    Read file contents.

    Args:
        file_path: Path to file
        max_lines: Maximum lines to read

    Returns:
        File contents
    """
    logger.info("read_file", file_path=file_path, max_lines=max_lines)

    try:
        path = Path(file_path)
        if not path.exists():
            return f"File not found: {file_path}"

        if not path.is_file():
            return f"Not a file: {file_path}"

        # Try to read as text
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        lines.append(f"\n... (truncated after {max_lines} lines)")
                        break
                    lines.append(line.rstrip())

                return "\n".join(lines)
        except UnicodeDecodeError:
            return f"Cannot read file (binary or unsupported encoding): {file_path}"

    except Exception as e:
        logger.error("read_file_failed", error=str(e))
        raise


@register_action(
    name="create_file",
    description="Create a new text file with content",
    parameters=[
        ToolParameter(
            name="file_path",
            type=ToolParameterType.STRING,
            description="Path to new file",
            required=True,
        ),
        ToolParameter(
            name="content",
            type=ToolParameterType.STRING,
            description="File content",
            required=True,
        ),
    ],
    permission=Permission.FILE_WRITE,
    risk_level=RiskLevel.MEDIUM,
)
def create_file(file_path: str, content: str) -> str:
    """
    Create a new file.

    Args:
        file_path: Path to new file
        content: File content

    Returns:
        Success message
    """
    logger.info("create_file", file_path=file_path)

    try:
        path = Path(file_path)

        # Check if file already exists
        if path.exists():
            return f"File already exists: {file_path}. Use write_file to overwrite."

        # Create parent directories if needed
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"Created file: {file_path}"

    except Exception as e:
        logger.error("create_file_failed", error=str(e))
        raise


@register_action(
    name="delete_file",
    description="Delete a file (DESTRUCTIVE - requires confirmation)",
    parameters=[
        ToolParameter(
            name="file_path",
            type=ToolParameterType.STRING,
            description="Path to file to delete",
            required=True,
        )
    ],
    permission=Permission.FILE_DELETE,
    risk_level=RiskLevel.HIGH,
)
def delete_file(file_path: str) -> str:
    """
    Delete a file.

    Args:
        file_path: Path to file

    Returns:
        Success message
    """
    logger.info("delete_file", file_path=file_path)

    try:
        path = Path(file_path)
        if not path.exists():
            return f"File not found: {file_path}"

        if not path.is_file():
            return f"Not a file: {file_path}"

        path.unlink()
        return f"Deleted file: {file_path}"

    except Exception as e:
        logger.error("delete_file_failed", error=str(e))
        raise

