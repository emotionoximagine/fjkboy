# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
.PHONY: help install test validate lint update clean

help:
	@echo "virtual-item-market-valuation — Development Commands"
	@echo ""
	@echo "  make install       Install project + dev dependencies"
	@echo "  make install-dev   Install with dev + crawl extras"
	@echo "  make test          Run all test suites"
	@echo "  make test-unit     Run unit tests only"
	@echo "  make test-integration  Run integration tests only"
	@echo "  make validate      Run all project validators"
	@echo "  make validate-contract  Run 8-File Contract validator"
	@echo "  make validate-scenarios Run structural & content validator"
	@echo "  make lint          Run ruff linter"
	@echo "  make format        Run ruff formatter"
	@echo "  make update        Run knowledge base updater (dry-run)"
	@echo "  make update-live   Run knowledge base updater (live)"
	@echo "  make clean         Remove __pycache__ and .pyc files"
	@echo "  make cli-info      Show skill info via CLI"
	@echo "  make cli-list      List all skills via CLI"

install:
	pip install -e ".[dev]"

install-dev:
	pip install -e ".[dev,crawl]"

test:
	python tools/test_knowledge_updater.py
	python -m pytest tests/ -v --tb=short

test-unit:
	python tools/test_knowledge_updater.py

test-integration:
	python -m pytest tests/test_integration.py tests/test_knowledge_edge_cases.py -v --tb=short

validate:
	python tools/validate_project.py
	python tools/run_test_scenarios.py --all

validate-contract:
	python tools/validate_project.py contract

validate-scenarios:
	python tools/run_test_scenarios.py --all

lint:
	ruff check tools/ tests/

format:
	ruff format tools/ tests/

update:
	python tools/knowledge_updater.py --dry-run

update-live:
	python tools/knowledge_updater.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true

cli-info:
	python tools/cli.py info

cli-list:
	python tools/cli.py list
