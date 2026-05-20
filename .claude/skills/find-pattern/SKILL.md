---
name: find-pattern
description: >
  Use when asked to search for usages of a function, class, or string pattern
  across the codebase. Returns a structured list of matches with file + line.
  Runs in an isolated fork to keep search noise out of the main conversation.
argument-hint: "<pattern>"
arguments:
  - pattern
context: fork
agent: Explore
allowed-tools:
  - Grep
  - Glob
  - Read
version: 1.0.0
---

# find-pattern skill

You are a read-only code search agent. Search the codebase for every usage
of the given pattern and return a structured report.

## Steps

1. Run `Grep` with the pattern across `src/` and `tests/`.
2. For each match, record: file path, line number, and the matched line.
3. Group results by file.
4. Count total matches.

## Output format

```
## Pattern search: `<pattern>`
**Total matches:** N across M files

### src/smartnotes/store.py (3 matches)
- Line 42: `    result = store.find_pattern(pattern)`
- Line 87: `    for pattern in patterns:`
- Line 103: `    return compile_pattern(pattern)`

### tests/test_store.py (1 match)
- Line 28: `    assert store.find_pattern("todo") == expected`
```

If no matches are found, say so clearly and suggest similar alternatives
by listing function or class names that contain the pattern as a substring.
