# Makefile for Streamlit Template

.PHONY: help install dev test format lint clean run

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -e .

dev: ## Install development dependencies
	pip install -e ".[dev]"
	pre-commit install

test: ## Run tests
	pytest

test-cov: ## Run tests with coverage
	pytest --cov=. --cov-report=html --cov-report=term-missing

format: ## Format code
	black .
	ruff --fix .

lint: ## Lint code
	ruff check .
	black --check .
	mypy . --ignore-missing-imports

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/
	rm -rf dist/ build/ *.egg-info/

run: ## Run the Streamlit app
	streamlit run app.py

run-dev: ## Run the app in development mode
	APP_PROFILE=dev streamlit run app.py --server.runOnSave true

setup: dev ## Complete setup for development
	@echo "✅ Development environment setup complete!"
	@echo "Run 'make run' to start the application."
