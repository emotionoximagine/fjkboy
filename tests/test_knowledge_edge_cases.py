# free signals: https://194-242-56-10.sslip.io/m/gh
"""
test_knowledge_edge_cases.py — Skill 193: virtual-item-market-valuation
Edge case and boundary tests for the knowledge updater.
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"

sys.path.insert(0, str(TOOLS))

spec = importlib.util.spec_from_file_location("ku", str(TOOLS / "knowledge_updater.py"))
assert spec is not None
ku = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(ku)


class TestHashDedup:
    def test_same_url_same_hash(self) -> None:
        h1 = ku.compute_hash("https://doi.org/10.1234/example")
        h2 = ku.compute_hash("https://doi.org/10.1234/example")
        assert h1 == h2

    def test_case_insensitive(self) -> None:
        h1 = ku.compute_hash("HTTPS://DOI.ORG/10.1234/Test")
        h2 = ku.compute_hash("https://doi.org/10.1234/test")
        assert h1 == h2

    def test_whitespace_insensitive(self) -> None:
        h1 = ku.compute_hash("  https://doi.org/10.1234/x  ")
        h2 = ku.compute_hash("https://doi.org/10.1234/x")
        assert h1 == h2

    def test_different_urls_different_hash(self) -> None:
        h1 = ku.compute_hash("https://doi.org/10.1234/a")
        h2 = ku.compute_hash("https://doi.org/10.1234/b")
        assert h1 != h2

    def test_empty_identifier(self) -> None:
        h = ku.compute_hash("")
        assert len(h) == 64
        assert h == ku.compute_hash("")

    def test_special_characters(self) -> None:
        h = ku.compute_hash("https://example.com/page?q=a&b=c%20d")
        assert len(h) == 64


class TestScoringEdgeCases:
    def test_zero_citation_score(self) -> None:
        e: Dict[str, Any] = {
            "title": "test",
            "abstract": "test",
            "published_date": datetime.now(),
            "citation_count": 0,
        }
        s = ku.score_entry(e, ["test"], datetime.now())
        assert 0 <= s <= 10

    def test_negative_citation_count(self) -> None:
        e: Dict[str, Any] = {
            "title": "test",
            "abstract": "test",
            "published_date": datetime.now(),
            "citation_count": -5,
        }
        s = ku.score_entry(e, ["test"], datetime.now())
        assert 0 <= s <= 10

    def test_very_old_entry(self) -> None:
        e: Dict[str, Any] = {
            "title": "old research",
            "abstract": "old research on virtual items",
            "published_date": datetime(2010, 1, 1),
            "citation_count": 5000,
        }
        s = ku.score_entry(e, ku.KNOWLEDGE_CONFIG["keywords"], datetime.now())
        assert 0 <= s <= 10

    def test_future_date_entry(self) -> None:
        e: Dict[str, Any] = {
            "title": "future paper",
            "abstract": "future",
            "published_date": datetime.now() + timedelta(days=30),
            "citation_count": 0,
        }
        s = ku.score_entry(e, ["test"], datetime.now())
        assert 0 <= s <= 10

    def test_no_published_date(self) -> None:
        e: Dict[str, Any] = {
            "title": "undated",
            "abstract": "undated",
            "citation_count": 5,
        }
        s = ku.score_entry(e, ["undated"], datetime.now())
        assert 0 <= s <= 10

    def test_empty_text(self) -> None:
        e: Dict[str, Any] = {
            "title": "",
            "abstract": "",
            "published_date": datetime.now(),
            "citation_count": 0,
        }
        s = ku.score_entry(e, ku.KNOWLEDGE_CONFIG["keywords"], datetime.now())
        assert 0 <= s <= 10

    def test_no_keywords_match(self) -> None:
        e: Dict[str, Any] = {
            "title": "unrelated topic about farming",
            "abstract": "agriculture in rural areas",
            "published_date": datetime.now(),
            "citation_count": 1000,
        }
        s = ku.score_entry(e, ku.KNOWLEDGE_CONFIG["keywords"], datetime.now())
        assert 0 <= s <= 10

    def test_all_keywords_match(self) -> None:
        e: Dict[str, Any] = {
            "title": " ".join(ku.KNOWLEDGE_CONFIG["keywords"]),
            "abstract": " ".join(ku.KNOWLEDGE_CONFIG["keywords"]),
            "published_date": datetime.now(),
            "citation_count": 500,
        }
        s = ku.score_entry(e, ku.KNOWLEDGE_CONFIG["keywords"], datetime.now())
        assert s >= 6.0, f"Expected high score for perfect match, got {s}"

    def test_empty_keywords_list(self) -> None:
        e: Dict[str, Any] = {
            "title": "test",
            "abstract": "test",
            "published_date": datetime.now(),
            "citation_count": 10,
        }
        s = ku.score_entry(e, [], datetime.now())
        assert 0 <= s <= 10

    def test_score_bounded_0_to_10(self) -> None:
        keywords = ku.KNOWLEDGE_CONFIG["keywords"]
        now = datetime.now()
        test_entries: List[Dict[str, Any]] = [
            {"title": "a" * 1000, "abstract": "b" * 1000, "published_date": now, "citation_count": 999999},
            {"title": "", "abstract": "", "published_date": datetime(2000, 1, 1), "citation_count": 0},
            {"title": "x", "abstract": "y", "published_date": None, "citation_count": None},
        ]
        for e in test_entries:
            s = ku.score_entry(e, keywords, now)
            assert 0 <= s <= 10, f"Score {s} out of [0,10] for entry {e['title'][:20]}"


class TestFormatting:
    def test_all_fields_present(self) -> None:
        entry: Dict[str, Any] = {
            "title": "Test Paper Title",
            "authors": ["Author One", "Author Two"],
            "year": 2026,
            "venue": "Test Venue",
            "doi_or_url": "https://doi.org/10.0000/test",
            "abstract": "This is a test abstract.",
        }
        txt = ku.format_entry(entry, 7.5)
        assert "Test Paper Title" in txt
        assert "Author One, Author Two" in txt
        assert "2026" in txt
        assert "Test Venue" in txt
        assert "doi.org/10.0000/test" in txt
        assert "7.5/10" in txt
        assert "This is a test abstract." in txt

    def test_missing_authors(self) -> None:
        entry: Dict[str, Any] = {
            "title": "No Authors Paper",
            "doi_or_url": "https://example.com",
            "abstract": "test",
            "year": 2026,
            "venue": "Test",
        }
        txt = ku.format_entry(entry, 3.0)
        assert "Unknown" in txt

    def test_missing_abstract(self) -> None:
        entry: Dict[str, Any] = {
            "title": "Paper",
            "doi_or_url": "https://example.com",
            "authors": ["A"],
            "year": 2026,
            "venue": "Test",
        }
        txt = ku.format_entry(entry, 5.0)
        assert "No abstract available" in txt

    def test_date_stamp_in_output(self) -> None:
        entry: Dict[str, Any] = {
            "title": "Paper",
            "doi_or_url": "https://example.com",
            "authors": ["A"],
            "year": 2026,
            "venue": "Test",
            "abstract": "test",
        }
        txt = ku.format_entry(entry, 1.0)
        today = datetime.now().strftime("%Y-%m-%d")
        assert today in txt


class TestKnowledgeConfig:
    def test_domain_not_empty(self) -> None:
        assert ku.KNOWLEDGE_CONFIG["domain"], "Domain should not be empty"
        assert len(ku.KNOWLEDGE_CONFIG["domain"]) > 10

    def test_arxiv_categories_populated(self) -> None:
        cats = ku.KNOWLEDGE_CONFIG["arxiv_categories"]
        assert len(cats) >= 3, f"Expected >=3 ArXiv categories, got {len(cats)}: {cats}"

    def test_rss_feeds_populated(self) -> None:
        feeds = ku.KNOWLEDGE_CONFIG["rss_feeds"]
        assert len(feeds) >= 1, f"Expected >=1 RSS feed, got {len(feeds)}: {feeds}"

    def test_scoring_weights_sum_to_1(self) -> None:
        w = ku.KNOWLEDGE_CONFIG["scoring_weights"]
        total = w["recency"] + w["keyword_relevance"] + w["citation_count"]
        assert abs(total - 1.0) < 0.01, f"Scoring weights sum to {total}, expected 1.0"

    def test_max_results_positive(self) -> None:
        assert ku.KNOWLEDGE_CONFIG["max_results_per_source"] > 0
        assert ku.KNOWLEDGE_CONFIG["max_new_entries_per_run"] > 0


class TestLoadExistingHashes:
    def test_returns_set(self) -> None:
        hashes = ku.load_existing_hashes()
        assert isinstance(hashes, set)

    def test_brain_has_existing_hashes(self) -> None:
        hashes = ku.load_existing_hashes()
        assert len(hashes) >= 4, f"Expected >=4 existing DOI hashes in brain, got {len(hashes)}"


class TestAppendToBrain:
    def test_dry_run_no_write(self) -> None:
        entry: Dict[str, Any] = {
            "title": "Dry Run Test Paper",
            "authors": ["Test"],
            "year": 2026,
            "venue": "Test",
            "doi_or_url": "https://dry-run-test.example.com/paper",
            "abstract": "test",
            "published_date": datetime.now(),
            "citation_count": 0,
            "source": "test",
        }
        count = ku.append_to_brain([entry], dry_run=True)
        assert isinstance(count, int)

    def test_empty_entries(self) -> None:
        count = ku.append_to_brain([], dry_run=True)
        assert count == 0

    def test_entry_without_doi_skipped(self) -> None:
        entry: Dict[str, Any] = {
            "title": "No DOI Paper",
            "authors": ["Test"],
            "year": 2026,
            "venue": "Test",
            "doi_or_url": "",
            "abstract": "test",
        }
        count = ku.append_to_brain([entry], dry_run=True)
        assert count == 0
