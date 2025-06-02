# Makefile for Bible CLI

.PHONY: install uninstall test clean dev help

help: ## Show this help message
	@echo "Bible CLI - Makefile commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install bible command globally
	@./install.sh

uninstall: ## Uninstall bible command
	@./uninstall.sh

dev: ## Install for development (editable)
	@echo "Setting up development environment..."
	@python3 -m venv venv
	@./venv/bin/pip install --upgrade pip
	@./venv/bin/pip install -r requirements.txt
	@echo "✅ Development environment ready!"
	@echo "   Activate with: source venv/bin/activate"
	@echo "   Run with: python main.py \"John 3:16\""

test: ## Run tests
	@echo "Running tests..."
	@python3 -m unittest tests.test_bible_cli -v

test-dev: ## Run tests in development environment
	@echo "Running tests in dev environment..."
	@./venv/bin/python -m unittest tests.test_bible_cli -v

clean: ## Clean build artifacts and cache
	@echo "Cleaning up..."
	@rm -rf build/ dist/ *.egg-info/ __pycache__/ src/__pycache__/ tests/__pycache__/
	@find . -name "*.pyc" -delete
	@find . -name "*.pyo" -delete
	@echo "✅ Cleaned up build artifacts"

pip-install: ## Install via pip (development mode)
	@pip install -e .

pip-uninstall: ## Uninstall pip installation
	@pip uninstall bible-cli