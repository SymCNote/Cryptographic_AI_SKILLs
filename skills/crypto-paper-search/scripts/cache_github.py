"""Push/pull local SQLite paper cache to/from a GitHub Release asset (cache-latest).

Design goals:
- Keeps Git commit history tiny and conflict-free (binary DB lives in GitHub Release, not Git tree).
- Supports user-configurable local cache path (--db or config/local.yaml).
- Pulls safely with --merge (default when local DB exists) or --replace.
- Pushes via GitHub REST API (GITHUB_TOKEN) or GitHub CLI (`gh`) if installed.
"""

from __future__ import annotations

import argparse
import gzip
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import httpx

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from db import (
    LOCAL_CONFIG_PATH,
    build_missing_embeddings,
    connect_db,
    get_default_db_path,
    get_default_github_repo,
    load_local_config,
    save_local_config,
    upsert_papers,
)

DEFAULT_TAG = "cache-latest"
ASSET_NAME = "papers-cache.db.gz"
USER_AGENT = "CryptoPaperSearchSkill/0.1"


def infer_git_repo() -> str:
    """Try to infer 'owner/repo' from git remote origin URL."""
    try:
        out = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            cwd=str(SCRIPT_DIR.parent),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except Exception:
        return ""
    # Handle https://github.com/owner/repo(.git) or git@github.com:owner/repo(.git)
    for prefix in ("https://github.com/", "http://github.com/", "git@github.com:"):
        if out.startswith(prefix):
            slug = out[len(prefix) :].strip("/")
            if slug.endswith(".git"):
                slug = slug[:-4]
            if slug.count("/") == 1:
                return slug
    return ""


def resolve_repo(explicit_repo: str) -> str:
    repo = explicit_repo.strip() or get_default_github_repo() or infer_git_repo()
    if not repo or "/" not in repo:
        raise SystemExit(
            "[error] 未指定 GitHub 仓库 (owner/repo)。请传 --repo owner/repo，"
            "或先运行: python scripts/cache_github.py config --repo owner/repo"
        )
    return repo


def resolve_db_path(explicit_db: str) -> Path:
    if explicit_db.strip():
        p = Path(explicit_db).expanduser()
        if p.is_dir() or explicit_db.endswith(("/", "\\")):
            p = p / "papers.db"
        return p
    return get_default_db_path()


def snapshot_and_gzip(db_path: Path, out_gz: Path) -> None:
    """Create a WAL-safe SQLite snapshot and gzip-compress it."""
    if not db_path.exists():
        raise SystemExit(f"[error] 本地缓存文件不存在: {db_path}")
    with tempfile.TemporaryDirectory() as tmpdir:
        snap_path = Path(tmpdir) / "snapshot.db"
        src = sqlite3.connect(str(db_path))
        dst = sqlite3.connect(str(snap_path))
        try:
            src.backup(dst)
        finally:
            dst.close()
            src.close()
        with snap_path.open("rb") as f_in, gzip.open(out_gz, "wb", compresslevel=6) as f_out:
            shutil.copyfileobj(f_in, f_out)


def merge_sqlite_dbs(target_db: Path, incoming_db: Path, rebuild_vectors: bool = True) -> dict[str, int]:
    """Safely merge papers and sync_state from incoming_db into target_db."""
    conn, vec_ok = connect_db(target_db)
    src = sqlite3.connect(str(incoming_db))
    src.row_factory = sqlite3.Row
    try:
        rows = src.execute("SELECT * FROM papers").fetchall()
        records = [dict(r) for r in rows]
        inserted, updated = upsert_papers(conn, records)

        # Merge sync_state keeping the newer last_sync_at
        try:
            src_states = src.execute("SELECT * FROM sync_state").fetchall()
            for st in src_states:
                cur = conn.execute(
                    "SELECT last_sync_at FROM sync_state WHERE source_key = ?",
                    (st["source_key"],),
                ).fetchone()
                if cur is None or (st["last_sync_at"] or "") > (cur["last_sync_at"] or ""):
                    conn.execute(
                        "INSERT OR REPLACE INTO sync_state (source_key, last_sync_at, cursor_date, total_synced) "
                        "VALUES (?, ?, ?, ?)",
                        (st["source_key"], st["last_sync_at"], st["cursor_date"], st["total_synced"]),
                    )
            conn.commit()
        except Exception:
            pass
    finally:
        src.close()

    built_vecs = build_missing_embeddings(conn, vec_ok) if rebuild_vectors else 0
    return {"inserted": inserted, "updated": updated, "embeddings_built": built_vecs}


