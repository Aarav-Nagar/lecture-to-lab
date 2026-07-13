from __future__ import annotations

from dataclasses import dataclass
import re


_LINE_RE = re.compile(
    r"^(?:\[(?P<timestamp>[0-9]{1,2}:[0-9]{2}(?::[0-9]{2})?)\]\s*)?"
    r"(?:(?P<speaker>[A-Za-z][A-Za-z .'-]{1,40}):\s*)?"
    r"(?P<text>.+)$"
)


@dataclass(frozen=True)
class TranscriptSegment:
    line_number: int
    text: str
    speaker: str = "Unknown"
    timestamp: str | None = None


@dataclass(frozen=True)
class Transcript:
    segments: tuple[TranscriptSegment, ...]

    @property
    def text(self) -> str:
        return " ".join(segment.text for segment in self.segments)

    @property
    def speakers(self) -> tuple[str, ...]:
        seen: list[str] = []
        for segment in self.segments:
            if segment.speaker not in seen:
                seen.append(segment.speaker)
        return tuple(seen)


def parse_transcript(raw_text: str) -> Transcript:
    """Parse timestamped or speaker-labeled transcript text into segments."""
    segments: list[TranscriptSegment] = []
    for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue

        match = _LINE_RE.match(line)
        if not match:
            continue

        text = _normalize_text(match.group("text"))
        if not text:
            continue

        speaker = (match.group("speaker") or "Unknown").strip()
        segments.append(
            TranscriptSegment(
                line_number=line_number,
                speaker=speaker,
                timestamp=match.group("timestamp"),
                text=text,
            )
        )

    return Transcript(segments=tuple(segments))


def split_sentences(text: str) -> list[str]:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
    return [sentence.rstrip(".!?") for sentence in sentences]


def _normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text.strip("- ")
