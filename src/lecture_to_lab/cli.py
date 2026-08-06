from __future__ import annotations

import argparse
import json
from pathlib import Path

from lecture_to_lab.notes import notes_to_transcript, parse_structured_notes
from lecture_to_lab.parser import parse_transcript
from lecture_to_lab.schema import build_study_pack


DEMO_TRANSCRIPT = """[00:00] Professor Lane: Retrieval practice means trying to recall an answer before looking it up.
[00:42] Professor Lane: Spaced review works because forgetting and recalling both strengthen memory.
[01:15] Teaching Assistant: A useful lab is to compare rereading notes with active self-testing over three days.
[02:03] Student: We should track confidence before and after each recall attempt.
"""


def summarize(transcript: str) -> dict[str, object]:
    """Convert transcript text into a deterministic study-pack dictionary."""
    parsed = parse_transcript(transcript)
    return build_study_pack(parsed).to_dict()


def summarize_notes(notes: str) -> dict[str, object]:
    """Convert structured lecture notes into a deterministic study-pack dictionary."""
    parsed = parse_structured_notes(notes)
    pack = build_study_pack(notes_to_transcript(parsed)).to_dict()
    pack["title"] = f"{parsed.title} Study Pack"
    pack["metadata"]["input_format"] = "structured-notes"
    pack["metadata"]["sections"] = list(parsed.sections)
    return pack


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn lecture transcripts into study packs.")
    parser.add_argument("transcript", nargs="?", type=Path, help="Path to a transcript text file.")
    parser.add_argument("--demo", action="store_true", help="Run a tiny transcript demo.")
    parser.add_argument("--notes", action="store_true", help="Treat input as structured Markdown-style notes.")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output.")
    args = parser.parse_args()

    if args.demo and args.notes:
        parser.error("--demo cannot be combined with --notes")

    if args.demo:
        transcript = DEMO_TRANSCRIPT
        output = summarize(transcript)
    elif args.transcript:
        transcript = args.transcript.read_text(encoding="utf-8")
        output = summarize_notes(transcript) if args.notes else summarize(transcript)
    else:
        parser.error("provide a transcript path or use --demo")

    indent = 2 if args.pretty else None
    print(json.dumps(output, indent=indent, sort_keys=True))


if __name__ == "__main__":
    main()
