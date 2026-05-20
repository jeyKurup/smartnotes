---
paths:
  - "src/**/*.py"
---

# Source code rules — `src/`

These rules activate whenever Claude reads or edits a file under `src/`.

## Module structure

Every module must have a module-level docstring explaining its purpose.
Public API surface lives in `src/smartnotes/__init__.py` — keep it minimal.

## Error handling

Wrap I/O operations in try/except and re-raise as domain errors:

```python
try:
    data = path.read_text()
except OSError as exc:
    raise RuntimeError(f"Cannot read notes file: {path}") from exc
```

## Data models

Use `dataclasses` or `pydantic.BaseModel` for all domain objects.
Never pass raw dicts between module boundaries — always use typed models.

## Logging

Use `logging.getLogger(__name__)` at the top of every module.
Log at `DEBUG` for internals, `INFO` for user-visible operations, `WARNING`/`ERROR` for problems.
Never use `print()` in library code — only in CLI entry points.

## Imports

Stdlib → third-party → local, separated by blank lines.
No wildcard imports. Prefer explicit names.
