#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""
validate_skillchain.py — Skill Chain Integrity Validator
Validates the integrity of the skill registration, configuration files, and execution chain.
This ensures that all skills are properly registered, quality gates are defined, and the execution flow is valid.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
SKILLS_DIR = PROJECT_ROOT / "skills"


class ValidationResult:
    """Container for validation results."""

    def __init__(self):
        self.passed: List[str] = []
        self.failed: List[Dict[str, Any]] = []
        self.warnings: List[str] = []

    def add_pass(self, check_name: str, message: str = ""):
        self.passed.append(f"[PASS] {check_name}: {message}" if message else f"[PASS] {check_name}")

    def add_fail(self, check_name: str, message: str, severity: str = "error"):
        self.failed.append({"check": check_name, "message": message, "severity": severity})

    def add_warning(self, message: str):
        self.warnings.append(f"[WARN] {message}")

    @property
    def is_valid(self) -> bool:
        return not any(f["severity"] == "error" for f in self.failed)

    def summary(self) -> Dict[str, Any]:
        return {
            "total_checks": len(self.passed) + len(self.failed),
            "passed": len(self.passed),
            "failed": len(self.failed),
            "warnings": len(self.warnings),
            "is_valid": self.is_valid
        }


def load_json_file(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load and parse a JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load {file_path}: {e}")
        return None


def validate_skill_registry(result: ValidationResult) -> Dict[str, Any]:
    """Validate the skill-registry.json file."""
    logger.info("Validating skill-registry.json...")

    registry_path = CONFIG_DIR / "skill-registry.json"
    registry = load_json_file(registry_path)

    if not registry:
        result.add_fail("skill-registry", "File not found or invalid JSON")
        return {}

    # Check required top-level fields
    required_fields = ["skills", "routing_rules", "metadata"]
    for field in required_fields:
        if field not in registry:
            result.add_fail(f"skill-registry.{field}", f"Missing required field: {field}")
        else:
            result.add_pass(f"skill-registry.{field}", f"Field present with {len(registry[field])} items")

    # Validate each skill
    skills = registry.get("skills", [])
    skill_ids: Set[str] = set()
    entry_points: List[str] = []

    for i, skill in enumerate(skills):
        skill_id = skill.get("skill_id")
        if not skill_id:
            result.add_fail(f"skill[{i}]", "Missing skill_id")
            continue

        if skill_id in skill_ids:
            result.add_fail(f"skill[{skill_id}]", "Duplicate skill_id")
        skill_ids.add(skill_id)

        # Check required skill fields
        required_skill_fields = ["name", "description", "file", "input_schema", "output_schema", "quality_gates"]
        for field in required_skill_fields:
            if field not in skill:
                result.add_fail(f"skill[{skill_id}].{field}", f"Missing required field: {field}")
            else:
                result.add_pass(f"skill[{skill_id}].{field}", "Present")

        # Check skill file exists
        skill_file = PROJECT_ROOT / skill.get("file", "")
        if not skill_file.exists():
            result.add_fail(f"skill[{skill_id}].file", f"File not found: {skill_file}")
        else:
            result.add_pass(f"skill[{skill_id}].file", f"File exists")

        # Check if entry point
        if skill.get("is_entry_point"):
            entry_points.append(skill_id)

    # Validate routing rules
    routing_rules = registry.get("routing_rules", [])
    for i, rule in enumerate(routing_rules):
        rule_id = rule.get("rule_id")
        if not rule_id:
            result.add_fail(f"routing_rule[{i}]", "Missing rule_id")
            continue

        required_rule_fields = ["condition", "action"]
        for field in required_rule_fields:
            if field not in rule:
                result.add_fail(f"routing_rule[{rule_id}].{field}", f"Missing field: {field}")
            else:
                result.add_pass(f"routing_rule[{rule_id}].{field}", "Present")

        # Validate target skill exists
        target_skill = rule.get("target_skill") or rule.get("action", "")
        if target_skill and target_skill not in skill_ids:
            result.add_warning(f"routing_rule[{rule_id}] references unknown skill: {target_skill}")

    # Check for entry points
    if not entry_points:
        result.add_fail("skill-registry.entry_points", "No entry point skills defined")
    else:
        result.add_pass("skill-registry.entry_points", f"Found {len(entry_points)} entry points: {', '.join(entry_points)}")

    return registry


def validate_quality_gates(result: ValidationResult) -> Dict[str, Any]:
    """Validate the quality-gates.json file."""
    logger.info("Validating quality-gates.json...")

    gates_path = CONFIG_DIR / "quality-gates.json"
    gates_config = load_json_file(gates_path)

    if not gates_config:
        result.add_fail("quality-gates", "File not found or invalid JSON")
        return {}

    # Check required top-level fields
    required_fields = ["universal_gates", "domain_gates", "gate_execution_order"]
    for field in required_fields:
        if field not in gates_config:
            result.add_fail(f"quality-gates.{field}", f"Missing required field: {field}")
        else:
            result.add_pass(f"quality-gates.{field}", "Field present")

    # Validate gate definitions
    all_gate_ids: Set[str] = set()

    for gate_type in ["universal_gates", "domain_gates"]:
        gates = gates_config.get(gate_type, {})
        for gate_id, gate_def in gates.items():
            all_gate_ids.add(gate_id)

            # Check required gate fields
            required_gate_fields = ["name", "description", "check_type", "severity", "auto_fix"]
            for field in required_gate_fields:
                if field not in gate_def:
                    result.add_fail(f"gate[{gate_id}].{field}", f"Missing field: {field}")
                else:
                    result.add_pass(f"gate[{gate_id}].{field}", "Present")

            # Validate auto_fix structure
            auto_fix = gate_def.get("auto_fix", {})
            if auto_fix:
                required_auto_fix_fields = ["enabled", "strategy"]
                for field in required_auto_fix_fields:
                    if field not in auto_fix:
                        result.add_fail(f"gate[{gate_id}].auto_fix.{field}", f"Missing field: {field}")

    # Validate execution order
    execution_order = gates_config.get("gate_execution_order", [])
    for gate_id in execution_order:
        if gate_id not in all_gate_ids:
            result.add_fail(f"execution_order.{gate_id}", f"Gate not defined: {gate_id}")

    # Check all defined gates are in execution order
    for gate_id in all_gate_ids:
        if gate_id not in execution_order:
            result.add_warning(f"Gate {gate_id} defined but not in execution_order")

    return gates_config


def validate_cross_references(
    result: ValidationResult,
    registry: Dict[str, Any],
    gates_config: Dict[str, Any]
) -> None:
    """Validate cross-references between registry and gates."""
    logger.info("Validating cross-references...")

    if not registry or not gates_config:
        return

    all_gate_ids: Set[str] = set()
    for gate_type in ["universal_gates", "domain_gates"]:
        all_gate_ids.update(gates_config.get(gate_type, {}).keys())

    # Check that skills reference valid gates
    skills = registry.get("skills", [])
    for skill in skills:
        skill_id = skill.get("skill_id")
        quality_gates = skill.get("quality_gates", [])

        for gate_id in quality_gates:
            if gate_id not in all_gate_ids:
                result.add_fail(f"skill[{skill_id}].quality_gates", f"References undefined gate: {gate_id}")
            else:
                result.add_pass(f"skill[{skill_id}].gate[{gate_id}]", "Valid gate reference")


def validate_skill_files(result: ValidationResult) -> None:
    """Validate that skill files exist and have valid frontmatter."""
    logger.info("Validating skill files...")

    skills_dir = PROJECT_ROOT / "skills"
    if not skills_dir.exists():
        result.add_fail("skills_directory", "Skills directory not found")
        return

    skill_files = list(skills_dir.glob("*.md"))
    if not skill_files:
        result.add_fail("skill_files", "No skill markdown files found")
        return

    for skill_file in skill_files:
        content = skill_file.read_text(encoding="utf-8")

        # Check for YAML frontmatter
        if not content.startswith("---"):
            result.add_fail(f"skill_file[{skill_file.name}]", "Missing YAML frontmatter")
            continue

        # Parse frontmatter
        try:
            frontmatter_end = content.find("---", 3)
            if frontmatter_end == -1:
                result.add_fail(f"skill_file[{skill_file.name}]", "Invalid YAML frontmatter format")
                continue

            frontmatter = content[3:frontmatter_end]
            has_name = "name:" in frontmatter
            has_description = "description:" in frontmatter

            if has_name:
                result.add_pass(f"skill_file[{skill_file.name}].frontmatter", "Valid frontmatter")
            else:
                result.add_fail(f"skill_file[{skill_file.name}].frontmatter", "Missing 'name' field")

        except Exception as e:
            result.add_fail(f"skill_file[{skill_file.name}].parse", f"Parse error: {e}")


def print_summary(result: ValidationResult) -> None:
    """Print validation summary."""
    print("\n" + "=" * 60)
    print("SKILL CHAIN VALIDATION SUMMARY")
    print("=" * 60)

    print("\nPASSED CHECKS:")
    for passed in result.passed:
        print(f"  {passed}")

    if result.failed:
        print("\nFAILED CHECKS:")
        for fail in result.failed:
            severity_symbol = "[FAIL]" if fail["severity"] == "error" else "[WARN]"
            print(f"  {severity_symbol} {fail['check']}: {fail['message']}")

    if result.warnings:
        print("\nWARNINGS:")
        for warning in result.warnings:
            print(f"  {warning}")

    print("\n" + "=" * 60)
    summary = result.summary()
    print(f"Total: {summary['total_checks']} | Passed: {summary['passed']} | Failed: {summary['failed']} | Warnings: {summary['warnings']}")
    print(f"Status: {'[VALID]' if result.is_valid else '[INVALID]'}")
    print("=" * 60)


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Validate skill chain integrity"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    result = ValidationResult()

    # Run all validations
    registry = validate_skill_registry(result)
    gates_config = validate_quality_gates(result)
    validate_cross_references(result, registry, gates_config)
    validate_skill_files(result)

    if args.json:
        print(json.dumps({
            "summary": result.summary(),
            "passed": result.passed,
            "failed": result.failed,
            "warnings": result.warnings
        }, indent=2))
        return 0 if result.is_valid else 1

    print_summary(result)
    return 0 if result.is_valid else 1


if __name__ == "__main__":
    sys.exit(main())
