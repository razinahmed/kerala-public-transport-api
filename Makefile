.PHONY: dev test lint format clean install docker-up docker-down migrate

install:
	pip install -r requirements.txt

install-dev:
	pip install -e ".[dev]"

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v --tb=short

test-cov:
	pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing

lint:
	ruff check app/ tests/

format:
	ruff format app/ tests/

typecheck:
	mypy app/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down -v

migrate:
	alembic upgrade head

migration:
	alembic revision --autogenerate -m "$(msg)"
