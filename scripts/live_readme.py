#!/usr/bin/env python3
"""Rewrite the LIVE block in README.md.

The block is deterministic for a given date in IST, so running the job twice
on the same day produces no diff and no second commit.

Usage: python3 scripts/live_readme.py README.md [--date YYYY-MM-DD] [--print]
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import pathlib
import sys

START = "<!-- LIVE:START -->"
END = "<!-- LIVE:END -->"
TZ_NAME = "Asia/Kolkata"

# Plaintext lines. The puzzle shows one of them encoded; the answer sits in a fold.
LINES = [
    "Absence of evidence is not evidence of absence.",
    "Verify, then trust. Never the other way round.",
    "Every image is a claim until it is geolocated.",
    "The first casualty of a rumour is the timestamp.",
    "Archive it before you argue about it.",
    "Three sources agreeing is a pattern, not proof.",
    "A shadow knows the hour better than a caption does.",
    "Separate what is confirmed, assessed, and unknown.",
    "Metadata lies politely.",
    "Show the reasoning, not just the conclusion.",
    "A pixel is a witness with a bad memory.",
    "Read the primary source or say you did not.",
    "Corroboration is a habit, not an event.",
    "The map is not the ground, and the caption is not the place.",
]

CURRENTLY = [
    ("researching how misleading narratives spread during regional security events",
     "building a repeatable workflow for archiving and verifying open-source evidence",
     "working through the MCA at IGNOU"),
    ("reading primary sources before the threads do",
     "sharpening a geolocation workflow: terrain, shadows, then landmarks",
     "practising SQL on messy event data"),
    ("testing how fast a claim travels before it is checked",
     "writing up worked geolocation examples from first clue to final fix",
     "learning TypeScript by breaking my own dashboards"),
    ("comparing archive snapshots of pages that quietly changed",
     "tidying a verification checklist so it survives contact with a deadline",
     "reading up on disinformation case studies"),
]


def rot13(text: str) -> str:
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + 13) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + 13) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def atbash(text: str) -> str:
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr(219 - ord(ch)))
        elif "A" <= ch <= "Z":
            out.append(chr(155 - ord(ch)))
        else:
            out.append(ch)
    return "".join(out)


def caesar(text: str, k: int) -> str:
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def reverse(text: str) -> str:
    return " ".join(word[::-1] for word in text.split(" ")[::-1])


def b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


CIPHERS = [
    ("ROT13", "every letter moved 13 places down the alphabet", rot13),
    ("Atbash", "the alphabet mirrored: A becomes Z", atbash),
    ("Caesar +7", "every letter shifted seven places forward", lambda s: caesar(s, 7)),
    ("Base64", "not a cipher: decode it", b64),
    ("Reversed", "read it backwards", reverse),
]


def today_ist() -> dt.date:
    try:
        from zoneinfo import ZoneInfo

        return dt.datetime.now(dt.timezone.utc).astimezone(ZoneInfo(TZ_NAME)).date()
    except Exception:
        return dt.datetime.now(dt.timezone.utc).date()


def build_block(day: dt.date) -> str:
    doy = day.timetuple().tm_yday
    year = day.year
    total = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365

    line = LINES[doy % len(LINES)]
    name, hint, fn = CIPHERS[(doy // 2) % len(CIPHERS)]
    encoded = fn(line)

    research, build, study = CURRENTLY[(doy // 3) % len(CURRENTLY)]

    pct = round(100 * doy / total)
    filled = max(0, min(20, int(20 * doy / total)))
    bar = "\u2588" * filled + "\u2591" * (20 - filled)

    return "\n".join(
        [
            f"### \U0001F9E9 Puzzle · day {doy} of {year}",
            "",
            f"> `{encoded}`",
            "",
            f"<sub>{name} · {hint} · the answer is one click down</sub>",
            "",
            "<details>",
            "<summary>Reveal today's line</summary>",
            "",
            f"**{line}**",
            "",
            "</details>",
            "",
            f"<sub>Currently: {research}, {build}, {study}</sub>",
            "",
            f"<sub>{year} progress {bar} {pct}% · next puzzle at 07:47 IST</sub>",
        ]
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("readme", nargs="?", default="README.md")
    ap.add_argument("--date", help="YYYY-MM-DD, for testing")
    ap.add_argument("--print", action="store_true", help="print the block only")
    args = ap.parse_args()

    day = dt.date.fromisoformat(args.date) if args.date else today_ist()
    block = build_block(day)

    if args.print:
        print(block)
        return 0

    path = pathlib.Path(args.readme)
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print(f"markers missing in {path}", file=sys.stderr)
        return 1

    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    path.write_text(f"{head}{START}\n{block}\n{END}{tail}", encoding="utf-8")
    print(f"live block updated for {day.isoformat()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
