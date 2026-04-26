from __future__ import annotations

import csv
import io
import json
import traceback
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader

from .config import Settings
from .models import ChunkRecord, SourceRecord
from .openai_client import OpenAIService
from .text_utils import (
    COURSE_FOLDERS,
    build_dedupe_key,
    build_family_id,
    chunk_text,
    detect_doc_type,
    detect_language,
    extract_title,
    normalize_whitespace,
    relative_source_path,
    stable_hash,
)

try:
    import fitz
except ImportError:  # pragma: no cover - optional at runtime
    fitz = None


@dataclass
class ExtractedSection:
    source_path: str
    folder: str
    doc_type: str
    page: int | None
    language: str
    title: str
    section: str | None
    family_id: str
    ingest_status: str
    text: str


class DocumentIngestor:
    def __init__(self, settings: Settings, openai_service: OpenAIService | None = None) -> None:
        self.settings = settings
        self.openai_service = openai_service

    def ingest(self) -> tuple[list[ChunkRecord], list[SourceRecord], dict]:
        chunks: list[ChunkRecord] = []
        sources: list[SourceRecord] = []

        for path in self.iter_course_files():
            source_record, sections = self.ingest_path(path)
            file_chunks = self._chunk_sections(sections)
            source_record.chunk_count = len(file_chunks)
            chunks.extend(file_chunks)
            sources.append(source_record)

        summary = self._build_summary(chunks, sources)
        return chunks, sources, summary

    def iter_course_files(self) -> list[Path]:
        files: list[Path] = []
        for folder in COURSE_FOLDERS:
            folder_path = self.settings.course_root / folder
            if not folder_path.exists():
                continue
            for path in sorted(folder_path.rglob("*")):
                if not path.is_file():
                    continue
                if ".git" in path.parts or ".rag_data" in path.parts:
                    continue
                files.append(path)
        return files

    def ingest_path(self, path: Path) -> tuple[SourceRecord, list[ExtractedSection]]:
        folder = path.parts[len(self.settings.course_root.parts)] if len(path.parts) > len(self.settings.course_root.parts) else path.parent.name
        doc_type = detect_doc_type(path)
        title = extract_title(path)
        family_id = build_family_id(path)
        relative_path = relative_source_path(path, self.settings.course_root)

        if doc_type == "zip":
            return (
                SourceRecord(
                    source_path=relative_path,
                    folder=folder,
                    doc_type=doc_type,
                    title=title,
                    language="en",
                    family_id=family_id,
                    ingest_status="skipped",
                    error="ZIP files are intentionally skipped to avoid duplicate content.",
                ),
                [],
            )

        try:
            if doc_type == "pdf":
                return self._ingest_pdf(path, relative_path, folder, title, family_id)
            if doc_type == "image":
                return self._ingest_image(path, relative_path, folder, title, family_id)
            if doc_type == "svg":
                return self._ingest_svg(path, relative_path, folder, title, family_id)
            if doc_type in {"markdown", "text", "csv"}:
                return self._ingest_text_like(path, relative_path, folder, title, family_id, doc_type)
        except Exception as exc:  # pragma: no cover - defensive
            return (
                SourceRecord(
                    source_path=relative_path,
                    folder=folder,
                    doc_type=doc_type,
                    title=title,
                    language="en",
                    family_id=family_id,
                    ingest_status="error",
                    error=f"{exc.__class__.__name__}: {exc}",
                ),
                [],
            )

        return (
            SourceRecord(
                source_path=relative_path,
                folder=folder,
                doc_type=doc_type,
                title=title,
                language="en",
                family_id=family_id,
                ingest_status="skipped",
                error=f"Unsupported file type: {path.suffix}",
            ),
            [],
        )

    def _ingest_pdf(
        self,
        path: Path,
        relative_path: str,
        folder: str,
        title: str,
        family_id: str,
    ) -> tuple[SourceRecord, list[ExtractedSection]]:
        try:
            reader = PdfReader(str(path))
            if reader.is_encrypted:
                reader.decrypt("")
        except Exception as exc:
            return (
                SourceRecord(
                    source_path=relative_path,
                    folder=folder,
                    doc_type="pdf",
                    title=title,
                    language="en",
                    family_id=family_id,
                    ingest_status="error",
                    error=f"Failed to open PDF: {exc}",
                ),
                [],
            )

        sections: list[ExtractedSection] = []
        indexed_pages = 0
        ocr_pages = 0
        skipped_pages = 0

        for page_number, page in enumerate(reader.pages, start=1):
            text = normalize_whitespace(page.extract_text() or "")
            if text:
                language = detect_language(text, path)
                sections.append(
                    ExtractedSection(
                        source_path=relative_path,
                        folder=folder,
                        doc_type="pdf",
                        page=page_number,
                        language=language,
                        title=title,
                        section=f"page {page_number}",
                        family_id=family_id,
                        ingest_status="ok",
                        text=text,
                    )
                )
                indexed_pages += 1
                continue

            ocr_text = self._ocr_pdf_page(path, page_number)
            if ocr_text:
                language = detect_language(ocr_text, path)
                sections.append(
                    ExtractedSection(
                        source_path=relative_path,
                        folder=folder,
                        doc_type="pdf",
                        page=page_number,
                        language=language,
                        title=title,
                        section=f"page {page_number}",
                        family_id=family_id,
                        ingest_status="ocr",
                        text=normalize_whitespace(ocr_text),
                    )
                )
                indexed_pages += 1
                ocr_pages += 1
            else:
                skipped_pages += 1

        if indexed_pages == 0 and skipped_pages == len(reader.pages):
            status = "skipped"
        elif ocr_pages > 0:
            status = "ocr"
        else:
            status = "ok"

        language = sections[0].language if sections else "en"
        return (
            SourceRecord(
                source_path=relative_path,
                folder=folder,
                doc_type="pdf",
                title=title,
                language=language,
                family_id=family_id,
                ingest_status=status,
                page_count=len(reader.pages),
                indexed_pages=indexed_pages,
                ocr_pages=ocr_pages,
                skipped_pages=skipped_pages,
            ),
            sections,
        )

    def _ingest_text_like(
        self,
        path: Path,
        relative_path: str,
        folder: str,
        title: str,
        family_id: str,
        doc_type: str,
    ) -> tuple[SourceRecord, list[ExtractedSection]]:
        if doc_type == "csv":
            text = self._csv_to_text(path)
        else:
            text = path.read_text(encoding="utf-8", errors="ignore")
        text = normalize_whitespace(text)
        language = detect_language(text, path)

        section = ExtractedSection(
            source_path=relative_path,
            folder=folder,
            doc_type=doc_type,
            page=None,
            language=language,
            title=title,
            section="document",
            family_id=family_id,
            ingest_status="ok",
            text=text,
        )
        return (
            SourceRecord(
                source_path=relative_path,
                folder=folder,
                doc_type=doc_type,
                title=title,
                language=language,
                family_id=family_id,
                ingest_status="ok",
                page_count=1,
                indexed_pages=1,
            ),
            [section],
        )

    def _ingest_svg(
        self,
        path: Path,
        relative_path: str,
        folder: str,
        title: str,
        family_id: str,
    ) -> tuple[SourceRecord, list[ExtractedSection]]:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        try:
            root = ET.fromstring(raw)
            svg_text = []
            for element in root.iter():
                tag = element.tag.split("}")[-1]
                if tag in {"title", "desc", "text"} and element.text:
                    svg_text.append(element.text.strip())
            text = "\n".join(line for line in svg_text if line)
        except ET.ParseError:
            text = raw

        text = normalize_whitespace(f"{title}\n{text}")
        language = detect_language(text, path)
        section = ExtractedSection(
            source_path=relative_path,
            folder=folder,
            doc_type="svg",
            page=None,
            language=language,
            title=title,
            section="svg-text",
            family_id=family_id,
            ingest_status="ok",
            text=text,
        )
        return (
            SourceRecord(
                source_path=relative_path,
                folder=folder,
                doc_type="svg",
                title=title,
                language=language,
                family_id=family_id,
                ingest_status="ok",
                page_count=1,
                indexed_pages=1,
            ),
            [section],
        )

    def _ingest_image(
        self,
        path: Path,
        relative_path: str,
        folder: str,
        title: str,
        family_id: str,
    ) -> tuple[SourceRecord, list[ExtractedSection]]:
        image_bytes = path.read_bytes()
        mime_type = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
        }.get(path.suffix.lower(), "image/jpeg")

        ocr_text = ""
        error = None
        if self.openai_service and self.openai_service.is_available():
            try:
                ocr_text = self.openai_service.ocr_image_bytes(image_bytes, mime_type, relative_path)
            except Exception as exc:  # pragma: no cover - network and API dependent
                error = f"OCR failed: {exc}"
        else:
            error = "OPENAI_API_KEY is not configured for image OCR."

        if not normalize_whitespace(ocr_text):
            return (
                SourceRecord(
                    source_path=relative_path,
                    folder=folder,
                    doc_type="image",
                    title=title,
                    language="en",
                    family_id=family_id,
                    ingest_status="skipped",
                    skipped_pages=1,
                    error=error,
                ),
                [],
            )

        language = detect_language(ocr_text, path)
        section = ExtractedSection(
            source_path=relative_path,
            folder=folder,
            doc_type="image",
            page=1,
            language=language,
            title=title,
            section="image-ocr",
            family_id=family_id,
            ingest_status="ocr",
            text=normalize_whitespace(ocr_text),
        )
        return (
            SourceRecord(
                source_path=relative_path,
                folder=folder,
                doc_type="image",
                title=title,
                language=language,
                family_id=family_id,
                ingest_status="ocr",
                page_count=1,
                indexed_pages=1,
                ocr_pages=1,
            ),
            [section],
        )

    def _csv_to_text(self, path: Path) -> str:
        rows: list[str] = []
        with path.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
            reader = csv.reader(handle)
            for row in reader:
                rows.append(" | ".join(cell.strip() for cell in row))
        return "\n".join(rows)

    def _ocr_pdf_page(self, path: Path, page_number: int) -> str:
        if fitz is None or not self.openai_service or not self.openai_service.is_available():
            return ""

        document = fitz.open(path)
        try:
            page = document.load_page(page_number - 1)
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            png_bytes = pixmap.tobytes("png")
            return self.openai_service.ocr_image_bytes(
                png_bytes,
                "image/png",
                f"{relative_source_path(path, self.settings.course_root)}#page={page_number}",
            )
        except Exception:  # pragma: no cover - optional rendering path
            return ""
        finally:
            document.close()

    def _chunk_sections(self, sections: list[ExtractedSection]) -> list[ChunkRecord]:
        chunk_records: list[ChunkRecord] = []
        for section in sections:
            body_chunks = chunk_text(
                section.text,
                chunk_size=self.settings.chunk_size,
                overlap=self.settings.chunk_overlap,
            )
            for chunk_index, body in enumerate(body_chunks):
                header_lines = [
                    f"folder: {section.folder}",
                    f"title: {section.title}",
                    f"source_path: {section.source_path}",
                ]
                if section.page is not None:
                    header_lines.append(f"page: {section.page}")
                if section.section:
                    header_lines.append(f"section: {section.section}")
                header_lines.append(f"language: {section.language}")
                text = "\n".join(header_lines) + "\n\n" + body
                chunk_id = stable_hash(
                    f"{section.source_path}|{section.page}|{section.section}|{chunk_index}|{body}",
                    length=16,
                )
                chunk_records.append(
                    ChunkRecord(
                        chunk_id=chunk_id,
                        source_path=section.source_path,
                        folder=section.folder,
                        doc_type=section.doc_type,
                        page=section.page,
                        language=section.language,
                        title=section.title,
                        section=section.section,
                        family_id=section.family_id,
                        ingest_status=section.ingest_status,
                        dedupe_key=build_dedupe_key(section.family_id, section.page, body),
                        chunk_index=chunk_index,
                        text=text,
                        chunk_text=body,
                        char_count=len(body),
                    )
                )
        return chunk_records

    def _build_summary(self, chunks: list[ChunkRecord], sources: list[SourceRecord]) -> dict:
        status_counts: dict[str, int] = {}
        for source in sources:
            status_counts[source.ingest_status] = status_counts.get(source.ingest_status, 0) + 1

        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "course_root": str(self.settings.course_root),
            "rag_data_dir": str(self.settings.rag_data_dir),
            "chunk_count": len(chunks),
            "source_count": len(sources),
            "status_counts": status_counts,
            "folders": sorted({source.folder for source in sources}),
            "doc_types": sorted({source.doc_type for source in sources}),
        }
