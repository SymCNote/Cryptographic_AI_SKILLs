"""Local SQLite + FTS5 + sqlite-vec storage and embedding helpers."""

from __future__ import annotations

import os
import sqlite3
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
LOCAL_CONFIG_PATH = REPO_ROOT / "config" / "local.yaml"

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM = 384

_EMBEDDER = None
_VEC_AVAILABLE: bool | None = None


def load_local_config() -> dict[str, Any]:
    if not LOCAL_CONFIG_PATH.exists():
        return {}
    try:
        with LOCAL_CONFIG_PATH.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def save_local_config(cfg: dict[str, Any]) -> None:
    LOCAL_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOCAL_CONFIG_PATH.open("w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, allow_unicode=True, sort_keys=False)


def get_default_db_path() -> Path:
    env_path = os.environ.get("CRYPTO_PAPER_DB")
    if env_path:
        return Path(env_path).expanduser()
    cfg = load_local_config()
    if cfg.get("cache_path"):
        return Path(str(cfg["cache_path"])).expanduser()
    cache_dir = Path.home() / ".cache" / "crypto-paper-search"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "papers.db"


def get_default_github_repo() -> str:
    env_repo = os.environ.get("CRYPTO_PAPER_GITHUB_REPO", "").strip()
    if env_repo:
        return env_repo
    cfg = load_local_config()
    return str(cfg.get("github_repo", "")).strip()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def serialize_f32(vector: Iterable[float]) -> bytes:
    vals = list(vector)
    return struct.pack(f"{len(vals)}f", *vals)


def get_embedder():
    """Lazy-load fastembed ONNX model (no PyTorch required)."""
    global _EMBEDDER
    if _EMBEDDER is not None:
        return _EMBEDDER
    try:
        from fastembed import TextEmbedding

        _EMBEDDER = TextEmbedding(model_name=EMBEDDING_MODEL_NAME)
        return _EMBEDDER
    except Exception as exc:
        print(f"[warn] fastembed unavailable ({exc}); falling back to BM25-only.", file=sys.stderr)
        return None


def load_sqlite_vec(conn: sqlite3.Connection) -> bool:
    global _VEC_AVAILABLE
    try:
        import sqlite_vec

        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
        _VEC_AVAILABLE = True
        return True
    except Exception as exc:
        if _VEC_AVAILABLE is None:
            print(f"[warn] sqlite-vec unavailable ({exc}); falling back to BM25-only.", file=sys.stderr)
        _VEC_AVAILABLE = False
        return False


def connect_db(db_path: Path | None = None) -> tuple[sqlite3.Connection, bool]:
    path = db_path or get_default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    vec_ok = load_sqlite_vec(conn)
    init_schema(conn, vec_ok)
    return conn, vec_ok


def init_schema(conn: sqlite3.Connection, vec_ok: bool) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id TEXT NOT NULL UNIQUE,
            source TEXT NOT NULL,
            venue_id TEXT NOT NULL,
            venue_name TEXT NOT NULL,
            venue_type TEXT NOT NULL DEFAULT 'preprint',
            title TEXT NOT NULL,
            authors TEXT NOT NULL DEFAULT '',
            abstract TEXT NOT NULL DEFAULT '',
            year INTEGER,
            published_date TEXT DEFAULT '',
            url TEXT NOT NULL,
            pdf_url TEXT DEFAULT '',
            categories TEXT DEFAULT '',
            publication_info TEXT DEFAULT '',
            fetched_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_papers_venue_id ON papers(venue_id);
        CREATE INDEX IF NOT EXISTS idx_papers_source ON papers(source);
        CREATE INDEX IF NOT EXISTS idx_papers_year ON papers(year);
        CREATE INDEX IF NOT EXISTS idx_papers_published_date ON papers(published_date);

        CREATE VIRTUAL TABLE IF NOT EXISTS papers_fts USING fts5(
            title,
            abstract,
            authors,
            venue_name,
            content='papers',
            content_rowid='id',
            tokenize='porter unicode61'
        );

        CREATE TRIGGER IF NOT EXISTS papers_ai AFTER INSERT ON papers BEGIN
            INSERT INTO papers_fts(rowid, title, abstract, authors, venue_name)
            VALUES (new.id, new.title, new.abstract, new.authors, new.venue_name);
        END;

        CREATE TRIGGER IF NOT EXISTS papers_ad AFTER DELETE ON papers BEGIN
            INSERT INTO papers_fts(papers_fts, rowid, title, abstract, authors, venue_name)
            VALUES ('delete', old.id, old.title, old.abstract, old.authors, old.venue_name);
        END;

        CREATE TRIGGER IF NOT EXISTS papers_au AFTER UPDATE ON papers BEGIN
            INSERT INTO papers_fts(papers_fts, rowid, title, abstract, authors, venue_name)
            VALUES ('delete', old.id, old.title, old.abstract, old.authors, old.venue_name);
            INSERT INTO papers_fts(rowid, title, abstract, authors, venue_name)
            VALUES (new.id, new.title, new.abstract, new.authors, new.venue_name);
        END;

        CREATE TABLE IF NOT EXISTS sync_state (
            source_key TEXT PRIMARY KEY,
            last_sync_at TEXT NOT NULL,
            cursor_date TEXT DEFAULT '',
            total_synced INTEGER NOT NULL DEFAULT 0
        );
        """
    )
    if vec_ok:
        conn.execute(
            f"""
            CREATE VIRTUAL TABLE IF NOT EXISTS paper_embeddings USING vec0(
                paper_rowid INTEGER PRIMARY KEY,
                embedding float[{EMBEDDING_DIM}] distance_metric=cosine
            );
            """
        )
    # Seamless schema migration for existing DBs lacking publication_info
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(papers)").fetchall()}
    if "publication_info" not in cols:
        conn.execute("ALTER TABLE papers ADD COLUMN publication_info TEXT DEFAULT ''")
    conn.commit()


def upsert_papers(conn: sqlite3.Connection, records: list[dict[str, Any]]) -> tuple[int, int]:
    """Insert or update paper records. Returns (inserted_count, updated_count)."""
    now = utc_now_iso()
    inserted = 0
    updated = 0
    for rec in records:
        existing = conn.execute(
            "SELECT id, abstract FROM papers WHERE paper_id = ?",
            (rec["paper_id"],),
        ).fetchone()
        if existing is None:
            conn.execute(
                """
                INSERT INTO papers (
                    paper_id, source, venue_id, venue_name, venue_type,
                    title, authors, abstract, year, published_date,
                    url, pdf_url, categories, publication_info, fetched_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["paper_id"],
                    rec["source"],
                    rec["venue_id"],
                    rec["venue_name"],
                    rec.get("venue_type", "preprint"),
                    rec["title"],
                    rec.get("authors", ""),
                    rec.get("abstract", ""),
                    rec.get("year"),
                    rec.get("published_date", ""),
                    rec["url"],
                    rec.get("pdf_url", ""),
                    rec.get("categories", ""),
                    rec.get("publication_info", ""),
                    now,
                    now,
                ),
            )
            inserted += 1
        else:
            new_abstract = rec.get("abstract", "") or existing["abstract"]
            pub_info = rec.get("publication_info", "")
            conn.execute(
                """
                UPDATE papers SET
                    venue_id = ?,
                    venue_name = ?,
                    venue_type = ?,
                    title = ?,
                    authors = ?,
                    abstract = ?,
                    year = COALESCE(?, year),
                    published_date = CASE WHEN ? != '' THEN ? ELSE published_date END,
                    url = ?,
                    pdf_url = CASE WHEN ? != '' THEN ? ELSE pdf_url END,
                    categories = CASE WHEN ? != '' THEN ? ELSE categories END,
                    publication_info = CASE WHEN ? != '' THEN ? ELSE publication_info END,
                    updated_at = ?
                WHERE paper_id = ?
                """,
                (
                    rec["venue_id"],
                    rec["venue_name"],
                    rec.get("venue_type", "preprint"),
                    rec["title"],
                    rec.get("authors", ""),
                    new_abstract,
                    rec.get("year"),
                    rec.get("published_date", ""),
                    rec.get("published_date", ""),
                    rec["url"],
                    rec.get("pdf_url", ""),
                    rec.get("pdf_url", ""),
                    rec.get("categories", ""),
                    rec.get("categories", ""),
                    pub_info,
                    pub_info,
                    now,
                    rec["paper_id"],
                ),
            )
            updated += 1
    conn.commit()
    return inserted, updated


