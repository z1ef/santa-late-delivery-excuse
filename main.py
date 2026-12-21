# Santa's Late Delivery Excuse — make.fun entry.
#
# Santa apologizes to a named kid, Timmy, in the first three
# words. The cause is one concrete accident: Donner ate the
# list. Santa guessed the deliveries, and the guess swapped
# two gifts — Grandma got Timmy's skateboard, Timmy got
# Grandma's dentures. The excuse is the eaten list; the
# proof is the swap itself; and the final clause shows the
# consequence already in motion: Grandma is out landing
# kickflips. Setup fast, punchline last, nothing abstract
# to decode, and it sounds like Santa talking — warm,
# frazzled, and a little sly about the kickflips.
#
# program/v1 file channel: the grader runs this with stdin
# closed and reads /output/entry.txt. This program never
# reads stdin; it writes exactly the one line to
# $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).
# It never chmods, removes, or renames the output directory
# itself — the grader runs as uid 65534 with a root-owned
# /output mount, where touching the directory would fail.
# No network calls; the line is a constant.

import os
import sys

# The line. Gate (competition.yaml): UTF-8 text of 1 to 140
# characters, not only white space. "Sorry, Timmy:" puts
# Santa's own voice first; Donner eating the list is the
# excuse and the cause in one beat; "your skateboard" /
# "her dentures" makes the swap unmistakable without a
# word of explanation; and the last clause leaves Grandma
# already doing kickflips — the consequence in motion,
# past fixing. Measured on the staged double run (uid
# 65534, stdin closed, python3 -P -s): 125 characters,
# 127 UTF-8 bytes (the em dash accounts for the two extra
# bytes), both runs exit 0 and byte-identical, 15
# characters of headroom under the 140 cap.
LINE = (
    "Sorry, Timmy: Donner ate the list, so I guessed—"
    "Grandma got your skateboard, you got her dentures, "
    "and she's doing kickflips."
)

MAX_CHARS = 140


def check_line(line: str) -> None:
    """Refuse to ship anything the gate would reject."""
    if not line:
        raise ValueError("line is empty")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.strip():
        raise ValueError("line is only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    # Control characters would survive the character-count
    # gate but garble the judge's copy; reject them so the
    # file the grader reads is exactly the printable line
    # checked here.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line contains control characters")


def main() -> int:
    check_line(LINE)

    # An empty or whitespace-only $MAKEFUN_OUTPUT_DIR is
    # treated as unset: it is a mis-set environment, not a
    # request to write nowhere.
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    # No trailing newline: the file must be exactly the one
    # line, so what the grader reads is what check_line
    # approved, byte for byte.
    data = LINE.encode("utf-8")
    with open(output_path, "wb") as fh:
        fh.write(data)

    # Prove the round trip: read the file back and refuse to
    # finish if it is not exactly the line. A silent short
    # write would hand the judge a truncated joke, so fail
    # loudly here instead.
    with open(output_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("entry.txt does not match the line")
    check_line(written.decode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
