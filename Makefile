.PHONY: help install backend frontend dev build start clean

VENV     := backend/.venv
PY       := $(VENV)/bin/python
NPM      := npm

help:
	@echo "Targets:"
	@echo "  install  - create Python venv and install backend deps; install frontend deps"
	@echo "  backend  - run the Flask backend on :5000"
	@echo "  frontend - run the Vite dev server on :5173"
	@echo "  dev      - run backend and frontend in parallel"
	@echo "  build    - build the frontend for production"
	@echo "  start    - run the backend serving the built frontend"
	@echo "  clean    - remove build artifacts and caches"

install:
	@test -d $(VENV) || python3 -m venv $(VENV)
	$(PY) -m pip install -q -r backend/requirements.txt
	cd frontend && $(NPM) install --no-audit --no-fund

backend:
	$(PY) backend/app.py

frontend:
	cd frontend && $(NPM) run dev

dev:
	@trap 'kill 0' EXIT INT TERM; \
		$(MAKE) backend & \
		cd frontend && $(NPM) run dev & \
		wait

build:
	cd frontend && $(NPM) run build

start:
	@if [ ! -f frontend/dist/index.html ]; then echo "frontend not built; run 'make build' first"; exit 1; fi
	$(PY) backend/app.py

clean:
	rm -rf frontend/dist backend/__pycache__ backend/.venv
