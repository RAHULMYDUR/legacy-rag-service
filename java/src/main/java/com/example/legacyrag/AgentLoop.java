package com.example.legacyrag;

import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import com.example.legacyrag.tools.WebSearchTool;

/**
 * Hand-rolled ReAct-style agent loop in Java.
 *
 * bespoke agent loop, predates framework adoption — we build the prompt by
 * string concatenation, parse the model's "Action:" / "Action Input:" lines
 * with regex, dispatch to tools manually, and run a custom retry/backoff loop.
 * Written before we adopted LangChain4j agents.
 *
 * last updated 2023-03, do not touch
 */
public class AgentLoop {

    private final LlmClient llm;
    private final WebSearchTool webSearch;

    private static final Pattern ACTION_RE = Pattern.compile("Action:\\s*(.+)");
    private static final Pattern ACTION_INPUT_RE = Pattern.compile("Action Input:\\s*(.+)");
    private static final Pattern FINAL_RE = Pattern.compile("Final Answer:\\s*(.+)");

    private static final String PREAMBLE =
            "You are a tool-using research agent. Use the format:\n"
          + "Thought: ...\nAction: web_search\nAction Input: ...\n"
          + "Observation: ...\nFinal Answer: ...\n\n";

    public AgentLoop(LlmClient llm, WebSearchTool webSearch) {
        this.llm = llm;
        this.webSearch = webSearch;
    }

    /** Custom retry/backoff loop around the legacy chat client. */
    private String callLlmWithRetry(String prompt, int retries) {
        long delayMs = 1000;
        RuntimeException last = null;
        int attempt = 0;
        while (attempt < retries) {
            try {
                return llm.generateChat(prompt, "");
            } catch (RuntimeException e) {
                last = e;
                try {
                    Thread.sleep(delayMs);
                } catch (InterruptedException ignored) {
                    Thread.currentThread().interrupt();
                }
                delayMs *= 2;
            }
            attempt++;
        }
        throw new RuntimeException("LLM call failed after retries", last);
    }

    private Map<String, String> parseAction(String text) {
        Map<String, String> parsed = new HashMap<>();
        for (String line : text.split("\\R")) {
            Matcher a = ACTION_RE.matcher(line.trim());
            if (a.matches()) {
                parsed.put("action", a.group(1).trim());
            }
            Matcher ai = ACTION_INPUT_RE.matcher(line.trim());
            if (ai.matches()) {
                parsed.put("input", ai.group(1).trim());
            }
        }
        return parsed;
    }

    public String run(String question, int maxSteps) {
        StringBuilder prompt = new StringBuilder(PREAMBLE);
        prompt.append("Question: ").append(question).append("\n");

        for (int step = 0; step < maxSteps; step++) {
            String output = callLlmWithRetry(prompt.toString(), 4);
            prompt.append(output);

            Matcher fin = FINAL_RE.matcher(output);
            if (fin.find()) {
                return fin.group(1).trim();
            }

            Map<String, String> action = parseAction(output);
            String tool = action.get("action");
            if (tool == null || !tool.equals("web_search")) {
                prompt.append("\nObservation: invalid action.\n");
                continue;
            }

            String observation;
            try {
                observation = webSearch.search(action.getOrDefault("input", ""));
            } catch (Exception e) {
                observation = "tool error: " + e.getMessage();
            }
            prompt.append("\nObservation: ").append(observation).append("\n");
        }
        return "ran out of steps without a final answer";
    }
}
