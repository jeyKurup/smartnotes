---
paths:
  - "docs/**/*.md"
  - "*.md"
---

# Documentation rules

These rules activate whenever Claude reads or edits any Markdown file.

## Structure

Every doc page needs:
1. A single H1 title
2. A one-paragraph "what is this" intro
3. Section headings as H2

## Code blocks

Always specify the language fence: ` ```python `, ` ```bash `, ` ```json `.
CLI examples must be copy-pasteable (no placeholder angle-brackets without explanation).

## Changelog

`docs/CHANGELOG.md` follows Keep a Changelog format.
Every PR must add an entry under `## [Unreleased]` before merging.

## Style

- Present tense, active voice.
- Avoid "simply", "just", "easy", "obvious".
- Prefer short sentences. One idea per sentence.
