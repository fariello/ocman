"""Synthetic OpenCode v2.x database builder for compatibility tests.

Mirrors the v2.4.5 layout verified against the live database on 2026-12-05
(IPD 20261205-1751-01-ocman-v2-compat):

- live data lives in ``session_v2`` / ``session_message`` / ``session_part`` /
  ``session_inbox`` (plus ``event`` / ``event_sequence`` and ``kv``);
- frozen v1 leftovers remain in ``session`` / ``message`` / ``part`` (v2 keeps
  the old tables around but they stop receiving writes at migration time);
- NO ``session_input``, NO ``session_context_epoch`` (the two tables v2
  dropped; ``session_input`` is the one that makes ``db clean`` crash today).

The v2 DDL is copied verbatim from the live database so tests catch
column-level mistakes. The legacy tables use the simplified shape the
existing ocman tests already rely on (enough columns for every v1 query).
"""

import json
import sqlite3
import time
from pathlib import Path

DAY_MS = 86_400_000

# --- v2 live tables (verbatim from the live v2.4.5 database) ----------------

# The real project table has more NOT NULL columns; ocman only reads
# id/worktree/name, so the simplified shape keeps seeding cheap and matches
# the existing v1 test fixtures.
PROJECT_DDL = """
    CREATE TABLE project (
        id TEXT PRIMARY KEY,
        worktree TEXT,
        name TEXT
    )
"""

SESSION_V2_DDL = """
    CREATE TABLE session_v2 (
        id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL,
        workspace_id TEXT,
        parent_id TEXT,
        fork_session_id TEXT,
        fork_boundary TEXT,
        slug TEXT NOT NULL,
        directory TEXT NOT NULL,
        path TEXT,
        title TEXT,
        version TEXT NOT NULL,
        share_url TEXT,
        summary_additions INTEGER,
        summary_deletions INTEGER,
        summary_files INTEGER,
        summary_diffs TEXT,
        metadata TEXT,
        cost REAL DEFAULT 0 NOT NULL,
        tokens_input INTEGER DEFAULT 0 NOT NULL,
        tokens_output INTEGER DEFAULT 0 NOT NULL,
        tokens_reasoning INTEGER DEFAULT 0 NOT NULL,
        tokens_cache_read INTEGER DEFAULT 0 NOT NULL,
        tokens_cache_write INTEGER DEFAULT 0 NOT NULL,
        revert TEXT,
        permission TEXT,
        agent TEXT,
        model TEXT,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        time_compacting INTEGER,
        time_archived INTEGER,
        time_suspended INTEGER,
        resume_attempts INTEGER DEFAULT 0 NOT NULL,
        time_idle INTEGER,
        time_viewed INTEGER,
        idle_outcome TEXT,
        time_busy INTEGER,
        CONSTRAINT fk_session_v2_project_id_project_id_fk
            FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
    )
"""

SESSION_MESSAGE_DDL = """
    CREATE TABLE session_message (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        type TEXT NOT NULL,
        seq INTEGER NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        data TEXT NOT NULL,
        CONSTRAINT fk_session_message_session_id_session_v2_id_fk
            FOREIGN KEY (session_id) REFERENCES session_v2(id) ON DELETE CASCADE
    )
"""

SESSION_PART_DDL = """
    CREATE TABLE session_part (
        message_id TEXT NOT NULL,
        session_id TEXT NOT NULL,
        ordinal INTEGER NOT NULL,
        type TEXT NOT NULL,
        call_id TEXT,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        data TEXT NOT NULL,
        CONSTRAINT session_part_pk PRIMARY KEY (message_id, ordinal),
        CONSTRAINT fk_session_part_message_id_session_message_id_fk
            FOREIGN KEY (message_id) REFERENCES session_message(id) ON DELETE CASCADE,
        CONSTRAINT fk_session_part_session_id_session_v2_id_fk
            FOREIGN KEY (session_id) REFERENCES session_v2(id) ON DELETE CASCADE
    )
"""

