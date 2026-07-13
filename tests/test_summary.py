from lecture_to_lab.cli import summarize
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
    assert result["source_segments"][0]["speaker"] == "Instructor"
    assert result["source_segments"][0]["line"] == 1
