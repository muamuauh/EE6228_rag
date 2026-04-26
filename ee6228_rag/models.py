from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class SourceRecord:
    source_path: str
    folder: str
    doc_type: str
    title: str
    language: str
    family_id: str
    ingest_status: str
    page_count: int = 0
    indexed_pages: int = 0
    ocr_pages: int = 0
    skipped_pages: int = 0
    chunk_count: int = 0
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ChunkRecord:
    chunk_id: str
    source_path: str
    folder: str
    doc_type: str
    page: int | None
    language: str
    title: str
    section: str | None
    family_id: str
    ingest_status: str
    dedupe_key: str
    chunk_index: int
    text: str
    chunk_text: str
    char_count: int

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SearchHit:
    score: float
    chunk_id: str
    source_path: str
    folder: str
    doc_type: str
    page: int | None
    language: str
    title: str
    section: str | None
    family_id: str
    snippet: str
    chunk_text: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class AnswerResult:
    answer: str
    sources: list[SearchHit]
    insufficient_evidence: bool = False

    def to_dict(self) -> dict:
        return {
            "answer": self.answer,
            "insufficient_evidence": self.insufficient_evidence,
            "sources": [source.to_dict() for source in self.sources],
        }