SESSION_INBOX_DDL = """
    CREATE TABLE session_inbox (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        type TEXT NOT NULL,
        payload TEXT NOT NULL,
        delivery TEXT NOT NULL,
        enqueued_seq INTEGER NOT NULL,
        time_created INTEGER NOT NULL,
        wake_on_restart INTEGER DEFAULT 0 NOT NULL,
        CONSTRAINT fk_session_inbox_session_id_session_v2_id_fk
            FOREIGN KEY (session_id) REFERENCES session_v2(id) ON DELETE CASCADE
    )
"""

EVENT_SEQUENCE_DDL = """
    CREATE TABLE event_sequence (
        aggregate_id TEXT PRIMARY KEY,
        seq INTEGER NOT NULL,
        owner_id TEXT
    )
"""

KV_DDL = """
    CREATE TABLE kv (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL
    )
"""

# Tables v2 KEPT from v1 (verified in the live v2.4.5 DB): event (event-sourced
# rows, FK to event_sequence), todo and session_share (FKs still point at the
# legacy session table), workspace, project_directory. ocman iterates several
# of these in SESSION_RELATIONAL_TABLES / PROJECT_RELATIONAL_TABLES, so the
# fixture must carry them for the delete-family tests to mirror reality.
EVENT_DDL = """
    CREATE TABLE event (
        id TEXT PRIMARY KEY,
        aggregate_id TEXT NOT NULL,
        seq INTEGER NOT NULL,
        type TEXT NOT NULL,
        data TEXT NOT NULL,
        created INTEGER DEFAULT 0 NOT NULL,
        CONSTRAINT fk_event_aggregate_id_event_sequence_aggregate_id_fk
            FOREIGN KEY (aggregate_id) REFERENCES event_sequence(aggregate_id)
            ON DELETE CASCADE
    )
"""

TODO_DDL = """
    CREATE TABLE todo (
        session_id TEXT NOT NULL,
        content TEXT NOT NULL,
        status TEXT NOT NULL,
        priority TEXT NOT NULL,
        position INTEGER NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        CONSTRAINT todo_pk PRIMARY KEY (session_id, position),
        CONSTRAINT fk_todo_session_id_session_id_fk
            FOREIGN KEY (session_id) REFERENCES session(id) ON DELETE CASCADE
    )
"""

SESSION_SHARE_DDL = """
    CREATE TABLE session_share (
        session_id TEXT PRIMARY KEY,
        id TEXT NOT NULL,
        secret TEXT NOT NULL,
        url TEXT NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        CONSTRAINT fk_session_share_session_id_session_id_fk
            FOREIGN KEY (session_id) REFERENCES session(id) ON DELETE CASCADE
    )
"""

WORKSPACE_DDL = """
    CREATE TABLE workspace (
        id TEXT PRIMARY KEY,
        provider TEXT NOT NULL,
        binding TEXT,
        created_at INTEGER NOT NULL,
        last_used_at INTEGER NOT NULL
    )
"""

PROJECT_DIRECTORY_DDL = """
    CREATE TABLE project_directory (
        project_id TEXT NOT NULL,
        directory TEXT NOT NULL,
        type TEXT,
        strategy TEXT,
        time_created INTEGER NOT NULL,
        CONSTRAINT project_directory_pk PRIMARY KEY (project_id, directory),
        CONSTRAINT fk_project_directory_project_id_project_id_fk
            FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
    )
"""

# --- frozen v1 leftovers (simplified shape, as in tests/test_ocman.py) ------

LEGACY_SESSION_DDL = """
    CREATE TABLE session (
        id TEXT PRIMARY KEY,
        project_id TEXT,
        title TEXT,
        time_created INTEGER,
        time_updated INTEGER,
        directory TEXT,
        cost REAL,
        tokens_input INTEGER,
        tokens_output INTEGER,
        tokens_cache_read INTEGER,
        summary_additions INTEGER,
        summary_deletions INTEGER,
        summary_files INTEGER,
        slug TEXT,
        model TEXT,
        agent TEXT,
        parent_id TEXT
    )
"""

