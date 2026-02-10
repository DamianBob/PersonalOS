"""
Response Formatter

Formats responses for Telegram, handling markdown escaping
and message length limits.
"""

import re
from typing import Optional


class ResponseFormatter:
    """
    Formats responses for Telegram display.

    Handles:
    - MarkdownV2 escaping
    - Message length limits
    - Code block formatting
    """

    # Characters that need escaping in MarkdownV2
    ESCAPE_CHARS = r'_*[]()~`>#+-=|{}.!'

    # Maximum message length for Telegram
    MAX_MESSAGE_LENGTH = 4096

    def escape_markdown(self, text: str) -> str:
        """
        Escape text for Telegram MarkdownV2.

        Args:
            text: Raw text to escape

        Returns:
            Escaped text safe for MarkdownV2
        """
        # Escape special characters
        for char in self.ESCAPE_CHARS:
            text = text.replace(char, f'\\{char}')
        return text

    def format_response(self, text: str, use_markdown: bool = True) -> str:
        """
        Format a response for Telegram.

        Args:
            text: Response text
            use_markdown: Whether to use MarkdownV2

        Returns:
            Formatted text
        """
        if not use_markdown:
            return self._truncate(text)

        # Handle code blocks specially - don't escape inside them
        result = self._format_with_code_blocks(text)
        return self._truncate(result)

    def _format_with_code_blocks(self, text: str) -> str:
        """
        Format text preserving code blocks.

        Args:
            text: Raw text

        Returns:
            Formatted text with preserved code blocks
        """
        # Split by code blocks
        parts = re.split(r'(```[\s\S]*?```|`[^`]+`)', text)

        result = []
        for part in parts:
            if part.startswith('```') or (part.startswith('`') and part.endswith('`')):
                # Code block - minimal escaping
                result.append(part)
            else:
                # Regular text - full escaping
                result.append(self.escape_markdown(part))

        return ''.join(result)

    def _truncate(self, text: str) -> str:
        """
        Truncate text to Telegram's max length.

        Args:
            text: Text to truncate

        Returns:
            Truncated text
        """
        if len(text) <= self.MAX_MESSAGE_LENGTH:
            return text

        # Truncate with indicator
        return text[:self.MAX_MESSAGE_LENGTH - 20] + "\n\\.\\.\\.(truncated)"

    def format_tool_result(
        self,
        tool_name: str,
        success: bool,
        output: str,
        error: Optional[str] = None
    ) -> str:
        """
        Format a tool execution result.

        Args:
            tool_name: Name of the tool
            success: Whether execution succeeded
            output: Tool output
            error: Error message if failed

        Returns:
            Formatted result message
        """
        if success:
            if output.strip():
                escaped_output = self.escape_markdown(output)
                return f"*{self.escape_markdown(tool_name)}* completed\\.\n\n```\n{output[:1000]}\n```"
            return f"*{self.escape_markdown(tool_name)}* completed\\."
        else:
            error_msg = self.escape_markdown(error or "Unknown error")
            return f"*{self.escape_markdown(tool_name)}* failed\\.\n\nError: {error_msg}"

    def format_confirmation_request(
        self,
        tool_name: str,
        parameters: dict
    ) -> str:
        """
        Format a tool confirmation request.

        Args:
            tool_name: Name of the tool
            parameters: Tool parameters

        Returns:
            Formatted confirmation message
        """
        escaped_name = self.escape_markdown(tool_name)
        params_lines = []
        for k, v in parameters.items():
            escaped_k = self.escape_markdown(str(k))
            escaped_v = self.escape_markdown(str(v)[:100])
            params_lines.append(f"  {escaped_k}: {escaped_v}")

        params_str = "\n".join(params_lines)

        return (
            f"*Paid API call*: {escaped_name}\n\n"
            f"Parameters:\n```\n{params_str}\n```\n\n"
            f"Reply 'yes' to proceed\\."
        )

    def format_tools_list(self, tools: list) -> str:
        """
        Format a list of available tools.

        Args:
            tools: List of UnifiedTool objects

        Returns:
            Formatted tools list
        """
        if not tools:
            return "No tools available\\."

        lines = ["*Available Tools*\n"]

        for tool in tools:
            name = self.escape_markdown(tool.name)
            desc = self.escape_markdown(tool.description[:60])
            cost = " \\(paid\\)" if tool.requires_confirmation else ""
            lines.append(f"• *{name}*{cost}: {desc}")

        return "\n".join(lines)

    def format_help(self) -> str:
        """Format help message."""
        return (
            "*Personal Assistant*\n\n"
            "Just send me a message and I'll help\\.\n\n"
            "*Commands:*\n"
            "/tools \\- List available tools\n"
            "/memory \\<query\\> \\- Search memory\n"
            "/vault \\- Show vault statistics\n"
            "/status \\- System status\n"
            "/cancel \\- Cancel pending action\n"
            "/refresh \\- Refresh tool discovery\n\n"
            "*Memory:*\n"
            "Say \"remember that\\.\\.\\.\" to store info"
        )
