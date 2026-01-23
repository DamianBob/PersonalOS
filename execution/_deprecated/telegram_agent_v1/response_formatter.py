"""
Response Formatter

Formats execution results for Telegram (with markdown, links, etc.)
"""

from typing import Optional
from workflow_executor import ExecutionResult
from tool_discovery import ToolDefinition


class ResponseFormatter:
    """Format workflow results for Telegram."""

    @staticmethod
    def format_success(tool: ToolDefinition, result: ExecutionResult) -> str:
        """
        Format a successful execution result.

        Args:
            tool: The tool that was executed
            result: Execution result

        Returns:
            Formatted message for Telegram
        """
        parts = []

        # Success header
        parts.append(f"✅ *{ResponseFormatter.escape_markdown(tool.name)}* completed")
        parts.append(f"⏱ {result.execution_time:.1f}s")

        # Main deliverable
        if result.deliverable:
            if tool.output_type == "url":
                # URLs don't need escaping and should be clickable
                parts.append(f"\n📎 {result.deliverable}")
            elif tool.output_type == "file":
                escaped_path = ResponseFormatter.escape_markdown(result.deliverable)
                parts.append(f"\n📁 File: `{escaped_path}`")
            else:
                escaped_output = ResponseFormatter.escape_markdown(result.deliverable)
                parts.append(f"\n{escaped_output}")

        return "\n".join(parts)

    @staticmethod
    def format_error(tool: Optional[ToolDefinition], result: ExecutionResult) -> str:
        """
        Format an error result.

        Args:
            tool: The tool that failed (if known)
            result: Execution result with error

        Returns:
            Formatted error message for Telegram
        """
        tool_name = tool.name if tool else "Workflow"
        escaped_name = ResponseFormatter.escape_markdown(tool_name)

        parts = [f"❌ *{escaped_name}* failed"]

        if result.error:
            # Truncate long errors
            error_preview = result.error[:500]
            if len(result.error) > 500:
                error_preview += "..."

            # Escape special characters for code block
            escaped_error = ResponseFormatter.escape_markdown(error_preview)
            parts.append(f"\n```\n{escaped_error}\n```")

        return "\n".join(parts)

    @staticmethod
    def format_clarification(question: str, tool_name: Optional[str] = None) -> str:
        """
        Format a clarification question.

        Args:
            question: The question to ask
            tool_name: Optional tool name for context

        Returns:
            Formatted clarification message
        """
        escaped_question = ResponseFormatter.escape_markdown(question)

        if tool_name:
            escaped_tool = ResponseFormatter.escape_markdown(tool_name)
            return f"🤔 For *{escaped_tool}*:\n\n{escaped_question}"

        return f"🤔 {escaped_question}"

    @staticmethod
    def format_progress(message: str) -> str:
        """
        Format a progress update.

        Args:
            message: Progress message

        Returns:
            Formatted progress message
        """
        escaped_msg = ResponseFormatter.escape_markdown(message)
        return f"⏳ {escaped_msg}"

    @staticmethod
    def format_tools_list(tools_summary: str) -> str:
        """
        Format the list of available tools.

        Args:
            tools_summary: Summary of tools from ToolDiscovery

        Returns:
            Formatted tools list
        """
        escaped_summary = ResponseFormatter.escape_markdown(tools_summary)
        return f"🛠 *Available Tools*\n\n{escaped_summary}"

    @staticmethod
    def escape_markdown(text: str) -> str:
        """
        Escape special characters for Telegram MarkdownV2.

        Note: This is for plain text. URLs and code blocks have different rules.

        Args:
            text: Text to escape

        Returns:
            Escaped text safe for Telegram MarkdownV2
        """
        if not text:
            return ""

        # Characters that need escaping in MarkdownV2
        special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

        for char in special_chars:
            text = text.replace(char, f'\\{char}')

        return text
