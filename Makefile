# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores

.PHONY: qa-lint qa-unit qa-security qa-lab qa-ci validate-calm certify qa-all clean-cache clean qa-clean \
	docs-llms docs-validate docs-build docs-exports docs-serve docs-serve-es docs-check docs-deploy docs-clean

COMPOSE_FILE ?= docker-compose.qa.yml
DOCS_COMPOSE_FILE ?= docker-compose.docs.yml
PROJECT_DIR ?= $(CURDIR)
QA_UID ?= $(shell id -u)
QA_GID ?= $(shell id -g)
QA_OFFLINE ?= 1
QA11X_CERTIFY_ARGS ?= --offline
COMPOSE_PARALLEL_LIMIT := 1
QA_MAX_CONCURRENT_CONTAINERS := 1
export QA_UID QA_GID QA_OFFLINE COMPOSE_PARALLEL_LIMIT QA_MAX_CONCURRENT_CONTAINERS

qa-lint:
	@echo "🔍 [docs-11x | 11X] Running serialized Rule Zero linters (Python, Bash & Edge TS)..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-python bash -euo pipefail -c '\
		ruff check scripts/ tests/ && \
		ruff format --check scripts/ tests/ && \
		mypy --strict --cache-dir=/tmp/mypy-cache scripts/brand_rules.py scripts/evergreen_rules.py scripts/generate-llms-txt.py scripts/validate-docs.py scripts/run-bash-kcov.py scripts/export_renderer.py scripts/export-docs.py && \
		cc_out="$$(radon cc --min B -s scripts/brand_rules.py scripts/evergreen_rules.py scripts/generate-llms-txt.py scripts/validate-docs.py scripts/export_renderer.py scripts/export-docs.py)" && if [ -n "$$cc_out" ]; then echo "$$cc_out" >&2; exit 1; fi && \
		mi_out="$$(radon mi --min B -s scripts/brand_rules.py scripts/evergreen_rules.py scripts/generate-llms-txt.py scripts/validate-docs.py scripts/export_renderer.py scripts/export-docs.py)" && if [ -n "$$mi_out" ]; then echo "$$mi_out" >&2; exit 1; fi && \
		bandit -c pyproject.toml -q -r scripts/brand_rules.py scripts/evergreen_rules.py scripts/generate-llms-txt.py scripts/validate-docs.py scripts/export_renderer.py'
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-bash bash -euo pipefail -c '\
		shellcheck -x scripts/deploy-cloudflare.sh scripts/run-qa11x-cli.sh scripts/run-docs-lab.sh scripts/build-exports.sh && \
		shfmt -i 2 -ci -d scripts/deploy-cloudflare.sh scripts/run-qa11x-cli.sh scripts/run-docs-lab.sh scripts/build-exports.sh'
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-edge bash -euo pipefail -c '\
		/opt/qa11x/node_modules/.bin/tsc --noEmit --strict --skipLibCheck --target es2022 --module esnext --moduleResolution bundler --lib es2022,dom --allowImportingTsExtensions functions/_middleware.ts && \
		/opt/qa11x/node_modules/.bin/prettier --check functions/_middleware.ts tests/unit/edge_middleware.unit.ts website/docs/_routes.json'

qa-unit:
	@echo "🧪 [docs-11x | 11X] Running serialized Rule Zero Python (>=95% branch), Bash BATS/kcov (>=95%), and Edge TS (>=95%) suites..."
	@mkdir -p "$(PROJECT_DIR)/.agents/.cache/coverage"
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-python bash -euo pipefail -c '\
		pytest -q --tb=short -o cache_dir=/tmp/pytest-cache \
			--cov=scripts --cov-branch --cov-fail-under=95 \
			--cov-report=xml:.agents/.cache/coverage/python.xml \
			--cov-report=term-missing:skip-covered tests/unit'
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-bash bash -euo pipefail -c 'python3 scripts/run-bash-kcov.py'
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-edge bash -euo pipefail -c '\
		node --test --experimental-test-coverage --test-coverage-lines=95 --test-coverage-branches=95 --test-coverage-functions=95 tests/unit/edge_middleware.unit.ts'

qa-security:
	@echo "🔐 [docs-11x | 11X] Running secrets, Trivy IaC/FS, and STIG/OWASP static audit..."
	@./scripts/verificar-secretos.sh
	@./scripts/auditar-infra.sh
	@./scripts/run-qa11x-cli.sh audit --mode security --project-path /app --fail-on high

