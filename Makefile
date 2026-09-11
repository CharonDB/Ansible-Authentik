COLLECTION_NAMESPACE := charondb
COLLECTION_NAME := authentik
COLLECTION_VERSION := $(shell grep version galaxy.yml | sed 's/version: //')

.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-24s\033[0m %s\n", $$1, $$2}'

.PHONY: build
build: ## Build the Ansible collection
	ansible-galaxy collection build --force

.PHONY: test
test: ## Run the unit test suite
	pytest tests/unit -v

.PHONY: lint
lint: ## Run ansible-lint on the collection
	ansible-lint

.PHONY: docs
docs: ## Generate documentation using ansible-doc-extractor
	ansible-doc-extractor -M plugins/modules/*.py docs/modules

.PHONY: format
format: ## Format code using black
	black plugins/
	isort plugins/

.PHONY: init-local-dev
init-local-dev: .env ## Install dev dependencies and create .env
	pip install -r requirements-dev.txt

.env: ## Create .env from .env.example if it does not exist
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example")

.PHONY: dev-up
dev-up: .env ## Start the local Authentik dev stack
	docker compose up -d
	@echo "Authentik: http://localhost:$$(grep -E '^COMPOSE_PORT_HTTP=' .env | cut -d= -f2)  (admin creds + API token in .env)"

.PHONY: dev-down
dev-down: ## Stop the local Authentik dev stack (keeps data)
	docker compose down

.PHONY: dev-logs
dev-logs: ## Follow the dev stack logs
	docker compose logs -f

.PHONY: dev-reset
dev-reset: ## Destroy the dev stack and ALL its data
	docker compose down -v
	rm -rf dev/

.PHONY: ansible-install-collection
ansible-install-collection: build ## Install the built collection into the local Ansible environment
	ansible-galaxy collection install $(COLLECTION_NAMESPACE)-$(COLLECTION_NAME)-$(COLLECTION_VERSION).tar.gz --force

.DEFAULT_GOAL := help