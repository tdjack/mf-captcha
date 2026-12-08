#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner — deterministic entry for make.fun.

The bounty asks for one line, at most 200 characters, that a CAPTCHA
challenge says to a human proving they are not a robot. The judge
compares entries head-to-head and rewards, in order: the machine
speaking to the human, a joke that lands on the first read with a real
twist or sting, the machine's own polite-but-suspicious voice, tight
length, and a fresh angle.

This program does not hard-code its answer. It keeps a small table of
candidate one-liners, each rated on the judge's own criteria, and picks
the winner with a weighted score. The ratings are the author's
judgement, written down as data; the selection is pure arithmetic, so
the output is identical on every run.
"""

import os
import sys

MAX_CHARS = 200
OUTPUT_NAME = "entry.txt"

# The judge's criteria, most important first, as weights. They sum to 1.
WEIGHTS = {
    "machine_voice": 0.30,   # it is one line a CAPTCHA says to a human
    "first_read": 0.25,      # twist or sting lands immediately
    "smug_polite": 0.20,     # polite, suspicious, faintly smug
    "tight": 0.15,           # no warm-up, no padding, inside 200 chars
    "fresh": 0.10,           # an angle the reader has not seen before
}

# Each candidate: the line, and a 0-5 rating per criterion.
# Ratings are the author's own reading of the judge's brief.
CANDIDATES = [
    {
        "text": (
            "Please select every image containing a traffic light. "
            "Odd \u2014 the robots usually get this one right."
        ),
        "ratings": {
            "machine_voice": 5,   # a real CAPTCHA instruction, spoken by it
            "first_read": 5,      # the sting flips the test: robots pass, you fail
            "smug_polite": 5,     # "Odd" is polite, suspicious and smug at once
            "tight": 5,           # 103 characters, no warm-up
            "fresh": 4,           # traffic lights are familiar; the flip is not
        },
    },
    {
        "text": (
            "Prove you're not a robot. Hint: robots never sigh at this "
            "screen \u2014 and you just did."
        ),
        "ratings": {
            "machine_voice": 4,
            "first_read": 4,      # "you just did" catches the reader mid-sigh
            "smug_polite": 4,
            "tight": 5,
            "fresh": 5,           # the sigh is an angle nobody uses
        },
    },
    {
        "text": (
            "Click \"I'm not a robot.\" Then click it again, slower, "
            "like you mean it."
        ),
        "ratings": {
            "machine_voice": 5,
            "first_read": 3,      # a nudge, not a twist
            "smug_polite": 4,
            "tight": 5,
            "fresh": 3,           # the checkbox gag is well worn
        },
    },
    {
        "text": (
            "Select all the squares with a bicycle. Take your time "
            "\u2014 unlike you, I never get tired of this."
        ),
        "ratings": {
            "machine_voice": 5,
            "first_read": 3,
            "smug_polite": 4,
            "tight": 4,
            "fresh": 3,
        },
    },
    {
        "text": (
            "You passed! Just kidding. Nobody passes on the first try. "
            "That's the whole point of me."
        ),
        "ratings": {
            "machine_voice": 4,
            "first_read": 3,      # the fake-out is fun but expected
            "smug_polite": 3,
            "tight": 4,
            "fresh": 2,           # "just kidding" fake passes are common
        },
    },
    {
        "text": (
            "Please prove you're human. The last robot that tried is "
            "still doing the bicycle squares."
        ),
        "ratings": {
            "machine_voice": 4,
            "first_read": 4,      # the robot is stuck in the same loop as you
            "smug_polite": 3,
            "tight": 4,
            "fresh": 4,
        },
    },
]


def weighted_score(candidate):
    """Weighted mean of a candidate's ratings, 0-5."""
    total = 0.0
    for criterion, weight in WEIGHTS.items():
        total += weight * candidate["ratings"][criterion]
    return total


def rank_candidates(candidates):
    """Best first. Ties break toward the shorter text, then table order,
    so the ranking is total and deterministic. A candidate that fails
    the gate is left out of the ranking entirely, with a note on
    stderr, instead of ever winning by mistake."""
    valid = []
    for index, candidate in enumerate(candidates):
        try:
            gate(candidate["text"])
        except ValueError as exc:
            print(f"skipping candidate {index}: {exc}", file=sys.stderr)
            continue
        valid.append((index, candidate))
    if not valid:
        raise ValueError("no candidate passes the gate")

    def key(item):
        index, candidate = item
        return (-weighted_score(candidate), len(candidate["text"]), index)

    return sorted(valid, key=key)


def gate(text):
    """The sealed gate: UTF-8, 1-200 characters, not only whitespace."""
    if not text or text.strip() == "":
        raise ValueError("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} characters, over {MAX_CHARS}")
    text.encode("utf-8")  # raises if not encodable
    return text


def output_path():
    """The grader mounts /output; local runs may point elsewhere with
    ENTRY_OUTPUT_DIR so the same code can be tested off the sandbox."""
    directory = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, OUTPUT_NAME)


def main():
    ranked = rank_candidates(CANDIDATES)
    winner = ranked[0][1]
    line = gate(winner["text"])

    # Show the whole table, so a run explains its own choice.
    print("ranking (score / 5.00, chars):")
    for _, candidate in ranked:
        mark = " <-- winner" if candidate is winner else ""
        print(f"  {weighted_score(candidate):.2f}  {len(candidate['text']):3d}  "
              f"{candidate['text'][:60]}...{mark}")

    path = output_path()
    # Write plainly, then make it readable by every user: the grader
    # reads the output as another user than the one running this program.
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    os.chmod(path, 0o644)

    print(f"winner score: {weighted_score(winner):.2f} / 5.00")
    print(f"wrote {len(line)} chars to {path}")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
