"""Red-first tests for OpenCode v2 compatibility.

Each test maps to a projectmem issue (see
.agents/plans/pending/20261205-1751-01-ocman-v2-compat-ipd.md):

- F2 -> #0001 (upstream #4): ``db clean`` crashes with "no such table:
  session_input" on a v2 database.
- F3 -> schema detection: the fingerprint cannot tell v2 from v1.
- F4 -> #0002 (upstream #3): recovery. DB export reads frozen v1 tables;
  ``extract_opencode_turns`` rejects the flat ``opencode session export``
  shape and yields no turns.
- F5 -> #0003: read paths report data frozen at the migration date.
- F6 -> #0004: the orphan check joins live v2 rows against the frozen legacy
  ``session`` table and flags them as orphans (doctor then recommends
  ``clean-orphans``, which would delete them).
- F7 -> P0: destructive paths must fail closed with a clear schema error on
  an unrecognized database.
- F9 -> P1.3: the move/rename/rebase family and session-subtree discovery
  still read/write the frozen legacy ``session``/``message`` tables, so on v2
  they miss live sessions (lookup "not found", bundle "Session not found") or
  silently rewrite frozen v1 leftovers instead of the live v2 rows.
"""

import argparse
import json
import re
import sqlite3
from pathlib import Path

import pytest

import ocman
from ocman import (
    RecoveryError,
    check_orphan_rows,
    db_export_session_data,
    db_get_session_stats,
    db_list_sessions,
    db_run_cleanup,
    db_schema_fingerprint,
    extract_opencode_turns,
)

from fixtures.v2_schema import (
    build_v1_db,
    build_v2_db,
    ms_ago,
    seed_event_sequence,
    seed_legacy_message,
    seed_legacy_session,
    seed_project,
    seed_v2_inbox,
    seed_v2_message,
    seed_v2_part,
    seed_v2_session,
)

FIXTURES = Path(__file__).parent / "fixtures"
V2_EXPORT = FIXTURES / "v2_session_export.json"
V1_EXPORT = FIXTURES / "opencode_export.json"


@pytest.fixture
def v2_db(tmp_path, monkeypatch):
    """A seeded v2.4.5-shaped database with OPENCODE_DB_PATH pointed at it.

    Seeded state:
    - live v2: ``ses_v2_old`` (created 40d ago, with child ``ses_v2_child``),
      ``ses_v2_new`` (1d ago, must survive a 30d retention clean);
    - frozen v1 leftovers: ``ses_v1_frozen`` (60d ago, migration remnant);
    - ``session_message``/``session_part``/``session_inbox``/``event_sequence``
      rows referencing the v2 session ids (these are what #0004 false-positives
      on).
    """
    db_path = tmp_path / "opencode_v2.db"
    fake_home = tmp_path / "home"
    fake_home.mkdir(exist_ok=True)
    monkeypatch.setattr(ocman.Path, "home", staticmethod(lambda: fake_home))
    for var in ("XDG_DATA_HOME", "XDG_CONFIG_HOME", "OPENCODE_DB",
                "OPENCODE_CONFIG_DIR"):
        monkeypatch.delenv(var, raising=False)

    orig_db = ocman.OPENCODE_DB_PATH
    orig_hist = ocman.OPENCODE_HISTORY_PATH
    ocman.OPENCODE_DB_PATH = db_path
    ocman.OPENCODE_HISTORY_PATH = tmp_path / "ocman_history.json"

    conn = build_v2_db(db_path)
    seed_project(conn)
    seed_v2_session(conn, "ses_v2_old", title="Old v2 session",
                    time_created=ms_ago(40), time_updated=ms_ago(39))
    seed_v2_session(conn, "ses_v2_child", title="Child of old v2 session",
                    parent_id="ses_v2_old",
                    time_created=ms_ago(38), time_updated=ms_ago(38))
    seed_v2_session(conn, "ses_v2_new", title="New v2 session",
                    time_created=ms_ago(1), time_updated=ms_ago(1),
                    cost=0.05, tokens_input=100, tokens_output=50)
    seed_v2_message(conn, "ses_v2_new", "msg_v2n_u1", "user", seq=1,
                    text="hello from v2")
    seed_v2_message(conn, "ses_v2_new", "msg_v2n_a1", "assistant", seq=2)
    seed_v2_part(conn, "ses_v2_new", "msg_v2n_a1", 0, "text",
                 text="assistant reply from v2")
    seed_v2_inbox(conn, "ses_v2_new")
    seed_event_sequence(conn, "ses_v2_new")
    # Frozen v1 leftovers (what makes stale reads SILENT instead of crashing).
    seed_legacy_session(conn, "ses_v1_frozen", title="Frozen v1 session",
                        time_created=ms_ago(60), time_updated=ms_ago(60))
    seed_legacy_message(conn, "ses_v1_frozen", "lm_v1_u1", "user")
    conn.commit()
    conn.close()

    yield db_path

    ocman.OPENCODE_DB_PATH = orig_db
    ocman.OPENCODE_HISTORY_PATH = orig_hist


