COLLECTION_NAMESPACE := authentik
COLLECTION_NAME := authentik
COLLECTION_VERSION := $(shell grep version galaxy.yml | sed 's/version: //')

.PHONY: help
help:
	@echo "Available targets:"
	@echo "  build       Build the Ansible collection"
	@echo "  publish     Publish the Ansible collection to Ansible Galaxy"
	@echo "  clean       Remove build artifacts"

.PHONY: build
build:
	ansible-galaxy collection build --force

.PHONY: install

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
init-local-dev: ## Initialize local development environment (install dependencies, etc.)
	pip install -r requirements-dev.txt
	curl -O https://docs.goauthentik.io/compose.yml
	echo "PG_PASS=$(openssl rand -base64 36 | tr -d '\n')" >> .env
	echo "AUTHENTIK_SECRET_KEY=$(openssl rand -base64 60 | tr -d '\n')" >> .env
	echo "AUTHENTIK_ERROR_REPORTING__ENABLED=true" >> .env
	echo "COMPOSE_PORT_HTTP=80" >> .env
	echo "COMPOSE_PORT_HTTPS=443" >> .env

.PHONY: ansible-install-collection
ansible-install-collection: build ## Install the built collection into the local Ansible environment
	ansible-galaxy collection install $(COLLECTION_NAMESPACE)-$(COLLECTION_NAME)-$(COLLECTION_VERSION).tar.gz --force

.DEFAULT_GOAL := help