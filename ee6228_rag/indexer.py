from __future__ import annotations

import numpy as np

from .config import Settings
from .ingest import DocumentIngestor
from .openai_client import OpenAIService
from .storage import save_index


class KnowledgeBaseBuilder:
    def __init__(self, settings: Settings, openai_service: OpenAIService | None = None) -> None:
        self.settings = settings
        self.openai_service = openai_service or OpenAIService(settings)

    def build(self) -> dict:
        ingestor = DocumentIngestor(self.settings, openai_service=self.openai_service)
        chunks, sources, summary = ingestor.ingest()

        if not chunks:
            save_index(self.settings.rag_data_dir, chunks, None, sources, summary)
            return summary

        if not self.openai_service.is_available():
            raise RuntimeError("OPENAI_API_KEY is required to build embeddings for the knowledge base.")

        vectors = np.asarray(self.openai_service.embed_texts([chunk.text for chunk in chunks]), dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        normalized = vectors / norms

        save_index(self.settings.rag_data_dir, chunks, normalized, sources, summary)
        return summary