# --- F2: db clean must not crash on v2 (#0001, upstream #4) ------------------

def test_f2_db_clean_dry_run_on_v2_does_not_crash(v2_db, capsys):
    """The unguarded SESSION_RELATIONAL_TABLES COUNT loop hits the v2-absent
    ``session_input`` table and aborts even a dry run."""
    ocman.db_run_cleanup(days=30, project_id=None, project_dir=None,
                         dry_run=True, force=True, clean_orphans=False,
                         verbosity=0)
    out = capsys.readouterr().out
    # After the fix the preview must target the live v2 rows only.
    assert "ses_v2_old" in out
    assert "ses_v1_frozen" not in out


def test_f2_db_clean_actual_on_v2_prunes_only_v2_rows(v2_db):
    """Non-dry-run clean: no crash, v2 rows pruned, frozen legacy rows left
    alone (they belong to the v1 history, ocman must not touch what it does
    not understand)."""
    ocman.db_run_cleanup(days=30, project_id=None, project_dir=None,
                         dry_run=False, force=True, clean_orphans=False,
                         verbosity=0, assume_yes=True)
    conn = sqlite3.connect(str(v2_db))
    try:
        v2_ids = {r[0] for r in conn.execute("SELECT id FROM session_v2")}
        legacy_ids = {r[0] for r in conn.execute("SELECT id FROM session")}
    finally:
        conn.close()
    assert "ses_v2_old" not in v2_ids      # 40d old -> pruned
    assert "ses_v2_child" not in v2_ids    # descendant of pruned root
    assert "ses_v2_new" in v2_ids          # 1d old -> kept
    assert legacy_ids == {"ses_v1_frozen"}  # v1 leftovers untouched


# --- F3: schema fingerprint must recognize v2 vs v1 --------------------------

def test_f3_fingerprint_detects_v2(v2_db):
    conn = sqlite3.connect(str(v2_db))
    try:
        fp = db_schema_fingerprint(conn.cursor())
    finally:
        conn.close()
    assert fp["recognized"] is True
    assert fp.get("schema") == "v2"


def test_f3_fingerprint_detects_v1(tmp_path):
    db_path = tmp_path / "opencode_v1.db"
    conn = build_v1_db(db_path)
    try:
        fp = db_schema_fingerprint(conn.cursor())
    finally:
        conn.close()
    assert fp["recognized"] is True
    assert fp.get("schema") == "v1"


# --- F4: recovery on v2 (#0002, upstream #3) ---------------------------------

def test_f4a_db_export_session_data_reads_v2(v2_db):
    """The DB-side export must reconstruct the nested export shape from the
    LIVE v2 tables, not the frozen legacy ones."""
    conn = sqlite3.connect(str(v2_db))
    try:
        data = db_export_session_data("ses_v2_new", conn)
    finally:
        conn.close()
    assert data is not None, "v2 session produced no export data"
    assert data["info"]["id"] == "ses_v2_new"
    assert data["info"]["title"] == "New v2 session"
    roles = [m["info"].get("role") for m in data["messages"]]
    assert roles == ["user", "assistant"]
    user_parts = data["messages"][0]["parts"]
    asst_parts = data["messages"][1]["parts"]
    assert any(p.get("text") == "hello from v2" for p in user_parts), \
        "user text (data.text on v2) not rendered"
    assert any(p.get("text") == "assistant reply from v2" for p in asst_parts), \
        "assistant part text not rendered"


def test_f4b_extract_opencode_turns_parses_flat_v2_export():
    """``opencode session export`` emits a FLAT shape (messages[].type/text/
    content). The parser must handle it instead of silently yielding nothing."""
    data = json.loads(V2_EXPORT.read_text(encoding="utf-8"))
    turns = extract_opencode_turns(data, include_tools=True, verbosity=0)
    assert turns is not None, "flat v2 export not recognized"
    assert [t.role for t in turns] == ["user", "assistant", "user", "assistant"]
    assert "Please add a hello function." in turns[0].text
    # Tool name lives under "name" in the v2 flat shape (v1 used "tool").
    assert "write" in turns[1].text
    assert "wrote 3 lines to hello.py" in turns[1].text
    assert "Thanks, now run the tests." in turns[2].text
    assert "All tests pass." in turns[3].text


