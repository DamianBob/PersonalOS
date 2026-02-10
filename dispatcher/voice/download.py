"""
Voice File Download

Downloads voice notes from Telegram for transcription.
"""

import httpx
import tempfile
from pathlib import Path


async def download_voice_file(
    bot_token: str,
    file_id: str,
    output_dir: Path = None
) -> Path:
    """
    Download a voice file from Telegram.

    Args:
        bot_token: Telegram bot token
        file_id: Telegram file ID
        output_dir: Directory to save file (defaults to temp)

    Returns:
        Path to downloaded file

    Raises:
        Exception: If download fails
    """
    api_url = f"https://api.telegram.org/bot{bot_token}"

    async with httpx.AsyncClient(timeout=60) as client:
        # Get file path from Telegram
        response = await client.get(
            f"{api_url}/getFile",
            params={"file_id": file_id}
        )
        response.raise_for_status()
        data = response.json()

        if not data.get("ok"):
            raise Exception(f"Failed to get file info: {data}")

        file_path = data["result"]["file_path"]

        # Download the file
        download_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path}"
        response = await client.get(download_url)
        response.raise_for_status()

        # Save to file
        if output_dir is None:
            output_dir = Path(tempfile.gettempdir())

        # Determine extension from file path
        ext = Path(file_path).suffix or ".ogg"
        output_path = output_dir / f"voice_{file_id}{ext}"

        output_path.write_bytes(response.content)

        return output_path


async def cleanup_voice_file(file_path: Path):
    """
    Clean up a downloaded voice file.

    Args:
        file_path: Path to file to delete
    """
    try:
        if file_path.exists():
            file_path.unlink()
    except Exception:
        pass
