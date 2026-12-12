# Contributing to deploykit

Thanks for your interest in contributing!

## Getting Started

```bash
git clone https://github.com/Mansi2221/deploykit.git
cd deploykit
pip install -e ".[dev]"
pytest tests/ -v
```

## Project Structure

```
deploykit/
├── cli.py           # Click CLI entrypoint
├── scanner.py       # Orchestrator — walks project, runs checks
├── models.py        # Pydantic models for CheckResult, Report
├── report.py        # Terminal (Rich), JSON, and HTML renderers
└── checks/
    ├── security.py      # Hardcoded secrets, .env exposure, debug mode
    ├── llm_config.py    # Timeouts, retries, model names, streaming
    ├── api_health.py    # Health endpoints, CORS, rate limiting
    ├── infra.py         # Dockerfile, .gitignore, CI/CD, deps
    ├── cost.py          # Model detection, caching, cost estimates
    └── reliability.py   # Logging, monitoring, graceful shutdown
```

## Adding a New Check

1. Create a function in the appropriate check module (or add a new module in `deploykit/checks/`)
2. Return a list of `CheckResult` objects with status `PASS`, `WARN`, or `FAIL`
3. Register it in `deploykit/checks/__init__.py`
4. Add tests in `tests/`

## Code Style

We use [ruff](https://docs.astral.sh/ruff/) for linting and formatting:

```bash
ruff check deploykit/
ruff format deploykit/
```

## Web Frontend

The web scanner lives in `web/` and is a Next.js app deployed on Vercel:

```bash
cd web
npm install
npm run dev
```
