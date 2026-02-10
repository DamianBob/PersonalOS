"""
Ollama Client

Async HTTP client for interacting with Ollama's API.
Supports chat completions with tool calling.
"""

import httpx
import json
from typing import Dict, Any, List, Optional, AsyncIterator
from dataclasses import dataclass


@dataclass
class OllamaMessage:
    """A message in the Ollama chat format."""
    role: str  # "system", "user", "assistant", "tool"
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to Ollama API format."""
        msg = {"role": self.role, "content": self.content}
        if self.tool_calls:
            msg["tool_calls"] = self.tool_calls
        if self.tool_call_id:
            msg["tool_call_id"] = self.tool_call_id
        return msg


@dataclass
class OllamaResponse:
    """Response from Ollama chat completion."""
    content: str
    tool_calls: Optional[List[Dict[str, Any]]]
    done: bool
    total_duration: Optional[int] = None
    prompt_eval_count: Optional[int] = None
    eval_count: Optional[int] = None

    @property
    def has_tool_calls(self) -> bool:
        """Check if response contains tool calls."""
        return bool(self.tool_calls)


class OllamaClient:
    """
    Async client for Ollama's chat API.

    Supports:
    - Chat completions with history
    - Tool/function calling
    - Streaming responses
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen3:30b-a3b-q4_K_M",
        timeout: int = 120
    ):
        """
        Initialize the Ollama client.

        Args:
            base_url: Ollama server URL
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def chat(
        self,
        messages: List[OllamaMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        stream: bool = False
    ) -> OllamaResponse:
        """
        Send a chat completion request.

        Args:
            messages: List of chat messages
            tools: Optional list of tool definitions (OpenAI format)
            temperature: Sampling temperature
            stream: Whether to stream the response

        Returns:
            OllamaResponse with completion
        """
        payload = {
            "model": self.model,
            "messages": [m.to_dict() for m in messages],
            "stream": stream,
            "options": {
                "temperature": temperature,
            }
        }

        if tools:
            payload["tools"] = tools

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            data = response.json()

        # Parse response
        message = data.get("message", {})
        return OllamaResponse(
            content=message.get("content", ""),
            tool_calls=message.get("tool_calls"),
            done=data.get("done", True),
            total_duration=data.get("total_duration"),
            prompt_eval_count=data.get("prompt_eval_count"),
            eval_count=data.get("eval_count"),
        )

    async def chat_stream(
        self,
        messages: List[OllamaMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7
    ) -> AsyncIterator[str]:
        """
        Stream a chat completion response.

        Args:
            messages: List of chat messages
            tools: Optional list of tool definitions
            temperature: Sampling temperature

        Yields:
            Content chunks as they arrive
        """
        payload = {
            "model": self.model,
            "messages": [m.to_dict() for m in messages],
            "stream": True,
            "options": {
                "temperature": temperature,
            }
        }

        if tools:
            payload["tools"] = tools

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        data = json.loads(line)
                        message = data.get("message", {})
                        content = message.get("content", "")
                        if content:
                            yield content
                        if data.get("done"):
                            break

    async def check_health(self) -> bool:
        """
        Check if Ollama server is reachable.

        Returns:
            True if server responds, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        """
        List available models on the Ollama server.

        Returns:
            List of model names
        """
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            data = response.json()

        return [m["name"] for m in data.get("models", [])]