LEGACY_MESSAGE_DDL = """
    CREATE TABLE message (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        data TEXT NOT NULL
    )
"""

LEGACY_PART_DDL = """
    CREATE TABLE part (
        id TEXT PRIMARY KEY,
        message_id TEXT NOT NULL,
        session_id TEXT NOT NULL,
        time_created INTEGER NOT NULL,
        time_updated INTEGER NOT NULL,
        data TEXT NOT NULL
    )
"""


# --- builders ---------------------------------------------------------------

def build_v2_db(path, *, include_legacy: bool = True) -> sqlite3.Connection:
    """Create a v2-schema database at ``path`` and return the open connection.

    ``include_legacy=True`` also creates the frozen v1 ``session``/``message``/
    ``part`` tables (real v2 databases keep them as migration leftovers).
    Deliberately does NOT create ``session_input``, ``session_context_epoch``,
    ``event``, ``todo``, ``session_share`` or any session_diff storage.
    """
    conn = sqlite3.connect(str(path))
    cur = conn.cursor()
    cur.execute(PROJECT_DDL)
    cur.execute(SESSION_V2_DDL)
    cur.execute(SESSION_MESSAGE_DDL)
    cur.execute(SESSION_PART_DDL)
    cur.execute(SESSION_INBOX_DDL)
    cur.execute(EVENT_SEQUENCE_DDL)
    cur.execute(EVENT_DDL)
    cur.execute(KV_DDL)
    # v2 keeps these v1-era tables around (live v2.4.5 DB verified); their FKs
    # still reference the legacy session table.
    cur.execute(TODO_DDL)
    cur.execute(SESSION_SHARE_DDL)
    cur.execute(WORKSPACE_DDL)
    cur.execute(PROJECT_DIRECTORY_DDL)
    if include_legacy:
        cur.execute(LEGACY_SESSION_DDL)
        cur.execute(LEGACY_MESSAGE_DDL)
        cur.execute(LEGACY_PART_DDL)
    conn.commit()
    return conn


def build_v1_db(path) -> sqlite3.Connection:
    """Create a v1-only database (legacy tables, no v2 tables) and return it.

    Used to pin the v1 side of schema detection: a v1 database must keep
    reporting as v1 after v2 support lands.
    """
    conn = sqlite3.connect(str(path))
    cur = conn.cursor()
    cur.execute(PROJECT_DDL)
    cur.execute(LEGACY_SESSION_DDL)
    cur.execute(LEGACY_MESSAGE_DDL)
    cur.execute(LEGACY_PART_DDL)
    conn.commit()
    return conn


# --- time helpers (fixed epoch-ms arithmetic for deterministic tests) ------

def now_ms() -> int:
    return int(time.time() * 1000)


def ms_ago(days: float) -> int:
    return now_ms() - int(days * DAY_MS)


# --- seeding helpers ---------------------------------------------------------

def seed_project(conn, project_id: str = "proj_v2",
                 worktree: str = "/home/me/proj", name: str = "V2 Project") -> None:
    conn.execute("INSERT INTO project (id, worktree, name) VALUES (?, ?, ?)",
                 (project_id, worktree, name))


def seed_v2_session(conn, sid: str, *, project_id: str = "proj_v2",
                    title: str = "v2 session", directory: str = "/home/me/proj",
                    time_created: int | None = None, time_updated: int | None = None,
                    cost: float = 0.0, tokens_input: int = 0, tokens_output: int = 0,
                    parent_id: str | None = None) -> None:
    ts = time_created if time_created is not None else now_ms()
    tu = time_updated if time_updated is not None else ts
    conn.execute(
        """INSERT INTO session_v2
           (id, project_id, parent_id, slug, directory, title, version,
            cost, tokens_input, tokens_output, time_created, time_updated)
           VALUES (?, ?, ?, ?, ?, ?, '2.4.5', ?, ?, ?, ?, ?)""",
        (sid, project_id, parent_id, f"slug-{sid}", directory, title,
         cost, tokens_input, tokens_output, ts, tu),
    )


