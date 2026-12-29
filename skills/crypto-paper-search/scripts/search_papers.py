"""Hybrid search (FTS5 BM25 + sqlite-vec cosine + RRF) with batch query expansion and optional live arXiv supplement."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from db import connect_db, get_embedder, serialize_f32, upsert_papers
from sync_papers import (
    ARXIV_API_URL,
    DBLP_API_URL,
    USER_AGENT,
    clean_text,
    extract_year,
    fetch_eprint_pub_info,
    parse_arxiv_feed,
)
from venues import detect_venue_from_pub_info, get_all_venues, get_venue_map, venue_sort_key

RRF_K = 60.0


def build_fts_query(raw_query: str) -> str:
    """Convert a natural/keyword query into a safe FTS5 MATCH expression."""
    # Preserve quoted phrases; quote tokens containing hyphens or special chars.
    tokens = re.findall(r'"[^"]+"|\S+', raw_query.strip())
    parts: list[str] = []
    for tok in tokens:
        if tok.upper() in ("AND", "OR", "NOT"):
            parts.append(tok.upper())
            continue
        if tok.startswith('"') and tok.endswith('"'):
            inner = tok[1:-1].replace('"', "").strip()
            if inner:
                parts.append(f'"{inner}"')
        else:
            cleaned = re.sub(r'["*^():]', "", tok).strip()
            if not cleaned:
                continue
            if "-" in cleaned or "/" in cleaned or "." in cleaned:
                parts.append(f'"{cleaned}"')
            else:
                parts.append(cleaned)
    return " ".join(parts)


def parse_span(span_str: str) -> tuple[str | None, str | None]:
    """Parse span like '7d', '2 weeks', '6 months', '2y', '2024-2026', or 'all' into (date_from, date_to)."""
    if not span_str:
        return None, None
    s = span_str.strip().lower()
    if s in ("all", "any", "none", "*"):
        return None, None

    # Explicit year range: 2024-2026 or single year: 2025
    m_range = re.fullmatch(r"((?:19|20)\d{2})\s*[-~to]+\s*((?:19|20)\d{2})", s)
    if m_range:
        y1, y2 = m_range.group(1), m_range.group(2)
        return f"{y1}-01-01", f"{y2}-12-31"
    m_year = re.fullmatch(r"(19|20)\d{2}", s)
    if m_year:
        y = m_year.group(0)
        return f"{y}-01-01", f"{y}-12-31"

    # Relative duration: 7d / 7 days / 2w / 2 weeks / 6m / 6 months / 2y / 2 years
    m_rel = re.fullmatch(r"(\d+)\s*(d|day|days|w|week|weeks|m|mo|mon|month|months|y|yr|yrs|year|years)", s)
    if m_rel:
        amount = int(m_rel.group(1))
        unit = m_rel.group(2)
        now = datetime.now(timezone.utc)
        if unit.startswith("d"):
            start = now - timedelta(days=amount)
        elif unit.startswith("w"):
            start = now - timedelta(weeks=amount)
        elif unit.startswith("m"):
            start = now - timedelta(days=amount * 30)
        else:
            start = now - timedelta(days=amount * 365)
        return start.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d")

    raise ValueError(f"Unsupported --span format: {span_str!r}. Use e.g. '7d', '2w', '6 months', '2y', '2024-2026', or 'all'.")


def filter_clause(
    venue_ids: list[str],
    exclude_venue_ids: list[str],
    venue_types: list[str],
    cacr_grades: set[str],
    ccf_grades: set[str],
    keep_preprints: bool,
    year_from: int | None,
    year_to: int | None,
    date_from: str | None,
    date_to: str | None,
    venue_map: dict[str, dict[str, Any]],
) -> tuple[str, list[Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    allowed_ids: set[str] | None = set(venue_ids) if venue_ids else None
    if cacr_grades or ccf_grades:
        grade_matched = set()
        for vid, v in venue_map.items():
            if keep_preprints and v.get("type") == "preprint":
                grade_matched.add(vid)
                continue
            ok_cacr = (not cacr_grades) or (v.get("cacr", "—") in cacr_grades)
            ok_ccf = (not ccf_grades) or (v.get("ccf", "—") in ccf_grades)
            if ok_cacr and ok_ccf:
                grade_matched.add(vid)
        allowed_ids = grade_matched if allowed_ids is None else (allowed_ids & grade_matched)

    if allowed_ids is not None:
        if exclude_venue_ids:
            allowed_ids -= set(exclude_venue_ids)
        if not allowed_ids:
            clauses.append("1 = 0")
        else:
            placeholders = ",".join("?" for _ in allowed_ids)
            clauses.append(f"p.venue_id IN ({placeholders})")
            params.extend(sorted(allowed_ids))
    elif exclude_venue_ids:
        placeholders = ",".join("?" for _ in exclude_venue_ids)
        clauses.append(f"p.venue_id NOT IN ({placeholders})")
        params.extend(sorted(set(exclude_venue_ids)))

    if venue_types:
        placeholders = ",".join("?" for _ in venue_types)
        clauses.append(f"p.venue_type IN ({placeholders})")
        params.extend(venue_types)

    if year_from is not None:
        clauses.append("p.year >= ?")
        params.append(year_from)
    if year_to is not None:
        clauses.append("p.year <= ?")
        params.append(year_to)
    if date_from:
        clauses.append("(p.published_date >= ? OR (p.published_date = '' AND p.year >= ?))")
        params.extend([date_from, int(date_from[:4])])
    if date_to:
        clauses.append("(p.published_date <= ? OR (p.published_date = '' AND p.year <= ?))")
        params.extend([date_to, int(date_to[:4])])

    return (" AND ".join(clauses) if clauses else "1 = 1"), params


def search_bm25(
    conn,
    query: str,
    where_sql: str,
    where_params: list[Any],
    top_k: int = 50,
) -> list[int]:
    fts_q = build_fts_query(query)
    if not fts_q:
        return []
    sql = f"""
        SELECT p.id
        FROM papers_fts
        JOIN papers p ON p.id = papers_fts.rowid
        WHERE papers_fts MATCH ? AND ({where_sql})
        ORDER BY bm25(papers_fts, 4.0, 2.0, 1.0, 0.5)
        LIMIT ?
    """
    try:
        rows = conn.execute(sql, [fts_q, *where_params, top_k]).fetchall()
        return [r["id"] for r in rows]
    except Exception as exc:
        print(f"[warn] FTS5 query failed for {query!r}: {exc}", file=sys.stderr)
        return []


def search_vector(
    conn,
    vec_ok: bool,
    query: str,
    where_sql: str,
    where_params: list[Any],
    top_k: int = 50,
) -> list[int]:
    if not vec_ok:
        return []
    count_row = conn.execute("SELECT COUNT(*) AS c FROM paper_embeddings").fetchone()
    if not count_row or count_row["c"] == 0:
        return []
    embedder = get_embedder()
    if embedder is None:
        return []

    q_vec = next(embedder.embed([query]))
    q_bytes = serialize_f32(q_vec)
    # Fetch slightly more KNN candidates before metadata filtering
    knn_k = max(top_k * 3, 100)
    sql = f"""
        SELECT p.id
        FROM (
            SELECT paper_rowid, distance
            FROM paper_embeddings
            WHERE embedding MATCH ?
              AND k = ?
            ORDER BY distance
        ) v
        JOIN papers p ON p.id = v.paper_rowid
        WHERE ({where_sql})
        ORDER BY v.distance
        LIMIT ?
    """
    try:
        rows = conn.execute(sql, [q_bytes, knn_k, *where_params, top_k]).fetchall()
        return [r["id"] for r in rows]
    except Exception as exc:
        print(f"[warn] Vector query failed for {query!r}: {exc}", file=sys.stderr)
        return []


def live_search_arxiv(queries: list[str], max_per_query: int = 10) -> list[dict[str, Any]]:
    """On-demand cross-domain arXiv API search for queries (supplements local cs.CR cache)."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(headers=headers, follow_redirects=True) as client:
        for idx, q in enumerate(queries[:3]):
            if idx > 0:
                time.sleep(3.0)  # polite arXiv rate limit
            params = {
                "search_query": f'all:"{q}"' if " " in q else f"all:{q}",
                "sortBy": "relevance",
                "sortOrder": "descending",
                "start": "0",
                "max_results": str(max_per_query),
            }
            try:
                resp = client.get(ARXIV_API_URL, params=params, timeout=30.0)
                resp.raise_for_status()
                items = parse_arxiv_feed(resp.text)
                for item in items:
                    if item["paper_id"] not in seen:
                        seen.add(item["paper_id"])
                        results.append(item)
            except Exception as exc:
                print(f"[warn] Live arXiv query failed for {q!r}: {exc}", file=sys.stderr)
    return results


