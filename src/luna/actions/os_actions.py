"""Operating system actions for Luna."""

import subprocess
import sys
from datetime import datetime

import pyttsx3
import speech_recognition as sr
import structlog

from luna.actions.registry import register_action
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel

logger = structlog.get_logger(__name__)


@register_action(
    name="get_current_time",
    description="Get the current date and time",
    parameters=[],
    permission=None,
    risk_level=RiskLevel.SAFE,
)
def get_current_time() -> str:
    """
    Get current time.

    Returns:
        Current time string
    """
    now = datetime.now()
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%B %d, %Y")
    return f"The current time is {time_str} on {date_str}"


@register_action(
    name="text_to_speech",
    description="Speak text aloud using text-to-speech",
    parameters=[
        ToolParameter(
            name="text",
            type=ToolParameterType.STRING,
            description="Text to speak",
            required=True,
        )
    ],
    permission=None,
    risk_level=RiskLevel.SAFE,
)
def text_to_speech(text: str) -> str:
    """
    Speak text using TTS.

    Args:
        text: Text to speak

    Returns:
        Success message
    """
    logger.info("text_to_speech", text=text)

    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 150)
        engine.say(text)
        engine.runAndWait()
        return f"Spoke: {text}"
    except Exception as e:
        logger.error("text_to_speech_failed", error=str(e))
        raise


@register_action(
    name="listen_speech",
    description="Listen to user speech and convert to text",
    parameters=[
        ToolParameter(
            name="timeout",
            type=ToolParameterType.INTEGER,
            description="Timeout in seconds",
            required=False,
            default=5,
        )
    ],
    permission=None,
    risk_level=RiskLevel.SAFE,
)
def listen_speech(timeout: int = 5) -> str:
    """
    Listen to speech and return transcription.

    Args:
        timeout: Timeout in seconds

    Returns:
        Transcribed text
    """
    logger.info("listen_speech", timeout=timeout)

    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            logger.debug("listening_for_speech")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=10)

        text = recognizer.recognize_google(audio)
        logger.info("speech_recognized", text=text)
        return text

    except sr.WaitTimeoutError:
        return "No speech detected (timeout)"
    except sr.UnknownValueError:
        return "Could not understand speech"
    except sr.RequestError as e:
        logger.error("speech_recognition_error", error=str(e))
        return f"Speech recognition error: {str(e)}"
    except Exception as e:
        logger.error("listen_speech_failed", error=str(e))
        raise


@register_action(
    name="execute_command",
    description="Execute a system command (DANGEROUS - requires explicit permission)",
    parameters=[
        ToolParameter(
            name="command",
            type=ToolParameterType.STRING,
            description="Command to execute",
            required=True,
        )
    ],
    permission=Permission.SYSTEM_COMMAND,
    risk_level=RiskLevel.CRITICAL,
)
def execute_command(command: str) -> str:
    """
    Execute a system command.

    Args:
        command: Command to execute

    Returns:
        Command output
    """
    logger.warning("execute_command", command=command)

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output = result.stdout + result.stderr
        return f"Command executed with return code {result.returncode}:\n{output}"

    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds"
    except Exception as e:
        logger.error("execute_command_failed", error=str(e))
        raise


@register_action(
    name="get_system_info",
    description="Get basic system information",
    parameters=[],
    permission=None,
    risk_level=RiskLevel.SAFE,
)
def get_system_info() -> str:
    """
    Get system information.

    Returns:
        System info string
    """
    import platform

    info = {
        "Platform": platform.system(),
        "Platform Version": platform.version(),
        "Architecture": platform.machine(),
        "Python Version": platform.python_version(),
    }

    return "\n".join(f"{key}: {value}" for key, value in info.items())

