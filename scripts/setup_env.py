#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
setup_env.py — Environment Setup and Dependency Checker
Validates and prepares the execution environment for the virtual-item-market-valuation skill.
This is a production-grade script with comprehensive validation and helpful error messages.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Project root determination
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
TOOLS_DIR = PROJECT_ROOT / "tools"
SKILLS_DIR = PROJECT_ROOT / "skills"


class Dependency:
    """Represents a single dependency with validation logic."""

    def __init__(
        self,
        name: str,
        import_name: str,
        version_spec: Optional[str] = None,
        required: bool = True,
        check_function: Optional[callable] = None
    ):
        self.name = name
        self.import_name = import_name
        self.version_spec = version_spec
        self.required = required
        self.check_function = check_function
        self.installed_version: Optional[str] = None
        self.status: str = "unknown"

    def check(self) -> Tuple[bool, str]:
        """Check if dependency is installed and meets version requirements."""
        try:
            module = __import__(self.import_name)
            if hasattr(module, "__version__"):
                self.installed_version = module.__version__
            else:
                self.installed_version = "unknown"

            if self.check_function:
                is_valid, message = self.check_function(module)
                if is_valid:
                    self.status = "ok"
                    return True, f"{self.name} {self.installed_version}: OK"
                else:
                    self.status = "failed"
                    return False, f"{self.name}: {message}"
            else:
                self.status = "ok"
                return True, f"{self.name} {self.installed_version}: OK"

        except ImportError:
            self.status = "missing"
            return False, f"{self.name}: NOT INSTALLED"
        except Exception as e:
            self.status = "error"
            return False, f"{self.name}: ERROR - {str(e)}"


def check_yaml(module: Any) -> Tuple[bool, str]:
    """Check if yaml module can load config files."""
    try:
        config_path = CONFIG_DIR / "env.yaml"
        if config_path.exists():
            import yaml
            with open(config_path, 'r') as f:
                yaml.safe_load(f)
            return True, "Can load YAML config"
        return True, "YAML loading works"
    except Exception as e:
        return False, f"YAML loading failed: {str(e)}"


def check_requests(module: Any) -> Tuple[bool, str]:
    """Check if requests can make basic HTTP calls."""
    try:
        resp = module.get("https://httpbin.org/status/200", timeout=5)
        if resp.status_code == 200:
            return True, "HTTP requests working"
        return False, f"HTTP returned {resp.status_code}"
    except Exception as e:
        return False, f"HTTP requests failed: {str(e)}"


def check_feedparser(module: Any) -> Tuple[bool, str]:
    """Check if feedparser can parse RSS feeds."""
    try:
        # Try parsing a known RSS feed
        result = module.parse("https://jvwr.net/feed/")
        if result and hasattr(result, 'entries'):
            return True, f"RSS parsing works ({len(result.entries)} entries found)"
        return False, "RSS parsing returned no data"
    except Exception as e:
        return False, f"RSS parsing failed: {str(e)}"


# Core dependencies with validation functions
DEPENDENCIES: List[Dependency] = [
    Dependency("requests", "requests", ">=2.31.0", required=True, check_function=check_requests),
    Dependency("feedparser", "feedparser", ">=6.0.10", required=True, check_function=check_feedparser),
    Dependency("python-dateutil", "dateutil", ">=2.8.2", required=True),
    Dependency("pyyaml", "yaml", required=True, check_function=check_yaml),
    Dependency("pytest", "pytest", required=False),
    Dependency("ruff", "ruff", required=False),
]


def validate_project_structure() -> Dict[str, Any]:
    """Validate that all required project files and directories exist."""
    logger.info("Validating project structure...")

    required_files = [
        PROJECT_ROOT / "CLAUDE.md",
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "pyproject.toml",
        PROJECT_ROOT / "SECOND-KNOWLEDGE-BRAIN.md",
        PROJECT_ROOT / "skills" / "main.md",
        PROJECT_ROOT / "tools" / "knowledge_updater.py",
        PROJECT_ROOT / "tools" / "cli.py",
        PROJECT_ROOT / "config" / "skill-registry.json",
        PROJECT_ROOT / "config" / "quality-gates.json",
        PROJECT_ROOT / "config" / "env.yaml",
    ]

    required_dirs = [
        PROJECT_ROOT / "skills",
        PROJECT_ROOT / "tools",
        PROJECT_ROOT / "tests",
        PROJECT_ROOT / "config",
        PROJECT_ROOT / "scripts",
        PROJECT_ROOT / "references",
    ]

    results = {
        "files": {},
        "directories": {},
        "all_present": True
    }

    for file_path in required_files:
        exists = file_path.exists()
        results["files"][str(file_path.relative_to(PROJECT_ROOT))] = exists
        if not exists:
            results["all_present"] = False
            logger.warning(f"Missing required file: {file_path}")
        else:
            logger.debug(f"Found: {file_path}")

    for dir_path in required_dirs:
        exists = dir_path.is_dir()
        results["directories"][str(dir_path.relative_to(PROJECT_ROOT))] = exists
        if not exists:
            results["all_present"] = False
            logger.warning(f"Missing required directory: {dir_path}")
        else:
            logger.debug(f"Found: {dir_path}")

    return results