def cmd_config(args: argparse.Namespace) -> None:
    cfg = load_local_config()
    changed = False
    if args.cache_path:
        p = Path(args.cache_path).expanduser()
        if p.is_dir() or args.cache_path.endswith(("/", "\\")):
            p = p / "papers.db"
        cfg["cache_path"] = str(p)
        changed = True
    if args.repo:
        cfg["github_repo"] = args.repo.strip()
        changed = True
    if changed:
        save_local_config(cfg)
        print(f"[config] 已保存本地配置到: {LOCAL_CONFIG_PATH}")
    print(f"Cache Path:  {get_default_db_path()}")
    print(f"GitHub Repo: {get_default_github_repo() or infer_git_repo() or '(未设置)'}")


def cmd_pull(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    db_path = resolve_db_path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    tag = args.tag

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    direct_url = f"https://github.com/{repo}/releases/download/{tag}/{ASSET_NAME}"
    print(f"[pull] 正在拉取 GitHub Release: {repo} ({tag})...")

    with httpx.Client(headers=headers, follow_redirects=True, timeout=120.0) as client:
        dl_url = ""
        dl_headers = {"User-Agent": USER_AGENT, "Accept": "application/octet-stream"}
        if token:
            dl_headers["Authorization"] = f"Bearer {token}"
            api_url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
            resp = client.get(api_url)
            if resp.status_code == 404:
                raise SystemExit(
                    f"[error] 仓库 {repo} 中尚未找到 Release `{tag}`。请先执行一次 push 或运行 GitHub Actions。"
                )
            resp.raise_for_status()
            release = resp.json()
            asset = next((a for a in release.get("assets", []) if a.get("name") == ASSET_NAME), None)
            if not asset:
                raise SystemExit(f"[error] Release `{tag}` 中未找到资产文件 `{ASSET_NAME}`。")
            dl_url = asset["url"]
            print(f"[pull] 正在下载 {ASSET_NAME} ({asset.get('size', 0) / 1024 / 1024:.2f} MB)...")
        else:
            # Public repo direct release URL bypasses api.github.com 60 req/hr rate limit
            dl_url = direct_url
            print(f"[pull] 正在通过 Release 直链下载 {ASSET_NAME}...")

        with tempfile.TemporaryDirectory() as tmpdir:
            gz_path = Path(tmpdir) / ASSET_NAME
            raw_db = Path(tmpdir) / "incoming.db"
            with client.stream("GET", dl_url, headers=dl_headers) as r:
                if r.status_code == 404:
                    raise SystemExit(
                        f"[error] 未找到 Release 资产 `{ASSET_NAME}` ({repo} / {tag})；"
                        f"若是私有仓库，请设置环境变量 GITHUB_TOKEN 后重试。"
                    )
                r.raise_for_status()
                with gz_path.open("wb") as f:
                    for chunk in r.iter_bytes():
                        f.write(chunk)
            print(f"[pull] 下载完成 ({gz_path.stat().st_size / 1024 / 1024:.2f} MB)，正在解压...")
            with gzip.open(gz_path, "rb") as f_in, raw_db.open("wb") as f_out:
                shutil.copyfileobj(f_in, f_out)

            if args.replace or not db_path.exists():
                shutil.copy2(raw_db, db_path)
                print(f"[pull] 已直接写入本地缓存: {db_path}")
            else:
                stats = merge_sqlite_dbs(db_path, raw_db, rebuild_vectors=not args.no_embed)
                print(
                    f"[pull] 已安全合并到本地缓存 {db_path}: "
                    f"inserted={stats['inserted']}, updated={stats['updated']}, "
                    f"embeddings_built={stats['embeddings_built']}"
                )


def push_via_gh(repo: str, tag: str, gz_path: Path) -> bool:
    if not shutil.which("gh"):
        return False
    # Check if release exists; create if not
    check = subprocess.run(
        ["gh", "release", "view", tag, "--repo", repo],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if check.returncode != 0:
        subprocess.run(
            [
                "gh",
                "release",
                "create",
                tag,
                str(gz_path),
                "--repo",
                repo,
                "--title",
                "Cryptography Paper Search Cache (Latest)",
                "--notes",
                "Automated & shared SQLite cache for crypto-paper-search-skill.",
            ],
            check=True,
        )
    else:
        subprocess.run(
            ["gh", "release", "upload", tag, str(gz_path), "--repo", repo, "--clobber"],
            check=True,
        )
    return True


def push_via_api(repo: str, tag: str, gz_path: Path, token: str) -> None:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
    }
    with httpx.Client(headers=headers, follow_redirects=True, timeout=120.0) as client:
        rel_url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
        resp = client.get(rel_url)
        if resp.status_code == 404:
            create_resp = client.post(
                f"https://api.github.com/repos/{repo}/releases",
                json={
                    "tag_name": tag,
                    "name": "Cryptography Paper Search Cache (Latest)",
                    "body": "Automated & shared SQLite cache for crypto-paper-search-skill.",
                    "draft": False,
                    "prerelease": False,
                },
            )
            create_resp.raise_for_status()
            release = create_resp.json()
        else:
            resp.raise_for_status()
            release = resp.json()

        # Delete existing asset with same name before uploading fresh one
        for asset in release.get("assets", []):
            if asset.get("name") == ASSET_NAME:
                del_resp = client.delete(asset["url"])
                del_resp.raise_for_status()

        upload_base = release["upload_url"].split("{")[0]
        upload_headers = {
            "User-Agent": USER_AGENT,
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/gzip",
        }
        data = gz_path.read_bytes()
        up_resp = client.post(
            f"{upload_base}?name={ASSET_NAME}",
            headers=upload_headers,
            content=data,
        )
        up_resp.raise_for_status()


def cmd_push(args: argparse.Namespace) -> None:
    repo = resolve_repo(args.repo)
    db_path = resolve_db_path(args.db)
    tag = args.tag

    with tempfile.TemporaryDirectory() as tmpdir:
        gz_path = Path(tmpdir) / ASSET_NAME
        print(f"[push] 正在打包本地缓存: {db_path} ...")
        snapshot_and_gzip(db_path, gz_path)
        size_mb = gz_path.stat().st_size / 1024 / 1024
        print(f"[push] 压缩完成 ({size_mb:.2f} MB)，正在上传到 GitHub Release {repo} ({tag})...")

        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if token:
            push_via_api(repo, tag, gz_path, token)
        elif push_via_gh(repo, tag, gz_path):
            pass
        else:
            raise SystemExit(
                "[error] 上传需要认证：请设置环境变量 GITHUB_TOKEN（带 repo/contents:write 权限），"
                "或安装并登录 GitHub CLI (`gh auth login`)。"
            )
    print(f"[push] 上传成功！全组成员现在可随时通过 `pull` 获取最新缓存。")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage local cache path and GitHub Release cache sync.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_cfg = sub.add_parser("config", help="View or set default local cache path and GitHub repo.")
    p_cfg.add_argument("--cache-path", default="", help="Set default local SQLite cache path or directory.")
    p_cfg.add_argument("--repo", default="", help="Set default GitHub repo (owner/repo).")
    p_cfg.set_defaults(func=cmd_config)

    p_pull = sub.add_parser("pull", help="Pull latest shared cache from GitHub Release at any time.")
    p_pull.add_argument("--repo", default="", help="GitHub repo (owner/repo).")
    p_pull.add_argument("--db", default="", help="Target local cache file or directory.")
    p_pull.add_argument("--tag", default=DEFAULT_TAG, help=f"Release tag (default: {DEFAULT_TAG}).")
    p_pull.add_argument("--replace", action="store_true", help="Replace local DB directly instead of merging.")
    p_pull.add_argument("--no-embed", action="store_true", help="Skip building embeddings for newly merged papers.")
    p_pull.set_defaults(func=cmd_pull)

    p_push = sub.add_parser("push", help="Push local cache snapshot to GitHub Release.")
    p_push.add_argument("--repo", default="", help="GitHub repo (owner/repo).")
    p_push.add_argument("--db", default="", help="Source local cache file or directory.")
    p_push.add_argument("--tag", default=DEFAULT_TAG, help=f"Release tag (default: {DEFAULT_TAG}).")
    p_push.set_defaults(func=cmd_push)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
