"""
Unified Tool Registry

Merges skills, directives, and internal tools into a single tool registry
with consistent interface and caching.
"""

import time
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
from dataclasses import dataclass

from .skills import SkillDefinition, discover_skills
from .directives import DirectiveDefinition, discover_directives
from .semantic_matcher import fuzzy_substring_match, SemanticTriggerMatcher


@dataclass
class UnifiedTool:
    """
    Unified tool representation that can be a skill, directive, or internal tool.

    Provides a consistent interface for the orchestrator regardless of source.
    """
    id: str
    name: str
    description: str
    triggers: List[str]
    source_type: str  # "skill", "directive", or "internal"
    source_path: str
    execution_script: Optional[str]
    requires_confirmation: bool
    full_content: Optional[str] = None
    parameters_schema: Optional[Dict] = None  # For internal tools with custom parameters

    def to_tool_schema(self) -> Dict:
        """
        Convert to OpenAI-compatible tool schema for LLM.

        Returns:
            Tool schema dict
        """
        # Use custom parameters schema if available (internal tools)
        if self.parameters_schema:
            parameters = self.parameters_schema
        else:
            parameters = {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's request or parameters for this tool"
                    }
                },
                "required": ["query"]
            }

        # Build description with triggers if available
        desc = self.description
        if self.triggers:
            desc += f". Triggers: {', '.join(self.triggers[:3])}"

        return {
            "type": "function",
            "function": {
                "name": self.id,
                "description": desc,
                "parameters": parameters
            }
        }

    @classmethod
    def from_skill(cls, skill: SkillDefinition) -> "UnifiedTool":
        """Create UnifiedTool from a SkillDefinition."""
        return cls(
            id=f"skill_{skill.skill_id}",
            name=skill.name,
            description=skill.description,
            triggers=skill.triggers,
            source_type="skill",
            source_path=skill.source_path,
            execution_script=None,
            requires_confirmation=skill.requires_confirmation,
            full_content=skill.full_content
        )

    @classmethod
    def from_directive(cls, directive: DirectiveDefinition) -> "UnifiedTool":
        """Create UnifiedTool from a DirectiveDefinition."""
        return cls(
            id=f"directive_{directive.directive_id}",
            name=directive.name,
            description=directive.description,
            triggers=directive.triggers,
            source_type="directive",
            source_path=directive.source_path,
            execution_script=directive.execution_script,
            requires_confirmation=directive.requires_confirmation,
            full_content=directive.full_content
        )

    @classmethod
    def from_internal_tool(cls, internal_tool: Any) -> "UnifiedTool":
        """Create UnifiedTool from an InternalTool."""
        return cls(
            id=internal_tool.id,
            name=internal_tool.name,
            description=internal_tool.description,
            triggers=internal_tool.triggers,
            source_type="internal",
            source_path="",  # Internal tools don't have a file path
            execution_script=None,
            requires_confirmation=False,  # Internal tools don't need confirmation
            parameters_schema=internal_tool.parameters
        )


