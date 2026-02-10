"""
Configuration Management

Loads environment variables and defines paths/constants for the dispatcher.
"""

import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class TelegramConfig:
    """Telegram bot configuration."""
    bot_token: str
    user_id: int


@dataclass
class OllamaConfig:
    """Ollama LLM configuration."""
    base_url: str
    model: str
    timeout: int = 120


@dataclass
class WhisperConfig:
    """Whisper transcription configuration."""
    model: str
    device: str
    compute_type: str


@dataclass
class VaultConfig:
    """Obsidian vault configuration."""
    path: Path
    daily_folder: str = "Daily"
    conversations_folder: str = "Conversations"
    entities_folder: str = "Entities"
    learnings_folder: str = "Learnings"
    pending_folder: str = "Pending"
    templates_folder: str = "Templates"
    system_folder: str = "System"


@dataclass
class RAGConfig:
    """RAG / Vector search configuration."""
    chroma_path: Path
    embedding_model: str = "nomic-embed-text"
    chunk_size: int = 500
    chunk_overlap: int = 50
    embedding_dimensions: int = 768


@dataclass
class SchedulerConfig:
    """APScheduler configuration for reminders."""
    db_path: Path
    timezone: str = "UTC"


@dataclass
class GoogleConfig:
    """Google API configuration."""
    credentials_path: Path
    token_path: Path
    calendar_id: str = "primary"


@dataclass
class Config:
    """Main configuration container."""
    telegram: TelegramConfig
    ollama: OllamaConfig
    whisper: WhisperConfig
    vault: VaultConfig
    rag: RAGConfig
    scheduler: SchedulerConfig
    google: GoogleConfig
    project_root: Path
    directives_path: Path
    skills_path: Path
    execution_path: Path
    data_path: Path
    discovery_cache_ttl: int = 60


def load_config() -> Config:
    """
    Load configuration from environment variables.

    Returns:
        Config object with all settings

    Raises:
        ValueError: If required environment variables are missing
    """
    # Validate required env vars
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

    user_id_str = os.getenv("TELEGRAM_USER_ID")
    if not user_id_str:
        raise ValueError("TELEGRAM_USER_ID environment variable is required")

    try:
        user_id = int(user_id_str)
    except ValueError:
        raise ValueError("TELEGRAM_USER_ID must be a valid integer")

    # Determine project root (parent of dispatcher folder)
    project_root = Path(__file__).parent.parent.resolve()

    # Create paths inside dispatcher
    dispatcher_path = project_root / "dispatcher"
    vault_path = dispatcher_path / "vault"
    data_path = dispatcher_path / "data"

    return Config(
        telegram=TelegramConfig(
            bot_token=bot_token,
            user_id=user_id,
        ),
        ollama=OllamaConfig(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.getenv("QWEN_MODEL", "qwen3:30b-a3b-q4_K_M"),
            timeout=int(os.getenv("OLLAMA_TIMEOUT", "120")),
        ),
        whisper=WhisperConfig(
            model=os.getenv("WHISPER_MODEL", "base.en"),
            device=os.getenv("WHISPER_DEVICE", "cuda"),
            compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "float16"),
        ),
        vault=VaultConfig(
            path=vault_path,
        ),
        rag=RAGConfig(
            chroma_path=data_path / "chroma",
            embedding_model=os.getenv("EMBEDDING_MODEL", "nomic-embed-text"),
            chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "50")),
        ),
        scheduler=SchedulerConfig(
            db_path=data_path / "scheduler.db",
            timezone=os.getenv("SCHEDULER_TIMEZONE", "UTC"),
        ),
        google=GoogleConfig(
            credentials_path=project_root / "credentials.json",
            token_path=project_root / "token.json",
            calendar_id=os.getenv("GOOGLE_CALENDAR_ID", "primary"),
        ),
        project_root=project_root,
        directives_path=project_root / "directives",
        skills_path=project_root / ".claude" / "skills",
        execution_path=project_root / "execution",
        data_path=data_path,
        discovery_cache_ttl=int(os.getenv("DISCOVERY_CACHE_TTL", "60")),
    )


# Singleton config instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the singleton config instance."""
    global _config
    if _config is None:
        _config = load_config()
    return _config
