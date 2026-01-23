"""
Webhook Handler

Processes incoming Telegram updates and orchestrates the flow.
"""

import httpx
import asyncio
from typing import Dict, Any, Optional

from tool_discovery import ToolDiscovery
from command_parser import CommandParser
from workflow_executor import WorkflowExecutor
from directive_orchestrator import DirectiveOrchestrator
from state_manager import StateManager, ConversationState
from response_formatter import ResponseFormatter


class WebhookHandler:
    """
    Handles Telegram webhook updates and orchestrates tool execution.
    """

    def __init__(
        self,
        allowed_user_id: int,
        bot_token: str,
        project_root: str = "/app"
    ):
        """
        Initialize the webhook handler.

        Args:
            allowed_user_id: Telegram user ID allowed to use the bot
            bot_token: Telegram bot token from BotFather
            project_root: Root directory of the project
        """
        self.allowed_user_id = allowed_user_id
        self.bot_token = bot_token
        self.telegram_api = f"https://api.telegram.org/bot{bot_token}"

        self.discovery = ToolDiscovery(f"{project_root}/directives")
        self.parser = CommandParser(self.discovery)
        self.executor = WorkflowExecutor(project_root)
        self.orchestrator = DirectiveOrchestrator()
        self.state = StateManager(use_modal=True)
        self.formatter = ResponseFormatter()

    async def handle(self, update: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for processing Telegram updates.

        Args:
            update: Telegram update object

        Returns:
            Response dict (typically {"ok": True})
        """
        # Extract message data
        message = update.get("message", {})
        if not message:
            return {"ok": True}

        user_id = message.get("from", {}).get("id")
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "").strip()

        # Security: Only allow your user ID
        if user_id != self.allowed_user_id:
            return {"ok": True}

        # Ignore empty messages
        if not text:
            return {"ok": True}

        # Handle special commands
        if text.startswith("/"):
            return await self._handle_command(chat_id, text)

        # Process natural language
        return await self._handle_message(user_id, chat_id, text)

    async def _handle_command(self, chat_id: int, text: str) -> Dict[str, Any]:
        """
        Handle slash commands.

        Args:
            chat_id: Telegram chat ID
            text: Command text

        Returns:
            Response dict
        """
        command = text.lower().split()[0]

        if command == "/start":
            await self.send_message(
                chat_id,
                "👋 Hey! I'm your personal workflow assistant\\.\n\n"
                "Just tell me what you want to do in plain English\\.\n\n"
                "Try: \"Scrape 100 plumber leads in Austin TX\"\n\n"
                "Type /tools to see what I can do\\."
            )

        elif command == "/tools":
            tools = self.discovery.discover_tools()
            if not tools:
                await self.send_message(chat_id, "No tools available yet\\. Add directives with YAML frontmatter\\.")
            else:
                tools_list = "\n".join([
                    f"• *{self.formatter.escape_markdown(t.name)}*: {self.formatter.escape_markdown(t.description[:100])}\\.\\.\\."
                    for t in tools.values()
                ])
                await self.send_message(chat_id, f"🛠 *Available Tools*\n\n{tools_list}")

        elif command == "/cancel":
            self.state.clear_state(self.allowed_user_id)
            await self.send_message(chat_id, "✅ Cancelled\\.")

        elif command == "/refresh":
            self.discovery.discover_tools(force_refresh=True)
            tools = self.discovery.discover_tools()
            await self.send_message(chat_id, f"🔄 Refreshed\\. Found {len(tools)} tools\\.")

        else:
            await self.send_message(chat_id, "Unknown command\\. Try /tools or /cancel")

        return {"ok": True}

    async def _handle_message(
        self,
        user_id: int,
        chat_id: int,
        text: str
    ) -> Dict[str, Any]:
        """
        Handle natural language messages.

        Args:
            user_id: Telegram user ID
            chat_id: Telegram chat ID
            text: User's message

        Returns:
            Response dict
        """
        # Check for existing conversation state (multi-turn clarification)
        state = self.state.get_state(user_id)

        if state and not self.state.is_stale(state):
            # Continue clarification flow
            return await self._continue_clarification(state, chat_id, text)

        # Fresh request - parse it
        parsed = self.parser.parse(text)

        if parsed.understood and parsed.tool_id and not parsed.missing_params:
            # Tool matched with all params - execute
            return await self._execute_tool(chat_id, parsed.tool_id, parsed.parameters)

        elif parsed.tool_id and parsed.missing_params:
            # Tool matched but missing params - ask for clarification
            state = ConversationState(
                user_id=user_id,
                chat_id=chat_id,
                pending_tool_id=parsed.tool_id,
                pending_parameters=parsed.parameters or {},
                missing_params=parsed.missing_params,
                history=[{"role": "user", "content": text}]
            )
            self.state.set_state(state)

            tool = self.discovery.get_tool(parsed.tool_id)
            await self.send_message(
                chat_id,
                self.formatter.format_clarification(
                    parsed.clarification_question,
                    tool.name if tool else None
                )
            )

        else:
            # No tool matched
            await self.send_message(
                chat_id,
                self.formatter.escape_markdown(
                    parsed.clarification_question or
                    "I'm not sure what you want. Type /tools to see what I can do."
                )
            )

        return {"ok": True}

    async def _continue_clarification(
        self,
        state: ConversationState,
        chat_id: int,
        text: str
    ) -> Dict[str, Any]:
        """
        Continue a multi-turn clarification flow.

        Args:
            state: Current conversation state
            chat_id: Telegram chat ID
            text: User's response

        Returns:
            Response dict
        """
        # Add user response to history
        state.history.append({"role": "user", "content": text})

        # Re-parse with history context
        parsed = self.parser.parse(text, state.history)

        if parsed.understood and not parsed.missing_params:
            # All params collected - execute
            self.state.clear_state(state.user_id)
            return await self._execute_tool(chat_id, parsed.tool_id, parsed.parameters)

        elif parsed.missing_params:
            # Still missing params
            state.pending_parameters = parsed.parameters
            state.missing_params = parsed.missing_params
            self.state.set_state(state)

            tool = self.discovery.get_tool(state.pending_tool_id)
            await self.send_message(
                chat_id,
                self.formatter.format_clarification(
                    parsed.clarification_question,
                    tool.name if tool else None
                )
            )

        else:
            # Something went wrong - reset
            self.state.clear_state(state.user_id)
            await self.send_message(
                chat_id,
                self.formatter.escape_markdown("Let's start over. What would you like to do?")
            )

        return {"ok": True}

    async def _execute_tool(
        self,
        chat_id: int,
        tool_id: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a tool and send results.

        Args:
            chat_id: Telegram chat ID
            tool_id: Tool identifier
            parameters: Tool parameters

        Returns:
            Response dict
        """
        tool = self.discovery.get_tool(tool_id)
        if not tool:
            await self.send_message(
                chat_id,
                self.formatter.escape_markdown(f"Tool '{tool_id}' not found.")
            )
            return {"ok": True}

        # Send initial acknowledgment
        await self.send_message(
            chat_id,
            f"⏳ Starting *{self.formatter.escape_markdown(tool.name)}*\\.\\.\\.\n\nThis may take a few minutes\\."
        )

        # Check if tool has full directive content (multi-step workflow)
        if tool.full_content and len(tool.full_content) > 1000:
            # Use DirectiveOrchestrator for complex workflows
            await self.send_message(
                chat_id,
                self.formatter.escape_markdown("📋 Reading directive workflow...")
            )

            # TODO: Implement orchestrator integration
            # For now, fall back to simple execution
            await self.send_message(
                chat_id,
                self.formatter.escape_markdown("⚠️ Multi-step orchestration not yet fully implemented. Using simple execution.")
            )

        # Progress callback
        async def progress_callback(message: str):
            await self.send_message(chat_id, self.formatter.format_progress(message))

        # Execute (simple single-script execution)
        result = await self.executor.execute(tool, parameters, progress_callback)

        # Send result
        if result.success:
            await self.send_message(
                chat_id,
                self.formatter.format_success(tool, result)
            )
        else:
            await self.send_message(
                chat_id,
                self.formatter.format_error(tool, result)
            )

        return {"ok": True}

    async def send_message(self, chat_id: int, text: str) -> None:
        """
        Send a message to Telegram.

        Args:
            chat_id: Telegram chat ID
            text: Message text (should already be escaped for MarkdownV2)
        """
        async with httpx.AsyncClient() as client:
            try:
                await client.post(
                    f"{self.telegram_api}/sendMessage",
                    json={
                        "chat_id": chat_id,
                        "text": text,
                        "parse_mode": "MarkdownV2",
                        "disable_web_page_preview": True
                    },
                    timeout=10.0
                )
            except Exception as e:
                # Log error but don't fail the webhook
                print(f"Error sending message: {e}")
