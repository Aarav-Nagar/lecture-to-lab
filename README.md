# Lecture To Lab

Lecture To Lab turns lecture transcripts into summaries, flashcards, quizzes, and study packs.

The goal is to give students a reproducible way to convert messy notes into active recall material.

## What It Does

- Parses timestamped and speaker-labeled transcript lines.
- Parses structured Markdown-style lecture notes into source sections.
- Produces a stable JSON study-pack schema for downstream exports.
- Extracts key points, vocabulary prompts, flashcards, quiz questions, lab prompts, and source citations.
- Runs without external services or API keys, so examples are reproducible.

## Quick Start

```powershell
$env:PYTHONPATH = (Resolve-Path 'src').Path
python -m lecture_to_lab.cli --demo --pretty
```

To process your own transcript:

```powershell
$env:PYTHONPATH = (Resolve-Path 'src').Path
python -m lecture_to_lab.cli samples\retrieval_practice.txt --pretty
```

To process structured Markdown-style lecture notes:

```powershell
$env:PYTHONPATH = (Resolve-Path 'src').Path
python -m lecture_to_lab.cli samples\retrieval_notes.md --notes --pretty
```

## Transcript Format

Each non-empty line can include an optional timestamp and speaker:

```text
[00:42] Professor Lane: Spaced review works because forgetting and recalling both strengthen memory.
Student: We should track confidence before and after each recall attempt.
```

Plain text lines are accepted too. Missing speakers are labeled `Unknown`.

## Structured Notes Format

Notes mode accepts headings, bullets, numbered items, and short `Term: explanation`
lines:

```markdown
# Retrieval Practice
## Core Ideas
- Active recall: produce an answer before checking notes.
- Spaced review creates repeated retrieval attempts.
1. Compare rereading with active self-testing.
```

Headings become source sections, term lines become vocabulary and active-recall
signals, and the output includes deterministic flashcards plus short-answer and
multiple-choice quiz questions.

## Study-Pack Schema

The CLI prints JSON with these top-level fields:

- `title`: generated from high-signal transcript keywords or the notes title.
- `overview`: the most representative point.
- `key_points`: ranked lecture takeaways.
- `vocabulary`: term prompts for review.
- `flashcards`: active-recall cards generated from key points and terms.
- `quiz`: short-answer and multiple-choice questions generated from key points and terms.
- `lab_prompts`: short activities that turn the lecture into practice.
- `source_segments`: parsed transcript lines or note items with speaker/section, timestamp, and line number.
- `metadata`: schema name and content counts.

## Verification

```powershell
$env:PYTHONPATH = (Resolve-Path 'src').Path
python -m pytest -q
```
