# SmartNotes — Claude Code Configuration

## Project overview

SmartNotes is a CLI tool for capturing, tagging, and summarising personal notes.
It stores notes as JSON, exposes a Python API, and ships with a small FastAPI server.

## Routing logic

- Simple edits (typos, renames, constant changes) → execute directly.
- New features touching `src/` → read the relevant path-targeted rule first.
- Any database migration → invoke the `db-migrate` skill.
- Any analysis across many files → invoke `analyze-notes` skill (runs forked).
- Summaries of note content → invoke `generate-summary` skill.
- Searching patterns in code → invoke `find-pattern` skill (runs forked, read-only).

## Universal coding standards

- Python 3.11+. Type-annotate every public function and class.
- `black` for formatting, `ruff` for linting. Run both before committing.
- Use `pathlib.Path` everywhere — never `os.path`.
- Raise `ValueError` for bad user input; `RuntimeError` for internal failures.
- All public functions need a one-line docstring minimum.

## Commit discipline

- Conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`.
- Never commit directly to `main`. Always branch.
- Run `pytest` before every commit.

## Testing requirements

- Every new function in `src/` needs a corresponding test in `tests/`.
- Use `pytest` with `pytest-cov`. Target ≥ 80 % coverage.
- Fixtures go in `tests/conftest.py`.
- Mock all filesystem I/O in unit tests.

## MCP server usage

This project integrates the **filesystem MCP server** (scoped to the project root).
Use MCP filesystem tools for any bulk file operations rather than raw Bash where possible.

## Memory note

This file is loaded at session start and applies to every file in the project.
Keep it focused on universal behaviour — domain rules live in `.claude/rules/`.
