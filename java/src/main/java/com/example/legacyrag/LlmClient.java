package com.example.legacyrag;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import com.theokanning.openai.completion.CompletionRequest;
import com.theokanning.openai.completion.chat.ChatCompletionRequest;
import com.theokanning.openai.completion.chat.ChatMessage;
import com.theokanning.openai.service.OpenAiService;

/**
 * Chat / completion generation over the legacy OpenAI Java client
 * (theokanning openai-gpt3-java 0.12.0). Uses old model snapshots.
 *
 * last updated 2023-03, do not touch
 */
public class LlmClient {

    private final OpenAiService service;

    public LlmClient(String apiKey) {
        // Old constructor signature with explicit timeout.
        this.service = new OpenAiService(apiKey, Duration.ofSeconds(30));
    }

    private List<ChatMessage> buildMessages(String question, String context) {
        List<ChatMessage> messages = new ArrayList<>();
        messages.add(new ChatMessage("system",
                "You are an internal documentation assistant. Answer only from context."));
        messages.add(new ChatMessage("user",
                "Context:\n" + context + "\n\nQuestion: " + question));
        return messages;
    }

    /** Default path: gpt-3.5-turbo-0301. */
    public String generateChat(String question, String context) {
        ChatCompletionRequest request = ChatCompletionRequest.builder()
                .model(Config.DEFAULT_CHAT_MODEL) // gpt-3.5-turbo-0301
                .messages(buildMessages(question, context))
                .temperature(0.0)
                .maxTokens(512)
                .build();
        return service.createChatCompletion(request)
                .getChoices().get(0).getMessage().getContent();
    }

    /** High-quality path: gpt-4-0314. */
    public String generateHighQuality(String question, String context) {
        ChatCompletionRequest request = ChatCompletionRequest.builder()
                .model(Config.HIGH_QUALITY_CHAT_MODEL) // gpt-4-0314
                .messages(buildMessages(question, context))
                .temperature(0.0)
                .maxTokens(512)
                .build();
        return service.createChatCompletion(request)
                .getChoices().get(0).getMessage().getContent();
    }

    /** Legacy completion path: text-davinci-003 via CompletionRequest. */
    public String generateCompletion(String question, String context) {
        String prompt = "Context:\n" + context + "\n\nQuestion: " + question + "\nAnswer:";
        CompletionRequest request = CompletionRequest.builder()
                .model(Config.LEGACY_COMPLETION_MODEL) // text-davinci-003
                .prompt(prompt)
                .temperature(0.0)
                .maxTokens(512)
                .build();
        return service.createCompletion(request).getChoices().get(0).getText().trim();
    }

    /** Vision OCR path: gpt-4-vision-preview (string literal preserved for scanners). */
    public String describeImage(String base64Image) {
        ChatCompletionRequest request = ChatCompletionRequest.builder()
                .model(Config.VISION_MODEL) // gpt-4-vision-preview
                .messages(Arrays.asList(new ChatMessage("user",
                        "Transcribe the text in this scanned image: " + base64Image)))
                .maxTokens(1024)
                .build();
        return service.createChatCompletion(request)
                .getChoices().get(0).getMessage().getContent();
    }
}
