"""
Internal Tools Module

Provides tools that the LLM can call directly for:
- Memory/vault operations
- RAG search
- Reminders
- Calendar operations
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Callable, Optional
from enum import Enum


class ToolCategory(Enum):
    """Categories of internal tools."""
    MEMORY = "memory"
    RAG = "rag"
    REMINDER = "reminder"
    CALENDAR = "calendar"
    SYSTEM = "system"


@dataclass
class InternalTool:
    """Definition of an internal tool callable by the LLM."""
    id: str
    name: str
    description: str
    category: ToolCategory
    parameters: Dict[str, Any]  # JSON Schema format
    handler: Optional[Callable] = None  # Set at runtime
    triggers: List[str] = field(default_factory=list)

    def to_tool_schema(self) -> Dict[str, Any]:
        """Convert to OpenAI-compatible tool schema."""
        return {
            "type": "function",
            "function": {
                "name": self.id,
                "description": self.description,
                "parameters": self.parameters
            }
        }


class InternalToolRegistry:
    """
    Registry for internal tools.

    Tools are registered here and can be discovered by the unified registry.
    """

    def __init__(self):
        self._tools: Dict[str, InternalTool] = {}
        self._handlers: Dict[str, Callable] = {}

    def register(self, tool: InternalTool, handler: Callable):
        """Register a tool with its handler."""
        self._tools[tool.id] = tool
        self._handlers[tool.id] = handler
        tool.handler = handler

    def get_tool(self, tool_id: str) -> Optional[InternalTool]:
        """Get a tool by ID."""
        return self._tools.get(tool_id)

    def get_handler(self, tool_id: str) -> Optional[Callable]:
        """Get a tool's handler."""
        return self._handlers.get(tool_id)

    def get_all_tools(self) -> Dict[str, InternalTool]:
        """Get all registered tools."""
        return self._tools.copy()

    def get_tools_by_category(self, category: ToolCategory) -> List[InternalTool]:
        """Get all tools in a category."""
        return [t for t in self._tools.values() if t.category == category]

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Get all tools in OpenAI schema format."""
        return [t.to_tool_schema() for t in self._tools.values()]

    async def execute(self, tool_id: str, parameters: Dict[str, Any]) -> str:
        """
        Execute a tool by ID.

        Args:
            tool_id: Tool identifier
            parameters: Tool parameters

        Returns:
            Tool execution result as string
        """
        handler = self._handlers.get(tool_id)
        if not handler:
            return f"Error: Unknown tool '{tool_id}'"

        try:
            result = await handler(**parameters)
            return str(result)
        except Exception as e:
            return f"Error executing {tool_id}: {str(e)}"


# Global registry instance
_registry: Optional[InternalToolRegistry] = None


def get_tool_registry() -> InternalToolRegistry:
    """Get the global tool registry."""
    global _registry
    if _registry is None:
        _registry = InternalToolRegistry()
    return _registry


# Re-export key classes
from .vault_tools import register_vault_tools
from .rag_tools import register_rag_tools
from .reminder_tools import register_reminder_tools
from .calendar_tools import register_calendar_tools

__all__ = [
    "InternalTool",
    "InternalToolRegistry",
    "ToolCategory",
    "get_tool_registry",
    "register_vault_tools",
    "register_rag_tools",
    "register_reminder_tools",
    "register_calendar_tools",
]
