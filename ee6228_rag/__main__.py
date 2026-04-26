from __future__ import annotations

import argparse
import json

from .config import load_settings
from .indexer import KnowledgeBaseBuilder
from .retrieval import KnowledgeBase
from .serve import create_app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="EE6228 personal RAG knowledge base")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest", help="Build or refresh the local knowledge base index")
    ingest_parser.add_argument("--course-root", default=None, help="Override COURSE_ROOT")

    serve_parser = subparsers.add_parser("serve", help="Run the local Flask web assistant")
    serve_parser.add_argument("--course-root", default=None, help="Override COURSE_ROOT")
    serve_parser.add_argument("--host", default=None, help="Override host")
    serve_parser.add_argument("--port", type=int, default=None, help="Override port")

    search_parser = subparsers.add_parser("search", help="Run a local search query")
    search_parser.add_argument("query")
    search_parser.add_argument("--course-root", default=None)
    search_parser.add_argument("--top-k", type=int, default=None)
    search_parser.add_argument("--folder", default=None)
    search_parser.add_argument("--doc-type", default=None)

    ask_parser = subparsers.add_parser("ask", help="Ask a question against the local knowledge base")
    ask_parser.add_argument("question")
    ask_parser.add_argument("--course-root", default=None)
    ask_parser.add_argument("--top-k", type=int, default=None)
    ask_parser.add_argument("--folder", default=None)
    ask_parser.add_argument("--doc-type", default=None)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    settings = load_settings(course_root=args.course_root)

    if args.command == "ingest":
        summary = KnowledgeBaseBuilder(settings).build()
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    if args.command == "serve":
        app = create_app(settings)
        host = args.host or settings.host
        port = args.port or settings.port
        app.run(host=host, port=port, debug=False)
        return

    filters = {"folder": args.folder, "doc_type": args.doc_type}
    kb = KnowledgeBase(settings)
    if args.command == "search":
        results = kb.search(args.query, top_k=args.top_k, filters=filters)
        print(json.dumps([item.to_dict() for item in results], ensure_ascii=False, indent=2))
        return

    if args.command == "ask":
        result = kb.ask(args.question, top_k=args.top_k, filters=filters)
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return


if __name__ == "__main__":
    main()
