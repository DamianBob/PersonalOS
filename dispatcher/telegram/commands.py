"""
Telegram Command Handler

Handles slash commands like /tools, /help, /status.
"""

from typing import Optional, Callable, Awaitable, TYPE_CHECKING
from dataclasses import dataclass

from ..discovery.unified import ToolRegistry
from .formatter import ResponseFormatter

if TYPE_CHECKING:
    from ..core.orchestrator import Orchestrator


@dataclass
class CommandResult:
    """Result from handling a command."""
    text: str
    use_markdown: bool = True


# Type for message sender function
MessageSender = Callable[[str], Awaitable[None]]


class CommandHandler:
    """
    Handles Telegram slash commands.

    Supported commands:
    - /start, /help - Show help
    - /tools - List available tools
    - /status - Show system status
    - /cancel - Cancel pending action
    - /refresh - Refresh tool discovery
    - /memory <query> - Search memory
    - /vault - Show vault statistics
    - /reminders - Show pending reminders
    - /calendar - Show today's schedule
    """

    def __init__(
        self,
        registry: ToolRegistry,
        formatter: ResponseFormatter,
        orchestrator: Optional["Orchestrator"] = None
    ):
        """
        Initialize the command handler.

        Args:
            registry: Tool registry
            formatter: Response formatter
            orchestrator: Optional orchestrator for memory access
        """
        self.registry = registry
        self.formatter = formatter
        self.orchestrator = orchestrator

    async def handle(self, command: str, args: str = "") -> Optional[CommandResult]:
        """
        Handle a slash command.

        Args:
            command: Command name (without slash)
            args: Command arguments

        Returns:
            CommandResult or None if not a command
        """
        command = command.lower().strip()

        handlers = {
            "start": self._handle_start,
            "help": self._handle_help,
            "tools": self._handle_tools,
            "status": self._handle_status,
            "cancel": self._handle_cancel,
            "refresh": self._handle_refresh,
            "memory": self._handle_memory,
            "vault": self._handle_vault,
            "reminders": self._handle_reminders,
            "calendar": self._handle_calendar,
        }

        handler = handlers.get(command)
        if handler:
            return await handler(args)

        return None

    async def _handle_start(self, args: str) -> CommandResult:
        """Handle /start command."""
        return CommandResult(
            text=self.formatter.format_help()
        )

    async def _handle_help(self, args: str) -> CommandResult:
        """Handle /help command."""
        return CommandResult(
            text=self.formatter.format_help()
        )

    async def _handle_tools(self, args: str) -> CommandResult:
        """Handle /tools command."""
        tools = list(self.registry.discover().values())
        return CommandResult(
            text=self.formatter.format_tools_list(tools)
        )

    async def _handle_status(self, args: str) -> CommandResult:
        """Handle /status command."""
        tool_count = self.registry.count()

        # Group by type
        tools = self.registry.discover()
        skills = sum(1 for t in tools.values() if t.source_type == "skill")
        directives = sum(1 for t in tools.values() if t.source_type == "directive")
        internal = sum(1 for t in tools.values() if t.source_type == "internal")

        lines = [
            "*System Status*\n",
            f"Tools: {tool_count} total",
            f"  \\- Internal: {internal}",
            f"  \\- Skills: {skills}",
            f"  \\- Directives: {directives}",
            "",
        ]

        # Add orchestrator stats if available
        if self.orchestrator:
            # RAG stats
            try:
                rag_stats = self.orchestrator.get_rag_stats()
                lines.append(f"RAG: {rag_stats.get('total_chunks', 0)} chunks indexed")
            except Exception:
                lines.append("RAG: Not available")

            # Scheduler stats
            try:
                sched_stats = self.orchestrator.get_scheduler_stats()
                lines.append(f"Reminders: {sched_stats.get('pending_count', 0)} pending")
            except Exception:
                lines.append("Reminders: Not available")

            # Calendar status
            try:
                calendar_ok = self.orchestrator.calendar.is_available()
                lines.append(f"Calendar: {'Connected' if calendar_ok else 'Not configured'}")
            except Exception:
                lines.append("Calendar: Not available")

        lines.extend([
            "",
            "Voice: faster\\-whisper",
            "LLM: Qwen via Ollama"
        ])

        return CommandResult(text="\n".join(lines))

    async def _handle_cancel(self, args: str) -> CommandResult:
        """Handle /cancel command."""
        # State clearing is done by the handler
        return CommandResult(
            text="Cancelled\\.",
            use_markdown=True
        )

    async def _handle_refresh(self, args: str) -> CommandResult:
        """Handle /refresh command."""
        self.registry.discover(force_refresh=True)
        count = self.registry.count()
        return CommandResult(
            text=f"Refreshed\\. Found {count} tools\\."
        )

    async def _handle_memory(self, args: str) -> CommandResult:
        """Handle /memory command."""
        if not args:
            return CommandResult(
                text="Usage: /memory \\<search query\\>",
                use_markdown=True
            )

        if not self.orchestrator:
            return CommandResult(
                text="Memory not available\\.",
                use_markdown=True
            )

        results = self.orchestrator.search_memory(args, limit=5)

        if not results:
            return CommandResult(
                text=f"No results for: {self.formatter.escape_markdown(args)}",
                use_markdown=True
            )

        lines = ["*Memory Search Results*\n"]
        for i, r in enumerate(results, 1):
            folder = self.formatter.escape_markdown(r["folder"])
            link = self.formatter.escape_markdown(r["link"])
            snippet = self.formatter.escape_markdown(r["snippet"][:100])
            lines.append(f"{i}\\. *{link}* \\({folder}\\)")
            lines.append(f"   {snippet}\\.\\.\\.\n")

        return CommandResult(text="\n".join(lines), use_markdown=True)

    async def _handle_vault(self, args: str) -> CommandResult:
        """Handle /vault command - show vault statistics."""
        if not self.orchestrator:
            return CommandResult(
                text="Vault not available\\.",
                use_markdown=True
            )

        stats = self.orchestrator.get_vault_stats()

        if not stats["exists"]:
            return CommandResult(
                text=f"Vault not found at: {self.formatter.escape_markdown(stats['path'])}",
                use_markdown=True
            )

        lines = [
            "*Obsidian Vault Status*\n",
            f"Path: `{self.formatter.escape_markdown(stats['path'])}`\n",
            "*Notes by folder:*"
        ]

        for folder, count in stats["folders"].items():
            folder_escaped = self.formatter.escape_markdown(folder)
            lines.append(f"  \\- {folder_escaped}: {count}")

        return CommandResult(text="\n".join(lines), use_markdown=True)

    async def _handle_reminders(self, args: str) -> CommandResult:
        """Handle /reminders command - show pending reminders."""
        if not self.orchestrator:
            return CommandResult(
                text="Reminders not available\\.",
                use_markdown=True
            )

        try:
            reminders = self.orchestrator.get_pending_reminders(limit=10)

            if not reminders:
                return CommandResult(
                    text="No pending reminders\\.",
                    use_markdown=True
                )

            lines = ["*Pending Reminders*\n"]

            for r in reminders:
                reminder_id = r.get("id", "?")[:8]
                message = self.formatter.escape_markdown(r.get("message", ""))
                run_time = r.get("run_time")

                if run_time:
                    time_str = run_time.strftime("%Y\\-%m\\-%d %H:%M")
                else:
                    time_str = "Unknown"

                lines.append(f"\\[{reminder_id}\\] {time_str}")
                lines.append(f"  {message}\n")

            return CommandResult(text="\n".join(lines), use_markdown=True)

        except Exception as e:
            return CommandResult(
                text=f"Error getting reminders: {self.formatter.escape_markdown(str(e))}",
                use_markdown=True
            )

    async def _handle_calendar(self, args: str) -> CommandResult:
        """Handle /calendar command - show today's schedule."""
        if not self.orchestrator:
            return CommandResult(
                text="Calendar not available\\.",
                use_markdown=True
            )

        if not self.orchestrator.calendar.is_available():
            return CommandResult(
                text="Google Calendar not configured\\. Please add credentials\\.json",
                use_markdown=True
            )

        try:
            from datetime import datetime, timedelta

            # Get today's events
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            tomorrow = today + timedelta(days=1)

            events = await self.orchestrator.calendar.list_events(
                start=today,
                end=tomorrow,
                max_results=15
            )

            if not events:
                return CommandResult(
                    text="*Today's Schedule*\n\nNo events scheduled\\.",
                    use_markdown=True
                )

            lines = ["*Today's Schedule*\n"]

            for event in events:
                title = self.formatter.escape_markdown(event.get("title", "Untitled"))
                start_dt = event.get("start_dt")

                if start_dt:
                    time_str = start_dt.strftime("%H:%M")
                else:
                    time_str = "All day"

                location = event.get("location")
                if location:
                    location = self.formatter.escape_markdown(location)
                    lines.append(f"\\- *{time_str}* {title} @ {location}")
                else:
                    lines.append(f"\\- *{time_str}* {title}")

            return CommandResult(text="\n".join(lines), use_markdown=True)

        except Exception as e:
            return CommandResult(
                text=f"Error getting calendar: {self.formatter.escape_markdown(str(e))}",
                use_markdown=True
            )
