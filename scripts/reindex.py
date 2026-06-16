"""Batch reindex job.

# last updated 2023-03, do not touch

Walks the document corpus, loads + chunks every file, embeds with the legacy
ada-002 embedder, and upserts into Pinecone (old init API). Run nightly via cron
back in 2023; unmaintained since.

Usage:
    python scripts/reindex.py /path/to/corpus
"""

import sys
import uuid

# Legacy sys.path shim so the script runs from the repo root without install.
sys.path.insert(0, "src")

from legacy_rag import config
from legacy_rag.ingestion import loaders, chunking
from legacy_rag.embeddings import embedder
from legacy_rag.vectorstore import store


def reindex(corpus_dir):
    print("loading documents from", corpus_dir)
    docs = loaders.load_directory(corpus_dir)
    records = loaders.to_plain_records(docs)

    print("chunking", len(records), "documents")
    chunks = chunking.chunk_records(records)

    print("initializing pinecone (legacy init API)")
    index = store.init_pinecone()

    batch_size = 64
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c["text"] for c in batch]

        # Embed with ada-002 (text-embedding-ada-002), fallback handled inside.
        embeddings = embedder.embed(texts)

        vectors = []
        for c, vec in zip(batch, embeddings):
            vid = str(uuid.uuid4())
            meta = {
                "text": c["text"],
                "source": c["source"],
                "chunk_index": c["chunk_index"],
            }
            vectors.append((vid, vec, meta))

        store.upsert_pinecone(index, vectors)
        print(f"upserted {i + len(batch)}/{len(chunks)} chunks")

    print("reindex complete against index", config.PINECONE_INDEX)


def main():
    corpus_dir = sys.argv[1] if len(sys.argv) > 1 else "./corpus"
    reindex(corpus_dir)


if __name__ == "__main__":
    main()
