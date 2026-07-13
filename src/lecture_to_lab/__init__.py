"""Lecture transcript parsing and study-pack helpers."""

from lecture_to_lab.parser import Transcript, TranscriptSegment, parse_transcript
from lecture_to_lab.schema import StudyPack, build_study_pack


def summarize(transcript: str) -> dict[str, object]:
    from lecture_to_lab.cli import summarize as summarize_transcript

    return summarize_transcript(transcript)

__all__ = [
    "StudyPack",
    "Transcript",
    "TranscriptSegment",
    "build_study_pack",
    "parse_transcript",
    "summarize",
]
