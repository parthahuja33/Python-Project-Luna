"""
Hotword (wake word) detection for Luna.

Provides a provider-agnostic interface for hotword detection.
Currently uses speech_recognition as the default provider.
"""

import asyncio
import threading
from abc import ABC, abstractmethod
from typing import Callable

import speech_recognition as sr
import structlog

from luna.config import Settings, get_settings


class HotwordProvider(ABC):
    """Abstract interface for hotword detection providers."""

    @abstractmethod
    def start(self, callback: Callable[[str], None]) -> None:
        """
        Start listening for the hotword.

        Args:
            callback: Function to call when hotword is detected
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop listening for the hotword."""
        pass

    @abstractmethod
    def is_listening(self) -> bool:
        """
        Check if currently listening.

        Returns:
            Whether the detector is active
        """
        pass


class SpeechRecognitionProvider(HotwordProvider):
    """
    Hotword detection using speech_recognition library.

    This is a simple implementation that continuously listens
    and checks if the recognized phrase matches the hotword.
    """

    def __init__(self, settings: Settings) -> None:
        """
        Initialize provider.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.logger = structlog.get_logger(__name__)
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self._listening = False
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        # Adjust for ambient noise on init
        with self.microphone as source:
            self.logger.info("adjusting_for_ambient_noise")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def _listen_loop(self, callback: Callable[[str], None]) -> None:
        """
        Main listening loop (runs in background thread).

        Args:
            callback: Function to call when hotword detected
        """
        self.logger.info("hotword_listening_started", phrase=self.settings.hotword_phrase)

        while not self._stop_event.is_set():
            try:
                with self.microphone as source:
                    # Listen with timeout
                    audio = self.recognizer.listen(
                        source,
                        timeout=self.settings.stt_timeout,
                        phrase_time_limit=5,
                    )

                # Recognize speech
                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    self.logger.debug("speech_recognized", text=text)

                    # Check if hotword is in the recognized text
                    if self.settings.hotword_phrase.lower() in text:
                        self.logger.info("hotword_detected", phrase=self.settings.hotword_phrase)
                        callback(text)

                except sr.UnknownValueError:
                    # Speech not understood - this is normal, just continue
                    pass
                except sr.RequestError as e:
                    self.logger.error("speech_recognition_error", error=str(e))

            except sr.WaitTimeoutError:
                # Timeout - continue listening
                continue
            except Exception as e:
                if not self._stop_event.is_set():
                    self.logger.error("hotword_listen_error", error=str(e), exc_info=True)

        self.logger.info("hotword_listening_stopped")

    def start(self, callback: Callable[[str], None]) -> None:
        """
        Start listening for the hotword.

        Args:
            callback: Function to call when hotword is detected
        """
        if self._listening:
            self.logger.warning("hotword_already_listening")
            return

        self._listening = True
        self._stop_event.clear()

        # Start listening thread
        self._thread = threading.Thread(
            target=self._listen_loop,
            args=(callback,),
            daemon=True,
            name="HotwordListener",
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop listening for the hotword."""
        if not self._listening:
            return

        self.logger.info("stopping_hotword_detection")
        self._stop_event.set()
        self._listening = False

        if self._thread:
            self._thread.join(timeout=5)

    def is_listening(self) -> bool:
        """
        Check if currently listening.

        Returns:
            Whether the detector is active
        """
        return self._listening


class HotwordDetector:
    """
    Main hotword detection coordinator.

    Manages the hotword provider and integrates with the daemon.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize hotword detector.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)
        self._provider: HotwordProvider | None = None
        self._callbacks: list[Callable[[str], None]] = []

    def _get_provider(self) -> HotwordProvider:
        """
        Get or create the hotword provider.

        Returns:
            Hotword provider instance
        """
        if not self._provider:
            # For now, we only support speech_recognition
            # In the future, this could select different providers
            # based on settings (e.g., Picovoice, Snowboy, etc.)
            self._provider = SpeechRecognitionProvider(self.settings)

        return self._provider

    def register_callback(self, callback: Callable[[str], None]) -> None:
        """
        Register a callback for hotword detection.

        Args:
            callback: Function to call when hotword detected
        """
        self._callbacks.append(callback)

    def _on_hotword_detected(self, text: str) -> None:
        """
        Internal callback when hotword is detected.

        Args:
            text: Full recognized text containing hotword
        """
        self.logger.info("hotword_callback_triggered", text=text)

        for callback in self._callbacks:
            try:
                callback(text)
            except Exception as e:
                self.logger.error(
                    "hotword_callback_error",
                    callback=callback.__name__,
                    error=str(e),
                    exc_info=True,
                )

    def start(self) -> None:
        """Start hotword detection."""
        if not self.settings.hotword_enabled:
            self.logger.info("hotword_detection_disabled")
            return

        provider = self._get_provider()
        provider.start(self._on_hotword_detected)
        self.logger.info("hotword_detector_started")

    def stop(self) -> None:
        """Stop hotword detection."""
        if self._provider:
            self._provider.stop()
            self.logger.info("hotword_detector_stopped")

