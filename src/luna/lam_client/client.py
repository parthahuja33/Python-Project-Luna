"""
LAM (Large Action Model) client implementation.

Provides a unified interface for different LAM providers.
"""

import json
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

import httpx
import structlog
from anthropic import Anthropic

from luna.config import Settings, get_settings
from luna.lam_client.schema import LAMResponse, Message, Tool, ToolCall


class LAMProvider(str, Enum):
    """Supported LAM providers."""

    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    LOCAL = "local"


class BaseLAMProvider(ABC):
    """Abstract base class for LAM providers."""

    @abstractmethod
    async def generate(
        self,
        messages: list[Message],
        tools: list[Tool] | None = None,
        **kwargs: Any,
    ) -> LAMResponse:
        """
        Generate response from LAM.

        Args:
            messages: Conversation history
            tools: Available tools
            **kwargs: Provider-specific options

        Returns:
            LAM response
        """
        pass


class AnthropicProvider(BaseLAMProvider):
    """Anthropic Claude provider."""

    def __init__(self, settings: Settings) -> None:
        """
        Initialize Anthropic provider.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.logger = structlog.get_logger(__name__)
        self.client = Anthropic(api_key=settings.lam_api_key)

    async def generate(
        self,
        messages: list[Message],
        tools: list[Tool] | None = None,
        **kwargs: Any,
    ) -> LAMResponse:
        """Generate response using Claude."""
        try:
            # Convert messages to Anthropic format
            anthropic_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
                if msg.role != "system"
            ]

            # Extract system message if present
            system_message = next(
                (msg.content for msg in messages if msg.role == "system"),
                None
            )

            # Prepare request
            request_params: dict[str, Any] = {
                "model": self.settings.lam_model,
                "messages": anthropic_messages,
                "max_tokens": self.settings.lam_max_tokens,
                "temperature": self.settings.lam_temperature,
            }

            if system_message:
                request_params["system"] = system_message

            # Add tools if provided
            if tools:
                request_params["tools"] = [tool.to_anthropic_schema() for tool in tools]

            # Override with kwargs
            request_params.update(kwargs)

            self.logger.debug("anthropic_request", params=request_params)

            # Make request
            response = self.client.messages.create(**request_params)

            self.logger.debug("anthropic_response", response=response)

            # Parse response
            message_content = ""
            tool_calls = []

            for block in response.content:
                if block.type == "text":
                    message_content += block.text
                elif block.type == "tool_use":
                    tool_calls.append(
                        ToolCall(
                            id=block.id,
                            name=block.name,
                            parameters=block.input,
                        )
                    )

            return LAMResponse(
                message=message_content if message_content else None,
                tool_calls=tool_calls,
                finish_reason=response.stop_reason or "stop",
                metadata={
                    "model": response.model,
                    "usage": {
                        "input_tokens": response.usage.input_tokens,
                        "output_tokens": response.usage.output_tokens,
                    },
                },
            )

        except Exception as e:
            self.logger.error("anthropic_error", error=str(e), exc_info=True)
            raise


class OpenAIProvider(BaseLAMProvider):
    """OpenAI GPT provider (placeholder)."""

    def __init__(self, settings: Settings) -> None:
        """
        Initialize OpenAI provider.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.logger = structlog.get_logger(__name__)
        # TODO: Initialize OpenAI client

    async def generate(
        self,
        messages: list[Message],
        tools: list[Tool] | None = None,
        **kwargs: Any,
    ) -> LAMResponse:
        """Generate response using GPT."""
        # TODO: Implement OpenAI integration
        raise NotImplementedError("OpenAI provider not yet implemented")


class LAMClient:
    """
    Unified LAM client that works with multiple providers.

    Handles:
    - Provider abstraction
    - Retry logic
    - Error handling
    - Response parsing
    """

    def __init__(self, settings: Settings | None = None) -> None:
        """
        Initialize LAM client.

        Args:
            settings: Application settings
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)
        self._provider = self._create_provider()

    def _create_provider(self) -> BaseLAMProvider:
        """
        Create LAM provider based on settings.

        Returns:
            Provider instance
        """
        if self.settings.lam_provider == LAMProvider.ANTHROPIC:
            return AnthropicProvider(self.settings)
        elif self.settings.lam_provider == LAMProvider.OPENAI:
            return OpenAIProvider(self.settings)
        elif self.settings.lam_provider == LAMProvider.LOCAL:
            # TODO: Implement local provider
            raise NotImplementedError("Local LAM provider not yet implemented")
        else:
            raise ValueError(f"Unknown LAM provider: {self.settings.lam_provider}")

    async def chat(
        self,
        user_message: str,
        conversation_history: list[Message] | None = None,
        tools: list[Tool] | None = None,
        system_prompt: str | None = None,
    ) -> LAMResponse:
        """
        Send a chat message to the LAM.

        Args:
            user_message: User's message
            conversation_history: Previous messages
            tools: Available tools
            system_prompt: System prompt

        Returns:
            LAM response
        """
        messages: list[Message] = []

        # Add system prompt
        if system_prompt:
            messages.append(Message(role="system", content=system_prompt))

        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)

        # Add current message
        messages.append(Message(role="user", content=user_message))

        self.logger.info(
            "lam_chat_request",
            user_message=user_message,
            tools_count=len(tools) if tools else 0,
        )

        try:
            response = await self._provider.generate(messages, tools)

            self.logger.info(
                "lam_chat_response",
                has_message=bool(response.message),
                tool_calls_count=len(response.tool_calls),
                finish_reason=response.finish_reason,
            )

            return response

        except Exception as e:
            self.logger.error("lam_chat_error", error=str(e), exc_info=True)
            raise

    def get_default_system_prompt(self) -> str:
        """
        Get default system prompt for Luna.

        Returns:
            System prompt
        """
        return """You are Luna, a helpful AI desktop assistant. You can:
- Answer questions
- Search the web
- Play music
- Send emails
- Navigate files
- Execute system commands (with permission)

Always be helpful, concise, and respectful of user privacy.
Before performing any potentially destructive action, explain what you're about to do.

When using tools:
1. Choose the most appropriate tool for the task
2. Provide all required parameters
3. Handle errors gracefully
4. Confirm completion to the user
"""

