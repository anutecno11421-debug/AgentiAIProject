"""
Locator Database (SQLite)
Stores all harvested locators, healing events, and test run results.
Schema:
  - locator_sets   : one row per element per URL (all locators + primary)
  - heal_events    : log of every healing action (what broke, what fixed it)
  - test_runs      : test execution history with pass/fail + steps
"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

DB_PATH = Path("db/locators.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# ─── Connection ───────────────────────────────────────────────────────────────

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


# ─── Schema Init ─────────────────────────────────────────────────────────────

def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS locator_sets (
            id              TEXT PRIMARY KEY,
            url             TEXT NOT NULL,
            element_key     TEXT NOT NULL,
            description     TEXT,
            tag             TEXT,
            type            TEXT,
            visible         INTEGER DEFAULT 1,
            primary_locator TEXT,
            primary_strategy TEXT,
            all_locators    TEXT,   -- JSON dict: {strategy: value}
            healed          INTEGER DEFAULT 0,
            collapsed       INTEGER DEFAULT 0,
            heal_count      INTEGER DEFAULT 0,
            created_at      TEXT,
            updated_at      TEXT,
            UNIQUE(url, element_key)
        );

        CREATE INDEX IF NOT EXISTS idx_locator_url ON locator_sets(url);
        CREATE INDEX IF NOT EXISTS idx_locator_key ON locator_sets(element_key);

        CREATE TABLE IF NOT EXISTS heal_events (
            id              TEXT PRIMARY KEY,
            test_id         TEXT,
            step_id         TEXT,
            url             TEXT NOT NULL,
            element_key     TEXT NOT NULL,
            failed_locator  TEXT NOT NULL,
            failed_strategy TEXT NOT NULL,
            healed_locator  TEXT,
            healed_strategy TEXT,
            confidence      REAL,
            reason          TEXT,
            success         INTEGER DEFAULT 0,
            healed_at       TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_heal_test ON heal_events(test_id);
        CREATE INDEX IF NOT EXISTS idx_heal_url  ON heal_events(url);

        CREATE TABLE IF NOT EXISTS test_runs (
            id              TEXT PRIMARY KEY,
            test_id         TEXT NOT NULL,
            url             TEXT NOT NULL,
            title           TEXT,
            status          TEXT,   -- passed | failed | running
            steps_total     INTEGER DEFAULT 0,
            steps_passed    INTEGER DEFAULT 0,
            steps_failed    INTEGER DEFAULT 0,
            locators_healed INTEGER DEFAULT 0,
            steps_json      TEXT,   -- JSON list of step results
            error           TEXT,
            started_at      TEXT,
            finished_at     TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_run_test ON test_runs(test_id);
        """)


# ─── Locator CRUD ─────────────────────────────────────────────────────────────

def upsert_locator_set(url: str, element_key: str, data: dict) -> str:
    """Insert or update a locator set for an element."""
    import uuid
    now = datetime.now().isoformat()
    row_id = f"{url}::{element_key}"

    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM locator_sets WHERE url=? AND element_key=?",
            (url, element_key)
        ).fetchone()

        if existing:
            conn.execute("""
                UPDATE locator_sets SET
                    description=?, tag=?, type=?, visible=?,
                    primary_locator=?, primary_strategy=?,
                    all_locators=?, healed=?, collapsed=?,
                    updated_at=?
                WHERE url=? AND element_key=?
            """, (
                data.get("description"), data.get("tag"), data.get("type"),
                int(data.get("visible", True)),
                data.get("primary"), data.get("primary_strategy"),
                json.dumps(data.get("locators", {})),
                int(data.get("healed", False)), int(data.get("collapsed", False)),
                now, url, element_key,
            ))
            return existing["id"]
        else:
            new_id = str(uuid.uuid4())
            conn.execute("""
                INSERT INTO locator_sets
                    (id, url, element_key, description, tag, type, visible,
                     primary_locator, primary_strategy, all_locators,
                     healed, collapsed, heal_count, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,0,?,?)
            """, (
                new_id, url, element_key,
                data.get("description"), data.get("tag"), data.get("type"),
                int(data.get("visible", True)),
                data.get("primary"), data.get("primary_strategy"),
                json.dumps(data.get("locators", {})),
                int(data.get("healed", False)), int(data.get("collapsed", False)),
                now, now,
            ))
            return new_id


def bulk_upsert_locator_map(url: str, locator_map: dict) -> int:
    """Save an entire harvested locator map to DB. Returns count saved."""
    count = 0
    for element_key, data in locator_map.items():
        upsert_locator_set(url, element_key, data)
        count += 1
    return count


