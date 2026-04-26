from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from .config import Settings, load_settings
from .indexer import KnowledgeBaseBuilder
from .retrieval import KnowledgeBase
from .storage import load_sources, load_summary


def create_app(settings: Settings | None = None) -> Flask:
    settings = settings or load_settings()
    app = Flask(__name__, template_folder="templates")
    app.config["RAG_SETTINGS"] = settings

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            settings=settings,
            summary=load_summary(settings.rag_data_dir),
            sources=load_sources(settings.rag_data_dir),
        )

    @app.get("/api/sources")
    def api_sources():
        return jsonify(
            {
                "summary": load_summary(settings.rag_data_dir),
                "sources": [source.to_dict() for source in load_sources(settings.rag_data_dir)],
            }
        )

    @app.post("/api/reindex")
    def api_reindex():
        try:
            summary = KnowledgeBaseBuilder(settings).build()
            return jsonify({"ok": True, "summary": summary})
        except Exception as exc:
            return jsonify({"ok": False, "error": str(exc)}), 500

    @app.post("/api/search")
    def api_search():
        payload = request.get_json(silent=True) or {}
        query = (payload.get("query") or "").strip()
        top_k = _clean_top_k(payload.get("top_k"), settings.default_top_k)
        filters = _extract_filters(payload)

        kb = KnowledgeBase(settings)
        results = kb.search(query, top_k=top_k, filters=filters)
        return jsonify({"results": [item.to_dict() for item in results], "summary": kb.summary})

    @app.post("/api/ask")
    def api_ask():
        payload = request.get_json(silent=True) or {}
        question = (payload.get("question") or "").strip()
        top_k = _clean_top_k(payload.get("top_k"), settings.default_top_k)
        filters = _extract_filters(payload)

        kb = KnowledgeBase(settings)
        result = kb.ask(question, top_k=top_k, filters=filters)
        return jsonify(result.to_dict())

    return app


def _extract_filters(payload: dict) -> dict:
    filters = {}
    folder = payload.get("folder")
    doc_type = payload.get("doc_type")
    if folder:
        filters["folder"] = folder
    if doc_type:
        filters["doc_type"] = doc_type
    return filters


def _clean_top_k(value: object, default: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(1, min(parsed, 20))
