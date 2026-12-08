#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner — make.fun entry.

The program writes a single line that a CAPTCHA challenge says to the
human trying to prove they are not a robot. The line is the machine's
own voice: a bored little gatekeeper, politely suspicious, faintly
smug, and holding a very small amount of power over the human in front
of it.

Run it:

    python3 main.py

It writes the line to ``$MAKEFUN_OUTPUT_DIR/entry.txt`` (or
``./output/entry.txt`` when that variable is unset), then reads the
file back and checks it byte for byte. ``python3 main.py --self-test``
runs the gate checks against a set of edge cases instead.
"""

import os
import sys

# The gate for this bounty: 1 to 200 characters, a single line, not
# only whitespace. (RULES.txt, "The gate".)
FLOOR = 1
CEILING = 200

# The line, kept in four pieces so each beat of the joke stays visible:
# the verdict, the (absent) enthusiasm, the permanent suspicion, and
# the fake-polite threat that closes it.
OPENING = "Humanity: confirmed."
MOOD = "Enthusiasm: none."
WATCH = "Suspicion: permanent."
FAREWELL = "Please enjoy the internet before I change my mind."


def build_line():
    """Join the four beats into the one line the CAPTCHA speaks."""
    return " ".join((OPENING, MOOD, WATCH, FAREWELL))


def gate_problems(text):
    """Return a list of the ways *text* breaks the bounty gate."""
    faults = []
    if not isinstance(text, str):
        return ["not text"]
    if len(text) < FLOOR:
        faults.append("too short: %d characters" % len(text))
    if len(text) > CEILING:
        faults.append("too long: %d characters" % len(text))
    if text != text.strip():
        faults.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        faults.append("more than one line")
    bad_chars = [ch for ch in text if ord(ch) < 32]
    if bad_chars:
        faults.append(
            "control character present: U+%04X" % ord(bad_chars[0])
        )
    if not any(ch.isalpha() for ch in text):
        faults.append("no letters at all")
    if text.strip() == "":
        faults.append("only whitespace")
    return faults


def write_entry(folder):
    """Write the line to ``entry.txt`` inside *folder* and verify it."""
    line = build_line()
    faults = gate_problems(line)
    if faults:
        raise SystemExit("line fails the gate: " + "; ".join(faults))
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    with open(target, "rb") as handle:
        stored = handle.read()
    if stored != line.encode("utf-8"):
        raise SystemExit("read-back mismatch: entry.txt is not the line")
    print("wrote %s (%d characters)" % (target, len(line)))
    return target


def self_test():
    """Check the gate against edge cases; exit non-zero on surprise."""
    line = build_line()
    cases = [
        ("the line itself", line, True),
        ("empty string", "", False),
        ("whitespace only", "   ", False),
        ("one character over the ceiling", "x" * 201, False),
        ("ceiling with letters", "a" * 199 + "b", True),
        ("ceiling without letters", "7" * 200, False),
        ("one-character minimum", "Q", True),
        ("control character inside", "Human\x01ity", False),
        ("tab inside", "Human\tity", False),
        ("trailing space", line + " ", False),
        ("leading space", " " + line, False),
        ("two lines", "Humanity: confirmed.\nEnthusiasm: none.", False),
        ("no letters at all", "1234567890!?.,", False),
        ("line plus newline", line + "\n", False),
    ]
    bad = 0
    for name, sample, should_pass in cases:
        faults = gate_problems(sample)
        passed = not faults
        mark = "ok " if passed == should_pass else "FAIL"
        if passed != should_pass:
            bad += 1
        print("%s %-32s pass=%s faults=%s" % (mark, name, passed, faults))
    print("%d/%d cases as expected" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    write_entry(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