docs-llms:
	@echo "📚 [docs-11x] Generating deterministic English llms.txt & llms-full.txt..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-python python3 scripts/generate-llms-txt.py --config zensical.toml

docs-validate:
	@echo "🧭 [docs-11x] Validating EN<->ES parity, internal links, SEC-06, extra.css, and Phase 2 slugs..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-python python3 scripts/validate-docs.py --en-config zensical.toml --es-config zensical.es.toml

docs-build: docs-llms docs-validate
	@echo "🏗️  [docs-11x] Building EN (/) and ES (/es/) static documentation sites offline via Zensical Docker..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(DOCS_COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" docs-build
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(DOCS_COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" docs-build-es
	@if [ -f website/docs/_headers ] && [ ! -f site/_headers ]; then cp website/docs/_headers site/_headers; fi
	@if [ -f website/docs/_routes.json ] && [ ! -f site/_routes.json ]; then cp website/docs/_routes.json site/_routes.json; fi
	@rm -rf .cache

docs-serve: docs-llms
	@echo "🌐 [docs-11x] Serving live English preview at http://127.0.0.1:8000 (Ctrl+C to stop)..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(DOCS_COMPOSE_FILE)" run --rm --service-ports -u "$(QA_UID):$(QA_GID)" docs-serve

docs-serve-es:
	@echo "🌐 [docs-11x] Serving live Spanish preview at http://127.0.0.1:8000 (Ctrl+C to stop)..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(DOCS_COMPOSE_FILE)" run --rm --service-ports -u "$(QA_UID):$(QA_GID)" docs-serve-es

docs-check:
	@echo "✅ [docs-11x] Verifying llms.txt freshness, EN/ES site/ integrity, zero spec leaks, and Cloudflare dry-run..."
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" run --rm -T -u "$(QA_UID):$(QA_GID)" qa-python bash -euo pipefail -c '\
		python3 scripts/generate-llms-txt.py --config zensical.toml --check && \
		python3 scripts/validate-docs.py --en-config zensical.toml --es-config zensical.es.toml --site-dir site && \
		for f in site/index.html site/es/index.html site/_headers site/_routes.json site/llms.txt site/llms-full.txt site/sitemap.xml site/es/sitemap.xml; do \
			test -s "$$f" || { echo "Missing or empty docs artifact: $$f" >&2; exit 1; }; \
		done && \
		if find site \( -path "site/specs*" -o -iname "*spec*" \) \
			! -path "site/mcp/skills/qa-11x-reverse-specs*" \
			! -path "site/es/mcp/skills/qa-11x-reverse-specs*" \
			! -path "site/mcp/skills/qa-11x-spec-driven*" \
			! -path "site/es/mcp/skills/qa-11x-spec-driven*" | grep -q .; then \
			echo "Internal specs leaked into site/" >&2; exit 1; \
		fi'
	@./scripts/deploy-cloudflare.sh --dry-run

docs-exports:
	@echo "📖 [docs-11x] Building 24 deterministic offline PDF & ePUB 3 books into site/downloads/..."
	@./scripts/build-exports.sh --lang all --volumes all

docs-deploy:
	@./scripts/deploy-cloudflare.sh --production --build --with-exports

docs-clean:
	@rm -rf site .cache

qa-lab:
	@echo "🧪 [docs-11x | 11X] Running offline trimodal lab (Virgin/Nominal/Degraded)..."
	@./scripts/run-docs-lab.sh

validate-calm:
	@echo "🏛️  [docs-11x | 11X] Validating FINOS CALM architecture via pinned @sinfallas/mcp-qa-11x..."
	@./scripts/run-qa11x-cli.sh audit --mode calm --project-path /app --architecture-path architecture/docs-11x.calm.json --profile generic

qa-ci: qa-lint qa-unit qa-security docs-build docs-check qa-lab validate-calm
	@echo "✅ [docs-11x | 11X] Full offline CI parity passed."

certify:
	@./scripts/run-qa11x-cli.sh certify --project-path /app $(QA11X_CERTIFY_ARGS)

qa-all: qa-ci certify
	@echo "✅ [docs-11x | 11X] Full enterprise pipeline certified."

clean-cache:
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(COMPOSE_FILE)" down --remove-orphans >/dev/null 2>&1 || true
	@docker compose --project-directory "$(PROJECT_DIR)" -f "$(DOCS_COMPOSE_FILE)" down --remove-orphans >/dev/null 2>&1 || true

clean: clean-cache docs-clean
	@[ ! -x ./scripts/limpieza.sh ] || ./scripts/limpieza.sh

qa-clean: clean
