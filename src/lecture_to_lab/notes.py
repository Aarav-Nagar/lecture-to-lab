from __future__ import annotations

from dataclasses import dataclass
import re

from lecture_to_lab.parser import Transcript, TranscriptSegment


_HEADING_RE = re.compile(r"^(?P<marks>#{1,6})\s+(?P<title>.+)$")
_BULLET_RE = re.compile(r"^(?:[-*]|\d+[.)])\s+(?P<text>.+)$")


@dataclass(frozen=True)
class NoteEntry:
    line_number: int
    section: str
    text: str
    kind: str = "note"
    term: str | None = None


@dataclass(frozen=True)
class StructuredNotes:
    title: str
    entries: tuple[NoteEntry, ...]

    @property
    def sections(self) -> tuple[str, ...]:
        seen: list[str] = []
        for entry in self.entries:
            if entry.section not in seen:
                seen.append(entry.section)
        return tuple(seen)


def parse_structured_notes(raw_text: str) -> StructuredNotes:
    """Parse Markdown-style lecture notes into normalized note entries."""
    title = "Lecture Notes"
    current_section = "Notes"
    entries: list[NoteEntry] = []

    for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            heading_text = _normalize_text(heading.group("title"))
            if heading.group("marks") == "#" and title == "Lecture Notes":
                title = heading_text
            current_section = heading_text
            continue

        kind = "note"
        text = line
        bullet = _BULLET_RE.match(line)
        if bullet:
            kind = "bullet"
            text = bullet.group("text")

        term = _term_from_text(text)
        if term:
            kind = "definition"

        normalized = _normalize_text(text)
        if normalized:
            entries.append(
                NoteEntry(
                    line_number=line_number,
                    section=current_section,
                    text=normalized,
                    kind=kind,
                    term=term,
                )
            )

    return StructuredNotes(title=title, entries=tuple(entries))


def notes_to_transcript(notes: StructuredNotes) -> Transcript:
    """Expose structured notes through the existing study-pack pipeline."""
    segments = [
        TranscriptSegment(
            line_number=entry.line_number,
            speaker=entry.section,
            timestamp=None,
            text=entry.text,
        )
        for entry in notes.entries
    ]
    return Transcript(segments=tuple(segments))


def _term_from_text(text: str) -> str | None:
    if ":" not in text:
        return None

    before, after = text.split(":", 1)
    term = _normalize_text(before)
    if not term or not after.strip():
        return None
    if len(term.split()) > 5:
        return None
    return term


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().strip("- ")