def seed_v2_message(conn, session_id: str, msg_id: str, msg_type: str, *,
                    seq: int = 1, time_created: int | None = None,
                    text: str | None = None, data: dict | None = None) -> None:
    """Insert a v2 message. Role lives in the ``type`` COLUMN (not in data).

    User messages carry their text in ``data.text``; assistant messages carry
    an (often empty) ``data.content`` list, with the real parts in
    ``session_part``.
    """
    ts = time_created if time_created is not None else now_ms()
    if data is None:
        if msg_type == "user":
            data = {"time": {"created": ts}, "text": text or "",
                    "files": [], "agents": []}
        else:
            data = {"time": {"created": ts}, "agent": "build",
                    "model": {"id": "test-model", "providerID": "test-provider"},
                    "content": [], "snapshot": None, "finish": "stop",
                    "rawFinish": "stop", "cost": 0.0,
                    "tokens": {"input": 0, "output": 0}}
    conn.execute(
        """INSERT INTO session_message
           (id, session_id, type, seq, time_created, time_updated, data)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (msg_id, session_id, msg_type, seq, ts, ts, json.dumps(data)),
    )


def seed_v2_part(conn, session_id: str, message_id: str, ordinal: int,
                 part_type: str = "text", *, text: str | None = None,
                 call_id: str | None = None, data: dict | None = None) -> None:
    """Insert a v2 part. NOTE: session_part has NO id column; PK is
    (message_id, ordinal), so ordering is by ``ordinal``."""
    ts = now_ms()
    if data is None:
        data = {"type": part_type}
        if text is not None:
            data["text"] = text
    conn.execute(
        """INSERT INTO session_part
           (message_id, session_id, ordinal, type, call_id,
            time_created, time_updated, data)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (message_id, session_id, ordinal, part_type, call_id, ts, ts,
         json.dumps(data)),
    )


def seed_v2_inbox(conn, session_id: str, inbox_id: str = "inbox_1", *,
                  msg_type: str = "notification") -> None:
    conn.execute(
        """INSERT INTO session_inbox
           (id, session_id, type, payload, delivery, enqueued_seq,
            time_created, wake_on_restart)
           VALUES (?, ?, ?, '{}', 'queued', 1, ?, 0)""",
        (inbox_id, session_id, msg_type, now_ms()),
    )


def seed_event_sequence(conn, aggregate_id: str, seq: int = 1) -> None:
    conn.execute("INSERT INTO event_sequence (aggregate_id, seq, owner_id) "
                 "VALUES (?, ?, NULL)", (aggregate_id, seq))


def seed_legacy_session(conn, sid: str, *, project_id: str = "proj_v2",
                        title: str = "frozen v1 session",
                        directory: str = "/home/me/proj",
                        time_created: int | None = None,
                        time_updated: int | None = None,
                        parent_id: str | None = None) -> None:
    ts = time_created if time_created is not None else ms_ago(60)
    tu = time_updated if time_updated is not None else ts
    conn.execute(
        """INSERT INTO session
           (id, project_id, parent_id, title, directory, time_created, time_updated)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (sid, project_id, parent_id, title, directory, ts, tu),
    )


def seed_legacy_message(conn, session_id: str, msg_id: str, role: str, *,
                        time_created: int | None = None) -> None:
    ts = time_created if time_created is not None else ms_ago(60)
    data = {"role": role, "time": {"created": ts}}
    conn.execute(
        """INSERT INTO message (id, session_id, time_created, time_updated, data)
           VALUES (?, ?, ?, ?, ?)""",
        (msg_id, session_id, ts, ts, json.dumps(data)),
    )


def seed_legacy_part(conn, session_id: str, message_id: str, part_id: str,
                     *, text: str = "legacy part text",
                     time_created: int | None = None) -> None:
    ts = time_created if time_created is not None else ms_ago(60)
    data = {"type": "text", "text": text}
    conn.execute(
        """INSERT INTO part (id, message_id, session_id, time_created, time_updated, data)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (part_id, message_id, session_id, ts, ts, json.dumps(data)),
    )