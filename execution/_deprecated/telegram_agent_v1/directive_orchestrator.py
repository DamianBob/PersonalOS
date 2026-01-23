"""
Directive Orchestrator

Reads full directive content and uses Claude to follow multi-step workflows.
This is the Layer 2 (Orchestration) component that bridges user intent and deterministic execution.

Architecture:
- Layer 1 (Directive): Natural language workflow instructions in directives/*.md
- Layer 2 (Orchestration): THIS - Uses Claude to interpret and follow directives
- Layer 3 (Execution): workflow_executor.py runs deterministic Python scripts
"""

import os
import anthropic
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass

from tool_discovery import ToolDefinition


@dataclass
class OrchestrationStep:
    """A step in the directive workflow execution."""
    step_number: int
    description: str
    script_to_run: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    requires_user_input: bool = False
    question_for_user: Optional[str] = None


class DirectiveOrchestrator:
    """
    Orchestrates multi-step directive workflows using Claude.

    Reads the full directive content and uses Claude to:
    1. Understand the workflow steps
    2. Ask user questions as needed
    3. Call scripts in the right order
    4. Handle errors and edge cases
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the orchestrator.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        """
        self.client = anthropic.Anthropic(
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY")
        )

    async def orchestrate(
        self,
        tool: ToolDefinition,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        execute_script_callback: Callable,
        ask_user_callback: Callable,
        send_message_callback: Callable
    ) -> Dict[str, Any]:
        """
        Orchestrate a directive workflow.

        Args:
            tool: The directive/tool to execute
            user_message: User's original request
            conversation_history: Previous messages in this conversation
            execute_script_callback: Async function to execute Python scripts
            ask_user_callback: Async function to ask user questions
            send_message_callback: Async function to send status updates

        Returns:
            Result dictionary with success status and output
        """
        # Build the orchestration prompt
        system_prompt = self._build_system_prompt()
        directive_content = tool.full_content or ""

        # Create the prompt for Claude
        messages = [
            {
                "role": "user",
                "content": f"""You are orchestrating the execution of this directive:

# Directive: {tool.name}

{directive_content}

---

The user's request is: "{user_message}"

Your job is to follow the directive's workflow exactly as written. You have access to these tools:

1. **execute_script** - Run a Python script from execution/ folder
   - Provide: script_path, arguments (dict)
   - Returns: script output

2. **ask_user** - Ask the user a question via Telegram
   - Provide: question (string)
   - Returns: user's answer

3. **send_message** - Send a status update to the user
   - Provide: message (string)
   - Returns: nothing

Read the directive carefully and follow its workflow step by step. Start with step 1.

What is your first action?"""
            }
        ]

        # Add conversation history
        for msg in conversation_history:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })

        # Use Claude to orchestrate the workflow
        response = self.client.messages.create(
            model="claude-haiku-4-20250122",  # Haiku 4.5
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
            tools=[
                {
                    "name": "execute_script",
                    "description": "Execute a Python script from the execution/ folder with the given arguments",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "script_path": {
                                "type": "string",
                                "description": "Path to the script relative to execution/ folder (e.g., 'organize_sheet.py' or 'ask_user_and_build_rules.py')"
                            },
                            "arguments": {
                                "type": "object",
                                "description": "Dictionary of command-line arguments (e.g., {'sheet_url': 'https://...', 'dry_run': True})"
                            }
                        },
                        "required": ["script_path", "arguments"]
                    }
                },
                {
                    "name": "ask_user",
                    "description": "Ask the user a question via Telegram and wait for their response",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "The question to ask the user"
                            }
                        },
                        "required": ["question"]
                    }
                },
                {
                    "name": "send_message",
                    "description": "Send a status update or informational message to the user",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "The message to send"
                            }
                        },
                        "required": ["message"]
                    }
                }
            ]
        )

        # Process Claude's response and tool calls
        return await self._process_response(
            response,
            execute_script_callback,
            ask_user_callback,
            send_message_callback,
            messages
        )

    def _build_system_prompt(self) -> str:
        """Build the system prompt for Claude orchestration."""
        return """You are a directive orchestrator. Your job is to read workflow directives and execute them step by step.

Key principles:
1. ALWAYS follow the directive's workflow exactly as written
2. NEVER skip steps or make assumptions
3. ASK the user questions when the directive says to ask
4. RUN scripts when the directive specifies a script to run
5. HANDLE errors gracefully and inform the user

You operate in the 3-layer architecture:
- Layer 1 (Directive): The markdown instructions you're reading
- Layer 2 (You): Decision-making and orchestration
- Layer 3 (Scripts): Deterministic Python scripts you call

When following a directive:
- Read each step carefully
- If a step says "ASK the user", use the ask_user tool
- If a step says "RUN" or mentions a script, use the execute_script tool
- If you need to inform the user of progress, use send_message tool
- Build up context from previous steps to inform later steps

Remember: Directives are written for you to follow, not for you to summarize or explain. Follow them."""

    async def _process_response(
        self,
        response,
        execute_script_callback: Callable,
        ask_user_callback: Callable,
        send_message_callback: Callable,
        messages: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Process Claude's response and execute tool calls.

        Args:
            response: Claude API response
            execute_script_callback: Callback to execute scripts
            ask_user_callback: Callback to ask user questions
            send_message_callback: Callback to send messages
            messages: Conversation history

        Returns:
            Result dictionary
        """
        # Check if Claude wants to use a tool
        if response.stop_reason == "tool_use":
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input

                    # Execute the requested tool
                    if tool_name == "execute_script":
                        script_path = tool_input.get("script_path")
                        arguments = tool_input.get("arguments", {})

                        # Call the executor callback
                        result = await execute_script_callback(script_path, arguments)

                        # Return result for now (multi-turn would continue conversation)
                        return {
                            "success": result.get("success", False),
                            "output": result.get("output"),
                            "requires_continuation": True,
                            "tool_result": result
                        }

                    elif tool_name == "ask_user":
                        question = tool_input.get("question")

                        # Ask the user
                        await ask_user_callback(question)

                        # Return that we're waiting for user input
                        return {
                            "success": True,
                            "waiting_for_user": True,
                            "question": question,
                            "requires_continuation": True
                        }

                    elif tool_name == "send_message":
                        message = tool_input.get("message")
                        await send_message_callback(message)

                        # Continue orchestration
                        return {
                            "success": True,
                            "requires_continuation": True
                        }

        # No tool use - Claude is done or asking for clarification
        text_response = ""
        for content_block in response.content:
            if hasattr(content_block, "text"):
                text_response += content_block.text

        return {
            "success": True,
            "output": text_response,
            "requires_continuation": False
        }

    def _build_script_command(self, script_path: str, arguments: Dict[str, Any]) -> str:
        """
        Build a command line string from script path and arguments.

        Args:
            script_path: Path to script (e.g., 'organize_sheet.py')
            arguments: Dict of arguments (e.g., {'sheet_url': 'https://...', 'dry_run': True})

        Returns:
            Command string (e.g., 'python3 execution/organize_sheet.py --sheet_url "..." --dry_run')
        """
        cmd_parts = [f"PYTHONPATH=. python3 execution/{script_path}"]

        for key, value in arguments.items():
            if isinstance(value, bool):
                if value:  # Only add flag if True
                    cmd_parts.append(f"--{key}")
            else:
                cmd_parts.append(f'--{key} "{value}"')

        return " ".join(cmd_parts)
