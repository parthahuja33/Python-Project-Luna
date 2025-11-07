"""Tests for LAM schema definitions."""

from luna.lam_client.schema import (
    Tool,
    ToolCall,
    ToolParameter,
    ToolParameterType,
    ToolResult,
)


def test_tool_parameter_creation() -> None:
    """Test creating tool parameters."""
    param = ToolParameter(
        name="query",
        type=ToolParameterType.STRING,
        description="Search query",
        required=True,
    )

    assert param.name == "query"
    assert param.type == ToolParameterType.STRING
    assert param.required is True


def test_tool_creation() -> None:
    """Test creating tool definitions."""
    tool = Tool(
        name="web_search",
        description="Search the web",
        parameters=[
            ToolParameter(
                name="query",
                type=ToolParameterType.STRING,
                description="Search query",
                required=True,
            )
        ],
        risk_level="safe",
    )

    assert tool.name == "web_search"
    assert len(tool.parameters) == 1


def test_tool_to_anthropic_schema() -> None:
    """Test converting tool to Anthropic schema."""
    tool = Tool(
        name="calculate",
        description="Perform calculation",
        parameters=[
            ToolParameter(
                name="expression",
                type=ToolParameterType.STRING,
                description="Math expression",
                required=True,
            ),
            ToolParameter(
                name="precision",
                type=ToolParameterType.INTEGER,
                description="Decimal precision",
                required=False,
            ),
        ],
    )

    schema = tool.to_anthropic_schema()

    assert schema["name"] == "calculate"
    assert "input_schema" in schema
    assert "expression" in schema["input_schema"]["properties"]
    assert "expression" in schema["input_schema"]["required"]
    assert "precision" not in schema["input_schema"]["required"]


def test_tool_to_openai_schema() -> None:
    """Test converting tool to OpenAI schema."""
    tool = Tool(
        name="get_weather",
        description="Get weather",
        parameters=[
            ToolParameter(
                name="location",
                type=ToolParameterType.STRING,
                description="City name",
                required=True,
            )
        ],
    )

    schema = tool.to_openai_schema()

    assert schema["name"] == "get_weather"
    assert "parameters" in schema
    assert "location" in schema["parameters"]["properties"]


def test_tool_call_creation() -> None:
    """Test creating tool calls."""
    call = ToolCall(
        id="call_123",
        name="web_search",
        parameters={"query": "Python tutorial"},
    )

    assert call.id == "call_123"
    assert call.name == "web_search"
    assert call.parameters["query"] == "Python tutorial"


def test_tool_result_success() -> None:
    """Test successful tool result."""
    result = ToolResult(
        call_id="call_123",
        success=True,
        result="Search completed",
    )

    assert result.success is True
    assert result.result == "Search completed"
    assert result.error is None


def test_tool_result_failure() -> None:
    """Test failed tool result."""
    result = ToolResult(
        call_id="call_456",
        success=False,
        error="Permission denied",
    )

    assert result.success is False
    assert result.error == "Permission denied"
    assert result.result is None

