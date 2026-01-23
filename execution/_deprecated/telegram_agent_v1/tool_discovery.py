"""
Tool Discovery System

Scans the directives/ folder and extracts tool metadata from YAML frontmatter.
This enables dynamic tool discovery without hardcoding tool definitions.
"""

import os
import yaml
import re
import time
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class ToolParameter:
    """Represents a tool parameter extracted from directive frontmatter."""
    name: str
    type: str
    required: bool
    description: str
    examples: List[str] = field(default_factory=list)
    default: Any = None
    min: Optional[float] = None
    max: Optional[float] = None


@dataclass
class ToolDefinition:
    """Complete tool definition extracted from a directive file."""
    tool_id: str
    name: str
    description: str
    triggers: List[str]
    parameters: List[ToolParameter]
    script: str
    timeout: int
    args_template: str
    output_type: str
    output_pattern: str
    output_description: str
    cost_estimate: Optional[str] = None
    telegram_enabled: bool = True
    full_content: Optional[str] = None  # Full directive markdown content for orchestration


class ToolDiscovery:
    """
    Discovers available tools by scanning directive files.
    Results are cached for performance.
    """

    def __init__(self, directives_path: str = "directives/"):
        self.directives_path = Path(directives_path)
        self._tools_cache: Dict[str, ToolDefinition] = {}
        self._last_scan: float = 0
        self._cache_ttl: int = 60  # Re-scan every 60 seconds

    def discover_tools(self, force_refresh: bool = False) -> Dict[str, ToolDefinition]:
        """
        Scan directives folder and return all telegram-enabled tools.
        Results are cached for performance.

        Args:
            force_refresh: If True, bypass cache and re-scan

        Returns:
            Dictionary mapping tool_id to ToolDefinition
        """
        now = time.time()
        if not force_refresh and (now - self._last_scan) < self._cache_ttl:
            return self._tools_cache

        tools = {}

        # Scan all markdown files in directives folder
        if not self.directives_path.exists():
            return tools

        for md_file in self.directives_path.glob("*.md"):
            tool = self._parse_directive(md_file)
            if tool and tool.telegram_enabled:
                tools[tool.tool_id] = tool

        self._tools_cache = tools
        self._last_scan = now

        return tools

    def _parse_directive(self, filepath: Path) -> Optional[ToolDefinition]:
        """
        Extract YAML frontmatter from a directive file.

        Args:
            filepath: Path to the directive markdown file

        Returns:
            ToolDefinition if valid frontmatter found, None otherwise
        """
        try:
            content = filepath.read_text(encoding='utf-8')
        except Exception:
            return None

        # Extract YAML frontmatter between --- markers
        frontmatter_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not frontmatter_match:
            return None

        try:
            meta = yaml.safe_load(frontmatter_match.group(1))
        except yaml.YAMLError:
            return None

        # Must have tool_id to be considered a tool
        if not meta.get("tool_id"):
            return None

        # Skip if not telegram-enabled
        if not meta.get("telegram_enabled", True):
            return None

        # Parse parameters
        params = []
        for p in meta.get("parameters", []):
            params.append(ToolParameter(
                name=p.get("name", ""),
                type=p.get("type", "string"),
                required=p.get("required", False),
                description=p.get("description", ""),
                examples=p.get("examples", []),
                default=p.get("default"),
                min=p.get("min"),
                max=p.get("max")
            ))

        execution = meta.get("execution", {})
        output = meta.get("output", {})

        return ToolDefinition(
            tool_id=meta["tool_id"],
            name=meta.get("name", meta["tool_id"]),
            description=meta.get("description", "No description"),
            triggers=meta.get("triggers", []),
            parameters=params,
            script=execution.get("script", ""),
            timeout=execution.get("timeout", 300),
            args_template=execution.get("args_template", ""),
            output_type=output.get("type", "text"),
            output_pattern=output.get("pattern", ""),
            output_description=output.get("description", ""),
            cost_estimate=meta.get("cost_estimate"),
            telegram_enabled=meta.get("telegram_enabled", True),
            full_content=content  # Store full directive content for orchestration
        )

    def get_tools_summary(self) -> str:
        """
        Generate a summary of all available tools for the Claude parser.
        This is injected into the system prompt.

        Returns:
            Formatted string describing all available tools
        """
        tools = self.discover_tools()

        if not tools:
            return "No tools available."

        summary_parts = []
        for tool_id, tool in tools.items():
            params_desc = []
            for p in tool.parameters:
                req = "required" if p.required else "optional"
                default_str = f", default: {p.default}" if p.default is not None else ""
                examples_str = f", examples: {p.examples}" if p.examples else ""
                params_desc.append(
                    f"    - {p.name} ({p.type}, {req}): {p.description}{default_str}{examples_str}"
                )

            params_section = "\n".join(params_desc) if params_desc else "    (no parameters)"

            summary_parts.append(f"""
Tool: {tool.name}
ID: {tool_id}
Description: {tool.description}
Triggers: {', '.join(tool.triggers)}
Parameters:
{params_section}
Output: {tool.output_description}
Cost: {tool.cost_estimate or 'Unknown'}
""".strip())

        return "\n\n---\n\n".join(summary_parts)

    def get_tool(self, tool_id: str) -> Optional[ToolDefinition]:
        """
        Get a specific tool by ID.

        Args:
            tool_id: The tool's unique identifier

        Returns:
            ToolDefinition if found, None otherwise
        """
        tools = self.discover_tools()
        return tools.get(tool_id)

    def count_tools(self) -> int:
        """Get the number of discovered tools."""
        return len(self.discover_tools())
