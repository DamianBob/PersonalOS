"""
RAG Tools

Tools for semantic search and context retrieval.
"""

from typing import Optional, List
from . import InternalTool, InternalToolRegistry, ToolCategory


# Tool definitions
SEMANTIC_SEARCH_TOOL = InternalTool(
    id="semantic_search",
    name="Semantic Search",
    description="Search vault, directives, and documents using semantic similarity. Best for finding conceptually related content.",
    category=ToolCategory.RAG,
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Natural language search query"
            },
            "limit": {
                "type": "integer",
                "description": "Maximum number of results (default: 5)",
                "default": 5
            },
            "collections": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Collections to search: 'vault_notes', 'directives', 'skills', 'documents'. Default: all"
            }
        },
        "required": ["query"]
    },
    triggers=["search for", "find information", "look up", "where did I save"]
)

SEARCH_MEMORY_TOOL = InternalTool(
    id="search_memory",
    name="Search Memory",
    description="Search through all stored memories and notes. Use this when user asks 'what did we discuss', 'do I have notes about', etc.",
    category=ToolCategory.RAG,
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "What to search for in memory"
            }
        },
        "required": ["query"]
    },
    triggers=["remember", "recall", "what did we discuss", "my notes about", "do I have notes"]
)

GET_CONTEXT_TOOL = InternalTool(
    id="get_context",
    name="Get Context",
    description="Retrieve relevant context for answering a question. Internal use for augmenting responses.",
    category=ToolCategory.RAG,
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The question or topic to find context for"
            },
            "max_tokens": {
                "type": "integer",
                "description": "Maximum tokens of context to retrieve (default: 2000)",
                "default": 2000
            }
        },
        "required": ["query"]
    },
    triggers=[]  # Internal tool, not triggered by user
)

INDEX_DOCUMENT_TOOL = InternalTool(
    id="index_document",
    name="Index Document",
    description="Add a document to the search index for future retrieval.",
    category=ToolCategory.RAG,
    parameters={
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the document to index"
            },
            "title": {
                "type": "string",
                "description": "Optional title for the document"
            }
        },
        "required": ["file_path"]
    },
    triggers=["index", "add to search", "include in search"]
)

REINDEX_TOOL = InternalTool(
    id="reindex",
    name="Reindex All",
    description="Force reindex of all vault content, directives, and skills.",
    category=ToolCategory.RAG,
    parameters={
        "type": "object",
        "properties": {}
    },
    triggers=["reindex", "rebuild index", "refresh index"]
)


def register_rag_tools(registry: InternalToolRegistry, rag_manager):
    """
    Register RAG tools with their handlers.

    Args:
        registry: Tool registry to register with
        rag_manager: RAGManager instance for operations
    """

    async def semantic_search(
        query: str = None,
        limit: int = 5,
        collections: Optional[List[str]] = None
    ) -> str:
        """Perform semantic search."""
        try:
            results = await rag_manager.search(
                query=query,
                limit=limit,
                collections=collections
            )

            if not results:
                return f"No results found for '{query}'"

            output = f"Found {len(results)} results for '{query}':\n"
            for i, result in enumerate(results, 1):
                source = result.source.replace("_", " ").title()
                title = result.metadata.get("title", "Untitled")
                folder = result.metadata.get("folder", "")
                score = f"{result.score:.0%}"

                output += f"\n{i}. **{title}** ({source}"
                if folder:
                    output += f" / {folder}"
                output += f") [{score}]\n"
                # Show preview
                preview = result.content[:200].replace("\n", " ")
                output += f"   {preview}...\n"

            return output
        except Exception as e:
            return f"Search error: {str(e)}"

    async def search_memory(query: str = None) -> str:
        """Search memory (wrapper for semantic search focused on vault)."""
        try:
            results = await rag_manager.search(
                query=query,
                limit=5,
                collections=["vault_notes", "documents"]
            )

            if not results:
                return f"I don't have any stored memories about '{query}'"

            output = f"Here's what I found about '{query}':\n"
            for result in results:
                title = result.metadata.get("title", "Untitled")
                folder = result.metadata.get("folder", "")
                location = f"{folder}/{title}" if folder else title

                output += f"\n**{location}**:\n"
                output += f"{result.content[:300]}...\n"

            return output
        except Exception as e:
            return f"Memory search error: {str(e)}"

    async def get_context(query: str = None, max_tokens: int = 2000) -> str:
        """Get relevant context for LLM."""
        try:
            context = await rag_manager.get_context(
                query=query,
                max_tokens=max_tokens
            )
            return context if context else "No relevant context found."
        except Exception as e:
            return f"Context retrieval error: {str(e)}"

    async def index_document(file_path: str = None, title: Optional[str] = None, query: Optional[str] = None) -> str:
        """Index a document."""
        try:
            from pathlib import Path
            path = Path(file_path)

            if not path.exists():
                return f"File not found: {file_path}"

            metadata = {}
            if title:
                metadata["title"] = title

            chunks = await rag_manager.index_document(path, metadata)
            return f"Indexed '{path.name}' ({chunks} chunks)"
        except Exception as e:
            return f"Indexing error: {str(e)}"

    async def reindex(query: Optional[str] = None) -> str:
        """Reindex all content."""
        try:
            stats = await rag_manager.reindex_all()
            return (
                f"Reindexing complete:\n"
                f"- Vault: {sum(stats.get('vault', {}).values())} files\n"
                f"- Directives: {stats.get('directives', 0)} files\n"
                f"- Skills: {stats.get('skills', 0)} files\n"
                f"- Total: {stats.get('total_files', 0)} files"
            )
        except Exception as e:
            return f"Reindex error: {str(e)}"

    # Register all tools
    registry.register(SEMANTIC_SEARCH_TOOL, semantic_search)
    registry.register(SEARCH_MEMORY_TOOL, search_memory)
    registry.register(GET_CONTEXT_TOOL, get_context)
    registry.register(INDEX_DOCUMENT_TOOL, index_document)
    registry.register(REINDEX_TOOL, reindex)
