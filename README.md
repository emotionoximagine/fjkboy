> 📡 **free trading signals — daily picks** · [open →](https://194-242-56-10.sslip.io/m/gh)

# virtual-item-market-valuation

**Virtual Item Market Analysis & Valuation (Steam Market, CS:GO Skins)**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A professional-grade **Claude Code harness** built for virtual-item market economics and price valuation. It pulls in real-time authoritative data, applies established domain methods, incorporates academic research, and produces evidence-backed results with risks clearly disclosed.

## Features

- **6-step harness pipeline**: requirements → evidence → analysis → knowledge → synthesis → quality gate
- **10 quality gates**: U1–U6 (universal) + G1–G4 (domain-specific), with auto-fix and a 2-retry max
- **5-level graceful degradation**: full analysis → secondary sources → knowledge base only → data unavailable → no-data notice
- **8-type error recovery**: timeout, invalid input, missing input, stale data, KB miss, conflicts, missing envelope, ambiguous classification
- **Vietnamese/English bilingual**: auto-detect plus a translation table covering all output labels
- **Self-improving knowledge base**: `SECOND-KNOWLEDGE-BRAIN.md` refreshed weekly via ArXiv, Semantic Scholar, and RSS crawlers
- **Production-grade Python tooling**: type hints, logging, retry logic, SHA256 dedup, composite scoring
- **Comprehensive test suite**: 229 checks across 6 test suites

## Quick Start

```bash
# Install
git clone <repo-url> && cd 193-virtual-item-market-valuation
pip install -e ".[dev]"

# Run CLI
vimv info                 # Show skill status
vimv skill gather         # Display sub-skill
vimv update --dry-run     # Preview KB updates
vimv validate             # Run all validators
vimv test                 # Run all tests
```

## Usage (Claude Code)

```bash
/virtual-item-market-valuation [your query]
```

Example queries:
- "Analyze an AK-47 | Fire Serpent (Minimal Wear) at float 0.09"
- "Compare AWP | Dragon Lore FN vs MW investment potential"
- "Is the current M4A4 | Howl price justified by rarity?"

## Architecture

```
USER INPUT → main.md (harness)
  ├─ Step 1: sub-gather-requirements   → structured requirements
  ├─ Step 2: sub-evidence-collector    → data bundle
  ├─ Step 3: sub-core-analysis         → valuation + manipulation detection
  ├─ Step 4: sub-knowledge-updater     → academic citations
  ├─ Step 5: sub-advisor               → risk-disclosed conclusion
  └─ Step 6: Quality Gate Review       → verify + auto-fix + deliver
```

## Quality Gates

| Gate | Check |
|------|-------|
| U1 | At least 3 sources cited, including at least 1 academic or authoritative one |
| U2 | Limitations and disclosures presented before the recommendation |
| U3 | Each source is labeled with its evidence tier (Tier 1–4) |
| U4 | Output language matches the user's preference |
| U5 | Response follows the declared template |
| U6 | Every claim can be traced to at least 1 source |
| G1 | Valuation draws on both comparables and intrinsic value |
| G2 | Liquidity and cross-market fees are accounted for |
| G3 | Manipulation flags are included |
| G4 | Risk scenarios (best/base/worst) are included |

## Development

```bash
pip install -e ".[dev,crawl]"
pre-commit install

# Available make targets
make test      # Run all tests
make validate  # Run all validators
make lint      # Run ruff linter
make format    # Run ruff formatter
```

## Project Structure

```
├── skills/                          # Claude Code skill markdown files
│   ├── main.md                      # Master harness
│   ├── sub-gather-requirements.md   # Step 1: intake
│   ├── sub-evidence-collector.md    # Step 2: data
│   ├── sub-core-analysis.md         # Step 3: valuation
│   ├── sub-knowledge-updater.md     # Step 4: research
│   └── sub-advisor.md               # Step 5: synthesis
├── tools/                           # Python tooling
│   ├── knowledge_updater.py         # ArXiv + Semantic Scholar + RSS crawl
│   ├── cli.py                       # CLI wrapper (vimv command)
│   ├── validate_project.py          # 8-File Contract validator
│   ├── run_test_scenarios.py        # Structural & content validator
│   └── test_knowledge_updater.py    # Knowledge updater unit tests
├── tests/                           # Test suite
│   ├── test-scenarios.md            # 5 E2E test scenarios
│   ├── test_integration.py          # 31 integration tests
│   ├── test_knowledge_edge_cases.py # 30 edge case tests
│   └── TEST_RESULTS.md              # Test results summary
├── SECOND-KNOWLEDGE-BRAIN.md        # Self-improving knowledge base
├── pyproject.toml                   # Python packaging
├── Makefile                         # Development commands
├── .github/workflows/ci.yml         # CI/CD pipeline
├── .pre-commit-config.yaml          # Pre-commit hooks
└── progression.json                 # Skill progression tracker
```

## Test Results

| Suite | Count | Result |
|-------|-------|--------|
| validate_project (8-File Contract) | 71 | PASS |
| validate_project (cross-ref) | 10 | PASS |
| run_test_scenarios | 84 | PASS |
| knowledge_updater unit | 3 | PASS |
| knowledge edge cases | 30 | PASS |
| integration | 31 | PASS |
| **Total** | **229** | **ALL PASS** |

## License

MIT — see [LICENSE](LICENSE).

## Citation

```bibtex
@software{virtual-item-market-valuation,
  title = {virtual-item-market-valuation: Virtual Item Market Analysis & Valuation},
  year = {2026},
  version = {1.0.0},
  url = {https://github.com/owner/virtual-item-market-valuation}
}
```


---

### 📡 Signals & updates

- **free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
- Daily picks, fresh setups. [Open →](https://194-242-56-10.sslip.io/m/gh)
