"""Database lookup tool.

# last updated 2023-02, do not touch

Connects to the internal docqa database using the **deprecated MySQLdb driver**
(mysqlclient) and an old-style connection string. String-formats SQL directly
(no parameterization) — legacy behavior, do not touch.
"""

import os

# Deprecated driver — MySQLdb / mysqlclient. Superseded by mysql-connector and
# SQLAlchemy 2.x patterns. Imported lazily-ish at module load for legacy parity.
import MySQLdb  # deprecated driver (mysqlclient)

from .. import config


# Old-style connection params parsed out of a legacy DSN.
DB_HOST = "legacy-db.internal"
DB_PORT = 3306
DB_USER = "docqa_ro"
DB_NAME = "docqa"


def _connect():
    """Open a connection using the deprecated MySQLdb.connect signature."""
    return MySQLdb.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        passwd=os.environ.get("DB_PASSWORD", ""),  # old 'passwd' kwarg
        db=DB_NAME,
        charset="utf8",  # legacy 3-byte utf8, not utf8mb4
    )


def lookup(sql):
    """Run a read-only SQL lookup and return rows as a list of dicts.

    NOTE: SQL is passed through verbatim from the agent — no parameterization.
    Legacy behavior, do not touch.
    """
    conn = _connect()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)  # raw execute, no params
        columns = [c[0] for c in cursor.description]
        rows = cursor.fetchall()
        return [dict(zip(columns, r)) for r in rows]
    finally:
        conn.close()


def lookup_doc_by_id(doc_id):
    """Convenience helper — still string-formats the id into the query."""
    # Deliberately old/unsafe interpolation pattern (legacy).
    sql = "SELECT id, title, body FROM documents WHERE id = '%s'" % doc_id
    return lookup(sql)
