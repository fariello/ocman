"""Tests for OpenCode 2.x compatibility across database, CLI, config, service auth, and TUI."""

import io
import json
import sqlite3
import subprocess
import urllib.error
import zipfile
from pathlib import Path

import pytest

import ocman
import ocman.cli as _cli


def _create_v2_db(db_path: Path, *, include_legacy_v1: bool = False) -> sqlite3.Connection:
    """Create a realistic OpenCode 2.5.x SQLite database (optionally with legacy v1 tables)."""
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE migration (id TEXT PRIMARY KEY, time_completed INTEGER NOT NULL)
    """)
    cur.execute(
        "INSERT INTO migration VALUES ('20261209143635_add_env_secret', 1797022364250)"
    )

    cur.execute("""
        CREATE TABLE project (
            id TEXT PRIMARY KEY,
            worktree TEXT NOT NULL,
            vcs TEXT,
            name TEXT,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL,
            sandboxes TEXT NOT NULL,
            time_active INTEGER DEFAULT 0 NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE project_directory (
            project_id TEXT NOT NULL,
            directory TEXT NOT NULL,
            type TEXT,
            strategy TEXT,
            time_created INTEGER NOT NULL,
            PRIMARY KEY (project_id, directory)
        )
    """)
    cur.execute("""
        CREATE TABLE worktree (
            project_id TEXT NOT NULL,
            directory TEXT NOT NULL,
            strategy TEXT,
            time_created INTEGER NOT NULL,
            PRIMARY KEY (project_id, directory)
        )
    """)
    # OpenCode 2.x workspace table no longer has a project_id column.
    cur.execute("""
        CREATE TABLE workspace (
            id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            binding TEXT,
            created_at INTEGER NOT NULL,
            last_used_at INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE permission (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            action TEXT NOT NULL,
            resource TEXT NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE env_secret (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            scope TEXT NOT NULL,
            scope_key TEXT NOT NULL,
            project_id TEXT,
            value TEXT NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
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
            resume_attempts INTEGER DEFAULT 0 NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE session_message (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            type TEXT NOT NULL,
            seq INTEGER NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL,
            data TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE session_part (
            message_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            ordinal INTEGER NOT NULL,
            type TEXT NOT NULL,
            call_id TEXT,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL,
            data TEXT NOT NULL,
            PRIMARY KEY (message_id, ordinal)
        )
    """)
    cur.execute("""
        CREATE TABLE session_inbox (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            type TEXT NOT NULL,
            payload TEXT NOT NULL,
            delivery TEXT NOT NULL,
            enqueued_seq INTEGER NOT NULL,
            time_created INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE instruction_state (
            session_id TEXT PRIMARY KEY,
            epoch_start INTEGER NOT NULL,
            through_seq INTEGER NOT NULL,
            initial_values TEXT NOT NULL,
            current_values TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE instruction_entry (
            session_id TEXT NOT NULL,
            key TEXT NOT NULL,
            value TEXT,
            removed INTEGER DEFAULT 0 NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL,
            PRIMARY KEY (session_id, key)
        )
    """)
    cur.execute("""
        CREATE TABLE blob_ref (
            session_id TEXT NOT NULL,
            message_id TEXT NOT NULL,
            hash TEXT NOT NULL,
            seq INTEGER NOT NULL,
            PRIMARY KEY (session_id, message_id, hash)
        )
    """)
    cur.execute("""
        CREATE TABLE blob_v2 (
            id TEXT PRIMARY KEY,
            session_id TEXT,
            hash TEXT NOT NULL,
            mime TEXT NOT NULL,
            bytes INTEGER NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE codemode_repl_blob_ref (
            session_id TEXT NOT NULL,
            hash TEXT NOT NULL,
            PRIMARY KEY (session_id, hash)
        )
    """)
    cur.execute("""
        CREATE TABLE codemode_repl_session (
            session_id TEXT PRIMARY KEY,
            visible_seq INTEGER NOT NULL,
            root_blob BLOB NOT NULL,
            bytes INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE job (
            notification_id TEXT PRIMARY KEY,
            id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            child_session_id TEXT,
            kind TEXT NOT NULL,
            title TEXT,
            status TEXT NOT NULL,
            recovery TEXT NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE artifact (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            session_id TEXT,
            directory TEXT NOT NULL,
            provider TEXT NOT NULL,
            title TEXT NOT NULL,
            entry TEXT NOT NULL,
            url TEXT NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE automation (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            session_id TEXT,
            directory TEXT NOT NULL,
            name TEXT NOT NULL,
            trigger TEXT NOT NULL,
            tz TEXT NOT NULL,
            action TEXT NOT NULL,
            status TEXT DEFAULT 'active' NOT NULL,
            time_created INTEGER NOT NULL,
            time_updated INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE event_sequence (
            aggregate_id TEXT PRIMARY KEY,
            seq INTEGER NOT NULL,
            owner_id TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE event (
            id TEXT PRIMARY KEY,
            aggregate_id TEXT NOT NULL,
            seq INTEGER NOT NULL,
            type TEXT NOT NULL,
            data TEXT NOT NULL,
            created INTEGER DEFAULT 0 NOT NULL
        )
    """)

    if include_legacy_v1:
        cur.execute("""
            CREATE TABLE session (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                parent_id TEXT,
                slug TEXT NOT NULL,
                directory TEXT NOT NULL,
                title TEXT NOT NULL,
                version TEXT NOT NULL,
                summary_additions INTEGER,
                summary_deletions INTEGER,
                summary_files INTEGER,
                cost REAL DEFAULT 0 NOT NULL,
                tokens_input INTEGER DEFAULT 0 NOT NULL,
                tokens_output INTEGER DEFAULT 0 NOT NULL,
                tokens_reasoning INTEGER DEFAULT 0 NOT NULL,
                tokens_cache_read INTEGER DEFAULT 0 NOT NULL,
                tokens_cache_write INTEGER DEFAULT 0 NOT NULL,
                agent TEXT,
                model TEXT,
                time_created INTEGER NOT NULL,
                time_updated INTEGER NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE message (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                time_created INTEGER NOT NULL,
                time_updated INTEGER NOT NULL,
                data TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE part (
                id TEXT PRIMARY KEY,
                message_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                time_created INTEGER NOT NULL,
                time_updated INTEGER NOT NULL,
                data TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE todo (
                session_id TEXT NOT NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL,
                priority TEXT NOT NULL,
                position INTEGER NOT NULL,
                time_created INTEGER NOT NULL,
                time_updated INTEGER NOT NULL,
                PRIMARY KEY (session_id, position)
            )
        """)
        cur.execute("""
            CREATE TABLE session_share (
                session_id TEXT PRIMARY KEY,
                id TEXT NOT NULL,
                secret TEXT NOT NULL,
                url TEXT NOT NULL,
                time_created INTEGER NOT NULL,
                time_updated INTEGER NOT NULL
            )
        """)

    conn.commit()
    return conn


@pytest.fixture
def v2_env(tmp_path, monkeypatch):
    """Isolate OPENCODE_DB_PATH, OPENCODE_HISTORY_PATH, OPENCODE_STORAGE_DIR for v2 tests."""
    db_path = tmp_path / "opencode.db"
    hist_path = tmp_path / "ocman_history.json"
    storage_dir = tmp_path / "storage" / "session_diff"
    storage_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(ocman, "OPENCODE_DB_PATH", db_path)
    monkeypatch.setattr(ocman, "OPENCODE_HISTORY_PATH", hist_path)
    monkeypatch.setattr(ocman, "OPENCODE_STORAGE_DIR", storage_dir)
    # Redirect home backups so tests never write under the real home directory.
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))
    return tmp_path, db_path, storage_dir


def _seed_v2_sample(conn: sqlite3.Connection, *, include_legacy_v1: bool = False) -> None:
    """Seed two projects, three v2 sessions (2.5.1 + 2.3.2 + child), messages, and parts."""
    now = 1797600000000
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO project (id, worktree, name, time_created, time_updated, sandboxes) "
        "VALUES (?, ?, ?, ?, ?, '[]')",
        ("proj_alpha", "/work/alpha", "alpha", now - 50000, now),
    )
    cur.execute(
        "INSERT INTO project (id, worktree, name, time_created, time_updated, sandboxes) "
        "VALUES (?, ?, ?, ?, ?, '[]')",
        ("proj_beta", "/work/beta", "beta", now - 40000, now),
    )
    cur.execute(
        "INSERT INTO worktree (project_id, directory, strategy, time_created) VALUES (?, ?, 'git', ?)",
        ("proj_alpha", "/work/alpha/wt1", now),
    )
    cur.execute(
        "INSERT INTO project_directory (project_id, directory, type, strategy, time_created) VALUES (?, ?, 'git', 'main', ?)",
        ("proj_alpha", "/work/alpha", now),
    )
    cur.execute(
        "INSERT INTO permission (id, project_id, action, resource, time_created, time_updated) VALUES (?, ?, 'read', '*', ?, ?)",
        ("perm_1", "proj_alpha", now, now),
    )

    # Session 1: OpenCode 2.5.1 (uses session_part; session_message.data.content is [])
    model_high = json.dumps({"id": "claude-opus", "providerID": "uri", "variant": "high"})
    model_low = json.dumps({"id": "claude-opus", "providerID": "uri", "variant": "low"})
    cur.execute(
        "INSERT INTO session_v2 (id, project_id, parent_id, slug, directory, title, version, "
        "cost, tokens_input, tokens_output, tokens_cache_read, model, agent, time_created, time_updated) "
        "VALUES (?, ?, NULL, 's1', ?, ?, '2.5.1', 3.50, 1000, 500, 2000, ?, 'build', ?, ?)",
        ("ses_v25_root", "proj_alpha", "/work/alpha", "Fix v2 parser", model_high, now - 10000, now - 1000),
    )
    # Child subagent of session 1
    cur.execute(
        "INSERT INTO session_v2 (id, project_id, parent_id, slug, directory, title, version, "
        "cost, tokens_input, tokens_output, tokens_cache_read, model, agent, time_created, time_updated) "
        "VALUES (?, ?, ?, 's1c', ?, ?, '2.5.1', 0.50, 200, 100, 300, ?, 'explore', ?, ?)",
        ("ses_v25_child", "proj_alpha", "ses_v25_root", "/work/alpha/sub", "Child lookup", model_low, now - 9000, now - 2000),
    )
    # Session 2: OpenCode 2.3.2 (inline content in session_message.data.content, no session_part)
    cur.execute(
        "INSERT INTO session_v2 (id, project_id, parent_id, slug, directory, title, version, "
        "cost, tokens_input, tokens_output, tokens_cache_read, model, agent, time_created, time_updated) "
        "VALUES (?, ?, NULL, 's2', ?, ?, '2.3.2', 1.25, 400, 200, 100, ?, 'build', ?, ?)",
        ("ses_v23_inline", "proj_beta", "/work/beta", "Inline beta work", model_high, now - 8000, now - 500),
    )

    # Messages for ses_v25_root (2.5.1: text/tool stored in session_part)
    cur.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES (?, ?, 'user', 1, ?, ?, ?)",
        ("msg_u1", "ses_v25_root", now - 9500, now - 9500,
         json.dumps({"time": {"created": now - 9500}, "text": "Please inspect alpha_needle_user.", "files": []})),
    )
    cur.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES (?, ?, 'assistant', 2, ?, ?, ?)",
        ("msg_a1", "ses_v25_root", now - 9000, now - 8900,
         json.dumps({"time": {"created": now - 9000}, "agent": "build", "content": [], "cost": 3.5})),
    )
    cur.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES (?, ?, 'idle', 3, ?, ?, ?)",
        ("msg_idle", "ses_v25_root", now - 8800, now - 8800,
         json.dumps({"time": {"created": now - 8800}, "outcome": "completed"})),
    )
    cur.execute(
        "INSERT INTO session_part (message_id, session_id, ordinal, type, call_id, time_created, time_updated, data) "
        "VALUES (?, ?, 0, 'reasoning', NULL, ?, ?, ?)",
        ("msg_a1", "ses_v25_root", now - 9000, now - 8950,
         json.dumps({"type": "reasoning", "text": "internal thought"})),
    )
    cur.execute(
        "INSERT INTO session_part (message_id, session_id, ordinal, type, call_id, time_created, time_updated, data) "
        "VALUES (?, ?, 1, 'tool', 'call_1', ?, ?, ?)",
        ("msg_a1", "ses_v25_root", now - 8940, now - 8920,
         json.dumps({
             "type": "tool", "id": "call_1", "name": "bash", "executed": True,
             "state": {
                 "status": "completed",
                 "input": {"command": "echo tool_v2_needle"},
                 "content": [{"type": "text", "text": "tool_v2_output_line"}],
             },
         })),
    )
    cur.execute(
        "INSERT INTO session_part (message_id, session_id, ordinal, type, call_id, time_created, time_updated, data) "
        "VALUES (?, ?, 2, 'text', NULL, ?, ?, ?)",
        ("msg_a1", "ses_v25_root", now - 8910, now - 8900,
         json.dumps({"type": "text", "text": "Done checking alpha_part_reply."})),
    )

    # Messages for ses_v23_inline (2.3.2: inline content)
    cur.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES (?, ?, 'user', 1, ?, ?, ?)",
        ("msg_b_u1", "ses_v23_inline", now - 7500, now - 7500,
         json.dumps({"time": {"created": now - 7500}, "text": "Check beta prompt.", "files": []})),
    )
    cur.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES (?, ?, 'assistant', 2, ?, ?, ?)",
        ("msg_b_a1", "ses_v23_inline", now - 7000, now - 6900,
         json.dumps({
             "time": {"created": now - 7000},
             "content": [
                 {"type": "text", "text": "Beta inline_v23_needle reply."},
                 {"type": "tool", "name": "read", "state": {"status": "completed", "input": {"filePath": "a.py"}, "content": [{"type": "text", "text": "ok"}]}},
             ],
         })),
    )

    # Auxiliary v2 tables
    cur.execute(
        "INSERT INTO event_sequence (aggregate_id, seq, owner_id) VALUES ('ses_v25_root', 3, NULL)"
    )
    cur.execute(
        "INSERT INTO event_sequence (aggregate_id, seq, owner_id) VALUES ('ses_v23_inline', 2, NULL)"
    )
    # Project-level event_sequence (must NOT be treated as an orphaned session row!)
    cur.execute(
        "INSERT INTO event_sequence (aggregate_id, seq, owner_id) VALUES ('proj_alpha', 10, NULL)"
    )
    cur.execute(
        "INSERT INTO instruction_state (session_id, epoch_start, through_seq, initial_values, current_values) "
        "VALUES ('ses_v25_root', 0, 3, '{}', '{}')"
    )
    cur.execute(
        "INSERT INTO session_inbox (id, session_id, type, payload, delivery, enqueued_seq, time_created) "
        "VALUES ('inb_1', 'ses_v25_root', 'note', '{}', 'queued', 1, ?)",
        (now,),
    )
    # Sessionless artifact (nullable session_id must NOT be flagged as orphan)
    cur.execute(
        "INSERT INTO artifact (id, project_id, session_id, directory, provider, title, entry, url, time_created, time_updated) "
        "VALUES ('art_proj', 'proj_alpha', NULL, '/work/alpha', 'local', 'A', 'index.html', 'http://x', ?, ?)",
        (now, now),
    )

    if include_legacy_v1:
        # Simulate an upgraded DB where legacy `session` only has 1 older migrated row.
        cur.execute(
            "INSERT INTO session (id, project_id, parent_id, slug, directory, title, version, "
            "cost, tokens_input, tokens_output, tokens_cache_read, time_created, time_updated) "
            "VALUES ('ses_v23_inline', 'proj_beta', NULL, 's2', '/work/beta', 'Inline beta work', '1.18.35', "
            "1.25, 400, 200, 100, ?, ?)",
            (now - 8000, now - 500),
        )
    conn.commit()


def test_v2_list_projects_sessions_stats_spend_and_info(v2_env, capsys):
    """OpenCode 2.x upgraded DB: projects, sessions, stats, spend, and db info read session_v2."""
    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path, include_legacy_v1=True)
    _seed_v2_sample(conn, include_legacy_v1=True)
    conn.close()

    projects = ocman.db_list_projects()
    assert {p["id"] for p in projects} == {"proj_alpha", "proj_beta"}
    alpha = next(p for p in projects if p["id"] == "proj_alpha")
    assert alpha["session_count"] == 2
    assert alpha["cost"] == pytest.approx(4.0)

    sessions = ocman.db_list_sessions()
    assert {s["id"] for s in sessions} == {"ses_v25_root", "ses_v25_child", "ses_v23_inline"}

    under = ocman.db_list_sessions_under_dir("/work/alpha")
    assert {s["id"] for s in under} == {"ses_v25_root", "ses_v25_child"}

    stats = ocman.db_get_session_stats()
    # 2.5.1 session: 3 session_message rows (1 user), 3 session_part rows
    assert stats["ses_v25_root"]["msgs"] == 3
    assert stats["ses_v25_root"]["interactions"] == 1
    assert stats["ses_v25_root"]["parts"] == 3
    # 2.3.2 session: 2 session_message rows (1 user), 2 inline content parts
    assert stats["ses_v23_inline"]["msgs"] == 2
    assert stats["ses_v23_inline"]["interactions"] == 1
    assert stats["ses_v23_inline"]["parts"] == 2

    spend = ocman.gather_spend(historical=False)
    assert spend["live_total"] == pytest.approx(5.25)

    # db info aggregates JSON model variants into a single entry
    class _Args:
        verbose = False
    ocman.db_show_info(_Args())
    out = capsys.readouterr().out
    assert "3 active (2 root, 1 subagent)" in out
    assert "5 active" in out
    assert "claude-opus (uri) (3 sessions)" in out


def test_v2_search_sessions_across_messages_parts_and_titles(v2_env):
    """Search finds user text, 2.3 inline content, 2.5 session_part text/tool output, and titles."""
    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path)
    _seed_v2_sample(conn)
    conn.close()

    r_user = ocman.db_search_sessions("alpha_needle_user")
    assert [r["id"] for r in r_user] == ["ses_v25_root"]
    assert r_user[0]["match_where"] == "content"

    r_part = ocman.db_search_sessions("alpha_part_reply")
    assert [r["id"] for r in r_part] == ["ses_v25_root"]

    r_tool = ocman.db_search_sessions("tool_v2_output_line")
    assert [r["id"] for r in r_tool] == ["ses_v25_root"]

    r_inline = ocman.db_search_sessions("inline_v23_needle")
    assert [r["id"] for r in r_inline] == ["ses_v23_inline"]

    r_title = ocman.db_search_sessions("Child lookup")
    assert [r["id"] for r in r_title] == ["ses_v25_child"]
    assert r_title[0]["match_where"] == "title"


def test_v2_doctor_and_orphan_cleanup_preserve_live_v2_and_project_events(v2_env, monkeypatch):
    """CRITICAL regression guard: orphan checks/cleanup must NEVER wipe live v2 rows or project event_sequence."""
    tmp_path, db_path, _storage = v2_env
    conn = _create_v2_db(db_path, include_legacy_v1=True)
    _seed_v2_sample(conn, include_legacy_v1=True)
    # Add ONE genuinely orphaned session_message row.
    conn.execute(
        "INSERT INTO session_message (id, session_id, type, seq, time_created, time_updated, data) "
        "VALUES ('msg_orphan', 'ses_does_not_exist', 'user', 1, 1, 1, '{}')"
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(ocman, "db_family_open_by_live_pid", lambda *a, **k: False)
    monkeypatch.setattr(ocman, "detect_running_instances", lambda *a, **k: [])
    monkeypatch.setattr(
        ocman,
        "discover_storage_locations",
        lambda db_path=None: {
            "db_path": db_path or ocman.OPENCODE_DB_PATH,
            "db_is_memory": False,
            "data_dir": tmp_path,
            "storage_dir": tmp_path / "storage" / "session_diff",
            "snapshot_dir": tmp_path / "snapshot",
            "log_dir": tmp_path / "log",
            "backup_dir": tmp_path / "backups",
            "temp_wal_glob": [],
            "temp_so_glob": [],
        },
    )

    records = ocman.run_doctor_checks(running=False, fast=True)
    by_key = {r["key"]: r for r in records}
    assert by_key["schema"]["status"] == "info"
    assert "v2" in by_key["schema"]["detail"]
    # Only the 1 genuine orphan is reported (not live v2 messages, project event_sequence, or NULL artifact).
    assert by_key["orphan_rows"]["status"] == "warn"
    assert by_key["orphan_rows"]["count"] == 1
    assert "session_message=1" in by_key["orphan_rows"]["detail"]

    # Now actually run orphan cleanup and verify ONLY msg_orphan is removed.
    ocman.db_run_cleanup(
        days=0,
        project_id=None,
        project_dir=None,
        clean_orphans=True,
        dry_run=False,
        force=True,
        verbosity=0,
        assume_yes=True,
    )
    conn = sqlite3.connect(str(db_path))
    remaining_msgs = {r[0] for r in conn.execute("SELECT id FROM session_message").fetchall()}
    assert "msg_orphan" not in remaining_msgs
    assert {"msg_u1", "msg_a1", "msg_idle", "msg_b_u1", "msg_b_a1"} == remaining_msgs
    remaining_ev = {r[0] for r in conn.execute("SELECT aggregate_id FROM event_sequence").fetchall()}
    assert {"ses_v25_root", "ses_v23_inline", "proj_alpha"} == remaining_ev
    assert conn.execute("SELECT COUNT(*) FROM artifact WHERE id = 'art_proj'").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM session_part").fetchone()[0] == 3
    conn.close()


def test_v2_delete_session_and_project_recursive(v2_env):
    """Recursive session and project deletes work on v2 schemas (no session_input, no workspace.project_id)."""
    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path)
    _seed_v2_sample(conn)
    conn.close()

    # Delete parent session (should also delete child + parts + messages + inbox + instruction_state + event_sequence)
    ocman.db_delete_session_recursive(
        session_id="ses_v25_root", dry_run=False, force=True, verbosity=0, confirm=False
    )
    conn = sqlite3.connect(str(db_path))
    assert conn.execute("SELECT id FROM session_v2").fetchall() == [("ses_v23_inline",)]
    assert conn.execute("SELECT COUNT(*) FROM session_part").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM session_inbox").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM instruction_state").fetchone()[0] == 0
    # Project-level event_sequence for proj_alpha is still intact after deleting its session.
    assert conn.execute("SELECT COUNT(*) FROM event_sequence WHERE aggregate_id = 'proj_alpha'").fetchone()[0] == 1
    conn.close()

    # Now delete proj_alpha entirely (should also delete worktree, project_directory, permission, artifact, project event_sequence)
    ocman.db_delete_project_recursive(
        project_id="proj_alpha", dry_run=False, force=True, verbosity=0, confirm=False, extracts=False
    )
    conn = sqlite3.connect(str(db_path))
    assert conn.execute("SELECT id FROM project").fetchall() == [("proj_beta",)]
    assert conn.execute("SELECT COUNT(*) FROM worktree WHERE project_id = 'proj_alpha'").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM permission WHERE project_id = 'proj_alpha'").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM event_sequence WHERE aggregate_id = 'proj_alpha'").fetchone()[0] == 0
    conn.close()


def test_v2_rename_move_and_rebase(v2_env):
    """Rename, move project/session metadata, and rebase update session_v2, worktree, and legacy session."""
    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path, include_legacy_v1=True)
    _seed_v2_sample(conn, include_legacy_v1=True)
    conn.close()

    old = ocman.db_rename_session("ses_v23_inline", "Renamed Beta")
    assert old == "Inline beta work"
    assert ocman.db_session_title("ses_v23_inline") == "Renamed Beta"
    # Legacy session table is also synced when present.
    conn = sqlite3.connect(str(db_path))
    assert conn.execute("SELECT title FROM session WHERE id = 'ses_v23_inline'").fetchone()[0] == "Renamed Beta"
    conn.close()

    ocman.db_move_project_metadata("proj_alpha", "/work/alpha", "/moved/alpha")
    found = ocman.db_find_session("ses_v25_root")
    assert found == ("ses_v25_root", "/moved/alpha", "proj_alpha")
    found_child = ocman.db_find_session("ses_v25_child")
    assert found_child == ("ses_v25_child", "/moved/alpha/sub", "proj_alpha")
    conn = sqlite3.connect(str(db_path))
    assert conn.execute("SELECT directory FROM worktree WHERE project_id = 'proj_alpha'").fetchone()[0] == "/moved/alpha/wt1"
    conn.close()

    stats = ocman.db_rebase_paths("/work/beta", "/relocated/beta")
    assert stats["projects_updated"] == 1
    assert stats["sessions_updated"] == 1
    assert ocman.db_find_session("ses_v23_inline")[1] == "/relocated/beta"


def test_v2_db_export_and_extract_opencode_turns(v2_env):
    """Direct SQLite export and extract_opencode_turns handle both 2.5 session_part and 2.3 inline content."""
    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path)
    _seed_v2_sample(conn)

    exp_v25 = ocman.db_export_session_data("ses_v25_root", conn)
    exp_v23 = ocman.db_export_session_data("ses_v23_inline", conn)
    conn.close()

    assert exp_v25 is not None
    turns_no_tools = ocman.extract_opencode_turns(exp_v25, include_tools=False, verbosity=0)
    assert turns_no_tools is not None
    assert [(t.role, t.text) for t in turns_no_tools] == [
        ("user", "Please inspect alpha_needle_user."),
        ("assistant", "Done checking alpha_part_reply."),
    ]

    turns_with_tools = ocman.extract_opencode_turns(exp_v25, include_tools=True, verbosity=0)
    assert turns_with_tools is not None
    assert "[Tool: bash(command='echo tool_v2_needle')]" in turns_with_tools[1].text
    assert "tool_v2_output_line" in turns_with_tools[1].text

    assert exp_v23 is not None
    turns_v23 = ocman.extract_opencode_turns(exp_v23, include_tools=True, verbosity=0)
    assert turns_v23 is not None
    assert turns_v23[0].role == "user"
    assert "Beta inline_v23_needle reply." in turns_v23[1].text
    assert "[Tool: read(filePath='a.py')]" in turns_v23[1].text


def test_v2_write_export_to_temp_dispatch(tmp_path, monkeypatch):
    """write_export_to_temp calls `opencode session export` on v2 and `opencode export` on v1."""
    calls: list[list[str]] = []

    def make_fake_run(version_str: str, *, fail_v2_export: bool = False):
        def fake_run(cmd, **kwargs):
            calls.append(list(cmd))
            if cmd[:2] == ["opencode", "--version"]:
                return subprocess.CompletedProcess(cmd, 0, stdout=version_str, stderr="")
            if cmd[:3] == ["opencode", "session", "export"]:
                if fail_v2_export:
                    return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="unknown command")
                kwargs["stdout"].write('{"info":{"id":"s1"},"messages":[]}')
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            if cmd[:2] == ["opencode", "export"]:
                kwargs["stdout"].write('{"info":{"id":"s1"},"messages":[]}')
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="unexpected")
        return fake_run

    # OpenCode 2.5.1 -> uses `opencode session export`
    calls.clear()
    monkeypatch.setattr(subprocess, "run", make_fake_run("opencode v2.5.1\n"))
    p = ocman.write_export_to_temp("ses_abc", tmp_path, verbosity=0)
    assert p.exists()
    assert ["opencode", "session", "export", "ses_abc"] in calls
    assert ["opencode", "export", "ses_abc"] not in calls

    # OpenCode 1.18.35 -> uses `opencode export`
    calls.clear()
    monkeypatch.setattr(subprocess, "run", make_fake_run("1.18.35\n"))
    p = ocman.write_export_to_temp("ses_abc", tmp_path, verbosity=0)
    assert p.exists()
    assert ["opencode", "export", "ses_abc"] in calls

    # Unknown version + v2 subcommand failure -> falls back to `opencode export`
    calls.clear()
    monkeypatch.setattr(subprocess, "run", make_fake_run("unknown\n", fail_v2_export=True))
    p = ocman.write_export_to_temp("ses_abc", tmp_path, verbosity=0)
    assert p.exists()
    assert ["opencode", "session", "export", "ses_abc"] in calls
    assert ["opencode", "export", "ses_abc"] in calls


def test_v2_ocbox_session_and_project_roundtrip(v2_env):
    """Export and import .ocbox session and project bundles on OpenCode 2.x schemas."""
    tmp_path, db_path, _storage = v2_env
    conn = _create_v2_db(db_path)
    _seed_v2_sample(conn)
    conn.close()

    # 1. Session bundle export + import into a brand-new project (tests NOT NULL project cols + collision remap)
    sess_bundle = tmp_path / "sess.ocbox"
    ocman.bundle_session_data("ses_v25_root", sess_bundle)
    with zipfile.ZipFile(sess_bundle, "r") as zf:
        names = zf.namelist()
        assert "db_data/session_v2.jsonl" in names
        assert "db_data/session_message.jsonl" in names
        assert "db_data/session_part.jsonl" in names

    new_sid = ocman.extract_and_import_session(
        sess_bundle,
        new_project_path=str(tmp_path / "imported_proj"),
        while_running=True,
    )
    assert new_sid != "ses_v25_root"
    conn = sqlite3.connect(str(db_path))
    assert conn.execute("SELECT COUNT(*) FROM session_v2 WHERE id = ?", (new_sid,)).fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM session_part WHERE session_id = ?", (new_sid,)).fetchone()[0] == 3
    conn.close()

    # 2. Project bundle export + import as new project (tests no duplicate artifact.jsonl and worktree rebase)
    proj_bundle = tmp_path / "proj.ocbox"
    ocman.bundle_project_data("proj_alpha", proj_bundle)
    with zipfile.ZipFile(proj_bundle, "r") as zf:
        names = zf.namelist()
        assert len(names) == len(set(names)), f"Duplicate ZIP entries: {names}"
        assert "db_data/worktree.jsonl" in names
        assert "db_data/session_v2.jsonl" in names

    new_proj_id = ocman.extract_and_import_project(
        proj_bundle,
        new_project_path=str(tmp_path / "cloned_alpha"),
        interactive=False,
        while_running=True,
    )
    assert new_proj_id != "proj_alpha"
    conn = sqlite3.connect(str(db_path))
    wt = conn.execute("SELECT directory FROM worktree WHERE project_id = ?", (new_proj_id,)).fetchone()
    assert wt is not None and wt[0].startswith(str((tmp_path / "cloned_alpha").resolve()))
    conn.close()


def test_v2_extract_models_from_config():
    """extract_models_from_config supports OpenCode 2.x providers/package/settings/cost-list format."""
    v2_config = {
        "providers": {
            "uri": {
                "name": "URI Gateway",
                "package": "aisdk:@ai-sdk/openai-compatible",
                "settings": {
                    "apiKey": "sk-v2-secret",
                    "baseURL": "https://gw.example/v1",
                },
                "models": {
                    "m1": {
                        "name": "Model One",
                        "cost": [{"input": 0.33, "output": 2.75, "cache": {"read": 0.08}}],
                    },
                },
            },
            "openai": {
                "package": "aisdk:@ai-sdk/openai",
                "settings": {"apiKey": "sk-openai"},
                "models": {
                    "gpt-5": {"name": "GPT-5", "cost": [{"input": 2.0, "output": 8.0}]},
                },
            },
        }
    }
    models = ocman.extract_models_from_config(v2_config)
    by_id = {(m.provider_id, m.model_id): m for m in models}
    assert ("uri", "m1") in by_id
    m1 = by_id[("uri", "m1")]
    assert m1.compatible is True
    assert m1.base_url == "https://gw.example/v1"
    assert m1.api_key == "sk-v2-secret"
    assert m1.cost_input == pytest.approx(0.33)
    assert m1.cost_output == pytest.approx(2.75)

    gpt5 = by_id[("openai", "gpt-5")]
    assert gpt5.compatible is True
    assert gpt5.base_url == "https://api.openai.com/v1"
    assert gpt5.cost_input == pytest.approx(2.0)


def test_v2_service_json_auth_and_probe(tmp_path, monkeypatch):
    """OpenCode 2.x background service auth is detected from service.json and /api/global/health 401."""
    state_dir = tmp_path / "state"
    cfg_dir = tmp_path / "config"
    (state_dir / "opencode").mkdir(parents=True)
    (cfg_dir / "opencode").mkdir(parents=True)
    (state_dir / "opencode" / "service.json").write_text(
        json.dumps({"pid": 12345, "url": "http://127.0.0.1:49374", "password": "secret-token"}),
        encoding="utf-8",
    )
    monkeypatch.setenv("XDG_STATE_HOME", str(state_dir))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(cfg_dir))

    assert _cli._service_json_auth_state(12345, "opencode serve --service") == "secured"
    assert _cli._service_json_auth_state(99999, "opencode serve") is None

    # Probe: /api/global/health returns 401 while /app serves 200 text/html (OpenCode 2.x behavior)
    import urllib.request

    class _HtmlResp:
        headers = {"Content-Type": "text/html"}
        def getcode(self):
            return 200
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=3.0):
        if req.full_url.endswith("/api/global/health"):
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b"{}"))
        return _HtmlResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    assert _cli._probe_app_auth("127.0.0.1:49374") == "secured"


def test_v2_tui_database_metrics(v2_env):
    """TUI OrsessionApp + DatabaseAdminWidget counts session_v2, session_message, and session_part."""
    import asyncio
    from textual.widgets import Static
    from ocman_tui.app import OrsessionApp
    from ocman_tui.widgets.database import DatabaseAdminWidget

    _tmp, db_path, _storage = v2_env
    conn = _create_v2_db(db_path, include_legacy_v1=True)
    _seed_v2_sample(conn, include_legacy_v1=True)
    conn.close()

    async def _run():
        app = OrsessionApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            w = app.query_one(DatabaseAdminWidget)
            w.refresh_metrics()
            assert str(w.query_one("#lbl-total-projects", Static).render()) == "2"
            assert str(w.query_one("#lbl-total-sessions", Static).render()) == "3"
            assert str(w.query_one("#lbl-total-messages", Static).render()) == "5"
            assert str(w.query_one("#lbl-total-parts", Static).render()) == "3"

    asyncio.run(_run())
