from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional at runtime
    load_dotenv = None


@dataclass(frozen=True)
class Settings:
    course_root: Path
    rag_data_dir: Path
    openai_api_key: str | None
    openai_chat_model: str
    openai_embed_model: str
    openai_vision_model: str
    chunk_size: int = 1000
    chunk_overlap: int = 160
    default_top_k: int = 6
    host: str = "127.0.0.1"
    port: int = 5050


def load_settings(course_root: str | Path | None = None) -> Settings:
    if load_dotenv is not None:
        load_dotenv()

    root = Path(course_root or os.getenv("COURSE_ROOT") or Path.cwd()).resolve()
    data_dir = Path(os.getenv("RAG_DATA_DIR") or root / ".rag_data").resolve()

    chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
    embed_model = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
    vision_model = os.getenv("OPENAI_VISION_MODEL", chat_model)

    return Settings(
        course_root=root,
        rag_data_dir=data_dir,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_chat_model=chat_model,
        openai_embed_model=embed_model,
        openai_vision_model=vision_model,
        chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "1000")),
        chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "160")),
        default_top_k=int(os.getenv("RAG_TOP_K", "6")),
        host=os.getenv("RAG_HOST", "127.0.0.1"),
        port=int(os.getenv("RAG_PORT", "5050")),
    )
