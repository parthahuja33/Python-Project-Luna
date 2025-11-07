"""Tests for conversation memory."""

from luna.lam_client.memory import ConversationMemory
from luna.lam_client.schema import Message


def test_memory_initialization() -> None:
    """Test memory initialization."""
    memory = ConversationMemory(max_messages=10)

    assert len(memory.get_messages()) == 0


def test_add_message() -> None:
    """Test adding messages to memory."""
    memory = ConversationMemory()

    memory.add_message(Message(role="user", content="Hello"))
    memory.add_message(Message(role="assistant", content="Hi there!"))

    messages = memory.get_messages()
    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[1].role == "assistant"


def test_max_messages_limit() -> None:
    """Test that memory respects max messages limit."""
    memory = ConversationMemory(max_messages=3)

    for i in range(5):
        memory.add_message(Message(role="user", content=f"Message {i}"))

    messages = memory.get_messages()
    assert len(messages) == 3
    # Should keep only the last 3 messages
    assert messages[0].content == "Message 2"
    assert messages[2].content == "Message 4"


def test_clear_memory() -> None:
    """Test clearing memory."""
    memory = ConversationMemory()

    memory.add_message(Message(role="user", content="Hello"))
    memory.add_message(Message(role="assistant", content="Hi"))

    assert len(memory.get_messages()) == 2

    memory.clear()

    assert len(memory.get_messages()) == 0


def test_get_token_count() -> None:
    """Test token count estimation."""
    memory = ConversationMemory()

    memory.add_message(Message(role="user", content="Hello"))
    memory.add_message(Message(role="assistant", content="Hi there, how can I help?"))

    # Rough estimate: should be > 0
    token_count = memory.get_token_count()
    assert token_count > 0


def test_context_window() -> None:
    """Test getting messages within context window."""
    memory = ConversationMemory(max_tokens=100)

    # Add messages that exceed token limit
    for i in range(10):
        memory.add_message(
            Message(role="user", content="A" * 50)  # ~12 tokens each
        )

    context = memory.get_context_window()

    # Should return fewer messages to fit in token limit
    assert len(context) < 10


def test_memory_serialization() -> None:
    """Test serializing and deserializing memory."""
    memory = ConversationMemory()
    memory.add_message(Message(role="user", content="Hello"))
    memory.add_message(Message(role="assistant", content="Hi"))

    # Serialize
    data = memory.to_dict()
    assert "messages" in data
    assert len(data["messages"]) == 2

    # Deserialize
    new_memory = ConversationMemory.from_dict(data)
    assert len(new_memory.get_messages()) == 2
    assert new_memory.get_messages()[0].content == "Hello"

