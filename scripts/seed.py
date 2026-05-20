"""Seed the data directory with sample notes for development and demo purposes."""

import sys
from pathlib import Path

# Allow running from project root without installing the package
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from smartnotes.store import NoteStore


def main() -> None:
    store = NoteStore()
    notes = [
        {
            "title": "Team standup — 2024-01-15",
            "body": (
                "Discussed the upcoming API refactor. Alice will handle auth middleware, "
                "Bob is picking up the pagination work. No blockers. Retrospective "
                "scheduled for Friday."
            ),
            "tags": ["meeting", "work", "engineering"],
        },
        {
            "title": "Ideas for the CLI UX",
            "body": (
                "The `list` command feels cluttered when there are many notes. "
                "Consider adding `--limit` and `--page` flags. Also, coloured output "
                "via `rich` would improve readability significantly."
            ),
            "tags": ["ideas", "work", "ux"],
        },
        {
            "title": "Weekend reading list",
            "body": (
                "- Crafting Interpreters (Nystrom)\n"
                "- The Pragmatic Programmer (anniversary edition)\n"
                "- A Philosophy of Software Design (Ousterhout)"
            ),
            "tags": ["personal", "reading"],
        },
        {
            "title": "Python dataclass tips",
            "body": (
                "Use `field(default_factory=list)` for mutable defaults. "
                "`__post_init__` is great for validation. "
                "Consider `@dataclass(frozen=True)` for value objects."
            ),
            "tags": ["python", "engineering"],
        },
        {
            "title": "Grocery run",
            "body": "Oat milk, sourdough, cheddar, apples, spinach, olive oil.",
            "tags": ["personal"],
        },
    ]

    for n in notes:
        note = store.create(title=n["title"], body=n["body"], tags=n["tags"])
        print(f"  ✓ {note.id[:8]}  {note.title}")

    print(f"\nSeeded {len(notes)} notes into {store.data_dir}")


if __name__ == "__main__":
    main()
