"""
Schema definitions for LAM tool/action system.

Defines the structure for tools, parameters, and results.
"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ToolParameterType(str, Enum):
    """Parameter types for tools."""

    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


class ToolParameter(BaseModel):
    """Tool parameter definition."""

    name: str = Field(description="Parameter name")
    type: ToolParameterType = Field(description="Parameter type")
    description: str = Field(description="Parameter description")
    required: bool = Field(default=False, description="Whether parameter is required")
    default: Any | None = Field(default=None, description="Default value")
    enum: list[str] | None = Field(default=None, description="Allowed values")


class Tool(BaseModel):
    """Tool/action schema for LAM."""

    name: str = Field(description="Tool identifier (e.g., 'web_search')")
    description: str = Field(description="Human-readable tool description")
    parameters: list[ToolParameter] = Field(
        default_factory=list,
        description="Tool parameters"
    )
    risk_level: str = Field(
        default="safe",
        description="Risk level: safe, low, medium, high, critical"
    )
    permission: str | None = Field(
        default=None,
        description="Required permission"
    )

    def to_anthropic_schema(self) -> dict[str, Any]:
        """
        Convert to Anthropic Claude tool schema.

        Returns:
            Anthropic-compatible tool schema
        """
        properties = {}
        required = []

        for param in self.parameters:
            properties[param.name] = {
                "type": param.type.value,
                "description": param.description,
            }
            if param.enum:
                properties[param.name]["enum"] = param.enum
            if param.required:
                required.append(param.name)

        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        }

    def to_openai_schema(self) -> dict[str, Any]:
        """
        Convert to OpenAI function calling schema.

        Returns:
            OpenAI-compatible function schema
        """
        properties = {}
        required = []

        for param in self.parameters:
            properties[param.name] = {
                "type": param.type.value,
                "description": param.description,
            }
            if param.enum:
                properties[param.name]["enum"] = param.enum
            if param.required:
                required.append(param.name)

        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        }


class ToolCall(BaseModel):
    """Represents a tool call from the LAM."""

    id: str = Field(description="Unique call identifier")
    name: str = Field(description="Tool name")
    parameters: dict[str, Any] = Field(
        default_factory=dict,
        description="Tool parameters"
    )


class ToolResult(BaseModel):
    """Result of a tool execution."""

    call_id: str = Field(description="Corresponding tool call ID")
    success: bool = Field(description="Whether execution succeeded")
    result: Any | None = Field(default=None, description="Execution result")
    error: str | None = Field(default=None, description="Error message if failed")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata"
    )


class Message(BaseModel):
    """Chat message."""

    role: str = Field(description="Message role: user, assistant, system")
    content: str = Field(description="Message content")


class LAMResponse(BaseModel):
    """Response from LAM."""

    message: str | None = Field(default=None, description="Text response")
    tool_calls: list[ToolCall] = Field(
        default_factory=list,
        description="Tool calls requested"
    )
    finish_reason: str = Field(
        default="stop",
        description="Why generation stopped"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Provider metadata"
    )

