"""
Commands Reference Generator

Auto-generates a commands reference document in the vault.
"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

from ..discovery.unified import ToolRegistry
from . import InternalToolRegistry, ToolCategory


def generate_commands_reference(
    tool_registry: ToolRegistry,
    internal_registry: InternalToolRegistry,
    vault_path: Path
) -> str:
    """
    Generate the commands reference markdown file.

    Args:
        tool_registry: The unified tool registry
        internal_registry: The internal tools registry
        vault_path: Path to the vault

    Returns:
        Path to the generated file
    """
    # Ensure System folder exists
    system_folder = vault_path / "System"
    system_folder.mkdir(parents=True, exist_ok=True)

    # Discover all tools
    all_tools = tool_registry.discover()
    internal_tools = internal_registry.get_all_tools()

    # Build the markdown content
    lines = [
        "# Available Commands",
        "",
        f"*Auto-generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "---",
        "",
    ]

    # Telegram Commands
    lines.extend([
        "## Telegram Commands",
        "",
        "| Command | Description |",
        "|---------|-------------|",
        "| `/help` | Show help message |",
        "| `/tools` | List available tools |",
        "| `/status` | Show system status |",
        "| `/memory <query>` | Search vault memory |",
        "| `/vault` | Vault statistics |",
        "| `/reminders` | List pending reminders |",
        "| `/cancel` | Cancel pending action |",
        "| `/refresh` | Refresh tool discovery |",
        "",
    ])

    # Internal Tools by Category
    lines.extend([
        "---",
        "",
        "## Internal Tools",
        "",
        "These tools are called automatically by the assistant when needed.",
        "",
    ])

    # Group internal tools by category
    by_category: Dict[ToolCategory, list] = {}
    for tool in internal_tools.values():
        cat = tool.category
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(tool)

    category_names = {
        ToolCategory.MEMORY: "Memory Tools",
        ToolCategory.RAG: "Search Tools",
        ToolCategory.REMINDER: "Reminder Tools",
        ToolCategory.CALENDAR: "Calendar Tools",
        ToolCategory.SYSTEM: "System Tools",
    }

    for category, tools in by_category.items():
        cat_name = category_names.get(category, category.value.title())
        lines.append(f"### {cat_name}")
        lines.append("")

        for tool in tools:
            triggers = ", ".join(f'"{t}"' for t in tool.triggers[:3]) if tool.triggers else ""
            lines.append(f"**{tool.id}**")
            lines.append(f"- {tool.description}")
            if triggers:
                lines.append(f"- Triggers: {triggers}")
            lines.append("")

    # Skills
    skills = [t for t in all_tools.values() if t.source_type == "skill"]
    if skills:
        lines.extend([
            "---",
            "",
            "## Claude Code Skills",
            "",
            "These skills can be triggered via Claude Code with `/<skill-name>`.",
            "",
        ])

        for tool in skills:
            skill_name = tool.id.replace("skill_", "")
            triggers = ", ".join(f'"{t}"' for t in tool.triggers[:3]) if tool.triggers else ""
            lines.append(f"**/{skill_name}**")
            lines.append(f"- {tool.description[:100]}")
            if triggers:
                lines.append(f"- Triggers: {triggers}")
            lines.append("")

    # Directives
    directives = [t for t in all_tools.values() if t.source_type == "directive"]
    if directives:
        lines.extend([
            "---",
            "",
            "## Directives",
            "",
            "Automation scripts that can be executed.",
            "",
        ])

        for tool in directives:
            cost = " (Paid API)" if tool.requires_confirmation else ""
            triggers = ", ".join(f'"{t}"' for t in tool.triggers[:3]) if tool.triggers else ""
            lines.append(f"**{tool.name}**{cost}")
            lines.append(f"- {tool.description[:100]}")
            if triggers:
                lines.append(f"- Triggers: {triggers}")
            if tool.execution_script:
                lines.append(f"- Script: `execution/{tool.execution_script}`")
            lines.append("")

    # Natural Language Examples
    lines.extend([
        "---",
        "",
        "## Natural Language Examples",
        "",
        "The assistant understands natural language. Here are some examples:",
        "",
        "### Memory",
        "- \"Remember that John's email is john@example.com\"",
        "- \"What did we discuss about the API?\"",
        "- \"Search my notes for meeting summaries\"",
        "",
        "### Reminders",
        "- \"Remind me at 7:30 PM to leave for the exam\"",
        "- \"Set a reminder for tomorrow at 9am\"",
        "- \"What reminders do I have?\"",
        "",
        "### Calendar",
        "- \"What's on my calendar today?\"",
        "- \"Schedule a meeting tomorrow at 2pm\"",
        "- \"When am I free this afternoon?\"",
        "",
        "### Combined",
        "- \"I have an exam at 8pm, remind me at 7:30 to leave\"",
        "- \"Check my schedule and find a free slot for a 1-hour meeting\"",
        "",
    ])

    # Write the file
    content = "\n".join(lines)
    output_path = system_folder / "Commands.md"
    output_path.write_text(content, encoding="utf-8")

    return str(output_path)


async def update_commands_on_startup(orchestrator) -> str:
    """
    Update the commands reference when the system starts.

    Args:
        orchestrator: The main Orchestrator instance

    Returns:
        Path to the generated file
    """
    return generate_commands_reference(
        tool_registry=orchestrator.registry,
        internal_registry=orchestrator.internal_tools,
        vault_path=orchestrator.config.vault.path
    )
