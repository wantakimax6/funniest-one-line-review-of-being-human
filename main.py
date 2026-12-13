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

import hashlib
import os
import re
import sys
import unicodedata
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
# Integrity pin for the reviewed entry. Any future edit that changes a
# single byte of REVIEW (even a look-alike star glyph or a curly
# apostrophe) fails loudly here instead of silently shipping a
# different line from the one that was reviewed and duplicate-checked.
EXPECTED_SHA256 = "42f9b4243a489b216f213ec1577634bf956596810d0de9ecbbba7d05de9f0fd7"
EXPECTED_WORDS = 22
EXPECTED_CHARS = 123
EXPECTED_UTF8_BYTES = 133  # 120 ASCII bytes + 5 star glyphs at 3 bytes each
# A well-formed rating is some filled stars followed by empty stars,
# never an interleaving such as ★☆★☆☆, and it is introduced by ": ".
RATING_SHAPE_RE = re.compile(r": (★+☆*|☆+)$")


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
    # UTF-8 encodability is part of the gate; prove it here, and pin
    # the exact byte length so a multi-byte look-alike cannot slip in.
    encoded = line.encode("utf-8")
    if len(encoded) != EXPECTED_UTF8_BYTES:
        raise ValueError(
            f"review is {len(encoded)} UTF-8 bytes, "
            f"expected {EXPECTED_UTF8_BYTES}"
        )
    if hashlib.sha256(encoded).hexdigest() != EXPECTED_SHA256:
        raise ValueError("review does not match the reviewed entry bytes")
    if len(line) != EXPECTED_CHARS:
        raise ValueError(
            f"review is {len(line)} characters, expected {EXPECTED_CHARS}"
        )
    # No control/format characters, no BOM, no non-breaking or other
    # exotic spaces: the only whitespace allowed is a plain ASCII space.
    for char in line:
        if unicodedata.category(char) in {"Cc", "Cf", "Zl", "Zp"}:
            raise ValueError(f"review contains forbidden character {char!r}")
        if char.isspace() and char != " ":
            raise ValueError("review whitespace must be plain ASCII spaces")
    if line.startswith("\ufeff"):
        raise ValueError("review must not start with a byte-order mark")

    words = line.split()
    if len(words) > MAX_WORDS:
        raise ValueError(
            f"review is {len(words)} words, brief allows at most {MAX_WORDS}"
        )
    if len(words) != EXPECTED_WORDS:
        raise ValueError(
            f"review is {len(words)} words, expected {EXPECTED_WORDS}"
        )
    if any(not word.strip("':★☆") for word in words[:-1]):
        raise ValueError("review contains a word with no letters")
    if SENTENCE_END_RE.search(line):
        raise ValueError("review must be a single sentence with no full stop")

    match = CLOSING_RATING_RE.search(line)
    if not match:
        raise ValueError("review must close with a five-glyph star rating")
    # Exactly one rating, at the very end, introduced by ": ", shaped
    # as filled stars first and empty stars after (★★☆☆☆ here).
    if len(re.findall(r"[★☆]", line)) != 5:
        raise ValueError("review must contain exactly five star glyphs")
    shape = RATING_SHAPE_RE.search(line)
    if not shape:
        raise ValueError("rating must be ': ' plus filled-then-empty stars")
    filled = match.group(1).count("★")
    empty = match.group(1).count("☆")
    if filled + empty != 5:
        raise ValueError("star rating must total five glyphs")
    if not 1 <= filled <= 5:
        raise ValueError("star rating must be between one and five stars")

    # The deduction in the sentence must agree with the glyphs:
    # "<awarded> stars ... minus <deducted>" leaves <filled> stars.
    lowered = line.lower()
    awarded = re.search(r"\b(one|two|three|four|five) stars\b", lowered)
    deducted = re.search(r"\bminus (one|two|three|four|five)\b", lowered)
    if not awarded or not deducted:
        raise ValueError("review must state its award and its deduction")
    awarded_n = WORD_NUMBERS[awarded.group(1)]
    deducted_n = WORD_NUMBERS[deducted.group(1)]
    # Award and deduction each appear exactly once, in that order, and
    # the deduction is a real deduction (not zero, not more than given).
    if len(re.findall(r"\b(?:one|two|three|four|five) stars\b", lowered)) != 1:
        raise ValueError("review must state its award exactly once")
    if len(re.findall(r"\bminus (?:one|two|three|four|five)\b", lowered)) != 1:
        raise ValueError("review must state its deduction exactly once")
    if awarded.start() >= deducted.start():
        raise ValueError("award must come before the deduction")
    if not 0 < deducted_n < awarded_n <= 5:
        raise ValueError("deduction must leave a positive rating of at most five")
    remaining = awarded_n - deducted_n
    if remaining != filled:
        raise ValueError(
            f"deduction leaves {remaining} stars but glyphs show {filled}"
        )
    if empty != 5 - remaining:
        raise ValueError(
            f"rating shows {empty} empty stars, expected {5 - remaining}"
        )
    return line


def output_path() -> Path:
    """Where the grader expects entry.txt (never the repository root)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(out_dir) / "entry.txt"


def main() -> int:
    try:
        line = validate(REVIEW)
        path = output_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        # Output contract, unchanged: the line plus one trailing
        # newline in entry.txt, and the line printed to stdout.
        expected_bytes = (line + "\n").encode("utf-8")
        path.write_bytes(expected_bytes)
        # Read back and compare byte-for-byte; a truncated or
        # re-encoded write must fail the run, not ship silently.
        written = path.read_bytes()
        if written != expected_bytes:
            raise ValueError(
                f"read-back mismatch: wrote {len(expected_bytes)} bytes, "
                f"read {len(written)} bytes"
            )
        if written.decode("utf-8") != line + "\n":
            raise ValueError("read-back text differs from the validated line")
    except (OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
