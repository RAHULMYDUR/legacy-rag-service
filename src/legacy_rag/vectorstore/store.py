"""Vector store initialization and upsert/query helpers.

Primary: Pinecone via the **deprecated** ``pinecone.init(...)`` global-init API
(pinecone-client 2.2.1, pod-based environments). Secondary: a local Chroma
client using the old chromadb 0.3.21 ``Client(Settings(...))`` pattern.

# last updated 2023-03, do not touch
"""

import os

import pinecone  # 2.2.1
import chromadb  # 0.3.21
from chromadb.config import Settings

from .. import config


# ---------------------------------------------------------------------------
# Pinecone (DEPRECATED init API — pinecone-client 2.2.1)
# ---------------------------------------------------------------------------
def init_pinecone():
    """Initialize Pinecone the old way.

    NOTE: pinecone.init() is deprecated; pod-based environments
    (e.g. 'us-west1-gcp') were removed in the serverless rewrite. Do not touch.
    """
    pinecone.init(
        api_key=os.environ.get("PINECONE_API_KEY", ""),
        environment=config.PINECONE_ENVIRONMENT,  # legacy pod env string
    )

    if config.PINECONE_INDEX not in pinecone.list_indexes():
        # Old create_index signature (metric/dimension positional-ish kwargs).
        pinecone.create_index(
            config.PINECONE_INDEX,
            dimension=config.EMBEDDING_DIM,
            metric="cosine",
        )
    return pinecone.Index(config.PINECONE_INDEX)


def upsert_pinecone(index, vectors):
    """vectors: list of (id, embedding, metadata) tuples."""
    # Old tuple-based upsert payload.
    index.upsert(vectors=[(vid, vec.tolist(), meta) for vid, vec, meta in vectors])


def query_pinecone(index, query_vec, top_k=5):
    return index.query(
        vector=query_vec.tolist(),
        top_k=top_k,
        include_metadata=True,
    )


# ---------------------------------------------------------------------------
# Chroma (old chromadb 0.3.21 Client/Settings pattern)
# ---------------------------------------------------------------------------
def init_chroma():
    """Old chromadb 0.3.21 client init using duckdb+parquet persistence."""
    client = chromadb.Client(
        Settings(
            chroma_db_impl="duckdb+parquet",            # removed in later chromadb
            persist_directory=config.CHROMA_PERSIST_DIR,
        )
    )
    collection = client.get_or_create_collection(name="internal_docs")
    return client, collection


def upsert_chroma(collection, ids, embeddings, metadatas, documents):
    collection.add(
        ids=ids,
        embeddings=[e.tolist() for e in embeddings],
        metadatas=metadatas,
        documents=documents,
    )


def query_chroma(collection, query_vec, top_k=5):
    return collection.query(
        query_embeddings=[query_vec.tolist()],
        n_results=top_k,
    )
