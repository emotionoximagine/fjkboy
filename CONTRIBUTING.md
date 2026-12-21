# Contributing to virtual-item-market-valuation

## Development Setup

```bash
git clone <repo-url>
cd 193-virtual-item-market-valuation
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
pre-commit install
```

## Project Structure

```
.
├── skills/           # Claude Code skill markdown files (harness + sub-skills)
├── tools/            # Python tooling (knowledge updater, validators, CLI)
├── tests/            # Test scenarios and results
├── .github/          # CI workflows
├── SECOND-KNOWLEDGE-BRAIN.md  # Self-updating knowledge base
└── PROJECT-DEVELOPMENT-PHASE-TRACKING.md  # Development roadmap
```

## Running Tests

```bash
pytest tests/ -v
python tools/test_knowledge_updater.py
python tools/run_test_scenarios.py --all
python tools/validate_project.py
```

## Code Style

- Python: PEP 8, type hints on all public functions
- Markdown: UTF-8, LF line endings, frontmatter blocks follow `---` convention
- Commit messages: conventional commits (`feat:`, `fix:`, `docs:`, `chore:`)

## Pull Request Checklist

- [ ] All tests pass locally
- [ ] New code has type hints and docstrings
- [ ] Knowledge base entries have DOI/URL for dedup
- [ ] Sub-skill files have frontmatter, Role & Persona, Workflow, Tools, Output Format, Quality Gates
- [ ] No commented-out code or placeholder stubs

## Skill File Format

Each sub-skill markdown file must include:

```markdown
---
name: <skill-name>
description: <one-line summary>
---
## Role & Persona
## Workflow
## Tools
## Output Format
## Quality Gates
```

## Knowledge Base Updates

The knowledge base is auto-updated via `tools/knowledge_updater.py`. Manual additions to `SECOND-KNOWLEDGE-BRAIN.md` should follow the entry format with DOI/URL, authors, year, venue, and relevance score.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
