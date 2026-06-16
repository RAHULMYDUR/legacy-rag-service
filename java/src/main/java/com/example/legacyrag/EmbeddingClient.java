package com.example.legacyrag;

import java.util.List;

import com.theokanning.openai.embedding.EmbeddingRequest;
import com.theokanning.openai.embedding.EmbeddingResult;
import com.theokanning.openai.service.OpenAiService;

import dev.langchain4j.model.openai.OpenAiChatModel;

/**
 * Embedding generation via the legacy OpenAI Java client using
 * text-embedding-ada-002. Also wires an old LangChain4j 0.22.0 chat model
 * to show the framework integration.
 *
 * last updated 2023-02, do not touch
 */
public class EmbeddingClient {

    private final OpenAiService service;

    public EmbeddingClient(String apiKey) {
        this.service = new OpenAiService(apiKey);
    }

    /** Embed a batch of texts with text-embedding-ada-002. */
    public List<List<Double>> embed(List<String> texts) {
        EmbeddingRequest request = EmbeddingRequest.builder()
                .model(Config.EMBEDDING_MODEL) // text-embedding-ada-002
                .input(texts)
                .build();
        EmbeddingResult result = service.createEmbeddings(request);
        java.util.List<java.util.List<Double>> out = new java.util.ArrayList<>();
        result.getData().forEach(e -> out.add(e.getEmbedding()));
        return out;
    }

    /**
     * Build an old LangChain4j 0.22.0 chat model. The builder API and package
     * layout changed substantially in later releases.
     */
    public static OpenAiChatModel legacyLangChainModel(String apiKey) {
        return OpenAiChatModel.builder()
                .apiKey(apiKey)
                .modelName(Config.HIGH_QUALITY_CHAT_MODEL) // gpt-4-0314
                .temperature(0.0)
                .build();
    }
}
