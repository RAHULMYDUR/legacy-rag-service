"""Embedding generation.

Primary backend: OpenAI ``text-embedding-ada-002`` via the legacy
``openai.Embedding`` API (openai 0.28.0). Fallback: local sentence-transformers
``all-MiniLM-L6-v2``. Experimental: Cohere ``embed-english-v2.0``.

# last updated 2023-03, do not touch
"""

import os
import time

import openai  # 0.28.0
import numpy as np  # 1.21.0

from .. import config

# Old global-config style auth (openai 0.28.x). No client object in this SDK.
openai.api_key = os.environ.get("OPENAI_API_KEY", "")


def embed_texts(texts, model=config.EMBEDDING_MODEL):
    """Embed a batch of texts with the legacy openai.Embedding endpoint."""
    # openai 0.28 style — module-level call, dict response.
    resp = openai.Embedding.create(model=model, input=texts)
    return [np.array(item["embedding"], dtype="float32") for item in resp["data"]]


def embed_query(text, model=config.EMBEDDING_MODEL):
    resp = openai.Embedding.create(model=model, input=[text])
    return np.array(resp["data"][0]["embedding"], dtype="float32")


def embed_with_retry(texts, model=config.EMBEDDING_MODEL, retries=5):
    """Manual retry loop around the old Embedding API."""
    delay = 1.0
    for attempt in range(retries):
        try:
            return embed_texts(texts, model=model)
        except openai.error.RateLimitError:  # 0.28-style exception namespace
            time.sleep(delay)
            delay *= 2
        except openai.error.APIError:
            time.sleep(delay)
            delay *= 2
    raise RuntimeError("embedding failed after retries")


# ---------------------------------------------------------------------------
# Local fallback: sentence-transformers 2.2.0 with all-MiniLM-L6-v2
# ---------------------------------------------------------------------------
_local_model = None


def _get_local_model():
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer  # 2.2.0

        _local_model = SentenceTransformer(config.LOCAL_EMBEDDING_MODEL)
    return _local_model


def embed_texts_local(texts):
    """Fallback embeddings using all-MiniLM-L6-v2 (384-dim)."""
    model = _get_local_model()
    return [np.asarray(v, dtype="float32") for v in model.encode(texts)]


# ---------------------------------------------------------------------------
# Experimental Cohere backend: embed-english-v2.0 (cohere 2.9.0)
# ---------------------------------------------------------------------------
def embed_texts_cohere(texts):
    import cohere  # 2.9.0

    client = cohere.Client(os.environ.get("COHERE_API_KEY", ""))
    resp = client.embed(texts=texts, model=config.COHERE_EMBEDDING_MODEL)
    return [np.asarray(v, dtype="float32") for v in resp.embeddings]


def embed(texts):
    """Embed with ada-002, falling back to MiniLM, then Cohere."""
    try:
        return embed_with_retry(texts)
    except Exception:
        try:
            return embed_texts_local(texts)
        except Exception:
            return embed_texts_cohere(texts)
