from __future__ import annotations

from dataclasses import dataclass
from collections import Counter
import re

from lecture_to_lab.parser import Transcript, split_sentences


_STOPWORDS = {
    "about",
    "after",
    "again",
    "because",
    "before",
    "being",
    "could",
    "every",
    "looking",
    "means",
    "notes",
    "should",
    "their",
    "there",
    "these",
    "three",
    "trying",
    "where",
    "works",
    "would",
}


@dataclass(frozen=True)
class StudyPack:
    title: str
    overview: str
    key_points: tuple[str, ...]
    vocabulary: tuple[dict[str, str], ...]
    flashcards: tuple[dict[str, str], ...]
    quiz: tuple[dict[str, object], ...]
    lab_prompts: tuple[str, ...]
    source_segments: tuple[dict[str, object], ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "title": self.title,
            "overview": self.overview,
            "key_points": list(self.key_points),
            "vocabulary": list(self.vocabulary),
            "flashcards": list(self.flashcards),
            "quiz": list(self.quiz),
            "lab_prompts": list(self.lab_prompts),
            "source_segments": list(self.source_segments),
            "metadata": {
                "schema": "lecture-to-lab.study-pack.v1",
                "key_point_count": len(self.key_points),
                "flashcard_count": len(self.flashcards),
                "quiz_question_count": len(self.quiz),
            },
        }


def build_study_pack(transcript: Transcript) -> StudyPack:
    sentences = split_sentences(transcript.text)
    key_points = tuple(_select_key_points(sentences))
    keywords = _keywords(transcript.text)

    return StudyPack(
        title=_build_title(keywords, transcript.speakers),
        overview=_build_overview(key_points, sentences),
        key_points=key_points,
        vocabulary=tuple(_build_vocabulary(keywords)),
        flashcards=tuple(_build_flashcards(key_points, keywords)),
        quiz=tuple(_build_quiz(key_points, keywords)),
        lab_prompts=tuple(_build_lab_prompts(key_points)),
        source_segments=tuple(_source_segments(transcript)),
    )


def _select_key_points(sentences: list[str], limit: int = 4) -> list[str]:
    if not sentences:
        return []

    scored: list[tuple[int, int, str]] = []
    words_by_sentence = [_content_words(sentence) for sentence in sentences]
    frequency = Counter(word for words in words_by_sentence for word in words)

    for index, sentence in enumerate(sentences):
        score = sum(frequency[word] for word in words_by_sentence[index])
        scored.append((score, -index, sentence))

    ranked = sorted(scored, reverse=True)
    selected = sorted(ranked[:limit], key=lambda item: -item[1])
    return [sentence for _, _, sentence in selected]


def _keywords(text: str, limit: int = 8) -> list[str]:
    counts = Counter(_content_words(text))
    return [word for word, _ in counts.most_common(limit)]


def _build_title(keywords: list[str], speakers: tuple[str, ...]) -> str:
    if keywords:
        topic = " ".join(word.title() for word in keywords[:3])
        return f"{topic} Study Pack"
    if speakers:
        return f"{speakers[0]} Lecture Study Pack"
    return "Lecture Study Pack"


def _build_overview(key_points: tuple[str, ...], sentences: list[str]) -> str:
    if key_points:
        return key_points[0]
    if sentences:
        return sentences[0]
    return "No transcript content was provided."


def _build_vocabulary(keywords: list[str]) -> list[dict[str, str]]:
    return [
        {
            "term": keyword,
            "definition_prompt": f"Explain how {keyword} was used in the lecture.",
        }
        for keyword in keywords[:5]
    ]


def _build_flashcards(key_points: tuple[str, ...], keywords: list[str]) -> list[dict[str, str]]:
    cards = [
        {
            "front": f"What is the main takeaway from point {index}?",
            "back": point,
        }
        for index, point in enumerate(key_points, start=1)
    ]

    for keyword in keywords[:2]:
        cards.append(
            {
                "front": f"Define or apply: {keyword}",
                "back": f"Use the transcript context to explain {keyword}.",
            }
        )

    return cards


def _build_quiz(key_points: tuple[str, ...], keywords: list[str]) -> list[dict[str, object]]:
    quiz: list[dict[str, object]] = []
    distractors = _quiz_distractors(keywords)

    for index, point in enumerate(key_points[:3], start=1):
        quiz.append(
            {
                "type": "short_answer",
                "question": f"Summarize key point {index} in your own words.",
                "answer": point,
                "source": point,
            }
        )

    for keyword in keywords[:2]:
        options = _dedupe_preserve_order([keyword, *distractors])[:4]
        quiz.append(
            {
                "type": "multiple_choice",
                "question": "Which term was emphasized in the lecture notes?",
                "options": options,
                "answer": keyword,
            }
        )

    return quiz


def _quiz_distractors(keywords: list[str]) -> list[str]:
    fallback = ["example", "method", "evidence", "practice"]
    return [word for word in [*keywords[2:], *fallback] if word]


def _dedupe_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        output.append(value)
    return output


def _build_lab_prompts(key_points: tuple[str, ...]) -> list[str]:
    if not key_points:
        return ["Create a short experiment that tests one claim from the lecture."]

    prompts = []
    for point in key_points[:3]:
        prompts.append(f"Design a five-minute activity that demonstrates: {point}")
    return prompts


def _source_segments(transcript: Transcript) -> list[dict[str, object]]:
    return [
        {
            "line": segment.line_number,
            "speaker": segment.speaker,
            "timestamp": segment.timestamp,
            "text": segment.text,
        }
        for segment in transcript.segments
    ]


def _content_words(text: str) -> list[str]:
    words = re.findall(r"[a-z][a-z'-]{3,}", text.lower())
    return [word for word in words if word not in _STOPWORDS]
