"""Sync cryptography & security papers from official machine-readable APIs.

Supported sources:
- eprint: IACR ePrint official OAI-PMH (incremental) or official RSS (latest)
- arxiv:  arXiv official Atom API (default category: cs.CR)
- venues: Official Crossref API (journals by ISSN) & DBLP API (conferences/journals)
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from db import build_missing_embeddings, connect_db, update_sync_state, upsert_papers
from venues import get_all_venues, get_venue_map

USER_AGENT = "CryptoPaperSearchSkill/0.1 (research-group-tool; polite-bot)"
EPRINT_OAI_URL = "https://eprint.iacr.org/oai"
EPRINT_RSS_URL = "https://eprint.iacr.org/rss/rss.xml"
ARXIV_API_URL = "https://export.arxiv.org/api/query"
CROSSREF_API_URL = "https://api.crossref.org/journals/{issn}/works"
DBLP_API_URL = "https://dblp.org/search/publ/api"

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")
EPRINT_ID_RE = re.compile(r"(\d{4})/(\d+)")
EPRINT_PUB_INFO_RE = re.compile(
    r"Publication\s+info\s*</dt>\s*<dd[^>]*>(.*?)</dd>",
    re.IGNORECASE | re.DOTALL,
)


def fetch_eprint_pub_info(client: httpx.Client, url: str) -> str:
    """Politely extract the 'Publication info' metadata field from an ePrint landing page."""
    if not url or "eprint.iacr.org/" not in url:
        return ""
    try:
        resp = client.get(url, timeout=15.0)
        if resp.status_code != 200:
            return ""
        m = EPRINT_PUB_INFO_RE.search(resp.text)
        if not m:
            return ""
        return clean_text(m.group(1))
    except Exception:
        return ""


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = TAG_RE.sub(" ", text)
    return WS_RE.sub(" ", text).strip()


def extract_year(date_str: str) -> int | None:
    m = re.search(r"(19|20)\d{2}", date_str or "")
    return int(m.group(0)) if m else None


RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504, 520, 521, 522, 523, 524}


def get_with_retry(
    client: httpx.Client,
    url: str,
    params: dict[str, str] | None = None,
    timeout: float = 45.0,
    retries: int = 3,
) -> httpx.Response:
    """HTTP GET with exponential backoff for transient 5xx/521/429/network errors."""
    delays = (3.0, 8.0, 15.0)
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            resp = client.get(url, params=params, timeout=timeout)
            if resp.status_code in RETRYABLE_STATUS_CODES and attempt < retries:
                wait = delays[min(attempt, len(delays) - 1)]
                print(
                    f"[warn] HTTP {resp.status_code} from {url} (attempt {attempt + 1}/{retries + 1}); retrying in {wait:.0f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait)
                continue
            resp.raise_for_status()
            return resp
        except (httpx.TransportError, httpx.TimeoutException) as exc:
            last_exc = exc
            if attempt < retries:
                wait = delays[min(attempt, len(delays) - 1)]
                print(
                    f"[warn] Network error on {url}: {exc} (attempt {attempt + 1}/{retries + 1}); retrying in {wait:.0f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait)
                continue
            raise
    if last_exc:
        raise last_exc
    raise RuntimeError(f"Failed to fetch {url}")


# ---------------------------------------------------------------------------
# 1. IACR ePrint (Official OAI-PMH & RSS)
# ---------------------------------------------------------------------------
def sync_eprint_rss(client: httpx.Client) -> list[dict[str, Any]]:
    resp = get_with_retry(client, EPRINT_RSS_URL, timeout=30.0)
    root = ET.fromstring(resp.text)
    records: list[dict[str, Any]] = []
    for item in root.findall(".//item"):
        title = clean_text(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        desc = clean_text(item.findtext("description"))
        pub_date = (item.findtext("pubDate") or "").strip()
        m = EPRINT_ID_RE.search(link)
        if not m:
            continue
        year_s, num_s = m.group(1), m.group(2)
        paper_id = f"eprint:{year_s}/{num_s}"
        iso_date = ""
        if pub_date:
            try:
                from email.utils import parsedate_to_datetime

                iso_date = parsedate_to_datetime(pub_date).strftime("%Y-%m-%d")
            except Exception:
                iso_date = ""
        # ePrint RSS description sometimes contains authors + abstract
        records.append(
            {
                "paper_id": paper_id,
                "source": "eprint",
                "venue_id": "eprint",
                "venue_name": "IACR ePrint",
                "venue_type": "preprint",
                "title": title,
                "authors": clean_text(item.findtext("{http://purl.org/dc/elements/1.1/}creator")),
                "abstract": desc,
                "year": int(year_s),
                "published_date": iso_date or f"{year_s}-01-01",
                "url": f"https://eprint.iacr.org/{year_s}/{num_s}",
                "pdf_url": f"https://eprint.iacr.org/{year_s}/{num_s}.pdf",
                "categories": "eprint",
            }
        )
    return records


def sync_eprint_oai(
    client: httpx.Client,
    from_date: str,
    max_pages: int = 0,
) -> list[dict[str, Any]]:
    ns = {
        "oai": "http://www.openarchives.org/OAI/2.0/",
        "dc": "http://purl.org/dc/elements/1.1/",
    }
    records: list[dict[str, Any]] = []
    params: dict[str, str] = {
        "verb": "ListRecords",
        "metadataPrefix": "oai_dc",
        "from": from_date,
    }

    page = 0
    while True:
        if max_pages > 0 and page >= max_pages:
            break
        page += 1
        resp = get_with_retry(client, EPRINT_OAI_URL, params=params, timeout=45.0)
        root = ET.fromstring(resp.text)

        error_el = root.find("oai:error", ns)
        if error_el is not None:
            code = error_el.attrib.get("code", "")
            if code == "noRecordsMatch":
                break
            raise RuntimeError(f"ePrint OAI-PMH error ({code}): {error_el.text}")

        for rec_el in root.findall(".//oai:record", ns):
            header = rec_el.find("oai:header", ns)
            if header is not None and header.attrib.get("status") == "deleted":
                continue
            datestamp = (header.findtext("oai:datestamp", default="", namespaces=ns) if header is not None else "")
            meta = rec_el.find("oai:metadata", ns)
            if meta is None:
                continue
            title = clean_text(meta.findtext(".//dc:title", default="", namespaces=ns))
            creators = [clean_text(c.text) for c in meta.findall(".//dc:creator", ns) if c.text]
            abstract = clean_text(meta.findtext(".//dc:description", default="", namespaces=ns))
            subjects = [clean_text(s.text) for s in meta.findall(".//dc:subject", ns) if s.text]
            dates = [clean_text(d.text) for d in meta.findall(".//dc:date", ns) if d.text]
            identifiers = [clean_text(i.text) for i in meta.findall(".//dc:identifier", ns) if i.text]

            eprint_match = None
            url = ""
            for ident in identifiers:
                m = EPRINT_ID_RE.search(ident)
                if m:
                    eprint_match = m
                    if ident.startswith("http"):
                        url = ident
                    break
            if not eprint_match and header is not None:
                oai_id = header.findtext("oai:identifier", default="", namespaces=ns)
                eprint_match = EPRINT_ID_RE.search(oai_id)
            if not eprint_match:
                continue

            year_s, num_s = eprint_match.group(1), eprint_match.group(2)
            canonical_url = url or f"https://eprint.iacr.org/{year_s}/{num_s}"
            pub_date = (dates[0] if dates else datestamp)[:10]

            records.append(
                {
                    "paper_id": f"eprint:{year_s}/{num_s}",
                    "source": "eprint",
                    "venue_id": "eprint",
                    "venue_name": "IACR ePrint",
                    "venue_type": "preprint",
                    "title": title,
                    "authors": ", ".join(creators),
                    "abstract": abstract,
                    "year": int(year_s),
                    "published_date": pub_date,
                    "url": canonical_url,
                    "pdf_url": f"https://eprint.iacr.org/{year_s}/{num_s}.pdf",
                    "categories": ", ".join(subjects),
                }
            )

        token_el = root.find(".//oai:resumptionToken", ns)
        if token_el is None or not (token_el.text and token_el.text.strip()):
            break
        params = {
            "verb": "ListRecords",
            "resumptionToken": token_el.text.strip(),
        }
        time.sleep(1.0)  # polite OAI-PMH delay

    return records


# ---------------------------------------------------------------------------
# 2. arXiv (Official Atom API)
# ---------------------------------------------------------------------------
def parse_arxiv_feed(xml_text: str) -> list[dict[str, Any]]:
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(xml_text)
    records: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns):
        raw_id = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
        if not raw_id or "/abs/" not in raw_id:
            continue
        arxiv_id_full = raw_id.split("/abs/")[-1].strip()
        arxiv_id_base = re.sub(r"v\d+$", "", arxiv_id_full)
        title = clean_text(entry.findtext("atom:title", default="", namespaces=ns))
        abstract = clean_text(entry.findtext("atom:summary", default="", namespaces=ns))
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "")[:10]
        authors = [
            clean_text(a.findtext("atom:name", default="", namespaces=ns))
            for a in entry.findall("atom:author", ns)
        ]
        cats = [
            c.attrib.get("term", "")
            for c in entry.findall("atom:category", ns)
            if c.attrib.get("term")
        ]
        records.append(
            {
                "paper_id": f"arxiv:{arxiv_id_base}",
                "source": "arxiv",
                "venue_id": "arxiv",
                "venue_name": "arXiv",
                "venue_type": "preprint",
                "title": title,
                "authors": ", ".join(a for a in authors if a),
                "abstract": abstract,
                "year": extract_year(published),
                "published_date": published,
                "url": f"https://arxiv.org/abs/{arxiv_id_base}",
                "pdf_url": f"https://arxiv.org/pdf/{arxiv_id_base}.pdf",
                "categories": ", ".join(cats),
            }
        )
    return records


def sync_arxiv(
    client: httpx.Client,
    category: str = "cs.CR",
    max_results: int = 200,
    page_size: int = 100,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    fetched = 0
    while fetched < max_results:
        batch = min(page_size, max_results - fetched)
        params = {
            "search_query": f"cat:{category}",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "start": str(fetched),
            "max_results": str(batch),
        }
        resp = get_with_retry(client, ARXIV_API_URL, params=params, timeout=45.0)
        items = parse_arxiv_feed(resp.text)
        if not items:
            break
        records.extend(items)
        fetched += len(items)
        if len(items) < batch:
            break
        time.sleep(3.0)  # arXiv API recommends >= 3s between calls
    return records


# ---------------------------------------------------------------------------
# 3. Journals (Crossref official API) & Conferences (DBLP official API)
# ---------------------------------------------------------------------------
def sync_journal_crossref(
    client: httpx.Client,
    venue: dict[str, Any],
    from_date: str,
    rows: int = 100,
) -> list[dict[str, Any]]:
    """Fetch journal articles via official Crossref API with cursor pagination.

    When rows <= 0, paginates through all records from `from_date` (up to safety cap 5000).
    """
    issns = venue.get("issn") or []
    if not issns:
        return []
    records: list[dict[str, Any]] = []
    seen_dois: set[str] = set()
    max_items = 5000 if rows <= 0 else rows
    page_size = min(200, max_items)

    for issn in issns[:1]:  # primary ISSN avoids duplicate calls
        url = CROSSREF_API_URL.format(issn=issn)
        cursor = "*"
        while len(records) < max_items:
            params = {
                "filter": f"from-pub-date:{from_date}",
                "rows": str(min(page_size, max_items - len(records))),
                "sort": "published",
                "order": "desc",
                "cursor": cursor,
                "mailto": "crypto-paper-search-skill@users.noreply.github.com",
            }
            try:
                resp = client.get(url, params=params, timeout=30.0)
                if resp.status_code == 404:
                    break
                resp.raise_for_status()
                data = resp.json()
            except Exception as exc:
                print(f"[warn] Crossref failed for {venue['name']} ({issn}): {exc}", file=sys.stderr)
                break

            msg = data.get("message", {})
            items = msg.get("items", []) or []
            if not items:
                break

            for item in items:
                doi = (item.get("DOI") or "").strip()
                if not doi or doi in seen_dois:
                    continue
                seen_dois.add(doi)
                titles = item.get("title") or []
                title = clean_text(titles[0] if titles else "")
                if not title:
                    continue
                authors_list = []
                for a in item.get("author", []) or []:
                    full = f"{a.get('given', '')} {a.get('family', '')}".strip()
                    if full:
                        authors_list.append(full)
                abstract = clean_text(item.get("abstract", ""))
                date_parts = (
                    item.get("published-online", {}).get("date-parts")
                    or item.get("published-print", {}).get("date-parts")
                    or item.get("created", {}).get("date-parts")
                    or [[None]]
                )
                parts = date_parts[0] if date_parts else []
                year = parts[0] if len(parts) >= 1 and parts[0] else None
                month = parts[1] if len(parts) >= 2 and parts[1] else 1
                day = parts[2] if len(parts) >= 3 and parts[2] else 1
                pub_date = f"{year:04d}-{month:02d}-{day:02d}" if year else ""
                item_url = item.get("URL") or f"https://doi.org/{doi}"
                records.append(
                    {
                        "paper_id": f"doi:{doi.lower()}",
                        "source": "crossref",
                        "venue_id": venue["id"],
                        "venue_name": venue["name"],
                        "venue_type": "journal",
                        "title": title,
                        "authors": ", ".join(authors_list),
                        "abstract": abstract,
                        "year": year,
                        "published_date": pub_date,
                        "url": item_url,
                        "pdf_url": "",
                        "categories": venue["id"],
                    }
                )
                if len(records) >= max_items:
                    break

            next_cursor = msg.get("next-cursor")
            if not next_cursor or next_cursor == cursor or len(items) < min(page_size, max_items):
                break
            cursor = next_cursor
            time.sleep(0.3)
    return records


def sync_venue_dblp(
    client: httpx.Client,
    venue: dict[str, Any],
    year_from: int,
    hits: int = 80,
) -> list[dict[str, Any]]:
    dblp_key = venue.get("dblp_key")
    if not dblp_key:
        return []
    params = {
        "q": f"streamid:streams/{dblp_key}:",
        "format": "json",
        "h": str(hits),
    }
    try:
        resp = client.get(DBLP_API_URL, params=params, timeout=30.0)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        print(f"[warn] DBLP failed for {venue['name']} ({dblp_key}): {exc}", file=sys.stderr)
        return []

    records: list[dict[str, Any]] = []
    hit_list = data.get("result", {}).get("hits", {}).get("hit", [])
    if isinstance(hit_list, dict):
        hit_list = [hit_list]

    for hit in hit_list:
        info = hit.get("info", {})
        year_raw = info.get("year")
        year = int(year_raw) if year_raw and str(year_raw).isdigit() else None
        if year is not None and year < year_from:
            continue
        title = clean_text(info.get("title", "")).rstrip(".")
        if not title:
            continue
        authors_raw = info.get("authors", {}).get("author", [])
        if isinstance(authors_raw, dict):
            authors_raw = [authors_raw]
        elif isinstance(authors_raw, str):
            authors_raw = [{"text": authors_raw}]
        authors = [clean_text(a.get("text") if isinstance(a, dict) else str(a)) for a in authors_raw]

        ee = info.get("ee")
        if isinstance(ee, list):
            url = ee[0] if ee else ""
        else:
            url = ee or info.get("url") or ""
        key = info.get("key") or hit.get("@id") or f"{venue['id']}:{title[:40]}"
        records.append(
            {
                "paper_id": f"dblp:{key}",
                "source": "dblp",
                "venue_id": venue["id"],
                "venue_name": venue["name"],
                "venue_type": venue["type"],
                "title": title,
                "authors": ", ".join(a for a in authors if a),
                "abstract": "",
                "year": year,
                "published_date": f"{year}-01-01" if year else "",
                "url": url,
                "pdf_url": "",
                "categories": venue["id"],
            }
        )
    time.sleep(0.5)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync cryptography papers from official machine-readable interfaces.")
    parser.add_argument(
        "--source",
        choices=["eprint", "arxiv", "venues", "all"],
        default="eprint",
        help="Which source(s) to sync.",
    )
    parser.add_argument(
        "--eprint-mode",
        choices=["oai", "rss"],
        default="oai",
        help="ePrint sync mode: oai (OAI-PMH incremental) or rss (latest feed).",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=180,
        help="Initial lookback window in days when no prior sync cursor exists (default: 180).",
    )
    parser.add_argument(
        "--from-date",
        default="",
        help="Explicit YYYY-MM-DD start date (overrides --days and saved cursor).",
    )
    parser.add_argument(
        "--force-window",
        action="store_true",
        help="Ignore saved incremental cursor_date and backfill full --days window.",
    )
    parser.add_argument(
        "--arxiv-max",
        type=int,
        default=200,
        help="Max recent arXiv cs.CR papers to fetch (default: 200).",
    )
    parser.add_argument(
        "--venue-ids",
        default="",
        help="Comma-separated venue IDs to sync when --source venues (default: all configured conferences & journals).",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=0,
        help="Max OAI-PMH pages for ePrint (0 = unlimited, default: 0).",
    )
    parser.add_argument(
        "--venue-hits",
        type=int,
        default=100,
        help="Max recent papers per venue for Crossref (0 = full cursor pagination up to 5000, default: 100).",
    )
    parser.add_argument(
        "--no-pub-info",
        action="store_true",
        help="Skip fetching ePrint 'Publication info' metadata for newly synced papers.",
    )
    parser.add_argument(
        "--no-embed",
        action="store_true",
        help="Skip building local vector embeddings after sync.",
    )
    parser.add_argument(
        "--embed-only",
        action="store_true",
        help="Only build missing embeddings for already synced papers.",
    )
    parser.add_argument(
        "--db",
        default="",
        help="Optional custom SQLite DB path.",
    )
    args = parser.parse_args()

    db_path = Path(args.db).expanduser() if args.db else None
    conn, vec_ok = connect_db(db_path)

    if args.embed_only:
        built = build_missing_embeddings(conn, vec_ok)
        print(f"Built {built} missing embeddings (vec_ok={vec_ok}).")
        return

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    default_from = (datetime.now(timezone.utc) - timedelta(days=args.days)).strftime("%Y-%m-%d")

    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(headers=headers, follow_redirects=True) as client:
        sources = ["eprint", "arxiv", "venues"] if args.source == "all" else [args.source]

        if "eprint" in sources:
            if args.eprint_mode == "rss":
                print("[sync] Fetching IACR ePrint via official RSS...")
                try:
                    recs = sync_eprint_rss(client)
                    ins, upd = upsert_papers(conn, recs)
                    update_sync_state(conn, "eprint:rss", cursor_date=today_str, delta_count=ins)
                    print(f"[sync] ePrint RSS done: fetched={len(recs)}, inserted={ins}, updated={upd}")
                except Exception as exc:
                    print(f"[warn] ePrint RSS failed after retries: {exc}", file=sys.stderr)
            else:
                row = conn.execute(
                    "SELECT cursor_date FROM sync_state WHERE source_key = 'eprint:oai'"
                ).fetchone()
                saved_cursor = row["cursor_date"] if row and row["cursor_date"] else ""
                if args.from_date:
                    from_date = args.from_date
                elif args.force_window or not saved_cursor:
                    from_date = default_from
                else:
                    from_date = saved_cursor
                print(f"[sync] Fetching IACR ePrint via official OAI-PMH from {from_date}...")
                try:
                    recs = sync_eprint_oai(client, from_date=from_date, max_pages=args.max_pages)
                    # Politely enrich Publication info for incremental daily/weekly batches (<= 150 papers)
                    if not args.no_pub_info and 0 < len(recs) <= 150:
                        enriched_pub = 0
                        for rec in recs:
                            pinfo = fetch_eprint_pub_info(client, rec["url"])
                            if pinfo:
                                rec["publication_info"] = pinfo
                                enriched_pub += 1
                            time.sleep(0.25)
                        print(f"[sync] ePrint Publication info enriched: {enriched_pub}/{len(recs)}")
                    ins, upd = upsert_papers(conn, recs)
                    update_sync_state(conn, "eprint:oai", cursor_date=today_str, delta_count=ins)
                    print(f"[sync] ePrint OAI-PMH done: fetched={len(recs)}, inserted={ins}, updated={upd}")
                except Exception as exc:
                    print(f"[warn] ePrint OAI-PMH failed after retries ({exc}).", file=sys.stderr)
                    if not args.force_window:
                        print("[sync] Falling back to official ePrint RSS feed...", file=sys.stderr)
                        try:
                            recs = sync_eprint_rss(client)
                            ins, upd = upsert_papers(conn, recs)
                            update_sync_state(conn, "eprint:rss", cursor_date=today_str, delta_count=ins)
                            print(f"[sync] ePrint RSS fallback done: fetched={len(recs)}, inserted={ins}, updated={upd}")
                        except Exception as rss_exc:
                            print(f"[warn] ePrint RSS fallback also failed: {rss_exc}", file=sys.stderr)

        if "arxiv" in sources:
            print(f"[sync] Fetching arXiv cs.CR via official Atom API (max={args.arxiv_max})...")
            try:
                recs = sync_arxiv(client, category="cs.CR", max_results=args.arxiv_max)
                ins, upd = upsert_papers(conn, recs)
                update_sync_state(conn, "arxiv:cs.CR", cursor_date=today_str, delta_count=ins)
                print(f"[sync] arXiv cs.CR done: fetched={len(recs)}, inserted={ins}, updated={upd}")
            except Exception as exc:
                print(f"[warn] arXiv cs.CR sync failed after retries: {exc}", file=sys.stderr)

        if "venues" in sources:
            venue_map = get_venue_map()
            if args.venue_ids:
                target_venues = [venue_map[v.strip()] for v in args.venue_ids.split(",") if v.strip() in venue_map]
            else:
                target_venues = [v for v in get_all_venues() if v["type"] in ("conference", "journal")]

            from_date = args.from_date or default_from
            year_from = extract_year(from_date) or (datetime.now(timezone.utc).year - 2)
            total_ins, total_upd = 0, 0

            for venue in target_venues:
                if venue["type"] == "journal" and venue.get("issn"):
                    recs = sync_journal_crossref(client, venue, from_date=from_date, rows=args.venue_hits)
                    if not recs and venue.get("dblp_key"):
                        recs = sync_venue_dblp(client, venue, year_from=year_from, hits=args.venue_hits)
                else:
                    recs = sync_venue_dblp(client, venue, year_from=year_from, hits=args.venue_hits)

                if recs:
                    ins, upd = upsert_papers(conn, recs)
                    total_ins += ins
                    total_upd += upd
                    print(f"[sync] {venue['name']}: fetched={len(recs)}, inserted={ins}, updated={upd}")

            update_sync_state(conn, "venues:all", cursor_date=today_str, delta_count=total_ins)
            print(f"[sync] Venues done: total_inserted={total_ins}, total_updated={total_upd}")

    if not args.no_embed:
        print("[embed] Building local vector embeddings for new papers...")
        built = build_missing_embeddings(conn, vec_ok)
        print(f"[embed] Done: built={built} embeddings (vec_ok={vec_ok}).")


if __name__ == "__main__":
    main()
