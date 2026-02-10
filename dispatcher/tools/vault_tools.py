"""
Vault Tools

Tools for interacting with the Obsidian vault.
"""

from typing import Optional, List
from . import InternalTool, InternalToolRegistry, ToolCategory


# Tool definitions
STORE_NOTE_TOOL = InternalTool(
    id="store_note",
    name="Store Note",
    description="Save a note to the vault. Use for remembering information, storing entities, or saving learnings.",
    category=ToolCategory.MEMORY,
    parameters={
        "type": "object",
        "properties": {
            "folder": {
                "type": "string",
                "description": "Vault folder: 'Entities/People', 'Entities/Companies', 'Entities/Projects', 'Learnings', 'Pending'",
                "enum": ["Entities/People", "Entities/Companies", "Entities/Projects", "Learnings", "Pending"]
            },
            "title": {
                "type": "string",
                "description": "Note title (becomes filename)"
            },
            "content": {
                "type": "string",
                "description": "Note content in markdown format"
            }
        },
        "required": ["folder", "title", "content"]
    },
    triggers=["remember", "save", "store", "note down", "write down", "keep track"]
)

READ_NOTE_TOOL = InternalTool(
    id="read_note",
    name="Read Note",
    description="Read a specific note from the vault by folder and title.",
    category=ToolCategory.MEMORY,
    parameters={
        "type": "object",
        "properties": {
            "folder": {
                "type": "string",
                "description": "Vault folder to read from"
            },
            "title": {
                "type": "string",
                "description": "Note title (without .md extension)"
            }
        },
        "required": ["folder", "title"]
    },
    triggers=["read note", "get note", "show note", "what's in"]
)

LIST_NOTES_TOOL = InternalTool(
    id="list_notes",
    name="List Notes",
    description="List all notes in a vault folder.",
    category=ToolCategory.MEMORY,
    parameters={
        "type": "object",
        "properties": {
            "folder": {
                "type": "string",
                "description": "Vault folder to list (e.g., 'Entities/People', 'Learnings')"
            }
        },
        "required": ["folder"]
    },
    triggers=["list notes", "show notes", "what notes", "list people", "list companies"]
)

KEYWORD_SEARCH_TOOL = InternalTool(
    id="keyword_search",
    name="Keyword Search",
    description="Search vault notes by keyword (fallback when semantic search unavailable).",
    category=ToolCategory.MEMORY,
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query (keywords)"
            },
            "folder": {
                "type": "string",
                "description": "Optional: limit search to a specific folder"
            }
        },
        "required": ["query"]
    },
    triggers=["find in vault", "search notes", "look for"]
)


def register_vault_tools(registry: InternalToolRegistry, vault_manager):
    """
    Register vault tools with their handlers.

    Args:
        registry: Tool registry to register with
        vault_manager: VaultManager instance for operations
    """

    async def store_note(folder: str = None, title: str = None, content: str = None, query: Optional[str] = None) -> str:
        """Store a note in the vault."""
        try:
            # Ensure folder exists
            vault_manager.ensure_structure()

            # Write the note
            success = vault_manager.write_note(
                folder=folder,
                filename=f"{title}.md",
                content=content,
                overwrite=True
            )

            if success:
                return f"Saved note '{title}' to {folder}"
            else:
                return f"Failed to save note '{title}'"
        except Exception as e:
            return f"Error saving note: {str(e)}"

    async def read_note(folder: str = None, title: str = None, query: Optional[str] = None) -> str:
        """Read a note from the vault."""
        try:
            content = vault_manager.read_note(folder, f"{title}.md")
            if content:
                return content
            else:
                return f"Note '{title}' not found in {folder}"
        except Exception as e:
            return f"Error reading note: {str(e)}"

    async def list_notes(folder: str = None, query: Optional[str] = None) -> str:
        """List notes in a folder."""
        try:
            notes = vault_manager.list_notes(folder)
            if notes:
                # Remove .md extension for display
                note_names = [n.replace(".md", "") for n in notes]
                return f"Notes in {folder}:\n" + "\n".join(f"- {n}" for n in note_names)
            else:
                return f"No notes found in {folder}"
        except Exception as e:
            return f"Error listing notes: {str(e)}"

    async def keyword_search(query: str = None, folder: Optional[str] = None) -> str:
        """Search notes by keyword."""
        try:
            from ..obsidian.search import VaultSearch
            searcher = VaultSearch(vault_manager.vault_path)
            results = searcher.search(query, folder=folder, limit=5)

            if results:
                output = f"Found {len(results)} results for '{query}':\n"
                for r in results:
                    output += f"\n**{r['file']}** ({r['folder']})\n"
                    output += f"  {r['snippet'][:150]}...\n"
                return output
            else:
                return f"No results found for '{query}'"
        except Exception as e:
            return f"Error searching: {str(e)}"

    # Register all tools
    registry.register(STORE_NOTE_TOOL, store_note)
    registry.register(READ_NOTE_TOOL, read_note)
    registry.register(LIST_NOTES_TOOL, list_notes)
    registry.register(KEYWORD_SEARCH_TOOL, keyword_search)