def reconstruct_openalex_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Reconstruct plain-text abstract from OpenAlex abstract_inverted_index."""
    if not inverted_index:
        return ""
    pos_words: list[tuple[int, str]] = []
    for word, positions in inverted_index.items():
        for p in positions:
            pos_words.append((p, word))
    if not pos_words:
        return ""
    pos_words.sort(key=lambda x: x[0])
    return clean_text(" ".join(w for _, w in pos_words))


def match_venue_from_metadata(
    source_name: str,
    issns: list[str],
    url: str,
    all_venues: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Match an OpenAlex/Crossref venue against authoritative config/venues.yaml."""
    url_l = (url or "").lower()
    src_l = (source_name or "").lower()

    if "eprint.iacr.org" in url_l or "iacr cryptology eprint" in src_l or "cryptology eprint" in src_l:
        return next((v for v in all_venues if v["id"] == "eprint"), None)
    if "arxiv.org" in url_l or src_l == "arxiv" or "arxiv (" in src_l:
        return next((v for v in all_venues if v["id"] == "arxiv"), None)

    norm_issns = {i.strip().upper() for i in (issns or []) if i}
    for v in all_venues:
        v_issns = {i.strip().upper() for i in (v.get("issn") or [])}
        if norm_issns and v_issns and (norm_issns & v_issns):
            return v

    # Name / acronym match for conferences & journals
    if src_l:
        for v in all_venues:
            if v["type"] == "preprint":
                continue
            v_name = v.get("name", "").lower()
            v_full = v.get("full_name", "").lower()
            if v_full and v_full in src_l:
                return v
            if v_name and len(v_name) >= 3 and re.search(rf"\b{re.escape(v_name)}\b", src_l):
                return v
    return None


