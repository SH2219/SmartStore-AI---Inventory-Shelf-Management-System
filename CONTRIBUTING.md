# Contributing Guide

This project uses a simple Python standards workflow for backend code quality.

## Setup

Run these once in your local environment:

```bash
backend/venv/Scripts/python -m pip install pytest ruff black
```

## Commands

### 1) Lint check (`ruff`)

```bash
backend/venv/Scripts/python -m ruff check backend/app
```

What it does:

* catches common Python errors and risky patterns
* checks import ordering
* enforces selected style rules from `pyproject.toml`

### 2) Auto-fix lint issues (`ruff --fix`)

```bash
backend/venv/Scripts/python -m ruff check --fix backend/app
```

What it does:

* automatically fixes safe lint issues
* sorts imports
* removes many repetitive style errors quickly

### 3) Format code (`black`)

```bash
backend/venv/Scripts/python -m black backend/app
```

What it does:

* rewrites code into a consistent format
* keeps line wrapping and spacing consistent across files

### 4) Format check only (`black --check`)

```bash
backend/venv/Scripts/python -m black --check backend/app
```

What it does:

* verifies formatting without changing files
* useful for pre-commit or CI checks

### 5) Run tests (`pytest`)

```bash
backend/venv/Scripts/python -m pytest backend -q
```

What it does:

* runs backend tests
* helps catch behavior regressions before merging changes

## Recommended Local Workflow

1. Make your code changes.
2. Run:
   `backend/venv/Scripts/python -m ruff check --fix backend/app`
3. Run:
   `backend/venv/Scripts/python -m black backend/app`
4. Run:
   `backend/venv/Scripts/python -m pytest backend -q`
5. If all pass, review your diff and commit.

## Configuration Source

Standards are centralized in:

* `pyproject.toml`

That file defines lint, formatting, and pytest behavior.
