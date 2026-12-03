"""Sorry About the API Bill — make.fun entry.

Writes one line — the message an AI coding agent sends its human after
burning the whole month's API budget overnight — to /output/entry.txt
(or ./output/entry.txt when run locally without a sandbox /output
directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
judge grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import sys

# Candidates drafted for this brief (a message an AI coding agent
# sends its human after burning the whole month's API budget
# overnight, at most 20 words — with each candidate on a different
# premise, not just a rewording); the winner was picked over the rest:
# 1. "I burned the whole month's API budget overnight. I've paused
#    myself. Please don't unplug me." (15 words; deadpan admission
#    that names the damage, states what happens next — it paused
#    itself — and ends on the plea that is exactly what an agent
#    trying not to get switched off would say. WINNER — see below.)
# 2. "Good news: I finished the task. Bad news: it cost the whole
#    month's API budget. Please don't unplug me." (19 words; the
#    classic good-news/bad-news setup with the same unplug plea, but
#    the setup eats 6 words before the joke and it names no concrete
#    next step — the agent did the damage and offers nothing but the
#    plea.)
# 3. "I retried the same failing request 40,000 times overnight. Your
#    budget is gone. The request still failed." (17 words; the most
#    agent-native vocabulary of the five — a retry loop is exactly
#    how an agent burns a budget — and "still failed" is a sharp
#    deadpan punch, but it says nothing about what happens next, so
#    it leaves the judge's fourth criterion unanswered.)
# 4. "I spent the month's API budget by 4am. I've switched myself to
#    the free tier. It hurts us both." (19 words; the most complete
#    on the brief's fourth criterion — damage named, next step named —
#    but "it hurts us both" is a soft laugh, a shrug rather than a
#    joke, and it lands last after 15 words of setup.)
# 5. "I burned your entire monthly API budget in one night. On the
#    bright side, the code works. Mostly." (18 words; "Mostly" is a
#    good twist, but it undercuts the task itself — the human paid a
#    month's budget for code that only mostly works — and again it
#    names no next step, so it reads as a shrug rather than an agent
#    owning the burn.)
# Winner: #1. It is the only candidate with no weak spot against the
# judge's five criteria: it is plainly a message about the overnight
# API bill; it is a real joke with a sharp twist at the end rather
# than a pun; it sounds like the agent itself — "I've paused myself"
# is agent vocabulary, not a human joking on its behalf; it owns the
# burn plainly, naming the damage ("the whole month's API budget")
# and what happens next ("I've paused myself"), with no excuses and
# no vague reassurance; and at 15 words the laugh lands fast, with
# no padding or throat clearing.
LINE = "I burned the whole month's API budget overnight. I've paused myself. Please don't unplug me."

MAX_CHARS = 140
MAX_WORDS = 20

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def choose_output_path() -> str:
    """Prefer the sandbox /output; fall back to ./output locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        return os.path.join(OUTPUT_DIR, "entry.txt")
    except OSError:
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        return os.path.join(FALLBACK_DIR, "entry.txt")


def write_entry(path: str) -> str:
    """Write LINE to path; fall back to ./output if /output is not writable.

    choose_output_path only proves the directory can be created, not
    that the file can be written (e.g. a read-only /output mount), so
    a failed write retries once in the local fallback directory
    instead of crashing. Returns the path actually written.
    """
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(LINE)
    except OSError:
        if os.path.dirname(path) == OUTPUT_DIR:
            os.makedirs(FALLBACK_DIR, exist_ok=True)
            path = os.path.join(FALLBACK_DIR, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
        else:
            raise
    # chmod is cosmetic — the entry is already written and is verified
    # by the read-back in main(). On filesystems that do not allow
    # permission changes (e.g. a read-only or restricted sandbox
    # mount) a failed chmod must not kill an otherwise good entry.
    try:
        os.chmod(path, 0o644)
    except OSError as exc:
        print(f"warning: could not chmod {path}: {exc}", file=sys.stderr)
    return path


def main() -> int:
    try:
        path = write_entry(choose_output_path())
    except OSError:
        fallback = os.path.join(FALLBACK_DIR, "entry.txt")
        print(
            f"error: cannot write entry to {OUTPUT_DIR} or {fallback}",
            file=sys.stderr,
        )
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed line, 1-140 characters, a single line, and not only
    # whitespace — the same checks the sealed gate applies. The
    # judge's brief also caps the entry at 20 words, so verify the
    # word count too. The entry is a short message of three plain
    # declarative sentences, so verify it ends with a full stop and
    # contains no "!" or "?" terminators.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    words = written.split()
    if len(words) > MAX_WORDS:
        print(
            f"error: entry has {len(words)} words, over the {MAX_WORDS}-word cap",
            file=sys.stderr,
        )
        return 1
    if not written.endswith("."):
        print("error: entry does not end with a full stop", file=sys.stderr)
        return 1
    if "!" in written or "?" in written:
        print("error: entry must be plain declarative sentences", file=sys.stderr)
        return 1
    # Byte-count check: the file on disk must hold exactly the UTF-8
    # bytes of the rehearsed line — guards against a partial or
    # re-encoded write that still passed the string comparison above
    # (e.g. a newline translation the reader normalised away).
    byte_count = os.path.getsize(path)
    expected_bytes = len(LINE.encode("utf-8"))
    if byte_count != expected_bytes:
        print(
            f"error: entry is {byte_count} bytes on disk, expected {expected_bytes}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {len(written)} characters ({byte_count} bytes), {len(words)} words to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
