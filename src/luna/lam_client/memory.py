"""
Memory management for Luna conversations.

Maintains conversation context and manages token limits.
"""

from collections import deque
from typing import Any

import structlog

from luna.config import Settings, get_settings
from luna.lam_client.schema import Message


class ConversationMemory:
    """
    Manages conversation history with token limit awareness.

    Features:
    - Rolling window of messages
    - Token counting (approximate)
    - Context summarization (future)
    """

    def __init__(
        self,
        settings: Settings | None = None,
        max_messages: int = 20,
        max_tokens: int = 4000,
    ) -> None:
        """
        Initialize conversation memory.

        Args:
            settings: Application settings
            max_messages: Maximum messages to retain
            max_tokens: Approximate token limit
        """
        self.settings = settings or get_settings()
        self.logger = structlog.get_logger(__name__)
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        self._messages: deque[Message] = deque(maxlen=max_messages)

    def add_message(self, message: Message) -> None:
        """
        Add message to memory.

        Args:
            message: Message to add
        """
        self._messages.append(message)
        self.logger.debug("message_added", role=message.role, length=len(message.content))

    def get_messages(self, limit: int | None = None) -> list[Message]:
        """
        Get conversation history.

        Args:
            limit: Optional limit on number of messages

        Returns:
            List of messages
        """
        messages = list(self._messages)
        if limit:
            messages = messages[-limit:]
        return messages

    def clear(self) -> None:
        """Clear conversation history."""
        self._messages.clear()
        self.logger.info("conversation_memory_cleared")

    def get_token_count(self) -> int:
        """
        Estimate token count for conversation.

        Returns:
            Approximate token count
        """
        # Rough approximation: ~4 chars per token
        total_chars = sum(len(msg.content) for msg in self._messages)
        return total_chars // 4

    def should_summarize(self) -> bool:
        """
        Check if conversation should be summarized.

        Returns:
            Whether summarization is needed
        """
        return self.get_token_count() > self.max_tokens * 0.8

    def get_context_window(self) -> list[Message]:
        """
        Get messages that fit in context window.

        Returns:
            Messages within token limit
        """
        messages = []
        token_count = 0

        # Add messages from most recent, stopping when we hit limit
        for msg in reversed(self._messages):
            msg_tokens = len(msg.content) // 4
            if token_count + msg_tokens > self.max_tokens:
                break
            messages.insert(0, msg)
            token_count += msg_tokens

        return messages

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize memory to dictionary.

        Returns:
            Serialized memory
        """
        return {
            "messages": [msg.model_dump() for msg in self._messages],
            "token_count": self.get_token_count(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], settings: Settings | None = None) -> "ConversationMemory":
        """
        Deserialize memory from dictionary.

        Args:
            data: Serialized memory
            settings: Application settings

        Returns:
            ConversationMemory instance
        """
        memory = cls(settings=settings)
        for msg_data in data.get("messages", []):
            memory.add_message(Message(**msg_data))
        return memory

