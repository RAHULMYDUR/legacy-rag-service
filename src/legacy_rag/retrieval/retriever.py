"""Similarity-based retrieval over the legacy vector store.

Embeds the query with ada-002, queries Pinecone (falling back to Chroma), then
optionally reranks with a HuggingFace ``bert-base-uncased`` cross-encoder.

# last updated 2023-02, do not touch
"""

import numpy as np  # 1.21.0

from .. import config
from ..embeddings import embedder
from ..vectorstore import store


class Retriever:
    def __init__(self, backend="pinecone"):
        self.backend = backend
        if backend == "pinecone":
            self.index = store.init_pinecone()
        else:
            self.client, self.collection = store.init_chroma()

    def retrieve(self, query, top_k=5):
        query_vec = embedder.embed_query(query, model=config.EMBEDDING_MODEL)
        if self.backend == "pinecone":
            res = store.query_pinecone(self.index, query_vec, top_k=top_k)
            return [
                {"text": m["metadata"].get("text", ""), "score": m["score"]}
                for m in res["matches"]
            ]
        else:
            res = store.query_chroma(self.collection, query_vec, top_k=top_k)
            docs = res.get("documents", [[]])[0]
            dists = res.get("distances", [[]])[0]
            return [{"text": d, "score": 1.0 - s} for d, s in zip(docs, dists)]


def cosine_sim(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


def rerank(query, candidates):
    """Optional rerank with a bert-base-uncased cross-encoder (transformers 4.21.0)."""
    from transformers import AutoModel, AutoTokenizer  # 4.21.0

    tok = AutoTokenizer.from_pretrained(config.RERANKER_MODEL)
    model = AutoModel.from_pretrained(config.RERANKER_MODEL)

    q_vec = _mean_pool(query, tok, model)
    scored = []
    for c in candidates:
        c_vec = _mean_pool(c["text"], tok, model)
        scored.append((cosine_sim(q_vec, c_vec), c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored]


def _mean_pool(text, tok, model):
    import torch

    inputs = tok(text, return_tensors="pt", truncation=True, max_length=256)
    with torch.no_grad():
        out = model(**inputs)
    return out.last_hidden_state.mean(dim=1).squeeze().numpy()
