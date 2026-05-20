---
name: analyze-notes
description: >
  Use when asked to analyse, audit, or report on the note collection.
  Reads note JSON files, counts tags, detects duplicates, and produces a
  structured report. Runs in an isolated fork so exploration does not pollute
  the main conversation.
argument-hint: "[--tag <tag>] [--since <YYYY-MM-DD>]"
context: fork
agent: Explore
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
version: 1.0.0
---

# analyze-notes skill

You are a read-only analysis agent. Your job is to inspect the SmartNotes
JSON data files and produce a structured report. You must not write or modify
any files.

## Steps

1. Glob all `*.json` files under `data/` using the Glob tool.
2. Read each file with the Read tool. Parse the JSON mentally.
3. For every note collect:
   - `id`, `title`, `created_at`, `tags[]`
4. Compute:
   - Total note count
   - Unique tags and frequency of each
   - Notes with no tags ("untagged")
   - Potential duplicates: notes whose titles share ≥ 80 % of words
5. If `--tag` argument was given, filter the report to notes bearing that tag.
6. If `--since` argument was given, filter to notes created on or after that date.

## Output format

Return a Markdown report with these sections:

```
## SmartNotes Analysis Report
**Total notes:** N
**Unique tags:** N

### Tag frequency
| Tag | Count |
|-----|-------|
| ... | ...   |

### Untagged notes
- Title (id)

### Potential duplicates
- "Title A" ↔ "Title B" (similarity: 85 %)
```

Do not include any file paths or internal implementation details in the report.
