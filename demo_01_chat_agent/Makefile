PYTHON ?= python3

.PHONY: help setup run test check

help:
	@printf "%s\n" "Demo 01: Chat Agent"
	@printf "%s\n" ""
	@printf "%s\n" "Available commands:"
	@printf "%s\n" "  make setup   Create .env if missing"
	@printf "%s\n" "  make run     Start the command-line chat agent"
	@printf "%s\n" "  make test    Run unit tests"
	@printf "%s\n" "  make check   Alias for make test"

setup:
	@if [ -f ".env" ]; then \
		printf "%s\n" ".env already exists"; \
	else \
		cp ".env.example" ".env"; \
		printf "%s\n" "Created .env. Fill in DEEPSEEK_API_KEY before running."; \
	fi

run:
	$(PYTHON) -m src.main

test:
	$(PYTHON) -m unittest discover -s tests -v

check: test
