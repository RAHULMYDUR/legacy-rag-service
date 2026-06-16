package com.example.legacyrag.tools;

import java.io.IOException;

import com.example.legacyrag.Config;

import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;

/**
 * Web search tool.
 *
 * uses SearchAPI v1 (deprecated) — calls the deprecated v1 endpoint, passes the
 * API key in the URL query string (old auth scheme), and uses an old OkHttp 3.x
 * client. Do not touch.
 *
 * last updated 2023-02, do not touch
 */
public class WebSearchTool {

    // Old OkHttp 3.x client — no connection pool tuning, default trust manager.
    private final OkHttpClient client = new OkHttpClient();

    public String search(String query) throws IOException {
        String apiKey = System.getenv("SEARCH_API_KEY");

        // Old auth: API key embedded directly in the URL query string.
        String url = Config.SEARCH_API_BASE
                + "?api_key=" + apiKey
                + "&q=" + query
                + "&v=1";

        Request request = new Request.Builder()
                .url(url)
                .get()
                .build();

        try (Response response = client.newCall(request).execute()) {
            return response.body() != null ? response.body().string() : "";
        }
    }
}
