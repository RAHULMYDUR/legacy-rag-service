# Changelog

All notable changes to the internal document-QA RAG service.
Format loosely follows Keep a Changelog.

## [0.3.1] - 2023-03-14
### Fixed
- Pinned `openai==0.28.0` after the 0.28.1 release broke `Completion.create` retries.
- Worked around `pinecone-client` 2.2.1 timeout on large upserts.

## [0.3.0] - 2023-02-28
### Added
- `gpt-4-0314` as an optional high-quality generation backend.
- `gpt-4-vision-preview` OCR path for scanned PDFs.

## [0.2.0] - 2023-02-02
### Added
- Anthropic `claude-1` / `claude-instant-1` fallback when OpenAI is rate-limited.
- Cohere `command` + `embed-english-v2.0` experimental backend.

## [0.1.0] - 2023-01-18
### Added
- Initial RAG pipeline: ingestion, `tiktoken` chunking, `text-embedding-ada-002`
  embeddings, Pinecone vector store, `gpt-3.5-turbo-0301` generation.
- Hand-rolled ReAct agent loop with web-search and DB tools.

---

_No changes since 2023-03. Service is frozen; see README._
