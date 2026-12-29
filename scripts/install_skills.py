"""One-command cross-platform installer & linker for Cryptographic_AI_SKILLs.

Supports:
1. Selective or full skill mounting (`--skills all`, `--skills search`, `--skills writing`, `--skills search,writing`)
2. Two deployment architectures:
   - `--mode skills` (default): mounts selected `skills/<name>` folders individually into the target agent's
     `skills/` directory. Works universally across Antigravity, Claude Code, Codex, Cursor, and project `.agents/`.
   - `--mode plugin`: mounts the entire repository root as a single native plugin bundle (`plugin.json`) into
     Antigravity's `plugins/cryptographic-ai-skills` (and removes duplicate standalone links to avoid name collisions).
3. Multiple AI clients (`--client antigravity|claude|codex|cursor|workspace` or `--target-dir <path>`).
4. Zero-admin OS links: Directory Junctions (`mklink /J`) on Windows, symbolic links (`ln -s`) on macOS/Linux,
   or physical copies (`--copy`).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
PLUGIN_SLUG = "cryptographic-ai-skills"

SKILL_ALIASES: dict[str, str] = {
    "search": "crypto-paper-search",
    "crypto-paper-search": "crypto-paper-search",
    "paper-search": "crypto-paper-search",
    "writing": "crypto-paper-writing",
    "crypto-paper-writing": "crypto-paper-writing",
    "paper-writing": "crypto-paper-writing",
}

CLIENT_ROOTS: dict[str, Path] = {
    "antigravity": Path.home() / ".gemini" / "config",
    "claude": Path.home() / ".claude",
    "codex": Path.home() / ".codex",
    "cursor": Path.home() / ".cursor",
}


def discover_available_skills() -> list[str]:
    if not SKILLS_ROOT.exists():
        return []
    return sorted(
        p.name
        for p in SKILLS_ROOT.iterdir()
        if p.is_dir() and (p / "SKILL.md").exists()
    )


def resolve_selected_skills(spec: str, available: list[str]) -> list[str]:
    tokens = [t.strip().lower() for t in spec.split(",") if t.strip()]
    if not tokens or "all" in tokens:
        return list(available)
    chosen: list[str] = []
    for tok in tokens:
        canonical = SKILL_ALIASES.get(tok, tok)
        if canonical not in available:
            raise SystemExit(
                f"[error] 未知 Skill `{tok}`。当前可用: {', '.join(available)} (或简写 search / writing / all)"
            )
        if canonical not in chosen:
            chosen.append(canonical)
    return chosen


def is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    if os.name == "nt" and path.exists():
        try:
            # Python 3.8+ Path.is_junction() in 3.12+, fallback via os.readlink
            if hasattr(path, "is_junction") and path.is_junction():
                return True
            os.readlink(path)
            return True
        except OSError:
            return False
    return False


def remove_existing_target(dst: Path, force: bool) -> None:
    if not dst.exists() and not dst.is_symlink():
        return
    if is_link_or_junction(dst):
        if os.name == "nt" and dst.is_dir() and not dst.is_symlink():
            subprocess.run(["cmd", "/c", "rmdir", str(dst)], check=True)
        else:
            dst.unlink()
        return
    if not force:
        raise SystemExit(
            f"[error] 目标路径已存在普通目录: {dst}\n"
            f"        请追加 `--force` 覆盖替换为本仓库的软链接/目录联接。"
        )
    if dst.is_dir():
        shutil.rmtree(dst)
    else:
        dst.unlink()


def link_or_copy_directory(src: Path, dst: Path, use_copy: bool, force: bool) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    remove_existing_target(dst, force=force)

    if use_copy:
        shutil.copytree(
            src,
            dst,
            ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", "*.egg-info", "*.pyc"),
        )
        return "copied"

    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(dst), str(src)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        return "junction"
    else:
        dst.symlink_to(src, target_is_directory=True)
        return "symlink"


def resolve_client_base(client: str, workspace: str, target_dir: str) -> Path:
    if target_dir.strip():
        return Path(target_dir).expanduser().resolve()
    if client == "workspace":
        ws = Path(workspace).expanduser().resolve() if workspace.strip() else Path.cwd()
        return ws / ".agents"
    return CLIENT_ROOTS[client]


def show_status(base_dir: Path, available: list[str]) -> None:
    print(f"Repository Root : {REPO_ROOT}")
    print(f"Target Base Dir : {base_dir}")
    plugin_dst = base_dir / "plugins" / PLUGIN_SLUG
    if plugin_dst.exists() or plugin_dst.is_symlink():
        kind = "link/junction" if is_link_or_junction(plugin_dst) else "directory"
        print(f"  [Plugin Mode] {PLUGIN_SLUG}: INSTALLED ({kind}) -> {plugin_dst}")
    else:
        print(f"  [Plugin Mode] {PLUGIN_SLUG}: not mounted")

    for name in available:
        sdst = base_dir / "skills" / name
        if sdst.exists() or sdst.is_symlink():
            kind = "link/junction" if is_link_or_junction(sdst) else "directory"
            print(f"  [Skill Mode]  {name}: INSTALLED ({kind}) -> {sdst}")
        else:
            print(f"  [Skill Mode]  {name}: not mounted")


def main() -> None:
    available = discover_available_skills()
    parser = argparse.ArgumentParser(
        description="Install or mount Cryptographic_AI_SKILLs into Antigravity, Claude Code, Codex, Cursor, or a workspace."
    )
    parser.add_argument(
        "--skills",
        default="all",
        help="Comma-separated skills to mount in `skills` mode: `all` (default), `search`, `writing`, or exact folder names.",
    )
    parser.add_argument(
        "--mode",
        choices=("skills", "plugin"),
        default="skills",
        help="`skills` (default: mount individual skills, supports selective install & all AI clients) or `plugin` (mount whole repo as one Antigravity/Claude plugin).",
    )
    parser.add_argument(
        "--client",
        choices=("antigravity", "claude", "codex", "cursor", "workspace"),
        default="antigravity",
        help="Target AI client (default: antigravity -> ~/.gemini/config).",
    )
    parser.add_argument(
        "--workspace",
        default="",
        help="Project path when `--client workspace` is chosen (mounts under `<workspace>/.agents/`).",
    )
    parser.add_argument(
        "--target-dir",
        default="",
        help="Optional explicit customization root (overrides `--client`).",
    )
    parser.add_argument(
        "--copy",
        action="store_true",
        help="Copy files instead of creating a Directory Junction / Symlink.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace non-link existing directories at the destination.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove mounted links/directories for the selected skills or plugin.",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Inspect current mount status without modifying anything.",
    )
    args = parser.parse_args()

    base_dir = resolve_client_base(args.client, args.workspace, args.target_dir)

    if args.status:
        show_status(base_dir, available)
        return

    selected = resolve_selected_skills(args.skills, available)

    if args.uninstall:
        plugin_dst = base_dir / "plugins" / PLUGIN_SLUG
        if args.mode == "plugin" and (plugin_dst.exists() or plugin_dst.is_symlink()):
            remove_existing_target(plugin_dst, force=True)
            print(f"[uninstall] 已移除整包插件挂载: {plugin_dst}")
        else:
            for name in selected:
                sdst = base_dir / "skills" / name
                if sdst.exists() or sdst.is_symlink():
                    remove_existing_target(sdst, force=True)
                    print(f"[uninstall] 已移除 Skill 挂载: {sdst}")
        return

    if args.mode == "plugin":
        if args.client in ("codex", "cursor") and not args.target_dir:
            print(
                f"[warn] `{args.client}` 原生推荐 `--mode skills`；若需通用兼容建议改用 `--mode skills`。",
                file=sys.stderr,
            )
        # Clean duplicate standalone skill links so plugin skills don't collide with standalone skills
        for name in available:
            sdst = base_dir / "skills" / name
            if is_link_or_junction(sdst):
                remove_existing_target(sdst, force=True)
                print(f"[clean] 已自动清理重复的独立 Skill 链接以避免命名冲突: {sdst}")
        plugin_dst = base_dir / "plugins" / PLUGIN_SLUG
        method = link_or_copy_directory(REPO_ROOT, plugin_dst, use_copy=args.copy, force=args.force)
        print(f"[ok] 已按 Plugin 整包模式挂载 ({method}): {plugin_dst} -> {REPO_ROOT}")
        print(f"     包含全部 Skills: {', '.join(available)}")
    else:
        # Clean plugin link if switching back from plugin mode to individual skills mode
        plugin_dst = base_dir / "plugins" / PLUGIN_SLUG
        if is_link_or_junction(plugin_dst):
            remove_existing_target(plugin_dst, force=True)
            print(f"[clean] 已自动移除整包 Plugin 链接，切换为独立 Skills 按需挂载模式: {plugin_dst}")
        skills_dst_root = base_dir if args.target_dir.rstrip("/\\").endswith("skills") else (base_dir / "skills")
        for name in selected:
            src = SKILLS_ROOT / name
            dst = skills_dst_root / name
            method = link_or_copy_directory(src, dst, use_copy=args.copy, force=args.force)
            print(f"[ok] 已挂载 Skill `{name}` ({method}): {dst} -> {src}")

    print("\n验证完成！后续仓库执行 `git pull` 后，软链接/目录联接下的全局 Skill 将自动同步生效。")


if __name__ == "__main__":
    main()
