"""
Dispatcher Entry Point

Main entry point for the personal assistant dispatcher.
Runs the Telegram polling loop.
"""

import asyncio
import logging
import signal
from typing import Optional

from .config import get_config, Config
from .core.orchestrator import Orchestrator
from .tools.commands_generator import update_commands_on_startup


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Dispatcher:
    """
    Main dispatcher application.

    Coordinates all components and runs the Telegram polling loop.
    """

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the dispatcher.

        Args:
            config: Optional config override
        """
        self.config = config or get_config()
        self.orchestrator: Optional[Orchestrator] = None
        self._running = False
        self._telegram_handler = None

    async def _send_reminder_notification(self, message: str, reminder_id: str):
        """
        Send a reminder notification via Telegram.

        Args:
            message: The reminder message
            reminder_id: The reminder ID
        """
        if self._telegram_handler:
            notification = f"Reminder: {message}"
            await self._telegram_handler.send_notification(notification)
            logger.info(f"Sent reminder notification: {reminder_id}")

    async def start(self):
        """Start the dispatcher."""
        logger.info("Starting dispatcher...")

        # Import Telegram handler early to use in callback
        from .telegram.handler import TelegramHandler

        # Initialize orchestrator with reminder callback
        self.orchestrator = Orchestrator(
            self.config,
            notification_callback=self._send_reminder_notification
        )

        # Initialize async components (RAG, scheduler)
        await self.orchestrator.initialize()

        # Health check
        is_healthy, status = await self.orchestrator.health_check()
        logger.info(f"Health check:\n{status}")

        if not is_healthy:
            logger.warning("Some components are not healthy, but continuing...")

        # Generate commands reference
        try:
            cmd_path = await update_commands_on_startup(self.orchestrator)
            logger.info(f"Generated commands reference: {cmd_path}")
        except Exception as e:
            logger.warning(f"Failed to generate commands reference: {e}")

        # Initialize Telegram handler
        self._telegram_handler = TelegramHandler(
            bot_token=self.config.telegram.bot_token,
            allowed_user_id=self.config.telegram.user_id,
            orchestrator=self.orchestrator
        )

        # Start polling
        self._running = True
        logger.info("Dispatcher started. Waiting for messages...")

        await self._telegram_handler.start_polling()

    async def stop(self):
        """Stop the dispatcher gracefully."""
        logger.info("Stopping dispatcher...")
        self._running = False

        if self._telegram_handler:
            await self._telegram_handler.stop()

        if self.orchestrator:
            self.orchestrator.shutdown()

        logger.info("Dispatcher stopped.")


async def main():
    """Main entry point."""
    dispatcher = Dispatcher()

    # Setup signal handlers for graceful shutdown
    loop = asyncio.get_event_loop()

    def signal_handler():
        logger.info("Received shutdown signal")
        asyncio.create_task(dispatcher.stop())

    # Register signal handlers (Unix-style, may not work on Windows)
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, signal_handler)
    except NotImplementedError:
        # Windows doesn't support add_signal_handler
        pass

    try:
        await dispatcher.start()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}")
        raise
    finally:
        await dispatcher.stop()


def run():
    """Synchronous entry point."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
