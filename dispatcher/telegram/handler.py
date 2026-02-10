"""
Telegram Handler

Main handler for Telegram messages and updates.
Uses polling (not webhooks) for local operation.
"""

import asyncio
import logging
import httpx
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta

from ..core.orchestrator import Orchestrator
from .commands import CommandHandler, CommandResult
from .formatter import ResponseFormatter


logger = logging.getLogger(__name__)


class TelegramHandler:
    """
    Handles Telegram updates via long polling.

    Features:
    - Text message handling
    - Voice note handling (via voice module)
    - Slash command handling
    - User authentication (single user only)
    """

    def __init__(
        self,
        bot_token: str,
        allowed_user_id: int,
        orchestrator: Orchestrator
    ):
        """
        Initialize the Telegram handler.

        Args:
            bot_token: Telegram bot token
            allowed_user_id: Only respond to this user ID
            orchestrator: Main orchestrator instance
        """
        self.bot_token = bot_token
        self.allowed_user_id = allowed_user_id
        self.orchestrator = orchestrator

        self.api_url = f"https://api.telegram.org/bot{bot_token}"
        self.formatter = ResponseFormatter()
        self.commands = CommandHandler(
            registry=orchestrator.registry,
            formatter=self.formatter,
            orchestrator=orchestrator  # Pass orchestrator for memory access
        )

        self._running = False
        self._offset = 0
        self._voice_handler = None
        self._user_chat_id: Optional[int] = None  # Cache the user's chat ID for notifications

        # Health monitoring
        self._last_update_time: Optional[datetime] = None
        self._last_heartbeat_time: datetime = datetime.now()
        self._consecutive_errors = 0
        self._total_updates_processed = 0

    async def start_polling(self):
        """Start the polling loop with resilient error handling."""
        self._running = True
        logger.info("Starting Telegram polling with health monitoring...")

        # Try to initialize voice handler
        try:
            from ..voice.transcribe import VoiceTranscriber
            from ..config import get_config
            config = get_config()
            self._voice_handler = VoiceTranscriber(
                model=config.whisper.model,
                device=config.whisper.device,
                compute_type=config.whisper.compute_type
            )
            logger.info("Voice transcription enabled")
        except ImportError as e:
            logger.warning(f"Voice transcription not available: {e}")
        except Exception as e:
            logger.warning(f"Failed to initialize voice: {e}")

        # Start heartbeat task
        heartbeat_task = asyncio.create_task(self._heartbeat_loop())

        while self._running:
            try:
                # Check if connection is stuck
                await self._check_connection_health()

                # Get updates
                updates = await self._get_updates()

                if updates:
                    self._last_update_time = datetime.now()
                    self._consecutive_errors = 0  # Reset error counter on success
                    logger.info(f"Received {len(updates)} update(s)")

                    for update in updates:
                        logger.debug(f"Processing update: {update.get('update_id')}")
                        await self._process_update(update)
                        self._total_updates_processed += 1

            except asyncio.CancelledError:
                break
            except Exception as e:
                self._consecutive_errors += 1
                backoff_time = min(5 * (2 ** (self._consecutive_errors - 1)), 300)  # Max 5 minutes

                logger.error(
                    f"Polling error (attempt {self._consecutive_errors}): {e}. "
                    f"Retrying in {backoff_time}s..."
                )
                await asyncio.sleep(backoff_time)

        # Clean up heartbeat task
        heartbeat_task.cancel()
        try:
            await heartbeat_task
        except asyncio.CancelledError:
            pass

    async def stop(self):
        """Stop the polling loop."""
        self._running = False

    async def _heartbeat_loop(self):
        """Log heartbeat every 60 seconds for monitoring."""
        while self._running:
            try:
                await asyncio.sleep(60)
                now = datetime.now()
                uptime = (now - self._last_heartbeat_time).total_seconds() / 60

                # Log health status
                if self._last_update_time:
                    time_since_update = (now - self._last_update_time).total_seconds() / 60
                    logger.info(
                        f"Heartbeat: {self._total_updates_processed} updates processed. "
                        f"Last update: {time_since_update:.1f}m ago. Errors: {self._consecutive_errors}"
                    )
                else:
                    logger.info(
                        f"Heartbeat: {self._total_updates_processed} updates processed. "
                        f"No updates yet. Errors: {self._consecutive_errors}"
                    )

                self._last_heartbeat_time = now

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")

    async def _check_connection_health(self):
        """
        Check if the connection is healthy.

        If no updates received for 10 minutes (and we expect some activity),
        log a warning. This helps detect stuck connections.
        """
        if self._last_update_time is None:
            # Haven't received any updates yet, skip check
            return

        now = datetime.now()
        time_since_update = (now - self._last_update_time).total_seconds() / 60

        # If no updates for 10 minutes, log warning (but don't restart - might just be quiet)
        if time_since_update > 10:
            logger.warning(
                f"No updates received for {time_since_update:.1f} minutes. "
                "Connection might be stuck (or just quiet period)."
            )

    async def _get_updates(self) -> list:
        """
        Get updates from Telegram using long polling.

        Returns:
            List of update objects
        """
        async with httpx.AsyncClient(timeout=60) as client:
            try:
                response = await client.get(
                    f"{self.api_url}/getUpdates",
                    params={
                        "offset": self._offset,
                        "timeout": 30,
                        "allowed_updates": ["message"]
                    }
                )
                response.raise_for_status()
                data = response.json()

                if data.get("ok") and data.get("result"):
                    updates = data["result"]
                    if updates:
                        # Update offset to acknowledge processed updates
                        self._offset = updates[-1]["update_id"] + 1
                        logger.debug(f"Received {len(updates)} update(s), new offset: {self._offset}")
                    return updates
                return []

            except httpx.TimeoutException:
                # Normal for long polling - Telegram closes connection after timeout
                logger.debug("Polling timeout (normal behavior)")
                return []
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error getting updates: {e.response.status_code} - {e}")
                raise  # Re-raise to trigger backoff
            except httpx.RequestError as e:
                logger.error(f"Network error getting updates: {e}")
                raise  # Re-raise to trigger backoff
            except Exception as e:
                logger.error(f"Unexpected error getting updates: {e}")
                raise  # Re-raise to trigger backoff

    async def _process_update(self, update: Dict[str, Any]):
        """
        Process a single update.

        Args:
            update: Telegram update object
        """
        message = update.get("message")
        if not message:
            logger.debug(f"Update has no message: {update}")
            return

        # Extract message details
        user_id = message.get("from", {}).get("id")
        chat_id = message.get("chat", {}).get("id")

        logger.info(f"Processing message from user_id={user_id}, chat_id={chat_id}")

        # Authentication check
        if user_id != self.allowed_user_id:
            logger.warning(f"Ignoring message from unauthorized user: {user_id} (expected {self.allowed_user_id})")
            return

        # Cache the chat ID for notifications
        if self._user_chat_id is None:
            self._user_chat_id = chat_id

        # Handle different message types
        if message.get("voice"):
            logger.info("Message is a voice note")
            await self._handle_voice(message, chat_id)
        elif message.get("text"):
            logger.info("Message is text")
            await self._handle_text(message, chat_id, user_id)
        else:
            logger.debug(f"Unsupported message type: {list(message.keys())}")

    async def _handle_text(
        self,
        message: Dict[str, Any],
        chat_id: int,
        user_id: int
    ):
        """
        Handle a text message.

        Args:
            message: Message object
            chat_id: Chat ID
            user_id: User ID
        """
        text = message.get("text", "").strip()
        if not text:
            return

        logger.info(f"Handling text message from user {user_id}: {text[:50]}...")

        # Check for slash commands
        if text.startswith("/"):
            parts = text[1:].split(maxsplit=1)
            command = parts[0]
            args = parts[1] if len(parts) > 1 else ""

            logger.info(f"Processing command: /{command}")

            # Handle /cancel specially to clear state
            if command == "cancel":
                self.orchestrator.state.clear_state(user_id)

            result = await self.commands.handle(command, args)
            if result:
                await self._send_message(chat_id, result.text, result.use_markdown)
                return

        # Regular message - send to orchestrator
        try:
            logger.info("Sending message to orchestrator...")
            response = await self.orchestrator.process_message(
                user_id=user_id,
                chat_id=chat_id,
                text=text
            )
            logger.info(f"Got response from orchestrator: {response[:50]}...")
            await self._send_message(chat_id, response)
            logger.info("Response sent to user")
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            await self._send_message(
                chat_id,
                "Error processing your request\\.",
                use_markdown=True
            )

    async def _handle_voice(self, message: Dict[str, Any], chat_id: int):
        """
        Handle a voice message.

        Args:
            message: Message object with voice
            chat_id: Chat ID
        """
        if not self._voice_handler:
            await self._send_message(
                chat_id,
                "Voice transcription not available\\.",
                use_markdown=True
            )
            return

        voice = message.get("voice", {})
        file_id = voice.get("file_id")
        user_id = message.get("from", {}).get("id")

        if not file_id:
            return

        try:
            # Download voice file
            from ..voice.download import download_voice_file
            audio_path = await download_voice_file(
                self.bot_token,
                file_id
            )

            # Transcribe
            text = await self._voice_handler.transcribe(audio_path)

            if not text:
                await self._send_message(
                    chat_id,
                    "Couldn't transcribe audio\\.",
                    use_markdown=True
                )
                return

            # Show transcription
            escaped_text = self.formatter.escape_markdown(text)
            await self._send_message(
                chat_id,
                f"_{escaped_text}_",
                use_markdown=True
            )

            # Process as regular message
            response = await self.orchestrator.process_message(
                user_id=user_id,
                chat_id=chat_id,
                text=text
            )
            await self._send_message(chat_id, response)

            # Cleanup
            if audio_path.exists():
                audio_path.unlink()

        except Exception as e:
            logger.error(f"Voice handling error: {e}")
            await self._send_message(
                chat_id,
                "Error processing voice message\\.",
                use_markdown=True
            )

    async def _send_message(
        self,
        chat_id: int,
        text: str,
        use_markdown: bool = True
    ):
        """
        Send a message to Telegram.

        Args:
            chat_id: Chat ID
            text: Message text
            use_markdown: Whether to use MarkdownV2 parsing
        """
        # Format if not already formatted
        if use_markdown and not any(
            c in text for c in ['\\', '*', '_', '`']
        ):
            text = self.formatter.escape_markdown(text)

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                payload = {
                    "chat_id": chat_id,
                    "text": text,
                    "disable_web_page_preview": True
                }

                if use_markdown:
                    payload["parse_mode"] = "MarkdownV2"

                response = await client.post(
                    f"{self.api_url}/sendMessage",
                    json=payload
                )

                if not response.is_success:
                    # Try without markdown if it fails
                    logger.warning(f"Markdown send failed, retrying plain: {response.text}")
                    payload.pop("parse_mode", None)
                    # Remove escape characters
                    payload["text"] = text.replace("\\", "")
                    await client.post(
                        f"{self.api_url}/sendMessage",
                        json=payload
                    )

            except Exception as e:
                logger.error(f"Error sending message: {e}")

    async def send_notification(self, text: str):
        """
        Send a notification to the user (used for reminders).

        Args:
            text: Notification text
        """
        if self._user_chat_id is None:
            # Try to use allowed_user_id as chat_id (works for private chats)
            chat_id = self.allowed_user_id
        else:
            chat_id = self._user_chat_id

        await self._send_message(chat_id, text, use_markdown=False)

    def get_health_status(self) -> Dict[str, Any]:
        """
        Get current health status of the polling handler.

        Returns:
            Dictionary with health metrics
        """
        now = datetime.now()
        status = {
            "running": self._running,
            "total_updates": self._total_updates_processed,
            "consecutive_errors": self._consecutive_errors,
            "current_offset": self._offset
        }

        if self._last_update_time:
            minutes_since_update = (now - self._last_update_time).total_seconds() / 60
            status["last_update"] = self._last_update_time.isoformat()
            status["minutes_since_update"] = round(minutes_since_update, 2)
            status["healthy"] = minutes_since_update < 15 and self._consecutive_errors < 3
        else:
            status["last_update"] = None
            status["minutes_since_update"] = None
            status["healthy"] = self._consecutive_errors < 3

        return status
