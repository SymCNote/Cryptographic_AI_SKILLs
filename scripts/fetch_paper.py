"""On-demand single-paper PDF fetcher and token-efficient section/keyword reader.

Designed strictly for explicit deep-read requests (e.g., checking attack rounds,
complexity tables, or specific lemmas of a chosen paper), NEVER run automatically
during normal metadata/abstract searches.

Features:
- Resolves pdf_url from local SQLite cache by paper_id (e.g. 'eprint:2026/3535',
  '2026/3535', 'arxiv:2501.12345', or 'doi:...'), or accepts a direct --pdf-url.
- Caches extracted per-page text as JSON next to the local cache DB (<cache_dir>/papers/).
- Supports --outline (section headings + page map), --pages (e.g. '1-3,12'),
  and --query (extracts matching snippets with surrounding context and page numbers).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import httpx

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from db import connect_db, get_default_db_path

USER_AGENT = "CryptoPaperSearchSkill/0.1 (on-demand-reader)"
HEADING_RE = re.compile(
    r"^\s*(?:(?:\d+(?:\.\d+){0,2}|[A-Z])\.?\s+[A-Z][^\n]{2,90}|Abstract|Introduction|Preliminaries|Conclusion|References|Appendix[^\n]{0,60})\s*$"
)


def sanitize_filename(key: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", key).strip("_")[:120]


def resolve_paper_target(
    conn,
    paper_ref: str,
    explicit_pdf_url: str,
) -> tuple[str, str, str]:
    """Return (canonical_id, title, pdf_url)."""
    ref = paper_ref.strip()
    if explicit_pdf_url:
        return (ref or sanitize_filename(explicit_pdf_url)), ref, explicit_pdf_url.strip()

    # Shorthand ePrint ID like '2026/3535'
    m_ep = re.fullmatch(r"(\d{4})/(\d+)", ref)
    if m_ep:
        ref = f"eprint:{m_ep.group(1)}/{m_ep.group(2)}"

    # Direct ePrint URL
    m_ep_url = re.search(r"eprint\.iacr\.org/(\d{4})/(\d+)", ref, re.IGNORECASE)
    if m_ep_url:
        y, n = m_ep_url.group(1), m_ep_url.group(2)
        return f"eprint:{y}/{n}", f"ePrint {y}/{n}", f"https://eprint.iacr.org/{y}/{n}.pdf"

    # Direct arXiv URL or ID
    m_ax = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", ref, re.IGNORECASE)
    if m_ax:
        aid = m_ax.group(1)
        return f"arxiv:{aid}", f"arXiv:{aid}", f"https://arxiv.org/pdf/{aid}.pdf"

    # Lookup in local SQLite cache
    row = conn.execute(
        "SELECT paper_id, title, url, pdf_url FROM papers WHERE paper_id = ? OR url = ? LIMIT 1",
        (ref, ref),
    ).fetchone()
    if row is not None:
        pdf_url = row["pdf_url"] or ""
        if not pdf_url and row["paper_id"].startswith("eprint:"):
            ep = row["paper_id"].split(":", 1)[1]
            pdf_url = f"https://eprint.iacr.org/{ep}.pdf"
        elif not pdf_url and row["paper_id"].startswith("arxiv:"):
            aid = row["paper_id"].split(":", 1)[1]
            pdf_url = f"https://arxiv.org/pdf/{aid}.pdf"
        if not pdf_url:
            raise SystemExit(
                f"[error] 论文 {row['paper_id']} ({row['title']}) 本地记录中暂无公开 PDF 链接；"
                f"如有公开 PDF 地址，请通过 --pdf-url 指定。"
            )
        return row["paper_id"], row["title"], pdf_url

    # Fallback if user passed eprint:YYYY/NNN not yet in DB
    if ref.startswith("eprint:"):
        ep = ref.split(":", 1)[1]
        return ref, ref, f"https://eprint.iacr.org/{ep}.pdf"
    if ref.startswith("arxiv:"):
        aid = ref.split(":", 1)[1]
        return ref, ref, f"https://arxiv.org/pdf/{aid}.pdf"

    raise SystemExit(f"[error] 未在本地缓存找到 `{paper_ref}`，且无法推断 PDF 链接。请传 ePrint 编号或 --pdf-url。")


def extract_pdf_pages(pdf_path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise SystemExit(
            "[error] 缺少 `pypdf` 依赖，请先运行: pip install pypdf"
        ) from exc

    reader = PdfReader(str(pdf_path))
    pages: list[str] = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        # Normalize excessive blank lines while preserving line breaks for headings/tables
        txt = re.sub(r"\r\n?", "\n", txt)
        txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
        pages.append(txt)
    return pages


def get_or_fetch_paper_cache(
    cache_dir: Path,
    paper_id: str,
    title: str,
    pdf_url: str,
    local_pdf: str = "",
    force_refresh: bool = False,
) -> dict[str, Any]:
    papers_dir = cache_dir / "papers"
    papers_dir.mkdir(parents=True, exist_ok=True)
    stem = sanitize_filename(paper_id)
    json_path = papers_dir / f"{stem}.json"
    pdf_path = papers_dir / f"{stem}.pdf"

    if json_path.exists() and not force_refresh and not local_pdf:
        with json_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    if local_pdf:
        src_pdf = Path(local_pdf).expanduser()
        if not src_pdf.exists():
            raise SystemExit(f"[error] 指定的本地 PDF 不存在: {src_pdf}")
        pages = extract_pdf_pages(src_pdf)
    else:
        headers = {"User-Agent": USER_AGENT}
        with httpx.Client(headers=headers, follow_redirects=True, timeout=60.0) as client:
            resp = client.get(pdf_url)
            if resp.status_code in (401, 403):
                raise SystemExit(
                    f"[blocked] 目标站点限制了自动下载 PDF (HTTP {resp.status_code}): {pdf_url}\n"
                    f"请在浏览器打开上述链接下载 PDF 后，使用 --local-pdf 进行解析与缓存：\n"
                    f"  python scripts/fetch_paper.py \"{paper_id}\" --local-pdf \"<本地PDF路径>\" --outline"
                )
            resp.raise_for_status()
            pdf_path.write_bytes(resp.content)

        pages = extract_pdf_pages(pdf_path)
        # Remove raw downloaded PDF after text extraction to keep local cache tiny
        try:
            pdf_path.unlink(missing_ok=True)
        except Exception:
            pass

    data = {
        "paper_id": paper_id,
        "title": title,
        "pdf_url": pdf_url or str(local_pdf),
        "num_pages": len(pages),
        "pages": pages,
    }
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return data


def build_outline(pages: list[str]) -> list[dict[str, Any]]:
    outline: list[dict[str, Any]] = []
    seen: set[tuple[int, str]] = set()
    for idx, text in enumerate(pages, start=1):
        for line in text.splitlines():
            clean = line.strip()
            if not clean or len(clean) > 100:
                continue
            if HEADING_RE.match(clean):
                key = (idx, clean.lower())
                if key not in seen:
                    seen.add(key)
                    outline.append({"page": idx, "heading": clean})
    return outline[:60]


def parse_page_spec(spec: str, max_page: int) -> list[int]:
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            if a.strip().isdigit() and b.strip().isdigit():
                start, end = max(1, int(a)), min(max_page, int(b))
                pages.update(range(start, end + 1))
        elif part.isdigit():
            p = int(part)
            if 1 <= p <= max_page:
                pages.add(p)
    return sorted(pages)


def search_in_pages(
    pages: list[str],
    queries: list[str],
    context_chars: int = 450,
    max_hits: int = 12,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    patterns = [re.compile(re.escape(q.strip()), re.IGNORECASE) for q in queries if q.strip()]
    if not patterns:
        return hits

    for page_num, text in enumerate(pages, start=1):
        for pat in patterns:
            for m in pat.finditer(text):
                start = max(0, m.start() - context_chars)
                end = min(len(text), m.end() + context_chars)
                snippet = text[start:end].strip()
                hits.append(
                    {
                        "page": page_num,
                        "matched": pat.pattern.replace("\\", ""),
                        "snippet": snippet,
                    }
                )
                if len(hits) >= max_hits:
                    return hits
    return hits


def main() -> None:
    parser = argparse.ArgumentParser(
        description="On-demand single-paper PDF fetcher & token-efficient section/keyword reader."
    )
    parser.add_argument(
        "paper",
        help="Paper ID (e.g. eprint:2026/3535, 2026/3535, arxiv:2501.12345, doi:...) or URL.",
    )
    parser.add_argument("--pdf-url", default="", help="Optional direct PDF URL override.")
    parser.add_argument("--local-pdf", default="", help="Optional local PDF file path (use when remote host restricts auto-download).")
    parser.add_argument("--outline", action="store_true", help="Return detected section outline and page stats.")
    parser.add_argument("--pages", default="", help="Specific page numbers/ranges to read, e.g. '1-2,10'.")
    parser.add_argument(
        "--query",
        nargs="+",
        default=[],
        help="Search keywords/phrases inside the paper and return matching excerpts with page numbers.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=12000,
        help="Max total characters returned for --pages mode (default: 12000).",
    )
    parser.add_argument("--refresh", action="store_true", help="Re-download and re-parse PDF.")
    parser.add_argument("--db", default="", help="Optional custom SQLite DB path.")
    args = parser.parse_args()

    db_path = Path(args.db).expanduser() if args.db else get_default_db_path()
    conn, _ = connect_db(db_path)

    paper_id, title, pdf_url = resolve_paper_target(conn, args.paper, args.pdf_url)
    data = get_or_fetch_paper_cache(
        db_path.parent,
        paper_id,
        title,
        pdf_url,
        local_pdf=args.local_pdf,
        force_refresh=args.refresh,
    )
    pages: list[str] = data["pages"]

    out: dict[str, Any] = {
        "paper_id": data["paper_id"],
        "title": data["title"],
        "pdf_url": data["pdf_url"],
        "num_pages": data["num_pages"],
    }

    if args.outline or (not args.pages and not args.query):
        out["outline"] = build_outline(pages)
        out["page_char_counts"] = [len(p) for p in pages]

    if args.query:
        out["matches"] = search_in_pages(pages, args.query)

    if args.pages:
        selected = parse_page_spec(args.pages, len(pages))
        extracted: list[dict[str, Any]] = []
        used = 0
        for pno in selected:
            txt = pages[pno - 1]
            if used + len(txt) > args.max_chars:
                remain = max(0, args.max_chars - used)
                if remain > 0:
                    extracted.append({"page": pno, "text": txt[:remain], "truncated": True})
                break
            extracted.append({"page": pno, "text": txt, "truncated": False})
            used += len(txt)
        out["pages_content"] = extracted

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
