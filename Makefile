.PHONY: help install test lint format clean run api docker-build docker-up docker-down

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "%-15s %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test: ## Run tests with coverage
	pytest tests/ -v --cov=src --cov-report=term-missing

lint: ## Run linters
	flake8 src/ tests/ --max-line-length=127
	black --check src/ tests/
	isort --check src/ tests/

format: ## Auto-format code
	black src/ tests/
	isort src/ tests/

clean: ## Remove caches and build artifacts
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .coverage htmlcov dist build *.egg-info

run: ## Run Streamlit app
	streamlit run src/main.py

api: ## Run FastAPI server
	uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload

docker-build: ## Build Docker image
	docker compose build

docker-up: ## Start containers
	docker compose up -d

docker-down: ## Stop containers
	docker compose down

.DEFAULT_GOAL := help
