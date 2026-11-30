# One line out: replay the pick, squeeze the winner into a single
# sentence, and write it to /output/entry.txt. The pick is replayed
# from thirteen hand-scored drafts, and the winner is checked by
# length, hash and edges before the write and read back after it.

from hashlib import sha256 as _sha
import pathlib

OUT = pathlib.Path("/output") / "entry.txt"
WINNER = (
    "fix: prod is down, and the only thing "
    "that changed since friday is that it is monday"
)
WINNER_HASH = (
    "f4eb20b4d8d2ced3e335c2faef57548120"
    "c4b4dc8333bb7ce81a85bf04f17ed1"
)

# A draft is a line, five marks, and a note on why it earned them.
# The marks run voice, laugh, plausible, quick, fresh; the highest
# total wins, and a tie goes to the shorter line.
DRAFTS = [
    (
        "fix: prod is down. the only thing that changed since friday is that it is monday",
        (10, 10, 8, 10, 9),
        "Monday is the only suspect left, so Monday did it.",
    ),
    (
        "fix: prod stopped overnight and left no note, which feels personal",
        (9, 8, 8, 9, 8),
        "A silent overnight death reads like a grudge.",
    ),
    (
        "fix: the monday restart cron ran on time. prod did not survive being helped",
        (9, 8, 8, 8, 9),
        "The cure killed the patient right on schedule.",
    ),
    (
        "fix: rolled back to friday's build. friday's build is down too now",
        (10, 8, 7, 10, 8),
        "The safety net fell with the thing it held.",
    ),
    (
        "fix: uptime ended at 9:01 and the weekend refuses to say what it saw",
        (8, 8, 8, 9, 8),
        "A witness that will not talk is a second outage.",
    ),
    (
        "fix: the alert went off at 9am. the on-call human went off slightly later",
        (9, 8, 9, 9, 7),
        "Two alarms, one human, no fix yet.",
    ),
    (
        "fix: status page is green. prod disagrees, loudly, in the logs",
        (9, 8, 8, 9, 8),
        "The dashboard is calm and wrong at once.",
    ),
    (
        "fix: zero deploys all weekend. prod broke anyway, out of habit",
        (9, 8, 9, 9, 8),
        "Nothing changed, so the break feels routine.",
    ),
    (
        "fix: the fix for friday is ready. it is stuck behind the outage it caused",
        (9, 8, 8, 9, 8),
        "The rescue is trapped behind its own damage.",
    ),
    (
        "fix: standup is cancelled. prod already gave its update and it is one word: down",
        (9, 8, 8, 8, 8),
        "The shortest status update of the quarter.",
    ),
    (
        "fix: prod is down and so is the coffee machine. we are triaging in that order",
        (9, 8, 7, 9, 8),
        "Two outages, one honest priority list.",
    ),
    (
        "fix: added logging to catch the bug. the bug is now the only thing still working",
        (9, 8, 8, 9, 7),
        "The diagnosis outlived the patient.",
    ),
    (
        "fix: shipped the fix at 9:01. prod stopped at 9:03. correlation is doing heavy lifting",
        (9, 8, 9, 8, 8),
        "Two minutes apart is a strong hint, not proof.",
    ),
]


def _marks_total(draft):
    marks = draft[1]
    if len(marks) != 5:
        raise ValueError("a draft needs exactly five marks")
    total = 0
    for value in marks:
        if not 0 <= value <= 10:
            raise ValueError("a mark fell outside 0 to 10")
        total += value
    return total


def _choose(drafts):
    ranked = sorted(drafts, key=lambda d: (_marks_total(d), -len(d[0])), reverse=True)
    winner = ranked[0]
    return winner


def _table(drafts):
    ordered = sorted(drafts, key=lambda d: (-_marks_total(d), len(d[0])))
    for draft in ordered[:3]:
        print(f"  {_marks_total(draft):2d} pts  {draft[0]}")
        print(f"         -- {draft[2]}")


def _squeeze(draft):
    single = draft.replace(". the only thing", ", and the only thing")
    if single == draft or "." in single:
        raise ValueError("the draft did not squeeze into one sentence")
    return single


def _guard(line):
    if WINNER != line:
        raise ValueError("the winner drifted")
    raw = line.encode("utf-8")
    if len(raw) != 84:
        raise ValueError("the winner is not 84 bytes")
    if _sha(raw).hexdigest() != WINNER_HASH:
        raise ValueError("the winner hash mismatch")
    if not line.startswith("fix: prod is down"):
        raise ValueError("the winner lost its opening")
    if not line.endswith("it is monday"):
        raise ValueError("the winner lost its ending")
    if not line.strip() or len(line) > 200:
        raise ValueError("the winner fails the length gate")


def _write_out(line):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(line, encoding="utf-8")
    back = OUT.read_text(encoding="utf-8")
    if line != back:
        raise ValueError("the read-back differs from the winner")
    if _sha(back.encode("utf-8")).hexdigest() != WINNER_HASH:
        raise ValueError("the read-back hash mismatch")


def run():
    top = _choose(DRAFTS)
    again = _choose(DRAFTS)
    if top != again:
        raise ValueError("the pick is not deterministic")
    print("top three drafts:")
    _table(DRAFTS)
    print(f"best draft ({_marks_total(top)} pts): {top[0]}")
    line = _squeeze(top[0])
    print(f"one sentence: {line}")
    _guard(line)
    _write_out(line)
    print(f"wrote {OUT} ({len(line.encode('utf-8'))} bytes)")


run()
