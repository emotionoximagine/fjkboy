# CLAUDE.md — Skill 193: virtual-item-market-valuation

## Skill Identity
- **Skill Name:** `virtual-item-market-valuation`
- **Tagline:** Virtual Item Market Analysis & Valuation (Steam Market, CS:GO Skins) — evidence-backed analysis harness.
- **Current Phase:** Phase 5 — Integration & Polish (COMPLETE)
- **Status:** PRODUCTION READY v1.0.0 — OPENSOURCE STANDARD
- **Folder:** `D:\972026\193-virtual-item-market-valuation\`

---

## Problem This Skill Solves

Provides a structured, evidence-backed analytical workflow for Virtual-Item Market Economics & Price Valuation. Gathers authoritative real-time and reference data, applies recognized domain methods, cross-references academic research, and delivers actionable outputs that are fully evidenced, risk/limitation-disclosed, and traceable to authoritative sources — continuously self-improving through an automated knowledge crawl pipeline.

---

## Harness Flow Summary

```
/virtual-item-market-valuation invoked
│
├─ Step 1: sub-gather-requirements   → Structured requirements object
├─ Step 2: sub-evidence-collector    → Evidence bundle with sources
├─ Step 3: sub-core-analysis         → Valuation + manipulation flags
├─ Step 4: sub-knowledge-updater     → Academic citations with tiers
├─ Step 5: sub-advisor               → Risk-disclosed conclusion
└─ Step 6: main (quality gate)       → 10-gate verification + auto-fix
```

---

## Sub-Skills

| File | Role |
|------|------|
| `skills/sub-gather-requirements.md` | intake specialist — clarify object, scope, timeframe, audience, language |
| `skills/sub-evidence-collector.md` | data librarian — fetch real-time data, docs, news, benchmarks |
| `skills/sub-core-analysis.md` | valuation analyst — comparables + intrinsic valuation, manipulation detection |
| `skills/sub-knowledge-updater.md` | research librarian — surface academic citations, flag knowledge gaps |
| `skills/sub-advisor.md` | senior advisor — synthesize into risk-disclosed conclusion |

---

## Tools Required

- **WebSearch** — live domain news, reports, standards updates
- **WebFetch** — scrape authoritative sources (Steam, Buff, Bitskins)
- **Read / Write** — read SECOND-KNOWLEDGE-BRAIN.md; append knowledge entries
- **Bash** — run `tools/knowledge_updater.py` for periodic crawl
- **Skill** — invoke sub-skills sequentially through the harness

---

## Knowledge Sources

### Domain Authoritative Sources
- Steam Community Market — steamcommunity.com/market
- CS:GO/CS2 economy data (skin float, rarity, cases)
- Buff / Bitskins / Skinport (third-party markets)
- Steam official API
- BitSkins market data
- SkinBaron / OPSkins archives

### Academic & Research Sources
- Journal of Virtual Worlds Research
- Computers in Human Behavior — Elsevier
- Journal of Economic Behavior & Organization — Elsevier
- Entertainment Computing — Elsevier
- Frontiers in Blockchain
- Information, Communication & Society — Taylor & Francis

### Academic Crawl Targets
- ArXiv categories: cs.CY, econ.GN, cs.HC, stat.AP, cs.AI, q-fin.EC, q-fin.TR, cs.SI
- Semantic Scholar keyword clusters
- RSS feeds: JVWR, ScienceDirect, Springer

---

## Supporting Python Tools

| File | Purpose |
|------|---------|
| `tools/knowledge_updater.py` | Crawl pipeline: ArXiv + Semantic Scholar + RSS → SECOND-KNOWLEDGE-BRAIN.md |
| `tools/cli.py` | CLI wrapper (vimv command) — info, skill, update, validate, test, list |
| `tools/validate_project.py` | 8-File Contract + cross-reference validator (71 checks) |
| `tools/run_test_scenarios.py` | Structural & content validator (84 checks) |
| `tools/test_knowledge_updater.py` | Knowledge updater unit tests |

## Development CLI

```bash
vimv info                     # Show skill status
vimv skill gather             # Display sub-skill
vimv update --dry-run         # Preview KB updates
vimv validate                 # Run all validators
vimv test                     # Run all tests
make test                     # Full test suite
make validate                 # Full validation
```

---

## Automated Knowledge Update Schedule

```cron
# Weekly academic update (Mondays 8:00 AM)
0 8 * * 1 python D:/972026/193-virtual-item-market-valuation/tools/knowledge_updater.py >> logs/knowledge_update.log 2>&1

# Daily news update (Daily 7:00 AM)
0 7 * * * python D:/972026/193-virtual-item-market-valuation/tools/knowledge_updater.py --news-only >> logs/knowledge_news.log 2>&1
```

Manual: `python tools/knowledge_updater.py --dry-run` | `--keywords "..."` | `--news-only` | `--verbose`

---

## Active Development Tasks

- [x] Phase 0: Architecture & source map
- [x] Phase 1: Core sub-skills (5 production-grade)
- [x] Phase 2: Main harness + 10 quality gates + degradation
- [x] Phase 3: Knowledge pipeline + crawl configs populated + type hints
- [x] Phase 4: Testing — 229 checks across 6 suites, all pass
- [x] Phase 5: Integration & polish — open-source standard achieved

---

## Test Results

| Suite | Count | Result |
|-------|-------|--------|
| validate_project (contract) | 71 | PASS |
| validate_project (cross-ref) | 10 | PASS |
| run_test_scenarios | 84 | PASS |
| knowledge_updater unit | 3 | PASS |
| knowledge edge cases | 30 | PASS |
| integration | 31 | PASS |
| **Total** | **229** | **ALL PASS** |

---

## References

- `PROJECT-detail.md` — full technical specification
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` — build roadmap (all phases 100%)
- `SECOND-KNOWLEDGE-BRAIN.md` — self-improving knowledge base
- `progression.json` — machine-readable progression tracker
- `D:\972026\SKILL-STANDARD.md` — library-wide standard
- Reference impl: `D:\vn-finance-analysis-hd-skill`
