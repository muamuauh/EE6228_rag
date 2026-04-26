from __future__ import annotations

from dataclasses import replace

import numpy as np

from .config import Settings
from .models import AnswerResult, ChunkRecord, SearchHit
from .openai_client import OpenAIService
from .storage import load_chunks, load_embeddings, load_sources, load_summary
from .text_utils import summarize_text, tokenize_for_keyword_match


class KnowledgeBase:
    def __init__(self, settings: Settings, openai_service: OpenAIService | None = None) -> None:
        self.settings = settings
        self.openai_service = openai_service or OpenAIService(settings)
        self.chunks = load_chunks(settings.rag_data_dir)
        self.embeddings = load_embeddings(settings.rag_data_dir)
        self.sources = load_sources(settings.rag_data_dir)
        self.summary = load_summary(settings.rag_data_dir)

    def is_ready(self) -> bool:
        return bool(self.chunks)

    def search(self, query: str, top_k: int | None = None, filters: dict | None = None) -> list[SearchHit]:
        cleaned_query = query.strip()
        if not cleaned_query or not self.chunks:
            return []

        filters = filters or {}
        candidate_indices = [index for index, chunk in enumerate(self.chunks) if self._matches_filters(chunk, filters)]
        if not candidate_indices:
            return []

        lexical_scores = self._keyword_scores(cleaned_query, candidate_indices)
        semantic_scores = np.zeros(len(candidate_indices), dtype=np.float32)
        if self.embeddings is not None and self.openai_service.is_available():
            query_vector = np.asarray(self.openai_service.embed_texts([cleaned_query])[0], dtype=np.float32)
            norm = np.linalg.norm(query_vector)
            if norm != 0:
                query_vector = query_vector / norm
                semantic_scores = self.embeddings[candidate_indices] @ query_vector

        combined = semantic_scores * 0.85 + lexical_scores * 0.15
        scored = sorted(
            zip(candidate_indices, combined, strict=False),
            key=lambda item: float(item[1]),
            reverse=True,
        )
        return self._diversify_hits(scored, top_k or self.settings.default_top_k)

    def ask(self, question: str, top_k: int | None = None, filters: dict | None = None) -> AnswerResult:
        hits = self.search(question, top_k=top_k, filters=filters)
        if not hits:
            return AnswerResult(
                answer="资料中未找到足够依据来回答这个问题。",
                sources=[],
                insufficient_evidence=True,
            )

        insufficient = hits[0].score < 0.12
        if insufficient or not self.openai_service.is_available():
            return AnswerResult(
                answer="资料中未找到足够依据来给出可靠回答。" if insufficient else self._fallback_answer(hits),
                sources=hits,
                insufficient_evidence=insufficient,
            )

        context_blocks = []
        for index, hit in enumerate(hits, start=1):
            location = f"page {hit.page}" if hit.page is not None else "document"
            context_blocks.append(
                f"[S{index}] {hit.source_path} ({location}, {hit.language})\n{hit.chunk_text}"
            )

        answer = self.openai_service.answer_question(question, context_blocks)
        return AnswerResult(answer=answer, sources=hits, insufficient_evidence=False)

    def _fallback_answer(self, hits: list[SearchHit]) -> str:
        lead = hits[0]
        return f"已找到最相关资料片段：{lead.snippet}\n\n资料来源请见下方列表。"

    def _matches_filters(self, chunk: ChunkRecord, filters: dict) -> bool:
        folder = filters.get("folder")
        doc_type = filters.get("doc_type")
        if folder and chunk.folder != folder:
            return False
        if doc_type and chunk.doc_type != doc_type:
            return False
        return True

    def _keyword_scores(self, query: str, candidate_indices: list[int]) -> np.ndarray:
        query_tokens = tokenize_for_keyword_match(query)
        scores = np.zeros(len(candidate_indices), dtype=np.float32)
        if not query_tokens:
            return scores

        lowered_query = query.lower()
        for offset, candidate_index in enumerate(candidate_indices):
            haystack = self.chunks[candidate_index].text.lower()
            chunk_tokens = tokenize_for_keyword_match(haystack)
            overlap = len(query_tokens & chunk_tokens) / len(query_tokens)
            substring_bonus = 0.2 if lowered_query in haystack else 0.0
            scores[offset] = min(overlap + substring_bonus, 1.0)
        return scores

    def _diversify_hits(self, scored: list[tuple[int, float]], top_k: int) -> list[SearchHit]:
        results: list[SearchHit] = []
        family_counts: dict[str, int] = {}
        dedupe_keys: set[str] = set()

        for candidate_index, score in scored:
            chunk = self.chunks[candidate_index]
            if chunk.dedupe_key in dedupe_keys:
                continue
            if family_counts.get(chunk.family_id, 0) >= 2:
                continue

            dedupe_keys.add(chunk.dedupe_key)
            family_counts[chunk.family_id] = family_counts.get(chunk.family_id, 0) + 1
            results.append(
                SearchHit(
                    score=float(score),
                    chunk_id=chunk.chunk_id,
                    source_path=chunk.source_path,
                    folder=chunk.folder,
                    doc_type=chunk.doc_type,
                    page=chunk.page,
                    language=chunk.language,
                    title=chunk.title,
                    section=chunk.section,
                    family_id=chunk.family_id,
                    snippet=summarize_text(chunk.chunk_text),
                    chunk_text=chunk.chunk_text,
                )
            )
            if len(results) >= top_k:
                break
        return results
