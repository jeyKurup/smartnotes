---
paths:
  - "tests/**/*.py"
---

# Test rules — `tests/`

These rules activate whenever Claude reads or edits a file under `tests/`.

## Test naming

Test functions: `test_<unit>_<scenario>_<expected>`.
Example: `test_create_note_duplicate_tag_raises_value_error`.

## Fixture guidelines

- Shared fixtures → `tests/conftest.py`.
- Use `tmp_path` (built-in pytest) for any filesystem fixtures.
- Never use real note files — always generate synthetic data in fixtures.

## Assertion style

Prefer plain `assert` statements over unittest-style methods.
For exceptions use `pytest.raises`:

```python
with pytest.raises(ValueError, match="duplicate tag"):
    store.create(note_with_dup_tags)
```

## Mocking

Use `unittest.mock.patch` as a decorator or context manager.
Mock at the boundary where I/O happens, not deep inside the call stack.

## Coverage

After adding tests run:
```bash
pytest --cov=src/smartnotes --cov-report=term-missing
```
Flag any module below 80 % and add targeted tests.
