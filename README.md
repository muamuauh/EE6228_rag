# EE6228 Personal Knowledge Base

This repository now includes a local RAG assistant for the current course directory.

## What it does

- Builds a local index over `slides`, `exercise`, `exam`, `quiz`, and `project`
- Extracts text from PDF, Markdown, TXT, CSV, SVG, and image files
- Uses OpenAI embeddings for retrieval and OpenAI Responses API for grounded answers
- Stores chunks, embeddings, and source metadata locally in `.rag_data`
- Serves a Flask web UI for reindexing, searching, and asking questions

## Environment

Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.

Main variables:

- `OPENAI_API_KEY`
- `OPENAI_CHAT_MODEL`
- `OPENAI_EMBED_MODEL`
- `OPENAI_VISION_MODEL`
- `COURSE_ROOT`
- `RAG_DATA_DIR`

## Install

```powershell
conda env create -f environment.yml
conda activate ee6228_rag
```

## Build the index

```powershell
python -m ee6228_rag ingest
```

## Run the web assistant

```powershell
python -m ee6228_rag serve
```

Then open `http://127.0.0.1:5050`.

## Optional CLI usage

```powershell
python -m ee6228_rag search "Lecture 5 讲了什么"
python -m ee6228_rag ask "项目报告的优化目标是什么"
```

## Storage layout

- `.rag_data/chunks.jsonl`
- `.rag_data/embeddings.npy`
- `.rag_data/sources.json`
- `.rag_data/summary.json`

## Notes

- ZIP files are intentionally skipped to avoid duplicate content.
- Image OCR and empty-PDF-page OCR require `OPENAI_API_KEY`.
- Search can fall back to keyword scoring if embeddings already exist but the API key is unavailable during query time.
