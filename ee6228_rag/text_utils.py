from __future__ import annotations

import hashlib
import re
from pathlib import Path

COURSE_FOLDERS = ("slides", "exercise", "exam", "quiz", "project")

TRANSLATION_SUFFIX_RE = re.compile(
    r"(?i)([-_](zh-cn|zh|cn))?([-_](dual|mono))?[-_]?doclingo\.ai$"
)


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def contains_cjk(text: str) -> bool:
    return any("\u4e00" <= char <= "\u9fff" for char in text)


def detect_language(text: str, path: Path) -> str:
    lower_name = path.name.lower()
    if "zh-cn" in lower_name or "doclingo" in lower_name:
        return "zh"
    if contains_cjk(text):
        return "zh"
    return "en"


def detect_doc_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".md":
        return "markdown"
    if suffix == ".txt":
        return "text"
    if suffix == ".csv":
        return "csv"
    if suffix == ".svg":
        return "svg"
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        return "image"
    if suffix == ".zip":
        return "zip"
    return suffix.lstrip(".") or "unknown"


def extract_title(path: Path) -> str:
    return path.stem.replace("_", " ").strip()


def build_family_id(path: Path) -> str:
    stem = TRANSLATION_SUFFIX_RE.sub("", path.stem)
    stem = re.sub(r"(?i)[-_]zh[-_]?cn$", "", stem)
    stem = re.sub(r"\s+", " ", stem.replace("_", " ")).strip().lower()
    return stable_hash(stem, length=16)


def stable_hash(value: str, length: int = 12) -> str:
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:length]


def relative_source_path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def build_dedupe_key(family_id: str, page: int | None, text: str) -> str:
    normalized = normalize_whitespace(text)
    return f"{family_id}:{page or 0}:{stable_hash(normalized[:1000], length=20)}"


def summarize_text(text: str, limit: int = 280) -> str:
    single_line = normalize_whitespace(text).replace("\n", " ")
    if len(single_line) <= limit:
        return single_line
    return f"{single_line[: limit - 3].rstrip()}..."


def _split_point(text: str, start: int, ideal_end: int, hard_end: int) -> int:
    window = text[start:hard_end]
    if len(window) <= ideal_end - start:
        return start + len(window)

    preferred_chars = "\n。！？.!?;；:"
    candidates: list[int] = []
    for marker in preferred_chars:
        index = text.rfind(marker, ideal_end - 80, hard_end)
        if index != -1:
            candidates.append(index + 1)
    if candidates:
        return max(candidates)
    return hard_end


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return []

    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    length = len(cleaned)
    while start < length:
        ideal_end = min(start + chunk_size, length)
        hard_end = min(start + chunk_size + 120, length)
        end = _split_point(cleaned, start, ideal_end, hard_end)
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= length:
            break
        start = max(0, end - overlap)
    return chunks


def tokenize_for_keyword_match(text: str) -> set[str]:
    lowered = text.lower()
    latin_tokens = set(re.findall(r"[a-z0-9_+-]{2,}", lowered))
    cjk_text = "".join(char for char in lowered if "\u4e00" <= char <= "\u9fff")
    cjk_tokens = {cjk_text[index : index + 2] for index in range(len(cjk_text) - 1)}
    return {token for token in latin_tokens | cjk_tokens if token}
