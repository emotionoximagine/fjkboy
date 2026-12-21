# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
cli.py — Skill 193: virtual-item-market-valuation
Command-line interface for the virtual-item market valuation skill harness.
Supports running sub-skills individually, the knowledge updater, and validators.
"""
import argparse
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
SKILLS_DIR = ROOT / "skills"

SUB_SKILLS = {
    "gather": "sub-gather-requirements",
    "evidence": "sub-evidence-collector",
    "analyze": "sub-core-analysis",
    "knowledge": "sub-knowledge-updater",
    "advise": "sub-advisor",
    "all": "main",
}


def cmd_info(args: argparse.Namespace) -> None:
    import json
    with open(ROOT / "progression.json", encoding="utf-8") as f:
        data = json.load(f)
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(f"Skill: {data['name']} (ID: {data['skill_id']})")
        print(f"Version: {data['version']}")
        print(f"Status: {data['status']}")
        print(f"Quality Gates: {', '.join(data['quality_gates']['universal'])} + {', '.join(data['quality_gates']['domain'])}")
        print("Phases:")
        for phase_key, phase in data["phases"].items():
            print(f"  Phase {phase_key}: {phase['name']} — {phase['completion']}% {phase['status']}")


def cmd_skill(args: argparse.Namespace) -> None:
    import locale

    skill_name = SUB_SKILLS.get(args.skill, args.skill)
    skill_path = SKILLS_DIR / f"{skill_name}.md"
    if not skill_path.exists():
        print(f"ERROR: skill '{skill_name}' not found at {skill_path}", file=sys.stderr)
        sys.exit(1)
    content = skill_path.read_text(encoding="utf-8")
    if args.output:
        Path(args.output).write_text(content, encoding="utf-8")
        print(f"Written to {args.output}")
    else:
        encoding = locale.getpreferredencoding()
        if encoding.lower() in ("cp1252", "cp1258", "latin-1"):
            content = content.encode("ascii", errors="replace").decode("ascii")
        sys.stdout.reconfigure(encoding="utf-8", errors="replace") if hasattr(sys.stdout, "reconfigure") else None
        try:
            print(content)
        except UnicodeEncodeError:
            print(content.encode("ascii", errors="replace").decode("ascii"))


def cmd_update(args: argparse.Namespace) -> None:
    cmd = [sys.executable, str(TOOLS_DIR / "knowledge_updater.py")]
    if args.dry_run:
        cmd.append("--dry-run")
    if args.news_only:
        cmd.append("--news-only")
    if args.keywords:
        cmd.extend(["--keywords"] + args.keywords)
    subprocess.run(cmd, check=False)


def cmd_validate(args: argparse.Namespace) -> None:
    validators = []
    if args.contract:
        validators.append(str(TOOLS_DIR / "validate_project.py"))
    if args.scenarios:
        validators.append(str(TOOLS_DIR / "run_test_scenarios.py"))
    if args.knowledge:
        validators.append(str(TOOLS_DIR / "test_knowledge_updater.py"))
    if not validators:
        validators = [
            str(TOOLS_DIR / "validate_project.py"),
            str(TOOLS_DIR / "run_test_scenarios.py"),
            str(TOOLS_DIR / "test_knowledge_updater.py"),
        ]
    failed = False
    for v in validators:
        print(f"\n--- Running {Path(v).name} ---")
        result = subprocess.run([sys.executable, v], check=False)
        if result.returncode != 0:
            failed = True
    if failed:
        sys.exit(1)


def cmd_list(args: argparse.Namespace) -> None:
    skills = sorted(SKILLS_DIR.glob("*.md"))
    for s in skills:
        txt = s.read_text(encoding="utf-8")
        desc = ""
        for line in txt.split("\n"):
            if line.startswith("description:"):
                desc = line.split("description:", 1)[1].strip()
                break
        print(f"  {s.stem:<35} {desc}")


def cmd_test(args: argparse.Namespace) -> None:
    test_dir = ROOT / "tests"
    test_files = sorted(test_dir.glob("test_*.py"))
    if args.filter:
        test_files = [tf for tf in test_files if args.filter in tf.name]
    if not test_files:
        print("No test files found.", file=sys.stderr)
        sys.exit(1)
    for tf in test_files:
        print(f"\n--- Running {tf.name} ---")
        result = subprocess.run([sys.executable, str(tf)], check=False)
        if result.returncode != 0:
            sys.exit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="vimv",
        description="Virtual Item Market Valuation — Claude Code skill harness CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  vimv info                  Show skill information
  vimv skill gather          Display gather-requirements sub-skill
  vimv skill all -o out.md   Export main harness to file
  vimv update --dry-run      Preview knowledge base updates
  vimv validate              Run all validators
  vimv test                  Run all test suites
  vimv list                  List all available skills
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    p_info = subparsers.add_parser("info", help="Show skill information and status")
    p_info.add_argument("--json", action="store_true", help="Output as JSON")

    p_skill = subparsers.add_parser("skill", help="Display a sub-skill or main harness")
    p_skill.add_argument("skill", help="Skill name: gather|evidence|analyze|knowledge|advise|all")
    p_skill.add_argument("-o", "--output", help="Write to file instead of stdout")

    p_update = subparsers.add_parser("update", help="Run the knowledge updater")
    p_update.add_argument("--dry-run", action="store_true", help="Preview without writing")
    p_update.add_argument("--news-only", action="store_true", help="Only fetch news (RSS)")
    p_update.add_argument("--keywords", nargs="+", help="Custom keywords for search")

    p_validate = subparsers.add_parser("validate", help="Run project validators")
    p_validate.add_argument("--contract", action="store_true", help="8-File Contract only")
    p_validate.add_argument("--scenarios", action="store_true", help="Test scenario structural checks only")
    p_validate.add_argument("--knowledge", action="store_true", help="Knowledge updater unit tests only")

    subparsers.add_parser("list", help="List all available skills")

    p_test = subparsers.add_parser("test", help="Run test suites")
    p_test.add_argument("--filter", help="Filter test files by name pattern")

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        sys.exit(1)

    commands = {
        "info": cmd_info,
        "skill": cmd_skill,
        "update": cmd_update,
        "validate": cmd_validate,
        "list": cmd_list,
        "test": cmd_test,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
