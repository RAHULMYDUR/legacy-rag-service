"""Central model + version configuration.

frozen 2023 — these constants pin the exact models validated in prod Q1 2023.
# last updated 2023-03, do not touch
"""

# ---------------------------------------------------------------------------
# Default models (frozen 2023)
# ---------------------------------------------------------------------------
DEFAULT_CHAT_MODEL = "gpt-3.5-turbo-0301"
HIGH_QUALITY_CHAT_MODEL = "gpt-4-0314"
LEGACY_COMPLETION_MODEL = "text-davinci-003"

EMBEDDING_MODEL = "text-embedding-ada-002"
LOCAL_EMBEDDING_MODEL = "all-MiniLM-L6-v2"
COHERE_EMBEDDING_MODEL = "embed-english-v2.0"

VISION_MODEL = "gpt-4-vision-preview"

SUMMARIZER_MODEL = "facebook/bart-large-cnn"
RERANKER_MODEL = "bert-base-uncased"

# Anthropic / Cohere / AI21 fallbacks (frozen 2023)
ANTHROPIC_MODEL = "claude-1"
ANTHROPIC_FAST_MODEL = "claude-instant-1"
COHERE_CHAT_MODEL = "command"
AI21_MODEL = "j2-jumbo-instruct"

# ---------------------------------------------------------------------------
# Model registry — the full set of backends wired up in 2023. Frozen.
# ---------------------------------------------------------------------------
MODEL_REGISTRY = {
    "openai_chat": "gpt-3.5-turbo-0301",
    "openai_chat_hq": "gpt-4-0314",
    "openai_completion": "text-davinci-003",
    "openai_embedding": "text-embedding-ada-002",
    "openai_vision": "gpt-4-vision-preview",
    "anthropic": "claude-1",
    "anthropic_fast": "claude-instant-1",
    "cohere_chat": "command",
    "cohere_embedding": "embed-english-v2.0",
    "ai21": "j2-jumbo-instruct",
    "hf_summarizer": "facebook/bart-large-cnn",
    "hf_reranker": "bert-base-uncased",
    "local_embedding": "all-MiniLM-L6-v2",
}

# ---------------------------------------------------------------------------
# Pinned SDK versions (mirror requirements.txt; frozen 2023-03)
# ---------------------------------------------------------------------------
PINNED_VERSIONS = {
    "openai": "0.28.0",
    "langchain": "0.0.150",
    "llama-index": "0.5.27",
    "pinecone-client": "2.2.1",
    "chromadb": "0.3.21",
    "faiss-cpu": "1.7.2",
    "tiktoken": "0.3.3",
    "transformers": "4.21.0",
    "huggingface-hub": "0.10.0",
    "sentence-transformers": "2.2.0",
    "cohere": "2.9.0",
    "anthropic": "0.2.10",
    "ai21": "1.0.0",
    "flask": "1.1.2",
    "requests": "2.25.1",
    "numpy": "1.21.0",
    "pydantic": "1.9.0",
}

# ---------------------------------------------------------------------------
# Vector store / endpoint config (frozen 2023)
# ---------------------------------------------------------------------------
PINECONE_ENVIRONMENT = "us-west1-gcp"          # legacy pod-based env
PINECONE_INDEX = "internal-docs-v1"
CHROMA_PERSIST_DIR = "./.index_cache/chroma"
EMBEDDING_DIM = 1536                            # ada-002 dim

# Token budget assumptions for gpt-3.5-turbo-0301 (4k context)
MAX_CONTEXT_TOKENS = 4096
CHUNK_TOKENS = 512
CHUNK_OVERLAP_TOKENS = 64

# Deprecated external endpoints (do not touch)
SEARCH_API_BASE = "https://api.searchapi.example.com/v1/search"   # v1, deprecated
DB_DSN = "mysql://docqa_ro@legacy-db.internal:3306/docqa"          # old driver