def test_f4b_v1_nested_export_still_parses():
    """Regression guard: the legacy nested shape must keep working (no v1
    removal)."""
    data = json.loads(V1_EXPORT.read_text(encoding="utf-8"))
    turns = extract_opencode_turns(data, include_tools=True, verbosity=0)
    assert turns is not None
    assert [t.role for t in turns] == ["user", "assistant", "user", "assistant"]
    assert "Please add a hello function." in turns[0].text
    assert "write" in turns[1].text


# --- F5: read paths must not report frozen v1 data (#0003) -------------------

def test_f5_list_sessions_reports_v2_rows(v2_db):
    sessions = db_list_sessions()
    ids = [s["id"] for s in sessions]
    assert "ses_v2_new" in ids, "live v2 session missing from listing"
    assert "ses_v2_old" in ids
    assert "ses_v1_frozen" not in ids, \
        "frozen legacy session leaked into a v2-schema listing"


def test_f5_session_stats_use_v2_message_type_column(v2_db):
    stats = db_get_session_stats()
    assert "ses_v2_new" in stats, "v2 session missing from stats"
    assert stats["ses_v2_new"]["msgs"] == 2
    # On v2 the role is the session_message.type COLUMN; v1 data.role JSON does
    # not exist there, so a json_extract-based count would report 0.
    assert stats["ses_v2_new"]["interactions"] == 1
    assert "ses_v1_frozen" not in stats


# --- F6: orphan check must not false-positive on v2 rows (#0004) -------------

def test_f6_orphan_rows_clean_on_v2(v2_db):
    conn = sqlite3.connect(str(v2_db))
    try:
        result = check_orphan_rows({}, conn.cursor())
    finally:
        conn.close()
    assert result["status"] == ocman.DOCTOR_OK, \
        f"false orphan positives: {result.get('detail')}"
    assert result["count"] == 0


# --- F7: fail closed on an unrecognized schema (P0) --------------------------

def _make_unrecognized_db(tmp_path) -> Path:
    db_path = tmp_path / "unrecognized.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE kv (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    conn.commit()
    conn.close()
    return db_path


def test_f7_cleanup_fails_closed_on_unrecognized_schema(tmp_path, monkeypatch):
    db_path = _make_unrecognized_db(tmp_path)
    # NOTE: patch the real cli module, not the ocman ModuleWrapper: ocman's
    # __setattr__ forwards to cli and the attribute never lands in the wrapper's
    # dict, which breaks monkeypatch undo (delattr). Same convention as the
    # repo's temp_db fixture (direct assignment) in the v2_db fixture above.
    monkeypatch.setattr(ocman.cli, "OPENCODE_DB_PATH", db_path)
    with pytest.raises(RecoveryError) as exc_info:
        ocman.db_run_cleanup(days=30, project_id=None, project_dir=None,
                             dry_run=True, force=True, clean_orphans=False,
                             verbosity=0)
    assert re.search(r"unrecognized|schema", str(exc_info.value), re.IGNORECASE), \
        f"unclear fail-closed error: {exc_info.value}"


def test_f7_delete_fails_closed_on_unrecognized_schema(tmp_path, monkeypatch):
    db_path = _make_unrecognized_db(tmp_path)
    fake_home = tmp_path / "home"
    fake_home.mkdir(exist_ok=True)
    monkeypatch.setattr(ocman.Path, "home", staticmethod(lambda: fake_home))
    monkeypatch.setattr(ocman.cli, "OPENCODE_DB_PATH", db_path)
    with pytest.raises(RecoveryError) as exc_info:
        ocman.db_delete_session_recursive("ses_missing", True, True, 0)
    assert re.search(r"unrecognized|schema", str(exc_info.value), re.IGNORECASE), \
        f"unclear fail-closed error: {exc_info.value}"


# --- F9: move/rename/rebase + subtree discovery on v2 (P1.3) -----------------

def _resolved(p: str) -> str:
    """The production move/rebase code resolves paths with Path.resolve(), which
    on Windows turns "/x" into "<cwd-drive>:\\x". Tests compare stored values
    against the same resolution so the assertions stay platform-neutral."""
    return str(Path(p).expanduser().resolve())


def test_f9_find_title_last_activity_use_v2_tables(v2_db):
    """Point lookups must resolve LIVE v2 sessions, not the frozen legacy
    table (old code: every live session "not found", breaking pending drain,
    ``session move``, and running-process attribution)."""
    found = ocman.db_find_session("ses_v2_new")
    assert found is not None, "live v2 session not found by db_find_session"
    assert found[0] == "ses_v2_new"
    assert ocman.db_session_title("ses_v2_new") == "New v2 session"
    last = ocman.db_session_last_activity("ses_v2_new")
    assert last is not None and last > 0
    # A frozen v1 leftover is not a live v2 session.
    assert ocman.db_find_session("ses_v1_frozen") is None


