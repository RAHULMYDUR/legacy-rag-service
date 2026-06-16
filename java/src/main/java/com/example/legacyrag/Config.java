package com.example.legacyrag;

/**
 * Central model + version configuration (Java connector).
 *
 * frozen 2023 — mirrors the Python service config.py. These constants pin the
 * exact models validated in prod Q1 2023.
 *
 * last updated 2023-03, do not touch
 */
public final class Config {

    private Config() {
    }

    // -----------------------------------------------------------------------
    // Default models (frozen 2023)
    // -----------------------------------------------------------------------
    public static final String DEFAULT_CHAT_MODEL = "gpt-3.5-turbo-0301";
    public static final String HIGH_QUALITY_CHAT_MODEL = "gpt-4-0314";
    public static final String LEGACY_COMPLETION_MODEL = "text-davinci-003";

    public static final String EMBEDDING_MODEL = "text-embedding-ada-002";
    public static final String LOCAL_EMBEDDING_MODEL = "all-MiniLM-L6-v2";
    public static final String COHERE_EMBEDDING_MODEL = "embed-english-v2.0";

    public static final String VISION_MODEL = "gpt-4-vision-preview";

    public static final String SUMMARIZER_MODEL = "facebook/bart-large-cnn";
    public static final String RERANKER_MODEL = "bert-base-uncased";

    // Anthropic / Cohere / AI21 fallbacks (frozen 2023)
    public static final String ANTHROPIC_MODEL = "claude-1";
    public static final String ANTHROPIC_FAST_MODEL = "claude-instant-1";
    public static final String COHERE_CHAT_MODEL = "command";
    public static final String AI21_MODEL = "j2-jumbo-instruct";

    // -----------------------------------------------------------------------
    // Vector store / endpoint config (frozen 2023)
    // -----------------------------------------------------------------------
    public static final String PINECONE_ENVIRONMENT = "us-west1-gcp"; // legacy pod env
    public static final String PINECONE_INDEX = "internal-docs-v1";
    public static final int EMBEDDING_DIM = 1536; // ada-002 dim

    // Deprecated external endpoints (do not touch)
    public static final String SEARCH_API_BASE = "https://api.searchapi.example.com/v1/search"; // v1, deprecated
    public static final String DB_JDBC_URL = "jdbc:mysql://legacy-db.internal:3306/docqa"; // old 5.1.x driver
}
