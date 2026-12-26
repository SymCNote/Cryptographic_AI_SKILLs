"""Inspect local cache statistics, sync freshness, and vector index coverage."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from db import connect_db, get_default_db_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Show local paper cache status.")
    parser.add_argument("--json", action="store_true", help="Output as JSON.")
    parser.add_argument("--db", default="", help="Optional custom SQLite DB path.")
    args = parser.parse_args()

    db_path = Path(args.db).expanduser() if args.db else get_default_db_path()
    conn, vec_ok = connect_db(db_path)

    total_papers = conn.execute("SELECT COUNT(*) AS c FROM papers").fetchone()["c"]
    total_embeddings = (
        conn.execute("SELECT COUNT(*) AS c FROM paper_embeddings").fetchone()["c"]
        if vec_ok
        else 0
    )
    by_venue = [
        dict(r)
        for r in conn.execute(
            "SELECT venue_id, venue_name, COUNT(*) AS count, "
            "MIN(published_date) AS earliest_date, MAX(published_date) AS latest_date "
            "FROM papers GROUP BY venue_id, venue_name ORDER BY count DESC"
        ).fetchall()
    ]
    sync_states = [
        dict(r)
        for r in conn.execute(
            "SELECT source_key, last_sync_at, cursor_date, total_synced FROM sync_state ORDER BY source_key"
        ).fetchall()
    ]

    info = {
        "db_path": str(db_path),
        "sqlite_vec_available": vec_ok,
        "total_papers": total_papers,
        "total_embeddings": total_embeddings,
        "sync_states": sync_states,
        "by_venue": by_venue,
    }

    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"DB Path:          {info['db_path']}")
        print(f"Total Papers:     {info['total_papers']}")
        print(f"Total Embeddings: {info['total_embeddings']} (sqlite-vec={vec_ok})")
        print("\nSync History:")
        for s in sync_states:
            print(f"  - {s['source_key']}: last_sync={s['last_sync_at']}, cursor={s['cursor_date']}, synced={s['total_synced']}")
        print("\nCached Venues:")
        for v in by_venue:
            print(f"  - {v['venue_name']} ({v['venue_id']}): {v['count']} papers ({v['earliest_date']} ~ {v['latest_date']})")


if __name__ == "__main__":
    main()
