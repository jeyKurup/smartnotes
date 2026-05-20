"""Domain models for SmartNotes."""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


@dataclass
class Tag:
    """A label that can be applied to a note."""

    name: str

    def __post_init__(self) -> None:
        """Validate and normalise the tag name."""
        self.name = self.name.strip().lower()
        if not self.name:
            raise ValueError("Tag name must not be empty.")
        if len(self.name) > 50:
            raise ValueError(f"Tag name too long (max 50 chars): {self.name!r}")

    def __hash__(self) -> int:
        return hash(self.name)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Tag):
            return self.name == other.name
        return NotImplemented

    def to_dict(self) -> str:
        """Serialise tag to a plain string for JSON storage."""
        return self.name


@dataclass
class Note:
    """A single note with a title, body, and optional tags."""

    id: str
    title: str
    body: str
    tags: list[Tag] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """Validate note fields and deduplicate tags."""
        if not self.title.strip():
            raise ValueError("Note title must not be empty.")
        if len(self.title) > 200:
            raise ValueError(f"Note title too long (max 200 chars).")

        # Deduplicate tags while preserving order
        seen: set[str] = set()
        unique: list[Tag] = []
        for tag in self.tags:
            if tag.name not in seen:
                seen.add(tag.name)
                unique.append(tag)
            else:
                logger.warning("Duplicate tag %r removed from note %r", tag.name, self.id)
        self.tags = unique

    def add_tag(self, tag: Tag) -> None:
        """Add a tag if not already present."""
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now(timezone.utc)

    def remove_tag(self, tag: Tag) -> None:
        """Remove a tag if present; silently ignore if absent."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        """Serialise to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "tags": [t.to_dict() for t in self.tags],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        """Deserialise from a JSON-compatible dictionary."""
        return cls(
            id=data["id"],
            title=data["title"],
            body=data["body"],
            tags=[Tag(name=t) for t in data.get("tags", [])],
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )
