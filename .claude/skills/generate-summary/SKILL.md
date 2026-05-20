---
name: generate-summary
description: >
  Use when asked to generate or update a summary document from a set of notes.
  Reads notes matching a tag or date range and writes a condensed Markdown
  summary to docs/summaries/. Runs inline (no fork) so the user can iterate.
argument-hint: "<tag> [--output <filename>]"
context: inline
allowed-tools:
  - Read
  - Write
  - Glob
  - Bash
version: 1.0.0
---

# generate-summary skill

You are a summarisation agent for SmartNotes. Your job is to read a filtered
set of notes and produce a concise, well-structured Markdown summary document.

## Inputs

- **Required argument:** a tag name to filter notes by (e.g. `meeting`).
- **Optional:** `--output <filename>` — defaults to `docs/summaries/<tag>-summary.md`.

## Steps

1. Glob `data/*.json` with the Glob tool.
2. Read each JSON file. Filter notes that include the requested tag.
3. Sort the filtered notes by `created_at` ascending.
4. Draft a Markdown document:
   - H1 title: `# Summary: <tag>`
   - Intro line: note count and date range covered.
   - One H2 section per note: `## <title>` with a 2–3 sentence synthesis of the note body.
   - A final `## Key themes` section listing recurring concepts across all notes.
5. Write the document to `docs/summaries/<tag>-summary.md` using the Write tool.
6. Confirm the path written and the word count of the output.

## Quality bar

- Summaries must be in plain English. No bullet soup.
- Each per-note section synthesises, not copies. Paraphrase; do not quote verbatim.
- Keep the total document under 1 500 words unless the note set is very large.
