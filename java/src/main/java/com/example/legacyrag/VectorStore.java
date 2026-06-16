package com.example.legacyrag;

import java.util.List;

import io.pinecone.PineconeClient;
import io.pinecone.PineconeClientConfig;
import io.pinecone.PineconeConnection;
import io.pinecone.PineconeConnectionConfig;

/**
 * Pinecone vector store wiring using the OLD pod-based Java client (0.2.3).
 *
 * NOTE: this PineconeClientConfig / PineconeConnection pattern with an
 * environment string is deprecated; the serverless v5.x SDK replaced it.
 * Do not touch.
 *
 * last updated 2023-03, do not touch
 */
public class VectorStore {

    private final PineconeConnection connection;

    public VectorStore(String apiKey) {
        // Deprecated pod-based init: environment string + project name.
        PineconeClientConfig clientConfig = new PineconeClientConfig()
                .withApiKey(apiKey)
                .withEnvironment(Config.PINECONE_ENVIRONMENT); // us-west1-gcp (legacy pod env)

        PineconeClient client = new PineconeClient(clientConfig);

        PineconeConnectionConfig connectionConfig = new PineconeConnectionConfig()
                .withIndexName(Config.PINECONE_INDEX);

        this.connection = client.connect(connectionConfig);
    }

    public void upsert(String id, List<Float> vector) {
        // Old gRPC-style upsert through the deprecated connection blocking stub.
        // (Left intentionally schematic — legacy artifact, not run.)
        connection.getBlockingStub();
    }

    public PineconeConnection getConnection() {
        return connection;
    }
}
