.PHONY: install dev test lint format eval clean

install:
	pip install -e ".[dev]"

dev:
	uvicorn reconciliation_agent.main:app --reload --port 8000

test:
	pytest tests/ -v --ignore=tests/evaluation -k "not evaluation"

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

eval:
	pytest tests/evaluation/ -v -m evaluation

lint:
	ruff check src/ tests/
	mypy src/

format:
	ruff format src/ tests/
	ruff check --fix src/ tests/

clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache htmlcov dist build *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
