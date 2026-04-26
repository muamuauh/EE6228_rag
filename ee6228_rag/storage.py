from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .models import ChunkRecord, SourceRecord

CHUNKS_FILE = "chunks.jsonl"
EMBEDDINGS_FILE = "embeddings.npy"
SOURCES_FILE = "sources.json"
SUMMARY_FILE = "summary.json"


def ensure_data_dir(data_dir: Path) -> Path:
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def save_index(
    data_dir: Path,
    chunks: list[ChunkRecord],
    embeddings: np.ndarray | None,
    sources: list[SourceRecord],
    summary: dict,
) -> None:
    ensure_data_dir(data_dir)

    chunks_path = data_dir / CHUNKS_FILE
    with chunks_path.open("w", encoding="utf-8") as handle:
        for chunk in chunks:
            handle.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")

    if embeddings is not None:
        np.save(data_dir / EMBEDDINGS_FILE, embeddings)

    with (data_dir / SOURCES_FILE).open("w", encoding="utf-8") as handle:
        json.dump([source.to_dict() for source in sources], handle, ensure_ascii=False, indent=2)

    with (data_dir / SUMMARY_FILE).open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)


def load_chunks(data_dir: Path) -> list[ChunkRecord]:
    path = data_dir / CHUNKS_FILE
    if not path.exists():
        return []
    chunks: list[ChunkRecord] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                chunks.append(ChunkRecord(**json.loads(line)))
    return chunks


def load_embeddings(data_dir: Path) -> np.ndarray | None:
    path = data_dir / EMBEDDINGS_FILE
    if not path.exists():
        return None
    return np.load(path)


def load_sources(data_dir: Path) -> list[SourceRecord]:
    path = data_dir / SOURCES_FILE
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [SourceRecord(**item) for item in payload]


def load_summary(data_dir: Path) -> dict:
    path = data_dir / SUMMARY_FILE
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))
