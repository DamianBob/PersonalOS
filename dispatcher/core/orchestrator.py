"""
Main Orchestrator

The brain of the dispatcher. Routes messages to tools,
handles confirmations, and coordinates responses.
"""

import asyncio
import hashlib
import logging
import time
from typing import Dict, Any, Optional, Tuple, List, Callable

from ..config import Config
from ..llm.ollama import OllamaClient, OllamaMessage
from ..llm.qwen import QwenToolCaller, ToolCall
from ..llm.prompts import SYSTEM_PROMPT, build_tools_summary
from ..discovery.unified import ToolRegistry, UnifiedTool
from ..obsidian.vault import VaultManager
from ..obsidian.memory import ConversationMemory
from ..obsidian.search import VaultSearch
from .state import StateManager, ConversationState
from .executor import ToolExecutor, ExecutionResult

# RAG imports
from ..rag import EmbeddingClient, VectorStore, RAGManager

# Scheduler imports
from ..scheduler import ReminderScheduler

# Integrations
from ..integrations import GoogleCalendarClient

# Internal tools
from ..tools import (
    get_tool_registry as get_internal_registry,
    register_vault_tools,
    register_rag_tools,
    register_reminder_tools,
    register_calendar_tools
)


logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Central orchestrator that coordinates:
    - Message understanding via Qwen
    - Tool discovery and routing
    - Paid API confirmation gates
    - Tool execution
    - Response formatting
    - RAG-based semantic search
    - Reminder scheduling
    - Calendar integration
    """

    def __init__(self, config: Config, notification_callback: Optional[Callable] = None):
        """
        Initialize the orchestrator.

        Args:
            config: Application configuration
            notification_callback: Async function to call for reminder notifications.
                                   Signature: async def callback(message: str, reminder_id: str)
        """
        self.config = config
        self._initialized = False
        self._running = False

        # Background task tracking
        self._cleanup_task: Optional[asyncio.Task] = None
        self._rag_task: Optional[asyncio.Task] = None
        self._rag_ready = asyncio.Event()

        # Initialize components
        self.ollama = OllamaClient(
            base_url=config.ollama.base_url,
            model=config.ollama.model,
            timeout=config.ollama.timeout
        )

        self.registry = ToolRegistry(
            skills_path=config.skills_path,
            directives_path=config.directives_path,
            cache_ttl=config.discovery_cache_ttl
        )

        self.state = StateManager()

        self.executor = ToolExecutor(
            execution_path=config.execution_path
        )

        # Initialize Obsidian vault for memory
        self.vault = VaultManager(config.vault.path)
        self.vault.ensure_structure()
        self.memory = ConversationMemory(self.vault)
        self.search = VaultSearch(self.vault)

        # Initialize RAG components
        self.embedding_client = EmbeddingClient(
            base_url=config.ollama.base_url,
            model=config.rag.embedding_model
        )

        # Ensure data directory exists
        config.data_path.mkdir(parents=True, exist_ok=True)

        self.vector_store = VectorStore(
            persist_path=config.rag.chroma_path,
            embedding_fn=self._get_embedding
        )

        self.rag_manager = RAGManager(
            embedding_client=self.embedding_client,
            vector_store=self.vector_store,
            vault_path=config.vault.path,
            directives_path=config.directives_path,
            skills_path=config.skills_path,
            chunk_size=config.rag.chunk_size,
            chunk_overlap=config.rag.chunk_overlap
        )

        # Initialize reminder scheduler
        self.scheduler = ReminderScheduler(
            db_path=config.scheduler.db_path,
            timezone=config.scheduler.timezone,
            notification_callback=notification_callback
        )

        # Initialize Google Calendar client
        self.calendar = GoogleCalendarClient(
            credentials_path=config.google.credentials_path,
            token_path=config.google.token_path,
            calendar_id=config.google.calendar_id
        )

        # Initialize internal tools registry
        self.internal_tools = get_internal_registry()
        self._register_internal_tools()

        # Wire up registries
        self.registry.set_internal_tool_registry(self.internal_tools)
        self.executor.set_internal_tool_registry(self.internal_tools)

        self.qwen = QwenToolCaller(
            client=self.ollama,
            system_prompt=self._build_system_prompt()
        )

    def _register_internal_tools(self):
        """Register all internal tools with their handlers."""
        register_vault_tools(self.internal_tools, self.vault)
        register_rag_tools(self.internal_tools, self.rag_manager)
        register_reminder_tools(self.internal_tools, self.scheduler)
        register_calendar_tools(self.internal_tools, self.calendar)

    async def _get_embedding(self, text: str) -> List[float]:
        """Get embedding for text (used by vector store)."""
        response = await self.embedding_client.embed(text)
        return response.embedding

    async def initialize(self):
        """
        Initialize async components.
        Call this after construction and before processing messages.
        """
        if self._initialized:
            return

        self._running = True

        # Start scheduler
        self.scheduler.start()

        # Initialize RAG index in background (don't block startup)
        async def init_rag_background():
            try:
                logger.info("Starting RAG initialization in background...")
                await self.rag_manager.initialize()
                logger.info("RAG index initialized")
                self._rag_ready.set()  # Signal RAG is ready
            except Exception as e:
                logger.warning(f"RAG initialization failed: {e}. Semantic search may not work.")
                self._rag_ready.set()  # Set anyway to unblock waiters

        # Track RAG initialization task
        self._rag_task = asyncio.create_task(init_rag_background())

        # Start cleanup loop
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

        self._initialized = True

    async def _cleanup_loop(self):
        """
        Periodically clean up stale state.
        Runs every hour to prevent memory leaks.
        """
        while self._running:
            try:
                await asyncio.sleep(3600)  # Every hour
                if self._running:  # Check again after sleep
                    self.state.cleanup_stale(max_age_hours=24)
                    logger.debug("Cleaned up stale conversation state")
            except asyncio.CancelledError:
                logger.debug("Cleanup loop cancelled")
                break
            except Exception as e:
                logger.error(f"Error in cleanup loop: {e}")

    async def wait_for_rag(self, timeout: float = 30) -> bool:
        """
        Wait for RAG initialization to complete.

        Args:
            timeout: Maximum time to wait in seconds

        Returns:
            True if RAG is ready, False if timeout occurred
        """
        try:
            await asyncio.wait_for(self._rag_ready.wait(), timeout=timeout)
            return True
        except asyncio.TimeoutError:
            logger.warning(f"RAG initialization timeout after {timeout}s")
            return False

    def shutdown(self):
        """Gracefully shutdown components."""
        self._running = False

        # Cancel background tasks
        if hasattr(self, '_cleanup_task') and self._cleanup_task:
            self._cleanup_task.cancel()
        if hasattr(self, '_rag_task') and self._rag_task:
            self._rag_task.cancel()

        # Shutdown scheduler
        self.scheduler.shutdown()

    def _build_system_prompt(self) -> str:
        """Build system prompt with current tools."""
        tools = list(self.registry.discover().values())
        tools_summary = build_tools_summary(tools)
        return f"{SYSTEM_PROMPT}\n\n## Available Tools\n{tools_summary}"

    async def process_message(
        self,
        user_id: int,
        chat_id: int,
        text: str
    ) -> str:
        """
        Process an incoming message and generate a response.

        Args:
            user_id: Telegram user ID
            chat_id: Telegram chat ID
            text: Message text

        Returns:
            Response text
        """
        # Get or create conversation state
        state = self.state.get_or_create_state(user_id, chat_id)

        # Log user message to Obsidian vault
        self.memory.add_message("user", text)

        # Check for pending confirmation response
        if state.pending_confirmation:
            response = await self._handle_confirmation_response(state, text)
            self.memory.add_message("assistant", response)
            return response

        # Add user message to history
        state.add_message("user", text)

        # Check for "remember" commands to store info
        if self._is_remember_command(text):
            return await self._handle_remember(text)

        # Check for direct tool trigger matches first
        matched_tools = self.registry.find_by_trigger(text)

        if matched_tools:
            tool = matched_tools[0]  # Use best match

            # Check if tool requires confirmation
            if tool.requires_confirmation:
                return self._request_confirmation(state, tool, {"query": text})

            # Execute directly
            response = await self._execute_tool(tool, {"query": text})
            self.memory.add_message("assistant", response)
            return response

        # No direct match - use Qwen to understand intent
        try:
            response = await self._query_qwen(state, text)
            state.add_message("assistant", response)
            self.memory.add_message("assistant", response)

            # Check if response contains learnings to store
            await self._extract_and_store_learnings(text, response)

            return response
        except asyncio.TimeoutError:
            logger.error("Timeout querying Qwen")
            return (
                "Request timed out. The model may be overloaded.\n\n"
                "Try again in a moment, or check Ollama logs."
            )
        except ConnectionError as e:
            logger.error(f"Connection error querying Qwen: {e}")
            return (
                "Cannot connect to Ollama.\n\n"
                "Make sure Ollama is running:\n"
                "  • Check: http://localhost:11434\n"
                "  • Start: ollama serve"
            )
        except Exception as e:
            logger.error(f"Error querying Qwen: {e}")
            error_msg = str(e).lower()

            if "model" in error_msg and ("not found" in error_msg or "pull" in error_msg):
                return (
                    f"Model not available: {self.config.ollama.model}\n\n"
                    f"Pull the model:\n"
                    f"  ollama pull {self.config.ollama.model}"
                )
            elif "connection" in error_msg or "refused" in error_msg:
                return (
                    "Cannot connect to Ollama.\n\n"
                    "Start Ollama: ollama serve"
                )
            else:
                return (
                    f"Error processing request: {e}\n\n"
                    "Check Ollama logs for details."
                )

    def _is_remember_command(self, text: str) -> bool:
        """Check if message is asking to remember something."""
        text_lower = text.lower()
        remember_triggers = [
            "remember that", "remember:", "store this",
            "save this", "note that", "keep in mind"
        ]
        return any(trigger in text_lower for trigger in remember_triggers)

    async def _handle_remember(self, text: str) -> str:
        """Handle a 'remember' command by storing in vault."""
        # Extract what to remember (remove trigger phrase)
        text_lower = text.lower()
        content = text

        for trigger in ["remember that", "remember:", "store this:",
                        "save this:", "note that", "keep in mind:"]:
            if trigger in text_lower:
                idx = text_lower.find(trigger) + len(trigger)
                content = text[idx:].strip()
                break

        # Validate content is not empty
        if not content or content.isspace():
            return (
                "What should I remember?\n\n"
                "Usage: 'remember that [your note]'"
            )

        # Detect if this is about a person, company, or general learning
        if any(word in text_lower for word in ["email is", "phone is", "works at", "contact"]):
            # Extract name (first capitalized word after trigger)
            words = content.split()
            name = words[0] if words else "Unknown"
            self.memory.store_entity("People", name, {"info": content})
            return f"Stored info about {name}."
        else:
            # Store as general learning
            topic = content[:50].replace(" ", "-")
            self.memory.store_learning(topic, content)
            return f"Noted."

    async def _extract_and_store_learnings(self, user_msg: str, response: str):
        """
        Extract learnings from conversation and store them.

        Called after each response to capture useful information.
        """
        # Store if the conversation reveals something worth remembering
        # This is a simple heuristic - could be enhanced with LLM analysis
        learning_indicators = [
            "learned that", "discovered", "turns out",
            "important:", "note:", "api constraint",
            "rate limit", "doesn't work", "the fix is"
        ]

        combined = f"{user_msg} {response}".lower()

        for indicator in learning_indicators:
            if indicator in combined:
                # Store this exchange as a learning
                # Use SHA256 hash for collision resistance
                hash_suffix = hashlib.sha256(user_msg.encode()).hexdigest()[:8]
                topic = f"conversation-insight-{hash_suffix}"
                self.memory.store_learning(
                    topic,
                    f"User: {user_msg}\n\nAssistant: {response}"
                )
                logger.debug(f"Stored learning: {topic}")
                break

    async def _query_qwen(
        self,
        state: ConversationState,
        text: str
    ) -> str:
        """
        Query Qwen with the user's message.

        Args:
            state: Conversation state
            text: User's message

        Returns:
            Qwen's response
        """
        # Get tool schemas
        tools = self.registry.get_tool_schemas()

        # Build history for context
        history = [
            OllamaMessage(role=m["role"], content=m["content"])
            for m in state.messages[:-1]  # Exclude current message
        ]

        # Tool executor function for Qwen
        async def execute_tool(name: str, args: Dict[str, Any]) -> str:
            tool = self.registry.get_tool(name)
            if not tool:
                return f"Unknown tool: {name}"

            # Check confirmation requirement
            if tool.requires_confirmation:
                state.set_pending_confirmation(tool.id, tool.name, args)
                return f"CONFIRMATION_REQUIRED:{tool.name}"

            result = await self._execute_tool(tool, args)
            return result

        # Query Qwen
        response = await self.qwen.chat(
            user_message=text,
            tools=tools,
            tool_executor=execute_tool,
            history=history
        )

        # Check if confirmation was requested
        if "CONFIRMATION_REQUIRED:" in response.content:
            # Return the confirmation request message
            if state.pending_confirmation:
                tool_name = state.pending_confirmation["tool_name"]
                params = state.pending_confirmation["parameters"]
                return self._format_confirmation_request(tool_name, params)

        return response.content

    async def _handle_confirmation_response(
        self,
        state: ConversationState,
        text: str
    ) -> str:
        """
        Handle user's response to a confirmation request.

        Args:
            state: Conversation state with pending confirmation
            text: User's response

        Returns:
            Response text
        """
        pending = state.pending_confirmation

        # Check for confirmation timeout (5 minutes)
        if time.time() - pending.get("timestamp", 0) > 300:
            state.clear_pending_confirmation()
            return "Confirmation expired. Please try again."

        text_lower = text.lower().strip()

        # Check for affirmative response
        if text_lower in ["yes", "y", "confirm", "ok", "proceed", "do it"]:
            tool = self.registry.get_tool(pending["tool_id"])
            if tool:
                # Execute tool first, then clear confirmation
                result = await self._execute_tool(tool, pending["parameters"])
                state.clear_pending_confirmation()  # Clear AFTER execution
                return result
            state.clear_pending_confirmation()
            return "Tool no longer available."

        # Check for negative response
        if text_lower in ["no", "n", "cancel", "abort", "stop"]:
            state.clear_pending_confirmation()
            return "Cancelled."

        # Unclear response
        return "Reply 'yes' to proceed or 'no' to cancel."

    def _request_confirmation(
        self,
        state: ConversationState,
        tool: UnifiedTool,
        parameters: Dict[str, Any]
    ) -> str:
        """
        Request user confirmation for a paid API tool.

        Args:
            state: Conversation state
            tool: Tool requiring confirmation
            parameters: Tool parameters

        Returns:
            Confirmation request message
        """
        state.set_pending_confirmation(tool.id, tool.name, parameters)
        return self._format_confirmation_request(tool.name, parameters)

    def _format_confirmation_request(
        self,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> str:
        """Format a confirmation request message."""
        params_str = "\n".join(f"  {k}: {v}" for k, v in parameters.items())
        return (
            f"Paid API call: {tool_name}\n"
            f"Parameters:\n{params_str}\n\n"
            f"Reply 'yes' to proceed."
        )

    async def _execute_tool(
        self,
        tool: UnifiedTool,
        parameters: Dict[str, Any]
    ) -> str:
        """
        Execute a tool and return the result.

        Args:
            tool: Tool to execute
            parameters: Tool parameters

        Returns:
            Execution result or error message
        """
        if tool.source_type == "skill":
            # Skills are Claude Code skills - explain how to use them
            return (
                f"This is a Claude Code skill: {tool.name}\n"
                f"Use it in Claude Code with: /{tool.id.replace('skill_', '')}"
            )

        if tool.source_type == "internal":
            # Execute internal tool directly
            result = await self.executor.execute(tool, parameters)
            if result.success:
                return result.output
            else:
                return f"Error: {result.error}"

        # Execute directive script
        if not tool.execution_script:
            return f"Tool {tool.name} has no execution script. Manual execution required."

        result = await self.executor.execute(tool, parameters)

        if result.success:
            # Truncate long output
            output = result.output
            if len(output) > 2000:
                output = output[:2000] + "\n...(truncated)"
            return f"Done.\n\n{output}" if output else "Done."
        else:
            return f"Error: {result.error}"

    async def health_check(self) -> Tuple[bool, str]:
        """
        Check if all components are healthy.

        Returns:
            Tuple of (is_healthy, status_message)
        """
        checks = []

        # Check Ollama
        ollama_ok = await self.ollama.check_health()
        checks.append(f"Ollama: {'OK' if ollama_ok else 'FAILED'}")

        # Check embedding model
        embedding_ok = await self.embedding_client.check_model_available()
        checks.append(f"Embeddings: {'OK' if embedding_ok else 'NOT FOUND'} ({self.config.rag.embedding_model})")

        # Check tool discovery
        tool_count = self.registry.count()
        internal_count = len(self.internal_tools.get_all_tools())
        checks.append(f"Tools: {tool_count} total ({internal_count} internal)")

        # Check vault
        vault_exists = self.config.vault.path.exists()
        checks.append(f"Vault: {'OK' if vault_exists else 'NOT FOUND'}")

        # Check RAG
        rag_stats = self.rag_manager.get_stats()
        checks.append(f"RAG: {rag_stats['total_chunks']} chunks indexed")

        # Check scheduler
        scheduler_stats = self.scheduler.get_stats()
        checks.append(f"Scheduler: {scheduler_stats['pending_count']} reminders pending")

        # Check calendar
        calendar_ok = self.calendar.is_available()
        checks.append(f"Calendar: {'OK' if calendar_ok else 'NOT CONFIGURED'}")

        is_healthy = ollama_ok
        return is_healthy, "\n".join(checks)

    def get_scheduler_stats(self) -> Dict[str, Any]:
        """Get scheduler/reminder statistics."""
        return self.scheduler.get_stats()

    def get_rag_stats(self) -> Dict[str, Any]:
        """Get RAG index statistics."""
        return self.rag_manager.get_stats()

    def get_pending_reminders(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get list of pending reminders."""
        return self.scheduler.get_pending_reminders(limit=limit)

    def search_memory(self, query: str, limit: int = 5) -> List[Dict[str, str]]:
        """
        Search the Obsidian vault for matching content.

        Args:
            query: Search query
            limit: Max results

        Returns:
            List of results with filename, folder, and snippet
        """
        results = self.search.search(query, limit=limit)
        return [
            {
                "file": r.filename,
                "folder": r.folder,
                "snippet": r.snippet[:200],
                "link": r.link
            }
            for r in results
        ]

    def get_vault_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vault.

        Returns:
            Dict with note counts by folder
        """
        stats = {
            "path": str(self.config.vault.path),
            "exists": self.config.vault.path.exists(),
            "folders": {}
        }

        if stats["exists"]:
            for folder in ["Daily", "Conversations", "Learnings", "Pending"]:
                notes = self.vault.list_notes(folder)
                stats["folders"][folder] = len(notes)

            # Count entities
            for entity_type in ["People", "Companies", "Projects"]:
                notes = self.vault.list_notes(f"Entities/{entity_type}")
                stats["folders"][f"Entities/{entity_type}"] = len(notes)

        return stats
