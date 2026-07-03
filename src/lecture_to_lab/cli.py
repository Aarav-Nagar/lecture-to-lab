from __future__ import annotations

import argparse


def summarize(transcript: str) -> dict[str, object]:
    sentences = [part.strip() for part in transcript.split(".") if part.strip()]
    return {
        "summary": sentences[0] if sentences else "",
        "flashcards": [{"front": "Main idea", "back": sentences[0]}] if sentences else [],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Run a tiny transcript demo.")
    args = parser.parse_args()

    if args.demo:
        print(summarize("Active recall improves retention. Spaced review helps memory."))


if __name__ == "__main__":
    main()