def validate_configuration_files() -> Dict[str, Any]:
    """Validate that configuration files are valid JSON/YAML."""
    logger.info("Validating configuration files...")

    results = {}

    # Validate JSON files
    json_files = [
        CONFIG_DIR / "skill-registry.json",
        CONFIG_DIR / "quality-gates.json",
        CONFIG_DIR / "degradation-levels.json",
        CONFIG_DIR / "source-tiers.json",
    ]

    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            results[str(json_file.relative_to(PROJECT_ROOT))] = {
                "valid": True,
                "schema_version": data.get("$schema", "unknown"),
                "version": data.get("version", "unknown")
            }
            logger.info(f"✓ {json_file.name}: valid")
        except Exception as e:
            results[str(json_file.relative_to(PROJECT_ROOT))] = {
                "valid": False,
                "error": str(e)
            }
            logger.error(f"✗ {json_file.name}: {str(e)}")

    # Validate YAML file
    yaml_file = CONFIG_DIR / "env.yaml"
    try:
        import yaml
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        results[str(yaml_file.relative_to(PROJECT_ROOT))] = {
            "valid": True,
            "app_name": data.get("app", {}).get("name", "unknown"),
            "environment": data.get("app", {}).get("environment", "unknown")
        }
        logger.info(f"✓ {yaml_file.name}: valid")
    except Exception as e:
        results[str(yaml_file.relative_to(PROJECT_ROOT))] = {
            "valid": False,
            "error": str(e)
        }
        logger.error(f"✗ {yaml_file.name}: {str(e)}")

    return results


def check_dependencies() -> Dict[str, Any]:
    """Check all Python dependencies."""
    logger.info("Checking Python dependencies...")

    results = {
        "all_required_ok": True,
        "dependencies": []
    }

    for dep in DEPENDENCIES:
        is_ok, message = dep.check()
        results["dependencies"].append({
            "name": dep.name,
            "required": dep.required,
            "status": dep.status,
            "installed_version": dep.installed_version,
            "message": message
        })

        if dep.required and not is_ok:
            results["all_required_ok"] = False

        status_symbol = "✓" if is_ok else "✗"
        req_mark = " [REQUIRED]" if dep.required else " [OPTIONAL]"
        logger.info(f"{status_symbol} {message}{req_mark}")

    return results


def generate_install_command() -> str:
    """Generate the appropriate install command for the current environment."""
    return f"pip install -e '{PROJECT_ROOT}'"


def main() -> int:
    """Main entry point for environment setup."""
    parser = argparse.ArgumentParser(
        description="Validate and set up the virtual-item-market-valuation environment"
    )
    parser.add_argument(
        "--fix", "-f",
        action="store_true",
        help="Attempt to fix issues (install missing dependencies)"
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

    logger.info("=" * 60)
    logger.info("Environment Setup: virtual-item-market-valuation")
    logger.info("=" * 60)

    # Run all validations
    structure_results = validate_project_structure()
    config_results = validate_configuration_files()
    dep_results = check_dependencies()

    # Compile overall results
    overall_success = (
        structure_results.get("all_present", False) and
        all(r.get("valid", False) for r in config_results.values()) and
        dep_results.get("all_required_ok", False)
    )

    output_results = {
        "success": overall_success,
        "project_structure": structure_results,
        "configuration_files": config_results,
        "dependencies": dep_results
    }

    if args.json:
        print(json.dumps(output_results, indent=2))
        return 0 if overall_success else 1

    # Human-readable output
    logger.info("")
    logger.info("=" * 60)
    logger.info("SUMMARY")
    logger.info("=" * 60)

    if overall_success:
        logger.info("✓ All checks passed! Environment is ready.")
        return 0
    else:
        logger.warning("✗ Some checks failed. Environment not fully ready.")

        if not structure_results.get("all_present"):
            missing = [k for k, v in structure_results["files"].items() if not v]
            logger.warning(f"Missing files: {', '.join(missing)}")

        if not dep_results.get("all_required_ok"):
            missing = [d["name"] for d in dep_results["dependencies"]
                      if d["required"] and d["status"] != "ok"]
            logger.warning(f"Missing dependencies: {', '.join(missing)}")
            logger.info(f"Install with: {generate_install_command()}")

        if args.fix:
            logger.info("Attempting to install missing dependencies...")
            install_cmd = generate_install_command()
            try:
                subprocess.run(install_cmd, shell=True, check=True)
                logger.info("✓ Dependencies installed successfully")
                return 0
            except subprocess.CalledProcessError as e:
                logger.error(f"✗ Failed to install dependencies: {e}")
                return 1

        return 1


if __name__ == "__main__":
    sys.exit(main())