def test_f9_rename_session_updates_v2_table(v2_db):
    old = ocman.db_rename_session("ses_v2_new", "Renamed v2 session")
    assert old == "New v2 session"
    conn = sqlite3.connect(str(v2_db))
    try:
        v2_title = conn.execute(
            "SELECT title FROM session_v2 WHERE id = 'ses_v2_new'").fetchone()[0]
        frozen_title = conn.execute(
            "SELECT title FROM session WHERE id = 'ses_v1_frozen'").fetchone()[0]
    finally:
        conn.close()
    assert v2_title == "Renamed v2 session"
    assert frozen_title == "Frozen v1 session"  # frozen leftovers untouched
    with pytest.raises(RecoveryError):
        ocman.db_rename_session("ses_does_not_exist", "x")


def test_f9_move_session_metadata_updates_v2_table(v2_db):
    ocman.db_move_session_metadata("ses_v2_new", "/home/me/proj", "/new/place")
    conn = sqlite3.connect(str(v2_db))
    try:
        v2_dirs = dict(conn.execute("SELECT id, directory FROM session_v2"))
        frozen_dirs = dict(conn.execute("SELECT id, directory FROM session"))
    finally:
        conn.close()
    assert v2_dirs == {
        "ses_v2_old": _resolved("/new/place"),
        "ses_v2_child": _resolved("/new/place"),
        "ses_v2_new": _resolved("/new/place"),
    }
    assert frozen_dirs == {"ses_v1_frozen": "/home/me/proj"}


def test_f9_move_project_metadata_updates_v2_table(v2_db):
    ocman.db_move_project_metadata("proj_v2", "/home/me/proj", "/moved/proj")
    conn = sqlite3.connect(str(v2_db))
    try:
        worktree = conn.execute(
            "SELECT worktree FROM project WHERE id = 'proj_v2'").fetchone()[0]
        v2_dirs = dict(conn.execute("SELECT id, directory FROM session_v2"))
        frozen_dirs = dict(conn.execute("SELECT id, directory FROM session"))
    finally:
        conn.close()
    assert worktree == _resolved("/moved/proj")
    assert set(v2_dirs.values()) == {_resolved("/moved/proj")}
    assert frozen_dirs == {"ses_v1_frozen": "/home/me/proj"}


def test_f9_rebase_paths_updates_v2_sessions(v2_db):
    stats = ocman.db_rebase_paths("/home/me/proj", "/elsewhere", while_running=True)
    assert stats["projects_updated"] == 1
    assert stats["sessions_updated"] == 3, \
        "rebase must count/update live v2 sessions only, not frozen leftovers"
    conn = sqlite3.connect(str(v2_db))
    try:
        v2_dirs = dict(conn.execute("SELECT id, directory FROM session_v2"))
        frozen_dirs = dict(conn.execute("SELECT id, directory FROM session"))
    finally:
        conn.close()
    assert set(v2_dirs.values()) == {_resolved("/elsewhere")}
    assert frozen_dirs == {"ses_v1_frozen": "/home/me/proj"}


def test_f9_subtree_and_bundle_discovery_use_v2_table(v2_db, tmp_path, monkeypatch):
    subtree = ocman.db_get_session_subtree("ses_v2_old")
    assert set(subtree) == {"ses_v2_old", "ses_v2_child"}
    # bundle_session_data must find the v2 session (old code: "Session not
    # found" because the subtree CTE reads the frozen legacy table).
    storage = tmp_path / "storage"
    storage.mkdir()
    monkeypatch.setattr(ocman.cli, "OPENCODE_STORAGE_DIR", storage)
    bundle = tmp_path / "ses_v2_old.ocbox"
    ocman.bundle_session_data("ses_v2_old", bundle)
    assert bundle.exists() and bundle.stat().st_size > 0


def test_f9_rename_fail_closed_on_unrecognized_schema(tmp_path, monkeypatch):
    db_path = _make_unrecognized_db(tmp_path)
    monkeypatch.setattr(ocman.cli, "OPENCODE_DB_PATH", db_path)
    with pytest.raises(RecoveryError) as exc_info:
        ocman.db_rename_session("ses_x", "t")
    assert re.search(r"unrecognized|schema", str(exc_info.value), re.IGNORECASE), \
        f"unclear fail-closed error: {exc_info.value}"