package com.example.legacyrag;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * Old Spring Boot 2.7.x entry point + a thin REST controller.
 *
 * No input validation, single global client, deprecated patterns. Mirrors the
 * Python Flask front-end. Do not touch.
 *
 * last updated 2023-03, do not touch
 */
@SpringBootApplication
@RestController
public class App {

    private final LlmClient llm = new LlmClient(System.getenv("OPENAI_API_KEY"));

    public static void main(String[] args) {
        SpringApplication.run(App.class, args);
    }

    @PostMapping("/ask")
    public Map<String, String> ask(@RequestBody Map<String, String> body) {
        // No validation — trusts the request shape (legacy).
        String question = body.get("question");
        String context = body.getOrDefault("context", "");
        String answer = llm.generateChat(question, context); // gpt-3.5-turbo-0301
        return Map.of("question", question, "answer", answer);
    }
}
