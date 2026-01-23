"""
Command Parser

Uses Claude to match natural language input to discovered tools and extract parameters.
"""

import json
import os
from anthropic import Anthropic
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

from tool_discovery import ToolDiscovery


@dataclass
class ParsedCommand:
    """Result of parsing a user's natural language command."""
    understood: bool
    tool_id: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    missing_params: Optional[List[str]] = None
    clarification_question: Optional[str] = None
    confidence: float = 0.0


class CommandParser:
    """
    Parses natural language commands into structured tool invocations.
    Uses Claude Opus 4.5 for flexible intent matching and parameter extraction.
    """

    def __init__(self, tool_discovery: ToolDiscovery, api_key: Optional[str] = None):
        """
        Initialize the command parser.

        Args:
            tool_discovery: ToolDiscovery instance for getting available tools
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        """
        self.tool_discovery = tool_discovery
        api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY must be set in environment or passed to constructor")

        # Check if using OpenRouter (API key starts with sk-or-v1)
        if api_key.startswith("sk-or-v1"):
            self.client = Anthropic(
                api_key=api_key,
                base_url="https://openrouter.ai/api/v1"
            )
            # OpenRouter model identifier for Claude Haiku 4.5
            self.model = "anthropic/claude-3.5-haiku:beta"
        else:
            self.client = Anthropic(api_key=api_key)
            # Use Claude Haiku 4.5 for fast, cheap command parsing (personal use)
            self.model = "claude-3-5-haiku-20250116"

    def parse(self, user_message: str, conversation_history: Optional[List[Dict]] = None) -> ParsedCommand:
        """
        Parse user message into a structured command.
        Uses conversation history for multi-turn clarification.

        Args:
            user_message: The user's natural language input
            conversation_history: Optional list of prior messages for context

        Returns:
            ParsedCommand with tool_id, parameters, or clarification question
        """
        tools_summary = self.tool_discovery.get_tools_summary()

        system_prompt = self._build_system_prompt(tools_summary)

        messages = []

        # Add conversation history for multi-turn
        if conversation_history:
            messages.extend(conversation_history)

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system=system_prompt,
                messages=messages
            )

            # Extract JSON from response
            response_text = response.content[0].text.strip()

            # Handle case where Claude wraps JSON in markdown code blocks
            if response_text.startswith("```"):
                # Extract JSON from code block
                lines = response_text.split("\n")
                json_lines = [l for l in lines if not l.startswith("```")]
                response_text = "\n".join(json_lines)

            result = json.loads(response_text)

            return ParsedCommand(
                understood=result.get("understood", False),
                tool_id=result.get("tool_id"),
                parameters=result.get("parameters", {}),
                missing_params=result.get("missing_params", []),
                clarification_question=result.get("clarification_question"),
                confidence=result.get("confidence", 0.0)
            )

        except json.JSONDecodeError:
            return ParsedCommand(
                understood=False,
                clarification_question="I had trouble understanding that. Could you rephrase?"
            )
        except Exception as e:
            return ParsedCommand(
                understood=False,
                clarification_question=f"Error parsing command: {str(e)}"
            )

    def _build_system_prompt(self, tools_summary: str) -> str:
        """Build the system prompt for Claude with available tools."""
        return f"""You are a command parser for a personal workflow assistant.
Your job is to match the user's natural language request to one of the available tools and extract the required parameters.

## Available Tools

{tools_summary}

## Instructions

1. Identify which tool the user wants to invoke based on their message and the tool triggers/descriptions.
2. Extract parameter values from the user's message.
3. If required parameters are missing, ask a clarification question.
4. If the request doesn't match any tool, say so.

## Response Format

Always respond with valid JSON only (no markdown, no explanation):

If tool is matched and all required params are present:
{{
  "understood": true,
  "tool_id": "tool_id_here",
  "parameters": {{"param1": "value1", "param2": "value2"}},
  "confidence": 0.95
}}

If tool is matched but required params are missing:
{{
  "understood": false,
  "tool_id": "tool_id_here",
  "parameters": {{"param1": "value1"}},
  "missing_params": ["param2", "param3"],
  "clarification_question": "What industry would you like to target?",
  "confidence": 0.8
}}

If no tool matches:
{{
  "understood": false,
  "tool_id": null,
  "clarification_question": "I don't have a tool for that. Here's what I can do: [list 2-3 relevant tools]",
  "confidence": 0.0
}}

## Parameter Extraction Rules

- For counts/numbers: Extract numeric values, apply defaults if not specified
- For locations: Accept any geographic description
- For industries: Accept any business type description
- Be flexible with phrasing - "100 plumbers in Austin" = industry: Plumbers, location: Austin, count: 100
- If a parameter has a default and user didn't specify, use the default
- Validate numeric params against min/max if specified
- Always extract as much as possible from the user's message

## Examples

User: "Scrape 100 plumber leads in Austin"
Response: {{"understood": true, "tool_id": "scrape_leads", "parameters": {{"industry": "Plumbers", "location": "Austin TX", "count": 100}}, "confidence": 0.95}}

User: "Find me some leads"
Response: {{"understood": false, "tool_id": "scrape_leads", "parameters": {{}}, "missing_params": ["industry", "location"], "clarification_question": "What industry and location would you like to target?", "confidence": 0.6}}

User: "What's the weather?"
Response: {{"understood": false, "tool_id": null, "clarification_question": "I don't have a weather tool. I can help with: lead scraping, proposal creation, video editing, and Upwork applications.", "confidence": 0.0}}
"""