class ToolRegistry:
    """
    Central registry for all discoverable tools.

    Features:
    - Automatic discovery from skills/ and directives/
    - Internal tools registration
    - Cached with configurable TTL
    - Trigger-based matching
    """

    def __init__(
        self,
        skills_path: Path,
        directives_path: Path,
        cache_ttl: int = 60,
        embedding_client=None
    ):
        """
        Initialize the registry.

        Args:
            skills_path: Path to .claude/skills/ folder
            directives_path: Path to directives/ folder
            cache_ttl: Cache time-to-live in seconds
            embedding_client: Optional EmbeddingClient for semantic matching
        """
        self.skills_path = skills_path
        self.directives_path = directives_path
        self.cache_ttl = cache_ttl

        self._cache: Dict[str, UnifiedTool] = {}
        self._last_scan: float = 0
        self._internal_tool_registry = None  # Set by orchestrator
        self._semantic_matcher = SemanticTriggerMatcher(embedding_client)

    def set_internal_tool_registry(self, registry):
        """
        Set the internal tool registry for including internal tools in discovery.

        Args:
            registry: InternalToolRegistry instance
        """
        self._internal_tool_registry = registry
        # Force refresh to include new tools
        self._last_scan = 0

    def discover(self, force_refresh: bool = False) -> Dict[str, UnifiedTool]:
        """
        Discover all tools from skills, directives, and internal tools.

        Args:
            force_refresh: Bypass cache and re-scan

        Returns:
            Dictionary mapping tool_id to UnifiedTool
        """
        now = time.time()
        if not force_refresh and (now - self._last_scan) < self.cache_ttl:
            return self._cache

        tools = {}

        # Discover skills
        skills = discover_skills(self.skills_path)
        for skill in skills.values():
            tool = UnifiedTool.from_skill(skill)
            tools[tool.id] = tool

        # Discover directives
        directives = discover_directives(self.directives_path)
        for directive in directives.values():
            tool = UnifiedTool.from_directive(directive)
            tools[tool.id] = tool

        # Add internal tools
        if self._internal_tool_registry:
            for internal_tool in self._internal_tool_registry.get_all_tools().values():
                tool = UnifiedTool.from_internal_tool(internal_tool)
                tools[tool.id] = tool

        self._cache = tools
        self._last_scan = now

        return tools

    def get_tool(self, tool_id: str) -> Optional[UnifiedTool]:
        """
        Get a specific tool by ID.

        Args:
            tool_id: The tool's unique identifier

        Returns:
            UnifiedTool if found, None otherwise
        """
        tools = self.discover()
        return tools.get(tool_id)

    def find_by_trigger(self, text: str, use_fuzzy: bool = True) -> List[UnifiedTool]:
        """
        Find tools whose triggers match the given text using fuzzy matching.

        Handles typos, word variations, and different phrasings.

        Args:
            text: Text to match against triggers
            use_fuzzy: Whether to use fuzzy matching (default: True)

        Returns:
            List of matching tools, sorted by relevance
        """
        tools = self.discover()
        text_lower = text.lower()

        matches = []

        if use_fuzzy:
            # Use fuzzy matching (handles typos and variations)
            for tool in tools.values():
                best_score = 0.0
                best_trigger_len = 0

                for trigger in tool.triggers:
                    if fuzzy_substring_match(trigger, text, threshold=0.75):
                        # Calculate score based on trigger length and specificity
                        score = len(trigger) / len(text) if len(text) > 0 else 0
                        if score > best_score:
                            best_score = score
                            best_trigger_len = len(trigger)

                if best_score > 0:
                    # Store tool with combined score (trigger length + match quality)
                    matches.append((tool, best_trigger_len, best_score))
        else:
            # Use exact substring matching (legacy behavior)
            for tool in tools.values():
                for trigger in tool.triggers:
                    if trigger.lower() in text_lower:
                        matches.append((tool, len(trigger), 1.0))
                        break

        # Sort by score (best match first), then by trigger length (more specific)
        matches.sort(key=lambda x: (x[2], x[1]), reverse=True)
        return [m[0] for m in matches]

    def get_tool_schemas(self) -> List[Dict]:
        """
        Get OpenAI-compatible tool schemas for all tools.

        Returns:
            List of tool schema dicts
        """
        tools = self.discover()
        return [tool.to_tool_schema() for tool in tools.values()]

    def get_summary(self) -> str:
        """
        Get a human-readable summary of all tools.

        Returns:
            Formatted string describing all tools
        """
        tools = self.discover()

        if not tools:
            return "No tools available."

        lines = []

        # Group by type
        skills = [t for t in tools.values() if t.source_type == "skill"]
        directives = [t for t in tools.values() if t.source_type == "directive"]
        internal = [t for t in tools.values() if t.source_type == "internal"]

        if internal:
            lines.append("**Internal Tools:**")
            for t in internal:
                lines.append(f"- {t.name}: {t.description[:80]}")

        if skills:
            lines.append("\n**Skills:**")
            for t in skills:
                cost = " (paid)" if t.requires_confirmation else ""
                lines.append(f"- {t.name}{cost}: {t.description[:80]}")

        if directives:
            lines.append("\n**Directives:**")
            for t in directives:
                cost = " (paid)" if t.requires_confirmation else ""
                lines.append(f"- {t.name}{cost}: {t.description[:80]}")

        return "\n".join(lines)

    def count(self) -> int:
        """Get total number of discovered tools."""
        return len(self.discover())
