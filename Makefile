.PHONY: install test lint demo verify-local

install:
	pip install -e ".[dev]"

test:
	python -m pytest -q

lint:
	python -m ruff check src tests scripts

demo:
	financial-analytics demo

verify-local:
	python -m pytest -q
	python -m ruff check src tests scripts
	python scripts/build_portfolio_preview.py --verify
