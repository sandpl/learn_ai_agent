PYTHON ?= python3
DEMO_01 := demo_01_chat_agent

.PHONY: help list setup-demo-01 demo-01 demo-01-run demo-01-test test check

help:
	@printf "%s\n" "AI Agent Learning Demos"
	@printf "%s\n" ""
	@printf "%s\n" "Available commands:"
	@printf "%s\n" "  make list            Show available demos"
	@printf "%s\n" "  make setup-demo-01   Create demo_01_chat_agent/.env if missing"
	@printf "%s\n" "  make demo-01         Run Demo 01 chat agent"
	@printf "%s\n" "  make demo-01-test    Run Demo 01 tests"
	@printf "%s\n" "  make test            Run all current demo tests"
	@printf "%s\n" "  make check           Alias for make test"

list:
	@printf "%s\n" "demo_01_chat_agent"

setup-demo-01:
	@if [ -f "$(DEMO_01)/.env" ]; then \
		printf "%s\n" "$(DEMO_01)/.env already exists"; \
	else \
		cp "$(DEMO_01)/.env.example" "$(DEMO_01)/.env"; \
		printf "%s\n" "Created $(DEMO_01)/.env. Fill in DEEPSEEK_API_KEY before running."; \
	fi

demo-01 demo-01-run:
	$(MAKE) -C $(DEMO_01) run

demo-01-test:
	$(MAKE) -C $(DEMO_01) test

test: demo-01-test

check: test