def normalize_title(title: str) -> str:
    return re.sub(r"\W+", "", (title or "").lower())


def enrich_papers_abstracts_and_venues(
    conn,
    papers: list[dict[str, Any]],
    all_venues: list[dict[str, Any]],
    allow_network: bool = True,
) -> int:
    """Enrich missing abstracts and resolve generic LNCS venues via:
    1) Local ePrint title matching (instant, 0 network)
    2) Semantic Scholar official batch API by DOI (single fast HTTP request)
    Returns count of papers enriched.
    """
    enriched = 0
    if not papers:
        return 0

    # 1. Local ePrint title index (instant)
    eprint_rows = conn.execute(
        "SELECT title, abstract, pdf_url FROM papers WHERE venue_id = 'eprint' AND abstract != ''"
    ).fetchall()
    eprint_by_title = {normalize_title(r["title"]): r for r in eprint_rows}

    need_s2: list[tuple[dict[str, Any], str]] = []
    for p in papers:
        if not p.get("abstract"):
            hit = eprint_by_title.get(normalize_title(p.get("title", "")))
            if hit:
                p["abstract"] = hit["abstract"]
                if not p.get("pdf_url") and hit["pdf_url"]:
                    p["pdf_url"] = hit["pdf_url"]
                enriched += 1

        # Queue for Semantic Scholar if still missing abstract OR venue is generic LNCS/other_crypto
        needs_abs = not p.get("abstract")
        needs_venue = p.get("venue_id") == "other_crypto"
        if allow_network and (needs_abs or needs_venue):
            doi = ""
            pid = p.get("paper_id", "")
            if pid.startswith("doi:"):
                doi = pid[4:]
            else:
                m = re.search(r"doi\.org/(10\.[^\s]+)", p.get("url", ""), re.IGNORECASE)
                if m:
                    doi = m.group(1)
            if doi:
                need_s2.append((p, f"DOI:{doi}"))

    if not need_s2:
        return enriched

    # 2. Semantic Scholar official batch endpoint (up to 100 papers per POST)
    headers = {"User-Agent": USER_AGENT}
    s2_api_key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if s2_api_key:
        headers["x-api-key"] = s2_api_key

    with httpx.Client(headers=headers, follow_redirects=True, timeout=30.0) as client:
        for start in range(0, len(need_s2), 50):
            batch = need_s2[start : start + 50]
            ids = [doi_id for _, doi_id in batch]
            try:
                resp = client.post(
                    "https://api.semanticscholar.org/graph/v1/paper/batch",
                    params={"fields": "title,abstract,venue,publicationVenue,openAccessPdf"},
                    json={"ids": ids},
                )
                if resp.status_code == 429:
                    time.sleep(2.0)
                    resp = client.post(
                        "https://api.semanticscholar.org/graph/v1/paper/batch",
                        params={"fields": "title,abstract,venue,publicationVenue,openAccessPdf"},
                        json={"ids": ids},
                    )
                resp.raise_for_status()
                s2_items = resp.json()
            except Exception as exc:
                print(f"[warn] Semantic Scholar batch enrich failed: {exc}", file=sys.stderr)
                continue

            if not isinstance(s2_items, list):
                continue

            for (p, _), s2 in zip(batch, s2_items):
                if not isinstance(s2, dict):
                    continue
                changed = False
                if not p.get("abstract") and s2.get("abstract"):
                    p["abstract"] = clean_text(s2["abstract"])
                    changed = True

                oa_pdf = (s2.get("openAccessPdf") or {}).get("url")
                if not p.get("pdf_url") and oa_pdf:
                    p["pdf_url"] = oa_pdf
                    changed = True

                # Resolve generic LNCS venue to real conference/journal in config/venues.yaml
                if p.get("venue_id") == "other_crypto":
                    pub_v = s2.get("publicationVenue") or {}
                    cand_names = [
                        s2.get("venue") or "",
                        pub_v.get("name") or "",
                        *(pub_v.get("alternate_names") or []),
                    ]
                    cand_issns = [i for i in [pub_v.get("issn")] if i]
                    for cname in cand_names:
                        if not cname:
                            continue
                        mv = match_venue_from_metadata(cname, cand_issns, p.get("url", ""), all_venues)
                        if mv is not None and mv["id"] != "other_crypto":
                            p["venue_id"] = mv["id"]
                            p["venue_name"] = mv["name"]
                            p["venue_type"] = mv["type"]
                            changed = True
                            break
                    # Even if not in our 35-venue list, replace generic LNCS with actual conference name if available
                    if p.get("venue_id") == "other_crypto" and s2.get("venue"):
                        real_v = clean_text(s2["venue"])
                        if real_v and "lecture notes" not in real_v.lower():
                            p["venue_name"] = real_v
                            changed = True

                if changed:
                    enriched += 1

    return enriched


