# ─── Tool paths ───────────────────────────────────────────────────────────────
# Resolve node/npm/npx from nvm even when nvm is not sourced in the shell
NVM_NODE := $(HOME)/.nvm/versions/node/v20.20.2/bin/node
NPM       := $(NVM_NODE) $(HOME)/.nvm/versions/node/v20.20.2/lib/node_modules/npm/bin/npm-cli.js
NPX       := $(NVM_NODE) $(HOME)/.nvm/versions/node/v20.20.2/lib/node_modules/npm/bin/npx-cli.js

# Docker: search common locations; empty string = not installed
DOCKER := $(shell \
  for p in \
    "$(HOME)/.docker/bin/docker" \
    "/Applications/Docker.app/Contents/Resources/bin/docker" \
    "/usr/local/bin/docker" \
    "/opt/homebrew/bin/docker"; \
  do [ -x "$$p" ] && echo "$$p" && break; done; \
  command -v docker 2>/dev/null)

.PHONY: help setup check-deps install-deps install-docker up down build logs ps clean web mobile

help:
	@echo ""
	@echo "  KYP App — commands"
	@echo ""
	@echo "  make setup           Copy .env → install npm deps"
	@echo "  make check-deps      Check all required tools"
	@echo "  make install-deps    Install npm deps (web + mobile)"
	@echo "  make install-docker  Show Docker Desktop install instructions"
	@echo ""
	@echo "  make up              Start all backend services (Docker required)"
	@echo "  make down            Stop all services"
	@echo "  make build           Rebuild Docker images"
	@echo "  make logs            Tail all service logs"
	@echo "  make ps              Show running containers"
	@echo "  make clean           Remove containers + volumes"
	@echo ""
	@echo "  make web             React web dev server  → http://localhost:3000"
	@echo "  make mobile          Expo mobile dev server"
	@echo ""

# ─── Require Docker (lazy check per target) ───────────────────────────────────
define require_docker
	@if [ -z "$(DOCKER)" ]; then \
	  echo ""; \
	  echo "  Docker not found. Run:  make install-docker"; \
	  echo ""; \
	  exit 1; \
	fi
endef

# ─── Setup ────────────────────────────────────────────────────────────────────
setup:
	@test -f .env || (cp .env.example .env && echo "✓ .env created from .env.example")
	@$(MAKE) install-deps

check-deps:
	@echo "── Node.js ──────────────────────────────────────────"
	@$(NVM_NODE) --version 2>/dev/null && echo "  ✓ node  $$($(NVM_NODE) --version)" || echo "  ✗ node  not found"
	@$(NPM) --version 2>/dev/null && echo "  ✓ npm   $$($(NPM) --version)" || echo "  ✗ npm   not found"
	@echo "── Docker ───────────────────────────────────────────"
	@if [ -n "$(DOCKER)" ]; then \
	  echo "  ✓ docker  $$($(DOCKER) --version)"; \
	else \
	  echo "  ✗ docker  not found  →  run: make install-docker"; \
	fi
	@echo "── Python ───────────────────────────────────────────"
	@python3 --version 2>/dev/null && echo "  ✓ python3  $$(python3 --version)" || echo "  ✗ python3  not found"
	@echo ""

install-deps:
	@echo "→ Installing web dependencies…"
	cd apps/web && PATH="$(HOME)/.nvm/versions/node/v20.20.2/bin:$$PATH" $(NPM) install
	@echo "→ Installing mobile dependencies…"
	cd apps/mobile && PATH="$(HOME)/.nvm/versions/node/v20.20.2/bin:$$PATH" $(NPM) install
	@echo "✓ Done"

install-docker:
	@echo ""
	@echo "  ╔══════════════════════════════════════════════════╗"
	@echo "  ║      Install Docker Desktop for Mac              ║"
	@echo "  ╚══════════════════════════════════════════════════╝"
	@echo ""
	@ARCH=$$(uname -m); \
	if [ "$$ARCH" = "arm64" ]; then \
	  echo "  Your chip: Apple Silicon (M1/M2/M3/M4)"; \
	  echo "  Download : https://desktop.docker.com/mac/main/arm64/Docker.dmg"; \
	else \
	  echo "  Your chip: Intel"; \
	  echo "  Download : https://desktop.docker.com/mac/main/amd64/Docker.dmg"; \
	fi
	@echo ""
	@echo "  After installing:"
	@echo "  1. Open Docker.dmg  →  drag Docker to /Applications"
	@echo "  2. Launch Docker from /Applications"
	@echo "  3. Wait for the whale icon to stop animating"
	@echo "  4. Run:  make up"
	@echo ""

# ─── Docker backend ───────────────────────────────────────────────────────────
up:
	$(call require_docker)
	$(DOCKER) compose up -d

down:
	$(call require_docker)
	$(DOCKER) compose down

build:
	$(call require_docker)
	$(DOCKER) compose build

logs:
	$(call require_docker)
	$(DOCKER) compose logs -f

ps:
	$(call require_docker)
	$(DOCKER) compose ps

clean:
	$(call require_docker)
	$(DOCKER) compose down -v --remove-orphans

# ─── Frontend ─────────────────────────────────────────────────────────────────
web:
	cd apps/web && PATH="$(HOME)/.nvm/versions/node/v20.20.2/bin:$$PATH" $(NPM) run dev

mobile:
	cd apps/mobile && PATH="$(HOME)/.nvm/versions/node/v20.20.2/bin:$$PATH" $(NPX) expo start
