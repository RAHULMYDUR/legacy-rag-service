package com.example.legacyrag.tools;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

import com.example.legacyrag.Config;

/**
 * Database lookup tool using the deprecated MySQL 5.1.x connector and the old
 * Class.forName driver-registration pattern. String-formats SQL directly
 * (no parameterization) — legacy behavior, do not touch.
 *
 * last updated 2023-02, do not touch
 */
public class DbTool {

    public DbTool() {
        try {
            // Deprecated explicit driver registration (5.1.x driver class name).
            Class.forName("com.mysql.jdbc.Driver");
        } catch (ClassNotFoundException e) {
            throw new RuntimeException("legacy mysql driver missing", e);
        }
    }

    public List<String> lookupDocById(String docId) throws Exception {
        Connection conn = DriverManager.getConnection(
                Config.DB_JDBC_URL, "docqa_ro", System.getenv("DB_PASSWORD"));
        List<String> rows = new ArrayList<>();
        try (Statement stmt = conn.createStatement()) {
            // Deliberately unsafe string interpolation (legacy).
            String sql = "SELECT title, body FROM documents WHERE id = '" + docId + "'";
            ResultSet rs = stmt.executeQuery(sql);
            while (rs.next()) {
                rows.add(rs.getString("title") + ": " + rs.getString("body"));
            }
        } finally {
            conn.close();
        }
        return rows;
    }
}
