from lecture_to_lab.cli import summarize, summarize_notes
from lecture_to_lab.notes import parse_structured_notes
from lecture_to_lab.parser import parse_transcript


def test_summarize_builds_flashcards() -> None:
    result = summarize("Testing makes learning visible.")
    assert result["flashcards"]


def test_parse_transcript_keeps_speaker_and_timestamp() -> None:
    transcript = parse_transcript("[01:20] Professor Kim: Models learn from labeled examples.")

    assert len(transcript.segments) == 1
    assert transcript.segments[0].speaker == "Professor Kim"
    assert transcript.segments[0].timestamp == "01:20"
    assert transcript.segments[0].text == "Models learn from labeled examples."


def test_summary_uses_stable_schema() -> None:
    result = summarize(
        "\n".join(
            [
                "[00:00] Instructor: Retrieval practice improves durable memory.",
                "[00:35] Instructor: Spaced review gives students repeated recall attempts.",
                "[01:10] Student: Confidence tracking shows which ideas need review.",
            ]
        )
    )

    assert result["metadata"]["schema"] == "lecture-to-lab.study-pack.v1"
    assert result["key_points"]
    assert result["vocabulary"]
    assert result["quiz"]
    assert result["metadata"]["quiz_question_count"] == len(result["quiz"])
    assert result["source_segments"][0]["speaker"] == "Instructor"
    assert result["source_segments"][0]["line"] == 1


def test_parse_structured_notes_keeps_sections_and_terms() -> None:
    notes = parse_structured_notes(
        "\n".join(
            [
                "# Retrieval Practice",
                "## Core Ideas",
                "- Active recall: trying to produce an answer before checking notes.",
                "- Confidence tracking helps students find weak concepts.",
            ]
        )
    )

    assert notes.title == "Retrieval Practice"
    assert notes.sections == ("Core Ideas",)
    assert notes.entries[0].kind == "definition"
    assert notes.entries[0].term == "Active recall"


def test_summarize_notes_builds_quiz_and_flashcards() -> None:
    result = summarize_notes(
        "\n".join(
            [
                "# Retrieval Practice",
                "## Evidence",
                "- Active recall: producing answers before rereading strengthens memory.",
                "- Spacing review across days creates repeated retrieval attempts.",
                "## Lab",
                "1. Compare rereading notes with active self-testing.",
            ]
        )
    )

    assert result["title"] == "Retrieval Practice Study Pack"
    assert result["flashcards"]
    assert result["quiz"]
    assert result["metadata"]["input_format"] == "structured-notes"
    assert result["metadata"]["sections"] == ["Evidence", "Lab"]
    assert result["source_segments"][0]["speaker"] == "Evidence"