def live_search_openalex_and_crossref(
    queries: list[str],
    date_from: str | None,
    date_to: str | None,
    exclude_venue_ids: list[str],
    max_per_query: int = 100,
) -> list[dict[str, Any]]:
    """Query official OpenAlex + Crossref APIs for multi-year recall across ePrint and configured venues."""
    all_venues = get_all_venues()
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_titles: set[str] = set()
    headers = {"User-Agent": USER_AGENT}

    with httpx.Client(headers=headers, follow_redirects=True, timeout=30.0) as client:
        # 1. Official OpenAlex API (rich abstracts, exact dates, covers ePrint + conferences + journals)
        for idx, q in enumerate(queries[:4]):
            if idx > 0:
                time.sleep(0.3)
            filters: list[str] = []
            if date_from:
                filters.append(f"from_publication_date:{date_from}")
            if date_to:
                filters.append(f"to_publication_date:{date_to}")
            params: dict[str, str] = {
                "search": q,
                "per-page": str(min(max_per_query, 100)),
                "sort": "relevance_score:desc",
                "mailto": "crypto-paper-search-skill@users.noreply.github.com",
            }
            if filters:
                params["filter"] = ",".join(filters)
            try:
                resp = client.get("https://api.openalex.org/works", params=params)
                resp.raise_for_status()
                data = resp.json()
            except Exception as exc:
                print(f"[warn] Live OpenAlex query failed for {q!r}: {exc}", file=sys.stderr)
                continue

            for w in data.get("results", []):
                title = clean_text(w.get("title") or w.get("display_name") or "")
                if not title:
                    continue
                loc = w.get("primary_location") or {}
                src = loc.get("source") or {}
                src_name = src.get("display_name") or ""
                src_issns = list(src.get("issn") or [])
                if src.get("issn_l"):
                    src_issns.append(src["issn_l"])
                url = loc.get("landing_page_url") or w.get("doi") or w.get("id") or ""
                if url and not url.startswith("http"):
                    url = f"https://doi.org/{url}"

                # Skip arXiv when excluded
                if "arxiv" in exclude_venue_ids and (
                    "arxiv.org" in url.lower() or "arxiv" in src_name.lower()
                ):
                    continue

                matched_venue = match_venue_from_metadata(src_name, src_issns, url, all_venues)
                if matched_venue is not None and matched_venue["id"] in exclude_venue_ids:
                    continue

                # Keep papers from configured venues/ePrint OR cryptography/security journals/conferences
                if matched_venue is None:
                    # Also allow LNCS/IACR/crypto proceedings indexed under generic series if clearly crypto
                    src_l = src_name.lower()
                    if any(k in src_l for k in ("lecture notes in computer science", "iacr", "crypt", "security", "information theory", "transactions on symmetric")):
                        venue_id = "other_crypto"
                        venue_name = src_name or "Cryptography Proceedings/Journal"
                        venue_type = "conference" if "conference" in src_l or "lecture notes" in src_l else "journal"
                    else:
                        continue
                else:
                    venue_id = matched_venue["id"]
                    venue_name = matched_venue["name"]
                    venue_type = matched_venue["type"]

                # Normalize canonical paper_id
                doi = (w.get("doi") or "").replace("https://doi.org/", "").strip().lower()
                eprint_m = re.search(r"eprint\.iacr\.org/(\d{4})/(\d+)", url, re.IGNORECASE)
                if eprint_m:
                    paper_id = f"eprint:{eprint_m.group(1)}/{eprint_m.group(2)}"
                    url = f"https://eprint.iacr.org/{eprint_m.group(1)}/{eprint_m.group(2)}"
                    venue_id, venue_name, venue_type = "eprint", "IACR ePrint", "preprint"
                elif doi:
                    paper_id = f"doi:{doi}"
                else:
                    oa_id = (w.get("id") or "").rsplit("/", 1)[-1]
                    paper_id = f"openalex:{oa_id}"

                title_norm = re.sub(r"\W+", "", title.lower())
                if paper_id in seen_ids or title_norm in seen_titles:
                    continue
                seen_ids.add(paper_id)
                seen_titles.add(title_norm)

                authors = [
                    clean_text((a.get("author") or {}).get("display_name", ""))
                    for a in (w.get("authorships") or [])
                ]
                abstract = reconstruct_openalex_abstract(w.get("abstract_inverted_index"))
                pub_date = (w.get("publication_date") or "")[:10]
                year = w.get("publication_year") or extract_year(pub_date)
                pdf_url = loc.get("pdf_url") or (f"{url}.pdf" if venue_id == "eprint" else "")

                results.append(
                    {
                        "paper_id": paper_id,
                        "source": "eprint" if venue_id == "eprint" else "openalex",
                        "venue_id": venue_id,
                        "venue_name": venue_name,
                        "venue_type": venue_type,
                        "title": title,
                        "authors": ", ".join(a for a in authors if a),
                        "abstract": abstract,
                        "year": year,
                        "published_date": pub_date or (f"{year}-01-01" if year else ""),
                        "url": url,
                        "pdf_url": pdf_url,
                        "categories": venue_id,
                    }
                )

        # 2. Supplement with Crossref API for any configured venue DOIs missed by OpenAlex
        for idx, q in enumerate(queries[:2]):
            if idx > 0:
                time.sleep(0.3)
            cr_params: dict[str, str] = {"query": q, "rows": "40"}
            cr_filters: list[str] = []
            if date_from:
                cr_filters.append(f"from-pub-date:{date_from}")
            if date_to:
                cr_filters.append(f"until-pub-date:{date_to}")
            if cr_filters:
                cr_params["filter"] = ",".join(cr_filters)
            try:
                resp = client.get("https://api.crossref.org/works", params=cr_params)
                resp.raise_for_status()
                items = resp.json().get("message", {}).get("items", [])
            except Exception as exc:
                print(f"[warn] Live Crossref query failed for {q!r}: {exc}", file=sys.stderr)
                continue

            for item in items:
                titles = item.get("title") or []
                title = clean_text(titles[0] if titles else "")
                if not title:
                    continue
                doi = (item.get("DOI") or "").strip().lower()
                if not doi:
                    continue
                paper_id = f"doi:{doi}"
                title_norm = re.sub(r"\W+", "", title.lower())
                if paper_id in seen_ids or title_norm in seen_titles:
                    continue

                containers = item.get("container-title") or []
                src_name = clean_text(containers[0] if containers else "")
                issns = item.get("ISSN") or []
                url = item.get("URL") or f"https://doi.org/{doi}"
                matched_venue = match_venue_from_metadata(src_name, issns, url, all_venues)
                if matched_venue is None:
                    continue
                if matched_venue["id"] in exclude_venue_ids:
                    continue

                seen_ids.add(paper_id)
                seen_titles.add(title_norm)
                authors = [
                    f"{a.get('given', '')} {a.get('family', '')}".strip()
                    for a in (item.get("author") or [])
                ]
                dp = (
                    item.get("published-online", {}).get("date-parts")
                    or item.get("published-print", {}).get("date-parts")
                    or item.get("created", {}).get("date-parts")
                    or [[None]]
                )
                parts = dp[0] if dp else []
                year = parts[0] if len(parts) >= 1 and parts[0] else None
                month = parts[1] if len(parts) >= 2 and parts[1] else 1
                day = parts[2] if len(parts) >= 3 and parts[2] else 1
                pub_date = f"{year:04d}-{month:02d}-{day:02d}" if year else ""
                results.append(
                    {
                        "paper_id": paper_id,
                        "source": "crossref",
                        "venue_id": matched_venue["id"],
                        "venue_name": matched_venue["name"],
                        "venue_type": matched_venue["type"],
                        "title": title,
                        "authors": ", ".join(a for a in authors if a),
                        "abstract": clean_text(item.get("abstract", "")),
                        "year": year,
                        "published_date": pub_date,
                        "url": url,
                        "pdf_url": "",
                        "categories": matched_venue["id"],
                    }
                )

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Hybrid search over local cryptography paper cache with batch query expansion."
    )
    parser.add_argument(
        "--queries",
        nargs="+",
        required=True,
        help="One or more query strings (e.g. expanded synonym groups) executed in one deduplicated batch.",
    )
    parser.add_argument(
        "--mode",
        choices=["hybrid", "bm25", "vector"],
        default="hybrid",
        help="Retrieval mode (default: hybrid = BM25 + sqlite-vec RRF).",
    )
    parser.add_argument("--venues", default="", help="Comma-separated venue IDs (e.g. eprint,arxiv,crypto,tifs).")
    parser.add_argument(
        "--exclude-venues",
        default="",
        help="Comma-separated venue IDs to exclude (e.g. arxiv or eprint,arxiv).",
    )
    parser.add_argument("--venue-types", default="", help="Comma-separated types: preprint,conference,journal.")
    parser.add_argument("--cacr", default="", help="Filter by CACR grades, e.g. A,B.")
    parser.add_argument("--ccf", default="", help="Filter by CCF grades, e.g. A,B.")
    parser.add_argument(
        "--keep-preprints",
        action="store_true",
        help="When filtering by --cacr/--ccf, still include preprints (ePrint/arXiv).",
    )
    parser.add_argument(
        "--span",
        default="",
        help="Time span filter, e.g. '7d', '2w', '6 months', '2y', '2024-2026', or 'all'.",
    )
    parser.add_argument("--date-from", default="", help="Explicit start date YYYY-MM-DD.")
    parser.add_argument("--date-to", default="", help="Explicit end date YYYY-MM-DD.")
    parser.add_argument("--year-from", type=int, default=None, help="Minimum publication year.")
    parser.add_argument("--year-to", type=int, default=None, help="Maximum publication year.")
    parser.add_argument("--limit", type=int, default=20, help="Max results to return (0 = unlimited, default: 20).")
    parser.add_argument(
        "--abstract-chars",
        type=int,
        default=1200,
        help="Max abstract characters per paper to keep output token-efficient (default: 1200).",
    )
    parser.add_argument(
        "--live-arxiv",
        action="store_true",
        help="Also query arXiv live API across all categories and merge results.",
    )
    parser.add_argument(
        "--cache-live-arxiv",
        action="store_true",
        help="When --live-arxiv is set, persist fetched cross-domain arXiv papers into local cache.",
    )
    parser.add_argument(
        "--live-academic",
        action="store_true",
        help="Supplement from official DBLP + ePrint OAI GetRecord + Crossref APIs for configured venues (great for multi-year spans).",
    )
    parser.add_argument(
        "--cache-live-academic",
        action="store_true",
        help="Persist --live-academic results into local SQLite cache.",
    )
    parser.add_argument(
        "--enrich-pub-info",
        action="store_true",
        help="Politely fetch ePrint 'Publication info' for returned ePrint hits missing it and cache locally.",
    )
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format.")
    parser.add_argument("--db", default="", help="Optional custom SQLite DB path.")
    args = parser.parse_args()

    db_path = Path(args.db).expanduser() if args.db else None
    conn, vec_ok = connect_db(db_path)
    venue_map = get_venue_map()

    venue_ids = [v.strip() for v in args.venues.split(",") if v.strip()]
    exclude_venue_ids = [v.strip() for v in args.exclude_venues.split(",") if v.strip()]
    venue_types = [t.strip() for t in args.venue_types.split(",") if t.strip()]
    cacr_grades = {g.strip().upper() for g in args.cacr.split(",") if g.strip()}
    ccf_grades = {g.strip().upper() for g in args.ccf.split(",") if g.strip()}

    span_from, span_to = parse_span(args.span) if args.span else (None, None)
    date_from = args.date_from or span_from
    date_to = args.date_to or span_to

    where_sql, where_params = filter_clause(
        venue_ids=venue_ids,
        exclude_venue_ids=exclude_venue_ids,
        venue_types=venue_types,
        cacr_grades=cacr_grades,
        ccf_grades=ccf_grades,
        keep_preprints=args.keep_preprints,
        year_from=args.year_from,
        year_to=args.year_to,
        date_from=date_from,
        date_to=date_to,
        venue_map=venue_map,
    )

    scores: dict[int, float] = {}
    matched_by: dict[int, set[str]] = {}
    matched_queries: dict[int, set[str]] = {}

    use_bm25 = args.mode in ("hybrid", "bm25")
    use_vec = args.mode in ("hybrid", "vector") and vec_ok

    cand_k = 500 if args.limit <= 0 else max(args.limit * 2, 40)

    for q in args.queries:
        if use_bm25:
            bm25_ids = search_bm25(conn, q, where_sql, where_params, top_k=cand_k)
            for rank, row_id in enumerate(bm25_ids, start=1):
                scores[row_id] = scores.get(row_id, 0.0) + 1.0 / (RRF_K + rank)
                matched_by.setdefault(row_id, set()).add("bm25")
                matched_queries.setdefault(row_id, set()).add(q)

        if use_vec:
            vec_ids = search_vector(conn, vec_ok, q, where_sql, where_params, top_k=min(cand_k, 100))
            for rank, row_id in enumerate(vec_ids, start=1):
                scores[row_id] = scores.get(row_id, 0.0) + 1.0 / (RRF_K + rank)
                matched_by.setdefault(row_id, set()).add("vector")
                matched_queries.setdefault(row_id, set()).add(q)

    ranked_ids = sorted(scores.keys(), key=lambda rid: scores[rid], reverse=True)
    if args.limit > 0:
        ranked_ids = ranked_ids[: args.limit]

    papers_out: list[dict[str, Any]] = []
    seen_paper_ids: set[str] = set()

    if ranked_ids:
        placeholders = ",".join("?" for _ in ranked_ids)
        rows = conn.execute(
            f"SELECT * FROM papers WHERE id IN ({placeholders})",
            ranked_ids,
        ).fetchall()
        row_map = {r["id"]: r for r in rows}

        # Build instant offline title index of non-preprint formal venues already in local SQLite
        formal_rows = conn.execute(
            "SELECT title, venue_id, venue_name, url FROM papers WHERE venue_type != 'preprint'"
        ).fetchall()
        formal_by_title = {normalize_title(fr["title"]): fr for fr in formal_rows}

        for rid in ranked_ids:
            r = row_map.get(rid)
            if not r:
                continue
            seen_paper_ids.add(r["paper_id"])
            vinfo = venue_map.get(r["venue_id"], {})
            pub_info = r["publication_info"] if "publication_info" in r.keys() else ""
            published_venue: dict[str, Any] | None = None

            if r["venue_id"] == "eprint":
                # 1) Match from stored ePrint Publication info
                if pub_info:
                    dv = detect_venue_from_pub_info(pub_info, venue_map)
                    if dv:
                        published_venue = {
                            "venue_id": dv["id"],
                            "venue_name": dv["name"],
                            "rankings": {
                                "cacr": dv.get("cacr", "—"),
                                "ccf": dv.get("ccf", "—"),
                                "core": dv.get("core", "—"),
                            },
                            "source": "eprint_pub_info",
                        }
                # 2) Offline cross-match against local formal journals/conferences
                if published_venue is None:
                    fhit = formal_by_title.get(normalize_title(r["title"]))
                    if fhit:
                        fv = venue_map.get(fhit["venue_id"], {})
                        published_venue = {
                            "venue_id": fhit["venue_id"],
                            "venue_name": fhit["venue_name"],
                            "published_url": fhit["url"],
                            "rankings": {
                                "cacr": fv.get("cacr", "—"),
                                "ccf": fv.get("ccf", "—"),
                                "core": fv.get("core", "—"),
                            },
                            "source": "local_venue_match",
                        }

            eff_rankings = (
                published_venue["rankings"]
                if published_venue
                else {
                    "cacr": vinfo.get("cacr", "—"),
                    "ccf": vinfo.get("ccf", "—"),
                    "core": vinfo.get("core", "—"),
                }
            )
            abstract = (r["abstract"] or "")[: args.abstract_chars]
            papers_out.append(
                {
                    "paper_id": r["paper_id"],
                    "title": r["title"],
                    "url": r["url"],
                    "pdf_url": r["pdf_url"] or "",
                    "venue_id": r["venue_id"],
                    "venue_name": r["venue_name"],
                    "venue_type": r["venue_type"],
                    "publication_info": pub_info or "",
                    "published_venue": published_venue,
                    "rankings": eff_rankings,
                    "year": r["year"],
                    "published_date": r["published_date"] or "",
                    "authors": r["authors"] or "",
                    "abstract": abstract,
                    "score": round(scores[rid], 5),
                    "matched_by": sorted(matched_by.get(rid, set())),
                    "matched_queries": sorted(matched_queries.get(rid, set())),
                }
            )

    if args.live_academic:
        acad_items = live_search_openalex_and_crossref(
            queries=args.queries,
            date_from=date_from,
            date_to=date_to,
            exclude_venue_ids=exclude_venue_ids,
            max_per_query=100,
        )
        all_venues = get_all_venues()
        enrich_papers_abstracts_and_venues(conn, acad_items, all_venues, allow_network=True)
        if args.cache_live_academic and acad_items:
            upsert_papers(conn, acad_items)
        for rank_idx, item in enumerate(acad_items, start=1):
            if item["paper_id"] in seen_paper_ids:
                continue
            vinfo = venue_map.get(item["venue_id"], {})
            if venue_ids and item["venue_id"] not in venue_ids:
                continue
            if venue_types and item["venue_type"] not in venue_types:
                continue
            if cacr_grades or ccf_grades:
                if not (args.keep_preprints and item["venue_type"] == "preprint"):
                    if cacr_grades and vinfo.get("cacr", "—") not in cacr_grades:
                        continue
                    if ccf_grades and vinfo.get("ccf", "—") not in ccf_grades:
                        continue
            seen_paper_ids.add(item["paper_id"])
            papers_out.append(
                {
                    "paper_id": item["paper_id"],
                    "title": item["title"],
                    "url": item["url"],
                    "pdf_url": item.get("pdf_url", ""),
                    "venue_id": item["venue_id"],
                    "venue_name": item["venue_name"],
                    "venue_type": item["venue_type"],
                    "rankings": {
                        "cacr": vinfo.get("cacr", "—"),
                        "ccf": vinfo.get("ccf", "—"),
                        "core": vinfo.get("core", "—"),
                    },
                    "year": item.get("year"),
                    "published_date": item.get("published_date", ""),
                    "authors": item.get("authors", ""),
                    "abstract": (item.get("abstract") or "")[: args.abstract_chars],
                    "score": round(0.8 / (RRF_K + rank_idx), 5),
                    "matched_by": ["live_academic"],
                    "matched_queries": args.queries,
                }
            )

    if args.live_arxiv and "arxiv" not in exclude_venue_ids:
        live_items = live_search_arxiv(args.queries, max_per_query=15 if args.limit <= 0 else min(args.limit, 15))
        if args.cache_live_arxiv and live_items:
            upsert_papers(conn, live_items)
        for rank_idx, item in enumerate(live_items, start=1):
            if item["paper_id"] in seen_paper_ids:
                continue
            pub_d = item.get("published_date", "")
            if date_from and pub_d and pub_d < date_from:
                continue
            if date_to and pub_d and pub_d > date_to:
                continue
            if args.year_from is not None and item.get("year") and item["year"] < args.year_from:
                continue
            if args.year_to is not None and item.get("year") and item["year"] > args.year_to:
                continue
            seen_paper_ids.add(item["paper_id"])
            papers_out.append(
                {
                    "paper_id": item["paper_id"],
                    "title": item["title"],
                    "url": item["url"],
                    "pdf_url": item.get("pdf_url", ""),
                    "venue_id": "arxiv",
                    "venue_name": "arXiv",
                    "venue_type": "preprint",
                    "rankings": {"cacr": "—", "ccf": "—", "core": "—"},
                    "year": item.get("year"),
                    "published_date": pub_d,
                    "authors": item.get("authors", ""),
                    "abstract": (item.get("abstract") or "")[: args.abstract_chars],
                    "score": round(0.5 / (RRF_K + rank_idx), 5),
                    "matched_by": ["live_arxiv"],
                    "matched_queries": args.queries,
                }
            )
            if args.limit > 0 and len(papers_out) >= args.limit:
                break

    # Also enrich any local-cache hits that still lack abstracts or have generic LNCS venue
    if papers_out:
        all_venues = get_all_venues()
        n_enriched = enrich_papers_abstracts_and_venues(
            conn,
            papers_out,
            all_venues,
            allow_network=args.live_academic,
        )
        if n_enriched > 0:
            # Refresh rankings after venue resolution and persist enriched abstracts back to local cache
            to_persist = []
            for p in papers_out:
                vinfo = venue_map.get(p["venue_id"], {})
                p["rankings"] = {
                    "cacr": vinfo.get("cacr", "—"),
                    "ccf": vinfo.get("ccf", "—"),
                    "core": vinfo.get("core", "—"),
                }
                to_persist.append(
                    {
                        "paper_id": p["paper_id"],
                        "source": "eprint" if p["venue_id"] == "eprint" else "openalex",
                        "venue_id": p["venue_id"],
                        "venue_name": p["venue_name"],
                        "venue_type": p["venue_type"],
                        "title": p["title"],
                        "authors": p["authors"],
                        "abstract": p["abstract"],
                        "year": p["year"],
                        "published_date": p["published_date"],
                        "url": p["url"],
                        "pdf_url": p.get("pdf_url", ""),
                        "categories": p["venue_id"],
                    }
                )
            upsert_papers(conn, to_persist)

    # Optional on-demand enrichment of ePrint 'Publication info' for returned hits
    if args.enrich_pub_info and papers_out:
        to_update_pub: list[tuple[str, str]] = []
        with httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True, timeout=15.0) as client:
            for p in papers_out:
                if p.get("venue_id") == "eprint" and not p.get("publication_info"):
                    pinfo = fetch_eprint_pub_info(client, p.get("url", ""))
                    if pinfo:
                        p["publication_info"] = pinfo
                        to_update_pub.append((pinfo, p["paper_id"]))
                        dv = detect_venue_from_pub_info(pinfo, venue_map)
                        if dv:
                            p["published_venue"] = {
                                "venue_id": dv["id"],
                                "venue_name": dv["name"],
                                "rankings": {
                                    "cacr": dv.get("cacr", "—"),
                                    "ccf": dv.get("ccf", "—"),
                                    "core": dv.get("core", "—"),
                                },
                                "source": "eprint_pub_info",
                            }
                            p["rankings"] = p["published_venue"]["rankings"]
                    time.sleep(0.25)
        if to_update_pub:
            conn.executemany(
                "UPDATE papers SET publication_info = ? WHERE paper_id = ?",
                to_update_pub,
            )
            conn.commit()

    # Guarantee final results are strictly sorted by relevance score descending
    papers_out.sort(key=lambda x: x["score"], reverse=True)
    if args.limit > 0:
        papers_out = papers_out[: args.limit]

    if args.format == "markdown":
        for i, p in enumerate(papers_out, start=1):
            r = p["rankings"]
            badges = f"CACR: {r['cacr']} | CCF: {r['ccf']} | CORE: {r['core']}"
            venue_disp = p["venue_name"]
            if p.get("published_venue"):
                venue_disp += f"（已录用/发表: {p['published_venue']['venue_name']}）"
            elif p.get("publication_info"):
                venue_disp += f"（{p['publication_info']}）"
            print(f"{i}. **[{p['title']}]({p['url']})**")
            print(f"   - {venue_disp} ({p['year'] or 'N/A'}) · {badges} · `{p['paper_id']}`")
            if p["abstract"]:
                print(f"   - Abstract: {p['abstract'][:400]}...")
            print()
    else:
        payload = {
            "queries": args.queries,
            "span_requested": args.span or "all",
            "date_from": date_from or "",
            "date_to": date_to or "",
            "mode_requested": args.mode,
            "vector_active": use_vec,
            "total_returned": len(papers_out),
            "results": papers_out,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
