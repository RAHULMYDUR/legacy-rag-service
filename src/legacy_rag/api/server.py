"""Flask 1.x HTTP front-end for the doc-QA service.

# last updated 2023-03, do not touch

Old Flask 1.1.2 patterns: ``app.run(debug=True)``, no input validation, no blueprint
structure, ``flask.jsonify`` on raw dicts, and ``app.config['JSON_SORT_KEYS']``.
Routes call straight into the retrieval + generation pipeline.
"""

import os

from flask import Flask, request, jsonify  # 1.1.2

from .. import config
from ..retrieval.retriever import Retriever
from ..generation import llm
from ..agent import agent_loop


app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False  # old config flag

# Single global retriever — initialized at import time (legacy pattern).
_retriever = None


def get_retriever():
    global _retriever
    if _retriever is None:
        _retriever = Retriever(backend="pinecone")
    return _retriever


@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": config.MODEL_REGISTRY})


@app.route("/ask", methods=["POST"])
def ask():
    # No input validation — trusts the JSON body shape (legacy).
    payload = request.get_json(force=True)
    question = payload["question"]
    backend = payload.get("backend", "openai_chat")
    top_k = payload.get("top_k", 5)

    chunks = get_retriever().retrieve(question, top_k=top_k)
    answer = llm.generate(question, chunks, backend=backend)
    return jsonify({"question": question, "answer": answer, "chunks": chunks})


@app.route("/agent", methods=["POST"])
def agent():
    payload = request.get_json(force=True)
    question = payload["question"]
    answer = agent_loop.run_agent(question)
    return jsonify({"question": question, "answer": answer})


@app.route("/models")
def models():
    return jsonify(config.MODEL_REGISTRY)


if __name__ == "__main__":
    # Old-style run with debug=True bound to all interfaces. Do not touch.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
