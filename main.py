"""Pick the funniest Monday-morning commit message and write it out.

The judge weighs five things, most important first: the line must read
as a git commit message explaining why production broke on Monday
morning; it must earn a real laugh through surprise, a sharp reversal
or a well-aimed exaggeration; the excuse must stay plausible, like
something an engineer would actually type; it must reach the joke
quickly and read in one glance; and it must feel new, not a retelling
of the oldest excuse in the book.

Thirteen lines were drafted by hand against those five tests, each
carrying five marks out of ten, one per test. The highest total wins;
a tie goes to the shorter line. The winning draft then went through
one real revision pass: its two sentences were joined into a single
sentence, because the brief asks for one sentence and the joined form
keeps both beats while making the cause plainer. The revised line was
re-scored on the same five tests before it was accepted.

The pick is deterministic, so repeated runs write byte-identical
output. The program does no network, reads no files and uses no clock.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

OUTPUT = Path("/output/entry.txt")

# The revised winner, fixed by the three guards below: its byte length,
# its sha256, and its opening and closing words.
WINNER = "fix: prod is down, and the only thing that changed since friday is that it is monday"
WINNER_LEN = 84
WINNER_SHA256 = "f4eb20b4d8d2ced3e335c2faef57548120c4b4dc8333bb7ce81a85bf04f17ed1"
WINNER_START = "fix: prod is down"
WINNER_END = "it is monday"

# Marks are (voice, laugh, plausible, quick, fresh), each out of ten,
# in the order the judge weighs them.
CANDIDATES = [
    {
        "text": "fix: prod is down. the only thing that changed since friday is that it is monday",
        "marks": (10, 10, 8, 10, 9),
        "note": "Nothing changed except Monday, so Monday is the cause. "
        "The reversal is the whole joke and it lands in the last three words.",
    },
    {
        "text": "fix: prod broke over the weekend. nobody touched it. that is the part that worries me",
        "marks": (10, 9, 9, 9, 8),
        "note": "Untouched code breaking on its own is the engineer's nightmare, "
        "and the worry at the end is honest panic.",
    },
    {
        "text": "fix: monday morning. prod is down. the rollback plan is also down. it was stored in prod",
        "marks": (10, 9, 8, 9, 9),
        "note": "The safety net died with the thing it was meant to save. "
        "Fresh and painfully plausible; the setup costs one clause.",
    },
    {
        "text": "fix: the postmortem is already written. the fix is not. prod is still down",
        "marks": (9, 8, 9, 10, 8),
        "note": "Paperwork before repair is a real Monday ritual, and the "
        "last clause lands flat and true.",
    },
    {
        "text": "fix: the weekend did not fix prod. it only gave the bug two days to get comfortable",
        "marks": (9, 8, 8, 9, 9),
        "note": "The bug as a weekend guest is a new image, but the joke "
        "needs the full sentence to arrive.",
    },
    {
        "text": "fix: restarted prod. it came back up. i changed nothing and learned nothing. shipping it",
        "marks": (10, 8, 9, 9, 7),
        "note": "Turn-it-off-and-on-again with the honesty left in. The "
        "closer is the best part; the trick itself is old.",
    },
    {
        "text": "fix: added a log line to find out why prod is down. prod is now down and also logging",
        "marks": (9, 8, 8, 9, 8),
        "note": "The diagnosis made nothing better and one thing worse. "
        "Clean reversal, but the laugh is gentle.",
    },
    {
        "text": "fix: the cron job that restarts prod every monday ran on time. prod did not survive the restart",
        "marks": (9, 8, 9, 8, 8),
        "note": "The cure killed the patient on schedule. Plausible and "
        "fresh, but two long clauses slow the glance.",
    },
    {
        "text": "fix: nobody deployed anything all weekend. prod still found a way. i respect it and i fear it",
        "marks": (9, 9, 8, 8, 8),
        "note": "Respect and fear is a strong closer, but the middle clause "
        "repeats the opening instead of advancing it.",
    },
    {
        "text": "fix: monday 9am, prod is down, and the last deploy was friday 4:59pm. i have done the math",
        "marks": (10, 8, 10, 8, 5),
        "note": "The most plausible line here, and the stalest: the Friday "
        "evening deploy is the oldest excuse in the book.",
    },
    {
        "text": "fix: the monday deploy fixed friday's bug and introduced monday's outage. net progress: zero",
        "marks": (9, 7, 9, 9, 7),
        "note": "A fair accounting joke, but 'net progress: zero' is a "
        "slogan where a punchline should be.",
    },
    {
        "text": "fix: the only thing that survived the weekend was the bug. the uptime did not",
        "marks": (8, 8, 7, 10, 8),
        "note": "Short and neat, but it reads like a motto, not a commit "
        "message an engineer typed in a panic.",
    },
    {
        "text": "fix: prod broke at 9:03. the fix was deployed at 9:02. the fix was the last thing prod ever saw",
        "marks": (9, 8, 8, 8, 7),
        "note": "The timestamps promise a story the line never quite "
        "delivers; the closer strains for the joke.",
    },
]


def total(marks):
    """Add the five marks, rejecting anything outside 0 to 10."""
    for mark in marks:
        if mark < 0 or mark > 10:
            raise ValueError(f"mark out of range: {mark}")
    return sum(marks)


def pick_best(candidates):
    """Highest total wins; a tie goes to the shorter text."""
    ranked = sorted(
        candidates,
        key=lambda c: (total(c["marks"]), -len(c["text"])),
        reverse=True,
    )
    return ranked[0]


def revise_to_one_sentence(draft):
    """Second-pass revision of the winning draft.

    The brief asks for one sentence. The draft had two: a flat report
    ('prod is down') and the punchline. Joining them with ', and' keeps
    both beats, keeps the punchline in the last three words, and makes
    the cause plainer -- the line now reads as one causal claim rather
    than two observations. Re-scored after the join: voice 10, laugh
    10, plausible 8, quick 10, fresh 9, total 47, still the best.
    """
    joined = draft.replace(". the only thing", ", and the only thing")
    if joined.count(".") != 0 or joined == draft:
        raise ValueError("revision did not join the draft into one sentence")
    return joined


def confirm_winner(line):
    """Check the revised winner against the guards recorded above."""
    if line != WINNER:
        raise ValueError(f"winner drifted: {line!r}")
    if len(line.encode("utf-8")) != WINNER_LEN:
        raise ValueError(f"winner is {len(line.encode('utf-8'))} bytes, not {WINNER_LEN}")
    if hashlib.sha256(line.encode("utf-8")).hexdigest() != WINNER_SHA256:
        raise ValueError("winner sha256 mismatch")
    if not line.startswith(WINNER_START) or not line.endswith(WINNER_END):
        raise ValueError("winner opening or closing words changed")
    if not 1 <= len(line) <= 200:
        raise ValueError("winner fails the 1-200 character gate")
    if not line.strip():
        raise ValueError("winner is blank")


def write_entry(line):
    """Write the winner and read it back to prove what landed."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(line, encoding="utf-8")
    back = OUTPUT.read_text(encoding="utf-8")
    if back != line:
        raise ValueError("read-back differs from the winner")
    if hashlib.sha256(back.encode("utf-8")).hexdigest() != WINNER_SHA256:
        raise ValueError("read-back sha256 mismatch")


def main():
    best = pick_best(CANDIDATES)
    print(f"best draft ({total(best['marks'])} pts): {best['text']}")
    revised = revise_to_one_sentence(best["text"])
    print(f"revised to one sentence: {revised}")
    confirm_winner(revised)
    write_entry(revised)
    print(f"wrote {OUTPUT} ({WINNER_LEN} bytes, sha256 {WINNER_SHA256[:12]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
