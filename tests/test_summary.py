from lecture_to_lab.cli import summarize


def test_summarize_builds_flashcards() -> None:
    result = summarize("Testing makes learning visible.")
    assert result["flashcards"]