def update_sync_state(
    conn: sqlite3.Connection,
    source_key: str,
    cursor_date: str = "",
    delta_count: int = 0,
) -> None:
    now = utc_now_iso()
    row = conn.execute(
        "SELECT total_synced, cursor_date FROM sync_state WHERE source_key = ?",
        (source_key,),
    ).fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO sync_state (source_key, last_sync_at, cursor_date, total_synced) VALUES (?, ?, ?, ?)",
            (source_key, now, cursor_date, delta_count),
        )
    else:
        final_cursor = cursor_date or row["cursor_date"]
        conn.execute(
            "UPDATE sync_state SET last_sync_at = ?, cursor_date = ?, total_synced = total_synced + ? WHERE source_key = ?",
            (now, final_cursor, delta_count, source_key),
        )
    conn.commit()


def build_missing_embeddings(
    conn: sqlite3.Connection,
    vec_ok: bool,
    batch_size: int = 64,
    limit: int | None = None,
) -> int:
    """Compute embeddings for papers that do not yet have a vector in paper_embeddings."""
    if not vec_ok:
        return 0
    embedder = get_embedder()
    if embedder is None:
        return 0

    sql = """
        SELECT p.id, p.title, p.abstract
        FROM papers p
        LEFT JOIN paper_embeddings e ON e.paper_rowid = p.id
        WHERE e.paper_rowid IS NULL
        ORDER BY p.id DESC
    """
    if limit:
        sql += f" LIMIT {int(limit)}"

    rows = conn.execute(sql).fetchall()
    if not rows:
        return 0

    total = 0
    for start in range(0, len(rows), batch_size):
        chunk = rows[start : start + batch_size]
        texts = [
            f"{r['title']}. {r['abstract'][:1500]}".strip()
            for r in chunk
        ]
        vectors = list(embedder.embed(texts))
        for r, vec in zip(chunk, vectors):
            conn.execute(
                "INSERT OR REPLACE INTO paper_embeddings (paper_rowid, embedding) VALUES (?, ?)",
                (r["id"], serialize_f32(vec)),
            )
        conn.commit()
        total += len(chunk)
    return total
