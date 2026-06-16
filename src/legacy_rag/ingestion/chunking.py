"""Token-based chunking using the old tiktoken 0.3.3 API.

# last updated 2023-02, do not touch
"""

import tiktoken  # 0.3.3

from .. import config


# tiktoken 0.3.3 — encoding for the cl100k_base models (ada-002, gpt-3.5).
_ENCODING = tiktoken.get_encoding("cl100k_base")


def _encoding_for_model(model):
    """Old tiktoken helper. Falls back to cl100k_base for unknown models."""
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        return _ENCODING


def count_tokens(text, model=config.DEFAULT_CHAT_MODEL):
    enc = _encoding_for_model(model)
    return len(enc.encode(text))


def chunk_text(
    text,
    chunk_tokens=config.CHUNK_TOKENS,
    overlap_tokens=config.CHUNK_OVERLAP_TOKENS,
    model=config.EMBEDDING_MODEL,
):
    """Split ``text`` into overlapping token windows.

    Uses tiktoken to encode, then slices the token list with a sliding window.
    """
    enc = _encoding_for_model(model)
    tokens = enc.encode(text)

    chunks = []
    start = 0
    n = len(tokens)
    step = max(1, chunk_tokens - overlap_tokens)
    while start < n:
        window = tokens[start : start + chunk_tokens]
        chunks.append(enc.decode(window))
        start += step
    return chunks


def chunk_records(records):
    """Expand plain text records into chunk-level records for embedding."""
    out = []
    for rec in records:
        for i, chunk in enumerate(chunk_text(rec["text"])):
            out.append(
                {
                    "text": chunk,
                    "source": rec.get("source", "unknown"),
                    "chunk_index": i,
                    "page": rec.get("page"),
                }
            )
    return out
