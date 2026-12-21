"""
test_integration.py — Skill 193: virtual-item-market-valuation
Integration tests for the full tool chain: knowledge updater, validators, CLI.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"

sys.path.insert(0, str(TOOLS))


def run_python(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, script, *args],
        capture_output=True,
        text=True,
        timeout=60,
    )


class TestKnowledgeUpdaterIntegration:
    def test_dry_run_no_crash(self) -> None:
        result = run_python(str(TOOLS / "knowledge_updater.py"), "--dry-run", "--news-only")
        assert result.returncode == 0, f"stderr: {result.stderr}"
        assert "DONE" in result.stderr, f"Expected DONE in stderr, got: {result.stderr}"

    def test_news_only_dry_run(self) -> None:
        result = run_python(str(TOOLS / "knowledge_updater.py"), "--dry-run", "--news-only")
        assert result.returncode == 0, f"stderr: {result.stderr}"

    def test_custom_keywords(self) -> None:
        result = run_python(
            str(TOOLS / "knowledge_updater.py"),
            "--dry-run",
            "--keywords",
            "CSGO",
            "skin",
            "float",
            "valuation",
        )
        assert result.returncode == 0, f"stderr: {result.stderr}"

    def test_knowledge_config_structure(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ku", str(TOOLS / "knowledge_updater.py"))
        assert spec is not None
        ku = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(ku)

        config = ku.KNOWLEDGE_CONFIG
        assert isinstance(config, dict)
        assert "domain" in config
        assert "keywords" in config
        assert len(config["keywords"]) >= 3
        assert "arxiv_categories" in config
        assert len(config["arxiv_categories"]) >= 3
        assert "rss_feeds" in config
        assert len(config["rss_feeds"]) >= 1
        assert "scoring_weights" in config
        weights = config["scoring_weights"]
        assert "recency" in weights and "keyword_relevance" in weights and "citation_count" in weights
        assert abs(sum(weights.values()) - 1.0) < 0.01

    def test_score_entry_range(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ku", str(TOOLS / "knowledge_updater.py"))
        assert spec is not None
        ku = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(ku)

        now = datetime.now()
        keywords: list[str] = ku.KNOWLEDGE_CONFIG["keywords"]

        e1 = {
            "title": ku.KNOWLEDGE_CONFIG["domain"],
            "abstract": " ".join(keywords),
            "published_date": now,
            "citation_count": 100,
        }
        s1 = ku.score_entry(e1, keywords, now)
        assert 0 <= s1 <= 10, f"Score {s1} out of range"
        assert s1 >= 5.0, f"Expected high relevance score, got {s1}"

        e2 = {
            "title": "unrelated topic",
            "abstract": "nothing relevant here",
            "published_date": datetime(2020, 1, 1),
            "citation_count": 0,
        }
        s2 = ku.score_entry(e2, keywords, now)
        assert 0 <= s2 <= 10, f"Score {s2} out of range"
        assert s2 < s1, f"Low relevance score {s2} should be < high score {s1}"


class TestValidateProject:
    def test_8_file_contract(self) -> None:
        result = run_python(str(TOOLS / "validate_project.py"), "contract")
        assert result.returncode == 0, f"stderr: {result.stderr}\nstdout: {result.stdout}"
        assert "checks passed" in result.stdout.lower() or "PASS" in result.stdout
        assert "FAIL" not in result.stdout

    def test_cross_references(self) -> None:
        result = run_python(str(TOOLS / "validate_project.py"), "cross")
        assert result.returncode == 0, f"stderr: {result.stderr}\nstdout: {result.stdout}"

    def test_full_validation(self) -> None:
        result = run_python(str(TOOLS / "validate_project.py"))
        assert result.returncode == 0, f"stderr: {result.stderr}\nstdout: {result.stdout}"


class TestRunTestScenarios:
    def test_all_checks(self) -> None:
        result = run_python(str(TOOLS / "run_test_scenarios.py"))
        assert result.returncode == 0, f"stderr: {result.stderr}\nstdout: {result.stdout}"
        assert "checks passed" in result.stdout.lower()


class TestProgression:
    def test_progression_json_exists(self) -> None:
        progression = ROOT / "progression.json"
        assert progression.exists(), "progression.json not found"

    def test_progression_structure(self) -> None:
        progression = ROOT / "progression.json"
        data: Dict[str, Any] = json.loads(progression.read_text(encoding="utf-8"))
        assert data["skill_id"] == 193
        assert data["name"] == "virtual-item-market-valuation"
        assert data["status"] == "production"
        assert data["production_ready"] is True
        assert len(data["phases"]) >= 6
        for key in data["phases"]:
            assert data["phases"][key]["completion"] == 100
        assert "deliverables" in data
        assert "quality_gates" in data


class TestProjectStructure:
    REQUIRED_FILES = [
        "LICENSE",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "CHANGELOG.md",
        "SECURITY.md",
        "pyproject.toml",
        ".pre-commit-config.yaml",
        "Makefile",
        ".github/workflows/ci.yml",
        "progression.json",
        "tools/validate_project.py",
        "tools/cli.py",
    ]

    @pytest.mark.parametrize("filepath", REQUIRED_FILES)
    def test_file_exists(self, filepath: str) -> None:
        assert (ROOT / filepath).exists(), f"Missing required file: {filepath}"

    def test_skills_have_frontmatter(self) -> None:
        skills_dir = ROOT / "skills"
        for md_file in sorted(skills_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            assert content.startswith("---\n"), f"{md_file.name}: missing frontmatter"
            assert "\nname:" in content.split("---")[1] if "---" in content else True

    def test_pyproject_toml_valid(self) -> None:
        if sys.version_info >= (3, 11):
            import tomllib
        else:
            import tomli as tomllib  # type: ignore[import-not-found, no-redef]
        pyproject = ROOT / "pyproject.toml"
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        assert "project" in data
        assert data["project"]["name"] == "virtual-item-market-valuation"
        assert "build-system" in data


class TestCLI:
    def test_cli_info(self) -> None:
        result = run_python(str(TOOLS / "cli.py"), "info")
        assert result.returncode == 0, f"stderr: {result.stderr}"
        assert "Status" in result.stdout or "production" in result.stdout.lower()

    def test_cli_info_json(self) -> None:
        result = run_python(str(TOOLS / "cli.py"), "info", "--json")
        assert result.returncode == 0, f"stderr: {result.stderr}"
        data = json.loads(result.stdout)
        assert data["skill_id"] == 193

    def test_cli_list(self) -> None:
        result = run_python(str(TOOLS / "cli.py"), "list")
        assert result.returncode == 0, f"stderr: {result.stderr}"
        assert "main" in result.stdout or "sub-" in result.stdout

    def test_cli_skill_output(self, tmp_path: Path) -> None:
        for skill in ["gather", "evidence", "analyze", "knowledge", "advise", "all"]:
            outfile = tmp_path / f"{skill}.md"
            result = run_python(str(TOOLS / "cli.py"), "skill", skill, "-o", str(outfile))
            assert result.returncode == 0, f"CLI skill {skill} failed: {result.stderr}"
            content = outfile.read_text(encoding="utf-8")
            assert len(content) > 50, f"CLI skill {skill} output file too short ({len(content)} bytes)"
            assert "---" in content, f"CLI skill {skill} output missing frontmatter"

    def test_cli_no_command_shows_help(self) -> None:
        result = run_python(str(TOOLS / "cli.py"))
        assert "usage" in result.stdout.lower() or "help" in result.stdout.lower()


class TestCIWorkflow:
    def test_ci_yml_exists_and_valid(self) -> None:
        ci_file = ROOT / ".github" / "workflows" / "ci.yml"
        assert ci_file.exists()
        content = ci_file.read_text(encoding="utf-8")
        assert "name:" in content
        assert "jobs:" in content
        assert "validate" in content or "Validate" in content
        assert "test" in content.lower()
        assert "lint" in content.lower()
