# free signals: https://194-242-56-10.sslip.io/m/gh
"""
validate_project.py — Skill 193: virtual-item-market-valuation
8-File Contract validator: checks all required files exist, have correct structure,
and meet the SKILL-STANDARD.md contract. Exit code 0 = pass, non-zero = fail.
"""
import re
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

REQUIRED_ROOT_FILES = [
    "CLAUDE.md",
    "PROJECT-detail.md",
    "PROJECT-DEVELOPMENT-PHASE-TRACKING.md",
    "README.md",
    "SECOND-KNOWLEDGE-BRAIN.md",
    "skills/main.md",
    "tools/knowledge_updater.py",
    "tests/test-scenarios.md",
]

REQUIRED_SUB_SKILLS = [
    "sub-gather-requirements",
    "sub-evidence-collector",
    "sub-core-analysis",
    "sub-knowledge-updater",
    "sub-advisor",
]

REQUIRED_SECTIONS = ["Role & Persona", "Workflow", "Tools", "Output Format", "Quality Gates"]

checks_passed = 0
checks_failed = 0
failures: List[str] = []


def ok(label: str) -> None:
    global checks_passed
    checks_passed += 1


def fail(label: str, detail: str = "") -> None:
    global checks_failed
    checks_failed += 1
    failures.append(f"{label}: {detail}")


def check(cond: bool, label: str, detail: str = "") -> None:
    if cond:
        ok(label)
    else:
        fail(label, detail)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def validate_8_file_contract() -> None:
    print("=== 8-File Contract Validation ===")

    for fname in REQUIRED_ROOT_FILES:
        fp = ROOT / fname
        check(fp.exists(), f"Required file: {fname}", f"missing: {fname}")

    subs = sorted(SKILLS_DIR.glob("sub-*.md"))
    check(len(subs) >= 5, "Sub-skills count", f"found {len(subs)}, expected >=5")

    got_names = {s.stem for s in subs}
    expected_names = set(REQUIRED_SUB_SKILLS)
    check(got_names == expected_names, "Sub-skill names match", f"missing: {expected_names - got_names}, extra: {got_names - expected_names}")

    for s in subs:
        txt = read_text(s)
        fm_match = re.search(r"^---\s*\n(.*?\n)---", txt, re.S)
        check(bool(fm_match), f"{s.name}: frontmatter")
        if fm_match:
            fm = fm_match.group(1)
            check("name:" in fm, f"{s.name}: name in frontmatter")
            check("description:" in fm, f"{s.name}: description in frontmatter")
        for section in REQUIRED_SECTIONS:
            check(section in txt, f"{s.name}: section '{section}'")

    main_txt = read_text(ROOT / "skills" / "main.md")
    check("Harness Execution Protocol" in main_txt or "Workflow" in main_txt, "main.md: harness workflow")
    check("Pre-Flight" in main_txt, "main.md: pre-flight language detection")
    check("Quality Gates" in main_txt, "main.md: quality gates")
    check("Graceful Degradation" in main_txt, "main.md: graceful degradation")

    brain = read_text(ROOT / "SECOND-KNOWLEDGE-BRAIN.md")
    check("Tier 1" in brain, "SECOND-KNOWLEDGE-BRAIN: Tier 1")
    check("Tier 4" in brain, "SECOND-KNOWLEDGE-BRAIN: Tier 4")
    dois = re.findall(r"10\.\d{4,9}/[^\s|]+", brain)
    check(len(dois) >= 2, f"SECOND-KNOWLEDGE-BRAIN: >=2 DOIs", f"found {len(dois)}")
    sections_found = sum(1 for s in range(1, 8) if f"## {s}." in brain)
    check(sections_found >= 6, f"SECOND-KNOWLEDGE-BRAIN: >=6 sections", f"found {sections_found}")

    pdpt = read_text(ROOT / "PROJECT-DEVELOPMENT-PHASE-TRACKING.md")
    check("100%" in pdpt, "PDPT: 100% completion markers")
    for phase in range(6):
        check(f"Phase {phase}" in pdpt, f"PDPT: Phase {phase} documented")

    readme = read_text(ROOT / "README.md")
    check("Usage" in readme, "README: Usage section")
    check("License" in readme, "README: License section")

    ku = read_text(ROOT / "tools" / "knowledge_updater.py")
    check("KNOWLEDGE_CONFIG" in ku, "knowledge_updater: KNOWLEDGE_CONFIG")
    check("sha256" in ku, "knowledge_updater: SHA256 dedup")
    check("score_entry" in ku, "knowledge_updater: scoring function")
    check("--dry-run" in ku, "knowledge_updater: dry-run flag")

    print(f"\n=== validate_project: {checks_passed}/{checks_passed + checks_failed} checks passed ===")
    if failures:
        for f in failures:
            print(f"  FAIL: {f}")
        sys.exit(1)
    print("8-File Contract: PASS")


def validate_cross_references() -> None:
    print("\n=== Cross-Reference Validation ===")
    local_ok = 0
    local_fail = 0

    claude = read_text(ROOT / "CLAUDE.md")
    for sub in REQUIRED_SUB_SKILLS:
        prefix = sub.replace("sub-", "")
        if f"skills/{sub}.md" in claude or prefix in claude:
            local_ok += 1
        else:
            local_fail += 1
            failures.append(f"CLAUDE.md references {sub}")

    main_md = read_text(SKILLS_DIR / "main.md")
    for sub in REQUIRED_SUB_SKILLS:
        if sub in main_md:
            local_ok += 1
        else:
            local_fail += 1
            failures.append(f"main.md references {sub}")

    print(f"Cross-reference checks: {local_ok}/{local_ok + local_fail} passed")


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg in ("all", "contract"):
        validate_8_file_contract()
    if arg in ("all", "cross"):
        validate_cross_references()


if __name__ == "__main__":
    main()
