#!/usr/bin/env python3
"""
enhanced_validators.py — Production-Grade Validation Tools
Comprehensive validation suite for the virtual-item-market-valuation project.
Provides type-safe, performant validators with detailed reporting.
"""
from __future__ import annotations

import json
import logging
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Type checking imports
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class ValidationResult:
    """Result of a single validation check."""
    check_name: str
    passed: bool
    message: str
    severity: ValidationSeverity = ValidationSeverity.MEDIUM
    location: Optional[str] = None
    suggestion: Optional[str] = None


@dataclass
class ValidationReport:
    """Comprehensive validation report."""
    total_checks: int = 0
    passed_checks: int = 0
    failed_checks: int = 0
    warnings: int = 0
    results: List[ValidationResult] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def add_result(self, result: ValidationResult) -> None:
        """Add a validation result to the report."""
        self.results.append(result)
        self.total_checks += 1

        if result.passed:
            self.passed_checks += 1
        else:
            if result.severity in (ValidationSeverity.CRITICAL, ValidationSeverity.HIGH):
                self.failed_checks += 1
            else:
                self.warnings += 1

    @property
    def is_valid(self) -> bool:
        """Check if validation passed (no critical/high failures)."""
        return not any(
            not r.passed and r.severity in (ValidationSeverity.CRITICAL, ValidationSeverity.HIGH)
            for r in self.results
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary."""
        return {
            "timestamp": self.timestamp,
            "summary": {
                "total": self.total_checks,
                "passed": self.passed_checks,
                "failed": self.failed_checks,
                "warnings": self.warnings,
                "is_valid": self.is_valid
            },
            "results": [
                {
                    "check": r.check_name,
                    "passed": r.passed,
                    "message": r.message,
                    "severity": r.severity.value,
                    "location": r.location,
                    "suggestion": r.suggestion
                }
                for r in self.results
            ]
        }


class SchemaValidator:
    """Validates JSON schema compliance for configuration files."""

    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.report = ValidationReport()

    def validate_json_files(self) -> ValidationReport:
        """Validate all JSON configuration files."""
        json_files = [
            ("skill-registry.json", self._validate_skill_registry_schema),
            ("quality-gates.json", self._validate_quality_gates_schema),
            ("degradation-levels.json", self._validate_degradation_schema),
            ("source-tiers.json", self._validate_source_tiers_schema),
        ]

        for filename, validator_func in json_files:
            file_path = self.config_dir / filename
            if not file_path.exists():
                self.report.add_result(ValidationResult(
                    check_name=f"json_file.{filename}",
                    passed=False,
                    message=f"Configuration file not found: {filename}",
                    severity=ValidationSeverity.CRITICAL,
                    location=str(file_path),
                    suggestion=f"Create {filename} in config directory"
                ))
                continue

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                validator_func(data, filename)

                self.report.add_result(ValidationResult(
                    check_name=f"json_file.{filename}",
                    passed=True,
                    message=f"Valid JSON structure in {filename}"
                ))

            except json.JSONDecodeError as e:
                self.report.add_result(ValidationResult(
                    check_name=f"json_file.{filename}",
                    passed=False,
                    message=f"Invalid JSON in {filename}: {str(e)}",
                    severity=ValidationSeverity.CRITICAL,
                    location=str(file_path)
                ))
            except Exception as e:
                self.report.add_result(ValidationResult(
                    check_name=f"json_file.{filename}",
                    passed=False,
                    message=f"Error validating {filename}: {str(e)}",
                    severity=ValidationSeverity.HIGH,
                    location=str(file_path)
                ))

        return self.report

    def _validate_skill_registry_schema(self, data: Dict[str, Any], filename: str) -> None:
        """Validate skill-registry.json schema."""
        required_top_level = ["skills", "routing_rules", "metadata"]
        for field in required_top_level:
            if field not in data:
                self.report.add_result(ValidationResult(
                    check_name=f"schema.{filename}.{field}",
                    passed=False,
                    message=f"Missing required field: {field}",
                    severity=ValidationSeverity.HIGH
                ))

        for i, skill in enumerate(data.get("skills", [])):
            skill_id = skill.get("skill_id", f"skill_{i}")
            required_fields = ["name", "description", "file", "input_schema", "output_schema", "quality_gates"]
            for field in required_fields:
                if field not in skill:
                    self.report.add_result(ValidationResult(
                        check_name=f"schema.{filename}.skill.{skill_id}.{field}",
                        passed=False,
                        message=f"Skill {skill_id} missing field: {field}",
                        severity=ValidationSeverity.MEDIUM
                    ))

    def _validate_quality_gates_schema(self, data: Dict[str, Any], filename: str) -> None:
        """Validate quality-gates.json schema."""
        required_top_level = ["universal_gates", "domain_gates", "gate_execution_order"]
        for field in required_top_level:
            if field not in data:
                self.report.add_result(ValidationResult(
                    check_name=f"schema.{filename}.{field}",
                    passed=False,
                    message=f"Missing required field: {field}",
                    severity=ValidationSeverity.HIGH
                ))

        for gate_type in ["universal_gates", "domain_gates"]:
            for gate_id, gate_def in data.get(gate_type, {}).items():
                required_fields = ["name", "description", "check_type", "severity", "auto_fix"]
                for field in required_fields:
                    if field not in gate_def:
                        self.report.add_result(ValidationResult(
                            check_name=f"schema.{filename}.gate.{gate_id}.{field}",
                            passed=False,
                            message=f"Gate {gate_id} missing field: {field}",
                            severity=ValidationSeverity.MEDIUM
                        ))

    def _validate_degradation_schema(self, data: Dict[str, Any], filename: str) -> None:
        """Validate degradation-levels.json schema."""
        if "degradation_levels" not in data:
            self.report.add_result(ValidationResult(
                check_name=f"schema.{filename}.degradation_levels",
                passed=False,
                message="Missing degradation_levels definition",
                severity=ValidationSeverity.HIGH
            ))
            return

        for level_id, level_def in data.get("degradation_levels", {}).items():
            required_fields = ["name", "description", "condition", "behavior"]
            for field in required_fields:
                if field not in level_def:
                    self.report.add_result(ValidationResult(
                        check_name=f"schema.{filename}.level.{level_id}.{field}",
                        passed=False,
                        message=f"Degradation level {level_id} missing field: {field}",
                        severity=ValidationSeverity.MEDIUM
                    ))

    def _validate_source_tiers_schema(self, data: Dict[str, Any], filename: str) -> None:
        """Validate source-tiers.json schema."""
        if "tier_definitions" not in data:
            self.report.add_result(ValidationResult(
                check_name=f"schema.{filename}.tier_definitions",
                passed=False,
                message="Missing tier_definitions",
                severity=ValidationSeverity.HIGH
            ))
            return

        for tier_id, tier_def in data.get("tier_definitions", {}).items():
            required_fields = ["name", "description", "weight", "examples"]
            for field in required_fields:
                if field not in tier_def:
                    self.report.add_result(ValidationResult(
                        check_name=f"schema.{filename}.tier.{tier_id}.{field}",
                        passed=False,
                        message=f"Tier {tier_id} missing field: {field}",
                        severity=ValidationSeverity.MEDIUM
                    ))


class SkillFileValidator:
    """Validates skill markdown files for proper structure and frontmatter."""

    def __init__(self, skills_dir: Path):
        self.skills_dir = skills_dir
        self.report = ValidationReport()

    def validate_skill_files(self) -> ValidationReport:
        """Validate all skill markdown files."""
        if not self.skills_dir.exists():
            self.report.add_result(ValidationResult(
                check_name="skill_files.directory_exists",
                passed=False,
                message=f"Skills directory not found: {self.skills_dir}",
                severity=ValidationSeverity.CRITICAL
            ))
            return self.report

        skill_files = list(self.skills_dir.glob("*.md"))
        if not skill_files:
            self.report.add_result(ValidationResult(
                check_name="skill_files.files_found",
                passed=False,
                message="No skill markdown files found",
                severity=ValidationSeverity.CRITICAL
            ))
            return self.report

        for skill_file in skill_files:
            self._validate_single_skill_file(skill_file)

        return self.report

    def _validate_single_skill_file(self, skill_file: Path) -> None:
        """Validate a single skill markdown file."""
        try:
            content = skill_file.read_text(encoding="utf-8")

            # Check for YAML frontmatter
            if not content.startswith("---"):
                self.report.add_result(ValidationResult(
                    check_name=f"skill_file.{skill_file.name}.frontmatter",
                    passed=False,
                    message="Missing YAML frontmatter (must start with ---)",
                    severity=ValidationSeverity.HIGH,
                    location=str(skill_file)
                ))
                return

            # Parse frontmatter
            frontmatter_end = content.find("---", 3)
            if frontmatter_end == -1:
                self.report.add_result(ValidationResult(
                    check_name=f"skill_file.{skill_file.name}.frontmatter_close",
                    passed=False,
                    message="Invalid YAML frontmatter (missing closing ---)",
                    severity=ValidationSeverity.HIGH,
                    location=str(skill_file)
                ))
                return

            frontmatter = content[3:frontmatter_end]

            # Check required frontmatter fields
            required_fields = ["name", "description"]
            for field in required_fields:
                if not re.search(rf"{field}:\s*\S+", frontmatter):
                    self.report.add_result(ValidationResult(
                        check_name=f"skill_file.{skill_file.name}.{field}",
                        passed=False,
                        message=f"Missing required frontmatter field: {field}",
                        severity=ValidationSeverity.MEDIUM,
                        location=str(skill_file),
                        suggestion=f"Add '{field}: <value>' to frontmatter"
                    ))

            # Check for required sections
            required_sections = ["## Role", "## Workflow", "## Tools"]
            for section in required_sections:
                if section not in content:
                    self.report.add_result(ValidationResult(
                        check_name=f"skill_file.{skill_file.name}.section",
                        passed=False,
                        message=f"Missing required section: {section}",
                        severity=ValidationSeverity.MEDIUM,
                        location=str(skill_file)
                    ))

            self.report.add_result(ValidationResult(
                check_name=f"skill_file.{skill_file.name}.valid",
                passed=True,
                message=f"Valid skill file: {skill_file.name}"
            ))

        except Exception as e:
            self.report.add_result(ValidationResult(
                check_name=f"skill_file.{skill_file.name}.error",
                passed=False,
                message=f"Error reading skill file: {str(e)}",
                severity=ValidationSeverity.HIGH,
                location=str(skill_file)
            ))


class CrossReferenceValidator:
    """Validates cross-references between configuration files and skills."""

    def __init__(self, config_dir: Path, skills_dir: Path):
        self.config_dir = config_dir
        self.skills_dir = skills_dir
        self.report = ValidationReport()

    def validate_cross_references(self) -> ValidationReport:
        """Validate all cross-references."""
        # Load configuration
        registry_path = self.config_dir / "skill-registry.json"
        gates_path = self.config_dir / "quality-gates.json"

        if not registry_path.exists() or not gates_path.exists():
            self.report.add_result(ValidationResult(
                check_name="xref.config_files",
                passed=False,
                message="Configuration files missing for cross-reference validation",
                severity=ValidationSeverity.HIGH
            ))
            return self.report

        try:
            with open(registry_path, 'r', encoding='utf-8') as f:
                registry = json.load(f)

            with open(gates_path, 'r', encoding='utf-8') as f:
                gates_config = json.load(f)

            # Collect all gate IDs
            all_gates: Set[str] = set()
            for gate_type in ["universal_gates", "domain_gates"]:
                all_gates.update(gates_config.get(gate_type, {}).keys())

            # Validate skill gate references
            for skill in registry.get("skills", []):
                skill_id = skill.get("skill_id", "unknown")
                quality_gates = skill.get("quality_gates", [])

                for gate_id in quality_gates:
                    if gate_id not in all_gates:
                        self.report.add_result(ValidationResult(
                            check_name=f"xref.skill.{skill_id}.gate.{gate_id}",
                            passed=False,
                            message=f"Skill references undefined gate: {gate_id}",
                            severity=ValidationSeverity.MEDIUM,
                            suggestion=f"Define gate {gate_id} in quality-gates.json or remove from skill"
                        ))

            # Validate execution order
            execution_order = gates_config.get("gate_execution_order", [])
            for gate_id in execution_order:
                if gate_id not in all_gates:
                    self.report.add_result(ValidationResult(
                        check_name=f"xref.execution_order.{gate_id}",
                        passed=False,
                        message=f"Execution order references undefined gate: {gate_id}",
                        severity=ValidationSeverity.MEDIUM
                    ))

            # Check for orphaned gates
            referenced_gates: Set[str] = set()
            for skill in registry.get("skills", []):
                referenced_gates.update(skill.get("quality_gates", []))

            for gate_id in all_gates:
                if gate_id not in referenced_gates and gate_id not in execution_order:
                    self.report.add_result(ValidationResult(
                        check_name=f"xref.orphaned_gate.{gate_id}",
                        passed=False,
                        message=f"Gate defined but not referenced: {gate_id}",
                        severity=ValidationSeverity.LOW,
                        suggestion=f"Add gate to execution order or remove if unused"
                    ))

            self.report.add_result(ValidationResult(
                check_name="xref.overall",
                passed=True,
                message="Cross-reference validation completed"
            ))

        except Exception as e:
            self.report.add_result(ValidationResult(
                check_name="xref.error",
                passed=False,
                message=f"Error during cross-reference validation: {str(e)}",
                severity=ValidationSeverity.HIGH
            ))

        return self.report


def run_all_validators(project_root: Path) -> ValidationReport:
    """Run all validators and return combined report."""
    config_dir = project_root / "config"
    skills_dir = project_root / "skills"

    combined_report = ValidationReport()

    # Run schema validator
    logger.info("Running schema validation...")
    schema_validator = SchemaValidator(config_dir)
    schema_report = schema_validator.validate_json_files()
    combined_report.results.extend(schema_report.results)
    combined_report.total_checks += schema_report.total_checks
    combined_report.passed_checks += schema_report.passed_checks
    combined_report.failed_checks += schema_report.failed_checks
    combined_report.warnings += schema_report.warnings

    # Run skill file validator
    logger.info("Running skill file validation...")
    skill_validator = SkillFileValidator(skills_dir)
    skill_report = skill_validator.validate_skill_files()
    combined_report.results.extend(skill_report.results)
    combined_report.total_checks += skill_report.total_checks
    combined_report.passed_checks += skill_report.passed_checks
    combined_report.failed_checks += skill_report.failed_checks
    combined_report.warnings += skill_report.warnings

    # Run cross-reference validator
    logger.info("Running cross-reference validation...")
    xref_validator = CrossReferenceValidator(config_dir, skills_dir)
    xref_report = xref_validator.validate_cross_references()
    combined_report.results.extend(xref_report.results)
    combined_report.total_checks += xref_report.total_checks
    combined_report.passed_checks += xref_report.passed_checks
    combined_report.failed_checks += xref_report.failed_checks
    combined_report.warnings += xref_report.warnings

    return combined_report


def main() -> int:
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Enhanced validation tools for virtual-item-market-valuation"
    )
    parser.add_argument(
        "--project-root", "-p",
        type=Path,
        default=Path(__file__).parent.parent,
        help="Project root directory"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    report = run_all_validators(args.project_root)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
        return 0 if report.is_valid else 1

    # Print human-readable report
    print("\n" + "=" * 60)
    print("VALIDATION REPORT")
    print("=" * 60)
    print(f"Timestamp: {report.timestamp}")
    print(f"\nSummary: {report.passed_checks}/{report.total_checks} passed")

    if report.failed_checks > 0:
        print(f"  FAILED: {report.failed_checks}")
    if report.warnings > 0:
        print(f"  WARNINGS: {report.warnings}")

    print("\nResults:")
    for result in report.results:
        status = "✓" if result.passed else "✗"
        severity = f"[{result.severity.value.upper()}]" if not result.passed else ""
        print(f"  {status} {result.check_name}: {result.message} {severity}")

        if result.suggestion:
            print(f"    → Suggestion: {result.suggestion}")

    print("\n" + "=" * 60)
    print(f"Status: {'✓ VALID' if report.is_valid else '✗ INVALID'}")
    print("=" * 60)

    return 0 if report.is_valid else 1


if __name__ == "__main__":
    sys.exit(main())
