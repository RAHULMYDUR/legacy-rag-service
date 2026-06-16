# legacy-rag-service

> Internal **document-QA** retrieval-augmented-generation service.
> **Deployed to prod 2023-Q1. Unmaintained since.** Do not touch without platform sign-off.

This service answers employee questions over the internal documentation corpus
(wiki exports, scanned PDFs, runbooks). It ingests documents, chunks them with
`tiktoken`, embeds them with OpenAI `text-embedding-ada-002` (with a
`sentence-transformers` fallback), stores vectors in Pinecone / Chroma, retrieves
the top-k chunks, and generates an answer with an OpenAI chat model.

## Architecture (as shipped, 2023)

```
docs ──► ingestion ──► chunking ──► embeddings ──► vectorstore
                                                       │
question ──────────────────────────────► retrieval ───┘
                                              │
                                              ▼
                                         generation (LLM) ──► answer
```

Optional components:
- **vision/ocr.py** — OCR for scanned documents via `gpt-4-vision-preview`.
- **agent/agent_loop.py** — hand-rolled ReAct loop with tool use (web search, DB lookups).
- **api/server.py** — Flask 1.x HTTP front-end.

## Running (historical)

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=...          # not included
python -m legacy_rag.api.server    # starts the Flask app on :5000
python scripts/reindex.py          # rebuild the index
```

## Models in use

| Role        | Model                                   |
|-------------|-----------------------------------------|
| Chat        | `gpt-3.5-turbo-0301` (default), `gpt-4-0314`, `text-davinci-003` |
| Fallback    | `claude-1`, `claude-instant-1`, `command`, `j2-jumbo-instruct` |
| Embeddings  | `text-embedding-ada-002`, `all-MiniLM-L6-v2`, `embed-english-v2.0` |
| Vision/OCR  | `gpt-4-vision-preview`                  |
| Summaries   | `facebook/bart-large-cnn`               |
| Reranking   | `bert-base-uncased`                     |

## Status

**Frozen.** Last meaningful change was 2023-03 (see `CHANGELOG.md`). The original
owning team has dispersed; treat as legacy. No active maintenance, no CI.
