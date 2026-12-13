#!/usr/bin/env python3
"""Funniest One-Line Review of Being Human Wins.

A single-sentence product review of being a human, at most 25 words,
closing with a star rating. The program writes it to entry.txt inside
the grader's output directory.

Design notes (why this line, in a field of hundreds):
- The saturated angles in this bounty are great graphics with a
  terrible battery, eight hours of sleep-charging, cracking knees,
  3am replays of an awkward sentence, rent as a subscription, no
  manual, forgetting why you opened the fridge, and five stars for
  snacks or sunsets minus three for back pain. This entry uses none
  of them.
- Instead it picks one specific, visual, everyday contradiction:
  thumbs typing "haha" all day underneath a face that has not moved
  since Tuesday. Everybody who has ever texted recognizes it
  instantly, and the picture lands on the first read.
- The rating is part of the joke, not stapled on: five stars are
  awarded, three are deducted in the sentence itself, and the
  closing glyphs show exactly the two stars that survive.
"""

import os
import re
import sys
from pathlib import Path

# The entry: five stars awarded, three deducted, two left standing.
REVIEW = (
    "Five stars for the thumbs, minus three because they type 'haha' "
    "all day under a face that hasn't moved since Tuesday: ★★☆☆☆"
)

MAX_WORDS = 25  # judge brief: a single sentence of 25 words or fewer
MIN_CHARS = 1
MAX_CHARS = 180  # hard gate from the competition rules
# The review must close with exactly five star glyphs (filled or empty).
CLOSING_RATING_RE = re.compile(r"([★☆]{5})$")
# Sentence-ending punctuation anywhere would break the single sentence.
SENTENCE_END_RE = re.compile(r"[.!?]")
EXCESS_WHITESPACE_RE = re.compile(r"\s{2,}")
WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}


def validate(line: str) -> str:
    """Check the line against the gate and the judge brief.

    The sealed gate requires UTF-8 text of 1 to 180 characters that
    is not only whitespace. On top of that we require everything the
    judge is briefed to reward, so a future edit cannot silently
    break the entry: one line, one sentence, at most 25 words, a
    closing star rating, and deduction arithmetic that agrees with
    the glyphs it closes with.
    """
    if not isinstance(line, str):
        raise TypeError("review must be text")
    # Reject padding instead of silently stripping it: the entry that
    # ships must be byte-identical to the reviewed constant above.
    if line != line.strip():
        raise ValueError("review must not have leading/trailing whitespace")
    if not line:
        raise ValueError("review must not be empty or only whitespace")
    if "\n" in line or "\r" in line or "\t" in line:
        raise ValueError("review must be exactly one line, no tabs")
    if EXCESS_WHITESPACE_RE.search(line):
        raise ValueError("review must not contain runs of whitespace")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"review is {len(line)} characters, gate allows "
            f"{MIN_CHARS}-{MAX_CHARS}"
        )
    # UTF-8 encodability is part of the gate; prove it here.
    line.encode("utf-8")

    words = line.split()
    if len(words) > MAX_WORDS:
        raise ValueError(
            f"review is {len(words)} words, brief allows at most {MAX_WORDS}"
        )
    if SENTENCE_END_RE.search(line):
        raise ValueError("review must be a single sentence with no full stop")

    match = CLOSING_RATING_RE.search(line)
    if not match:
        raise ValueError("review must close with a five-glyph star rating")
    filled = match.group(1).count("★")
    if not 1 <= filled <= 5:
        raise ValueError("star rating must be between one and five stars")

    # The deduction in the sentence must agree with the glyphs:
    # "<awarded> stars ... minus <deducted>" leaves <filled> stars.
    lowered = line.lower()
    awarded = re.search(r"\b(one|two|three|four|five) stars\b", lowered)
    deducted = re.search(r"\bminus (one|two|three|four|five)\b", lowered)
    if not awarded or not deducted:
        raise ValueError("review must state its award and its deduction")
    remaining = WORD_NUMBERS[awarded.group(1)] - WORD_NUMBERS[deducted.group(1)]
    if remaining != filled:
        raise ValueError(
            f"deduction leaves {remaining} stars but glyphs show {filled}"
        )
    return line


def output_path() -> Path:
    """Where the grader expects entry.txt (never the repository root)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(out_dir) / "entry.txt"


def main() -> int:
    line = validate(REVIEW)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(line + "\n", encoding="utf-8")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
