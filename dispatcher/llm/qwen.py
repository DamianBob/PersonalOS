"""
Qwen Tool Calling Interface

Wraps Ollama client with tool-calling logic for Qwen3-Coder.
Handles the tool call / tool result loop.
"""

import json
from typing import Dict, Any, List, Optional, Callable, Awaitable
from dataclasses import dataclass

from .ollama import OllamaClient, OllamaMessage, OllamaResponse


@dataclass
class ToolCall:
    """Represents a tool call from the model."""
    id: str
    name: str
    arguments: Dict[str, Any]


@dataclass
class ToolResult:
    """Result from executing a tool."""
    tool_call_id: str
    content: str
    success: bool = True


@dataclass
class QwenResponse:
    """Final response from Qwen after tool execution."""
    content: str
    tool_calls_made: List[ToolCall]
    tool_results: List[ToolResult]


# Type alias for tool executor function
ToolExecutor = Callable[[str, Dict[str, Any]], Awaitable[str]]


class QwenToolCaller:
    """
    Manages tool-calling conversations with Qwen3-Coder.

    Handles the loop of:
    1. Send message to model
    2. If model returns tool calls, execute them
    3. Send tool results back to model
    4. Repeat until model returns final response
    """

    def __init__(
        self,
        client: OllamaClient,
        system_prompt: str,
        max_tool_iterations: int = 5
    ):
        """
        Initialize the tool caller.

        Args:
            client: Ollama client instance
            system_prompt: System prompt to use
            max_tool_iterations: Max rounds of tool calling
        """
        self.client = client
        self.system_prompt = system_prompt
        self.max_tool_iterations = max_tool_iterations

    async def chat(
        self,
        user_message: str,
        tools: List[Dict[str, Any]],
        tool_executor: ToolExecutor,
        history: Optional[List[OllamaMessage]] = None,
        temperature: float = 0.7
    ) -> QwenResponse:
        """
        Send a message and handle any tool calls.

        Args:
            user_message: User's input message
            tools: List of tool definitions (OpenAI format)
            tool_executor: Async function to execute tools
            history: Optional conversation history
            temperature: Sampling temperature

        Returns:
            QwenResponse with final content and tool execution info
        """
        # Build message list
        messages = [OllamaMessage(role="system", content=self.system_prompt)]

        if history:
            messages.extend(history)

        messages.append(OllamaMessage(role="user", content=user_message))

        all_tool_calls: List[ToolCall] = []
        all_tool_results: List[ToolResult] = []

        # Tool calling loop
        for _ in range(self.max_tool_iterations):
            response = await self.client.chat(
                messages=messages,
                tools=tools,
                temperature=temperature
            )

            # Check if model wants to call tools
            if not response.has_tool_calls:
                # No tool calls - return final response
                return QwenResponse(
                    content=response.content,
                    tool_calls_made=all_tool_calls,
                    tool_results=all_tool_results
                )

            # Process tool calls
            tool_calls = self._parse_tool_calls(response.tool_calls)
            all_tool_calls.extend(tool_calls)

            # Add assistant message with tool calls
            messages.append(OllamaMessage(
                role="assistant",
                content=response.content,
                tool_calls=response.tool_calls
            ))

            # Execute each tool and collect results
            for tc in tool_calls:
                try:
                    result = await tool_executor(tc.name, tc.arguments)
                    tool_result = ToolResult(
                        tool_call_id=tc.id,
                        content=result,
                        success=True
                    )
                except Exception as e:
                    tool_result = ToolResult(
                        tool_call_id=tc.id,
                        content=f"Error executing tool: {str(e)}",
                        success=False
                    )

                all_tool_results.append(tool_result)

                # Add tool result message
                messages.append(OllamaMessage(
                    role="tool",
                    content=tool_result.content,
                    tool_call_id=tc.id
                ))

        # Max iterations reached
        return QwenResponse(
            content="Reached maximum tool iterations. Please try a simpler request.",
            tool_calls_made=all_tool_calls,
            tool_results=all_tool_results
        )

    def _parse_tool_calls(
        self,
        raw_tool_calls: Optional[List[Dict[str, Any]]]
    ) -> List[ToolCall]:
        """
        Parse raw tool calls from Ollama response.

        Args:
            raw_tool_calls: Raw tool call data from API

        Returns:
            List of parsed ToolCall objects
        """
        if not raw_tool_calls:
            return []

        parsed = []
        for i, tc in enumerate(raw_tool_calls):
            # Handle different tool call formats
            func = tc.get("function", tc)

            # Parse arguments - may be string or dict
            args = func.get("arguments", {})
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {"raw": args}

            parsed.append(ToolCall(
                id=tc.get("id", f"call_{i}"),
                name=func.get("name", "unknown"),
                arguments=args
            ))

        return parsed


def build_tool_schema(
    name: str,
    description: str,
    parameters: Dict[str, Any],
    required: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Build an OpenAI-compatible tool schema.

    Args:
        name: Tool name
        description: Tool description
        parameters: Parameter definitions
        required: List of required parameter names

    Returns:
        Tool schema dict
    """
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": parameters,
                "required": required or []
            }
        }
    }
