# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
knowledge_updater.py — Skill 193: virtual-item-market-valuation
Crawl pipeline: fetches latest papers + news -> scores -> appends to
SECOND-KNOWLEDGE-BRAIN.md.

Dependencies: pip install requests feedparser python-dateutil
Usage:
    python tools/knowledge_updater.py [--dry-run] [--news-only] [--keywords ...]
"""
from __future__ import annotations

import argparse
import hashlib
import logging
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import requests

try:
    import feedparser
except ImportError:
    feedparser = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)

# ---------------- KNOWLEDGE_CONFIG (per-project) ----------------
KNOWLEDGE_CONFIG: Dict[str, Any] = {
    "domain": "Virtual-Item Market Economics & Price Valuation",
    "keywords": [
        "virtual item market valuation",
        "Steam market price history",
        "CS:GO skin float rarity",
        "virtual economy supply demand",
        "cross-market arbitrage skins",
        "speculation virtual goods",
    ],
    "arxiv_categories": [
        "cs.CY",
        "econ.GN",
        "cs.HC",
        "stat.AP",
        "cs.AI",
        "q-fin.EC",
        "q-fin.TR",
        "cs.SI",
    ],
    "arxiv_base": "https://export.arxiv.org/api/query",
    "semantic_scholar_base": "https://api.semanticscholar.org/graph/v1/paper/search",
    "rss_feeds": [
        "https://jvwr.net/feed/",
        "https://www.sciencedirect.com/science/journal/07475632/rss",
        "https://link.springer.com/search.rss?facet-content-type=Article&query=virtual+economy+gaming",
    ],
    "authoritative_docs": [
        "Journal of Virtual Worlds Research",
        "Computers in Human Behavior — Elsevier",
        "Journal of Economic Behavior & Organization — Elsevier",
        "Entertainment Computing — Elsevier",
        "Frontiers in Blockchain",
        "Information, Communication & Society — Taylor & Francis",
    ],
    "scoring_weights": {"recency": 0.4, "keyword_relevance": 0.4, "citation_count": 0.2},
    "max_results_per_source": 10,
    "max_new_entries_per_run": 20,
}
# ---------------------------------------------------------------

BRAIN_PATH = Path(__file__).parent.parent / "SECOND-KNOWLEDGE-BRAIN.md"


def fetch_with_retry(
    url: str,
    params: Optional[Dict[str, Any]] = None,
    max_retries: int = 3,
    base_delay: float = 2.0,
) -> Optional[requests.Response]:
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                time.sleep(base_delay * (2**attempt))
            resp = requests.get(url, params=params or {}, timeout=30)
            if resp.status_code == 429:
                logger.warning("429 on attempt %d", attempt + 1)
                if attempt < max_retries - 1:
                    continue
                return None
            if resp.status_code >= 500:
                logger.warning("5xx on attempt %d", attempt + 1)
                if attempt < max_retries - 1:
                    continue
                return None
            resp.raise_for_status()
            return resp
        except requests.RequestException as ex:
            logger.warning("Request failed attempt %d: %s", attempt + 1, ex)
            if attempt < max_retries - 1:
                time.sleep(base_delay)
            else:
                return None
    return None


def compute_hash(identifier: str) -> str:
    return hashlib.sha256(identifier.strip().lower().encode()).hexdigest()


def load_existing_hashes() -> Set[str]:
    if not BRAIN_PATH.exists():
        return set()
    hashes: Set[str] = set()
    content = BRAIN_PATH.read_text(encoding="utf-8")
    for m in re.finditer(r"\*\*DOI/URL:\*\*\s*(\S+)", content):
        hashes.add(compute_hash(m.group(1)))
    for m in re.finditer(r"\|\s*(10\.\d{4,9}/[^\s|]+)\s*\|", content):
        hashes.add(compute_hash(m.group(1)))
    return hashes


def score_entry(entry: Dict[str, Any], keywords: List[str], now: datetime) -> float:
    pub = entry.get("published_date")
    recency = 0.0
    if pub:
        try:
            days_diff = (now - pub).days if isinstance(pub, datetime) else 0
            recency = max(0.0, 1.0 - days_diff / 730.0)
        except Exception:
            recency = 0.0
    text = ((entry.get("title") or "") + " " + (entry.get("abstract") or "")).lower()
    hits = sum(1 for kw in keywords if kw.lower() in text)
    relevance = min(hits / max(len(keywords), 1), 1.0)
    cit = max(entry.get("citation_count", 0) or 0, 0)
    cit_score = min(math.log1p(cit) / math.log1p(1000), 1.0)
    w = KNOWLEDGE_CONFIG["scoring_weights"]
    return round((recency * w["recency"] + relevance * w["keyword_relevance"] + cit_score * w["citation_count"]) * 10.0, 2)


def fetch_arxiv(keywords: List[str]) -> List[Dict[str, Any]]:
    if not KNOWLEDGE_CONFIG["arxiv_categories"]:
        return []
    cats: List[str] = KNOWLEDGE_CONFIG["arxiv_categories"]
    cat_query = " OR ".join("cat:" + c for c in cats)
    kw_query = " OR ".join('"' + k + '"' for k in keywords[:5])
    q = f"({cat_query}) AND ({kw_query})"
    resp = fetch_with_retry(
        KNOWLEDGE_CONFIG["arxiv_base"],
        {
            "search_query": q,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": KNOWLEDGE_CONFIG["max_results_per_source"],
        },
    )
    if resp is None:
        return []
    import xml.etree.ElementTree as ET

    ns = {"atom": "http://www.w3.org/2005/Atom"}
    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError:
        logger.warning("Failed to parse ArXiv XML response")
        return []

    out: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns):
        t = entry.find("atom:title", ns)
        s = entry.find("atom:summary", ns)
        i = entry.find("atom:id", ns)
        p = entry.find("atom:published", ns)
        title = (t.text or "").strip().replace("\n", " ") if t is not None else ""
        url = (i.text or "").strip() if i is not None else ""
        if not title or not url:
            continue
        pub = None
        if p is not None and p.text:
            try:
                from dateutil import parser as dp  # type: ignore[import-untyped]

                pub = dp.parse(p.text).replace(tzinfo=None)
            except Exception:
                pass
        authors = [
            a.find("atom:name", ns).text
            for a in entry.findall("atom:author", ns)
            if a.find("atom:name", ns) is not None and a.find("atom:name", ns).text
        ][:3]
        abstract_raw = (s.text or "")[:300] if s is not None else ""
        out.append(
            {
                "title": title,
                "authors": authors,
                "year": pub.year if pub else datetime.now().year,
                "venue": "ArXiv",
                "doi_or_url": url,
                "abstract": abstract_raw,
                "published_date": pub,
                "citation_count": 0,
                "source": "arxiv",
            }
        )
    logger.info("ArXiv: %d results", len(out))
    return out


def fetch_semantic_scholar(keywords: List[str]) -> List[Dict[str, Any]]:
    resp = fetch_with_retry(
        KNOWLEDGE_CONFIG["semantic_scholar_base"],
        {
            "query": " ".join(keywords[:4]),
            "fields": "title,authors,year,venue,externalIds,abstract,citationCount",
            "limit": KNOWLEDGE_CONFIG["max_results_per_source"],
        },
    )
    if resp is None:
        return []
    try:
        data: Dict[str, Any] = resp.json()
    except ValueError:
        logger.warning("Failed to parse Semantic Scholar JSON response")
        return []

    out: List[Dict[str, Any]] = []
    for p in data.get("data", []):
        title: str = p.get("title", "")
        if not title:
            continue
        year = p.get("year") or datetime.now().year
        ext: Dict[str, str] = p.get("externalIds", {})
        doi = ext.get("DOI")
        if not doi:
            arxiv_id = ext.get("ArXiv", "")
            doi = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ""
        if not doi:
            doi = f"https://www.semanticscholar.org/paper/{p.get('paperId', '')}"
        out.append(
            {
                "title": title,
                "authors": [a.get("name", "") for a in p.get("authors", [])[:3]],
                "year": year,
                "venue": p.get("venue") or "Unknown",
                "doi_or_url": doi,
                "abstract": (p.get("abstract") or "")[:300],
                "published_date": datetime(year, 1, 1),
                "citation_count": p.get("citationCount", 0),
                "source": "semantic_scholar",
            }
        )
    logger.info("Semantic Scholar: %d results", len(out))
    return out


def fetch_rss() -> List[Dict[str, Any]]:
    if feedparser is None or not KNOWLEDGE_CONFIG["rss_feeds"]:
        return []
    out: List[Dict[str, Any]] = []
    for feed_url in KNOWLEDGE_CONFIG["rss_feeds"]:
        try:
            feed = feedparser.parse(feed_url)
        except Exception as ex:
            logger.warning("RSS %s failed: %s", feed_url, ex)
            continue
        for item in feed.entries[:10]:
            title: str = item.get("title", "")
            link: str = item.get("link", "")
            if not title or not link:
                continue
            pp = item.get("published_parsed")
            pub = datetime(*pp[:6]) if pp else datetime.now()
            summary = (item.get("summary", ""))[:200]
            out.append(
                {
                    "title": title,
                    "authors": ["Editorial"],
                    "year": pub.year,
                    "venue": "RSS",
                    "doi_or_url": link,
                    "abstract": summary,
                    "published_date": pub,
                    "citation_count": 0,
                    "source": "rss",
                }
            )
    logger.info("RSS: %d results", len(out))
    return out


def format_entry(entry: Dict[str, Any], score: float) -> str:
    d = datetime.now().strftime("%Y-%m-%d")
    authors = ", ".join(entry.get("authors", [])) or "Unknown"
    return (
        f"\n### {d} — {entry.get('title', 'Untitled')}\n"
        f"- **Authors:** {authors}\n"
        f"- **Year:** {entry.get('year', '')}\n"
        f"- **Venue:** {entry.get('venue', 'Unknown')}\n"
        f"- **DOI/URL:** {entry.get('doi_or_url', '')}\n"
        f"- **Relevance Score:** {score}/10\n"
        f"- **Key Finding:** {entry.get('abstract', 'No abstract available.')}\n"
    )


def append_to_brain(entries: List[Dict[str, Any]], dry_run: bool = False) -> int:
    if not BRAIN_PATH.exists():
        logger.error("Brain not found: %s", BRAIN_PATH)
        return 0
    existing = load_existing_hashes()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    new_entries: List[Dict[str, Any]] = []
    for e in entries:
        doi = e.get("doi_or_url", "")
        if not doi:
            continue
        h = compute_hash(doi)
        if h in existing:
            continue
        existing.add(h)
        new_entries.append(e)
    if not new_entries:
        logger.info("No new entries")
        return 0
    for e in new_entries:
        e["_score"] = score_entry(e, KNOWLEDGE_CONFIG["keywords"], now)
    new_entries.sort(key=lambda x: x["_score"], reverse=True)
    new_entries = new_entries[: KNOWLEDGE_CONFIG["max_new_entries_per_run"]]
    text = "".join(format_entry(e, e["_score"]) for e in new_entries)
    if dry_run:
        logger.info("[DRY] would append %d entries", len(new_entries))
        return len(new_entries)
    content = BRAIN_PATH.read_text(encoding="utf-8")
    if "## 7. Knowledge Update Log" in content:
        content += text
    else:
        content += f"\n## 7. Knowledge Update Log\n{text}"
    BRAIN_PATH.write_text(content, encoding="utf-8")
    logger.info("Appended %d entries", len(new_entries))
    return len(new_entries)


def main() -> None:
    ap = argparse.ArgumentParser(description="Knowledge base crawler for virtual-item-market-valuation")
    ap.add_argument("--dry-run", action="store_true", help="Preview without writing to knowledge base")
    ap.add_argument("--news-only", action="store_true", help="Only fetch news from RSS feeds")
    ap.add_argument("--keywords", nargs="+", default=KNOWLEDGE_CONFIG["keywords"], help="Custom search keywords")
    ap.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    args = ap.parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=log_level, format="%(levelname)s: %(message)s")

    logger.info("START %s dry=%s news=%s", datetime.now().isoformat(), args.dry_run, args.news_only)
    all_entries: List[Dict[str, Any]] = []
    if not args.news_only:
        all_entries += fetch_arxiv(args.keywords)
        time.sleep(1)
        all_entries += fetch_semantic_scholar(args.keywords)
        time.sleep(1)
    all_entries += fetch_rss()
    logger.info("Total candidates: %d", len(all_entries))
    n = append_to_brain(all_entries, args.dry_run)
    logger.info("DONE appended %d", n)


if __name__ == "__main__":
    main()