def get_locator_set(url: str, element_key: str) -> Optional[dict]:
    """Fetch a locator set by URL + element key."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM locator_sets WHERE url=? AND element_key=?",
            (url, element_key)
        ).fetchone()
        if row:
            d = dict(row)
            d["all_locators"] = json.loads(d["all_locators"] or "{}")
            return d
    return None


def get_all_locators_for_url(url: str) -> list[dict]:
    """Get all locator sets for a URL."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM locator_sets WHERE url=? ORDER BY element_key",
            (url,)
        ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["all_locators"] = json.loads(d["all_locators"] or "{}")
            result.append(d)
        return result


def update_primary_locator(url: str, element_key: str, new_locator: str, new_strategy: str):
    """Promote a healed locator to primary."""
    with get_conn() as conn:
        conn.execute("""
            UPDATE locator_sets
            SET primary_locator=?, primary_strategy=?, healed=1,
                heal_count=heal_count+1, updated_at=?
            WHERE url=? AND element_key=?
        """, (new_locator, new_strategy, datetime.now().isoformat(), url, element_key))


def collapse_locators(url: str, element_key: str):
    """After a test passes, mark non-primary locators as collapsed (archived)."""
    with get_conn() as conn:
        conn.execute("""
            UPDATE locator_sets SET collapsed=1, updated_at=?
            WHERE url=? AND element_key=?
        """, (datetime.now().isoformat(), url, element_key))


# ─── Heal Event CRUD ──────────────────────────────────────────────────────────

def log_heal_event(
    test_id: str, step_id: str, url: str, element_key: str,
    failed_locator: str, failed_strategy: str,
    healed_locator: Optional[str], healed_strategy: Optional[str],
    confidence: float, reason: str, success: bool
) -> str:
    import uuid
    event_id = str(uuid.uuid4())
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO heal_events
                (id, test_id, step_id, url, element_key,
                 failed_locator, failed_strategy,
                 healed_locator, healed_strategy,
                 confidence, reason, success, healed_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            event_id, test_id, step_id, url, element_key,
            failed_locator, failed_strategy,
            healed_locator, healed_strategy,
            confidence, reason, int(success),
            datetime.now().isoformat(),
        ))
    return event_id


def get_heal_events(url: Optional[str] = None, test_id: Optional[str] = None) -> list[dict]:
    with get_conn() as conn:
        if test_id:
            rows = conn.execute(
                "SELECT * FROM heal_events WHERE test_id=? ORDER BY healed_at DESC",
                (test_id,)
            ).fetchall()
        elif url:
            rows = conn.execute(
                "SELECT * FROM heal_events WHERE url=? ORDER BY healed_at DESC",
                (url,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM heal_events ORDER BY healed_at DESC LIMIT 100"
            ).fetchall()
        return [dict(r) for r in rows]


# ─── Test Run CRUD ────────────────────────────────────────────────────────────

def create_test_run(run_id: str, test_id: str, url: str, title: str):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO test_runs (id, test_id, url, title, status, started_at)
            VALUES (?, ?, ?, ?, 'running', ?)
        """, (run_id, test_id, url, title, datetime.now().isoformat()))


def finish_test_run(run_id: str, status: str, steps: list, healed: int, error: Optional[str] = None):
    passed = sum(1 for s in steps if s.get("status") == "passed")
    failed = sum(1 for s in steps if s.get("status") == "failed")
    with get_conn() as conn:
        conn.execute("""
            UPDATE test_runs SET
                status=?, steps_total=?, steps_passed=?, steps_failed=?,
                locators_healed=?, steps_json=?, error=?, finished_at=?
            WHERE id=?
        """, (
            status, len(steps), passed, failed,
            healed, json.dumps(steps), error,
            datetime.now().isoformat(), run_id,
        ))


def get_test_runs(test_id: Optional[str] = None) -> list[dict]:
    with get_conn() as conn:
        if test_id:
            rows = conn.execute(
                "SELECT * FROM test_runs WHERE test_id=? ORDER BY started_at DESC",
                (test_id,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM test_runs ORDER BY started_at DESC LIMIT 50"
            ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["steps_json"] = json.loads(d["steps_json"] or "[]")
            result.append(d)
        return result


# ─── Stats ────────────────────────────────────────────────────────────────────

def get_stats() -> dict:
    with get_conn() as conn:
        total_elements = conn.execute("SELECT COUNT(*) FROM locator_sets").fetchone()[0]
        healed_elements = conn.execute("SELECT COUNT(*) FROM locator_sets WHERE healed=1").fetchone()[0]
        total_heals = conn.execute("SELECT COUNT(*) FROM heal_events WHERE success=1").fetchone()[0]
        total_runs = conn.execute("SELECT COUNT(*) FROM test_runs").fetchone()[0]
        passed_runs = conn.execute("SELECT COUNT(*) FROM test_runs WHERE status='passed'").fetchone()[0]
        return {
            "total_elements_tracked": total_elements,
            "elements_healed": healed_elements,
            "total_successful_heals": total_heals,
            "total_test_runs": total_runs,
            "passed_runs": passed_runs,
            "failed_runs": total_runs - passed_runs,
        }


# Auto-init on import
init_db()
