"""
Telegram Personal Agent - Modal Application

Entry point for the Modal serverless application.
Handles Telegram webhooks and executes workflows.
"""

import modal
import os
import sys
from typing import Dict, Any

# Define the Modal app
app = modal.App("telegram-personal-agent")

# Build the image with all dependencies and code
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "fastapi",  # Required for web endpoints
        "anthropic",
        "httpx",
        "pyyaml",
        "apify-client",
        "gspread",
        "google-auth",
        "python-dotenv"
    )
    .add_local_dir("../../directives", "/app/directives")
    .add_local_dir("..", "/app/execution")
    .add_local_dir(".", "/app/execution/telegram_agent")
)

# Secrets
secrets = modal.Secret.from_name("telegram-agent-secrets")


@app.function(
    image=image,
    secrets=[secrets],
    timeout=900,  # 15 min max for long workflows
)
@modal.web_endpoint(method="POST")
async def webhook(request_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main Telegram webhook endpoint.
    Receives updates from Telegram and processes them.

    Args:
        request_dict: Telegram update object

    Returns:
        Response dict ({"ok": True})
    """
    # Add /app to Python path so imports work
    sys.path.insert(0, "/app/execution/telegram_agent")

    from webhook_handler import WebhookHandler

    handler = WebhookHandler(
        allowed_user_id=int(os.environ["TELEGRAM_USER_ID"]),
        bot_token=os.environ["TELEGRAM_BOT_TOKEN"],
        project_root="/app"
    )

    return await handler.handle(request_dict)


@app.function(image=image, secrets=[secrets])
@modal.web_endpoint(method="GET")
async def health() -> Dict[str, Any]:
    """
    Health check endpoint.

    Returns:
        Status and available tools count
    """
    sys.path.insert(0, "/app/execution/telegram_agent")

    from tool_discovery import ToolDiscovery

    discovery = ToolDiscovery("/app/directives")
    tools = discovery.discover_tools()

    return {
        "status": "healthy",
        "tools_available": len(tools),
        "tool_ids": list(tools.keys())
    }


@app.local_entrypoint()
def setup():
    """
    CLI entrypoint for setup tasks.
    Run: modal run telegram_agent/main.py

    Registers the webhook with Telegram.
    """
    import httpx

    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not set in environment")
        print("   Set it in .env or export it before running")
        return

    # Get the webhook URL from Modal
    webhook_url = webhook.web_url
    print(f"📡 Webhook URL: {webhook_url}")

    # Register webhook with Telegram
    print("\n🔄 Registering webhook with Telegram...")
    response = httpx.post(
        f"https://api.telegram.org/bot{bot_token}/setWebhook",
        json={
            "url": webhook_url,
            "allowed_updates": ["message"],
            "drop_pending_updates": True
        },
        timeout=10.0
    )

    result = response.json()
    if result.get("ok"):
        print("✅ Webhook registered successfully!")
        print(f"\n🤖 Your bot is ready! Message it on Telegram to test.")
    else:
        print(f"❌ Failed to register webhook: {result}")


@app.local_entrypoint()
def unset_webhook():
    """
    Remove the webhook (useful for local testing).
    Run: modal run telegram_agent/main.py::unset_webhook
    """
    import httpx

    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not set")
        return

    print("🔄 Removing webhook...")
    response = httpx.post(
        f"https://api.telegram.org/bot{bot_token}/deleteWebhook",
        json={"drop_pending_updates": True},
        timeout=10.0
    )

    result = response.json()
    if result.get("ok"):
        print("✅ Webhook removed successfully!")
    else:
        print(f"❌ Failed to remove webhook: {result}")
