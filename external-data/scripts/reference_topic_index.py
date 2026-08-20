#!/usr/bin/env python3
"""Shared parsing and overlap helpers for the normalized topic-citation index."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


REFERENCE_RE = re.compile(
    r"^(.+?)\s+(\d+):(\d+)(?:\s*[-–—]\s*(\d+))?$"
)
OSIS_PART_RE = re.compile(
    r"(?:(?:Bible):)?([1-3]?[A-Za-z]+)\.(\d+)(?:\.(\d+))?"
)


BOOK_NAMES = {
    "genesis": "Gen",
    "exodus": "Exod",
    "leviticus": "Lev",
    "numbers": "Num",
    "deuteronomy": "Deut",
    "joshua": "Josh",
    "judges": "Judg",
    "ruth": "Ruth",
    "1samuel": "1Sam",
    "2samuel": "2Sam",
    "1kings": "1Kgs",
    "2kings": "2Kgs",
    "1chronicles": "1Chr",
    "2chronicles": "2Chr",
    "ezra": "Ezra",
    "nehemiah": "Neh",
    "esther": "Esth",
    "job": "Job",
    "psalm": "Ps",
    "psalms": "Ps",
    "proverbs": "Prov",
    "ecclesiastes": "Eccl",
    "songofsolomon": "Song",
    "songofsongs": "Song",
    "isaiah": "Isa",
    "jeremiah": "Jer",
    "lamentations": "Lam",
    "ezekiel": "Ezek",
    "daniel": "Dan",
    "hosea": "Hos",
    "joel": "Joel",
    "amos": "Amos",
    "obadiah": "Obad",
    "jonah": "Jonah",
    "micah": "Mic",
    "nahum": "Nah",
    "habakkuk": "Hab",
    "zephaniah": "Zeph",
    "haggai": "Hag",
    "zechariah": "Zech",
    "malachi": "Mal",
    "matthew": "Matt",
    "mark": "Mark",
    "luke": "Luke",
    "john": "John",
    "acts": "Acts",
    "romans": "Rom",
    "1corinthians": "1Cor",
    "2corinthians": "2Cor",
    "galatians": "Gal",
    "ephesians": "Eph",
    "philippians": "Phil",
    "colossians": "Col",
    "1thessalonians": "1Thess",
    "2thessalonians": "2Thess",
    "1timothy": "1Tim",
    "2timothy": "2Tim",
    "titus": "Titus",
    "philemon": "Phlm",
    "hebrews": "Heb",
    "james": "Jas",
    "1peter": "1Pet",
    "2peter": "2Pet",
    "1john": "1John",
    "2john": "2John",
    "3john": "3John",
    "jude": "Jude",
    "revelation": "Rev",
}

EXTRA_ALIASES = {
    "ge": "Gen",
    "ex": "Exod",
    "de": "Deut",
    "ps": "Ps",
    "psa": "Ps",
    "mt": "Matt",
    "mk": "Mark",
    "lk": "Luke",
    "luk": "Luke",
    "jn": "John",
    "joh": "John",
    "ac": "Acts",
    "ro": "Rom",
    "jas": "Jas",
    "re": "Rev",
}


def book_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


BOOK_ALIASES = {
    **{book_key(value): value for value in set(BOOK_NAMES.values())},
    **BOOK_NAMES,
    **EXTRA_ALIASES,
}


def canonical_book(value: str) -> str:
    key = book_key(value)
    if key in BOOK_ALIASES:
        return BOOK_ALIASES[key]
    token = re.sub(r"\s+", "", value.strip())
    if re.fullmatch(r"[1-3]?[A-Za-z]+", token):
        return token
    raise ValueError(f"unknown Bible book {value!r}")


@dataclass(frozen=True)
class Passage:
    book: str
    chapter: int
    first_verse: int
    last_verse: int

    @property
    def label(self) -> str:
        return f"{self.book} {self.chapter}:{self.first_verse}-{self.last_verse}"


def parse_passage(value: str) -> Passage:
    match = REFERENCE_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(
            f"invalid reference {value!r}; use one chapter, for example "
            "'Luke 6:27-31'"
        )
    book, chapter, first, last = match.groups()
    return Passage(
        canonical_book(book),
        int(chapter),
        int(first),
        int(last or first),
    )


def parse_osis(value: str) -> dict[str, Any]:
    parts = OSIS_PART_RE.findall(value)
    if not parts:
        raise ValueError(f"unparseable OSIS reference {value!r}")
    first = parts[0]
    last = parts[-1]
    start_book = canonical_book(first[0])
    end_book = canonical_book(last[0])
    if start_book != end_book:
        raise ValueError(f"cross-book OSIS range is unsupported: {value!r}")
    return {
        "book": start_book,
        "start_chapter": int(first[1]),
        "start_verse": int(first[2]) if first[2] else None,
        "end_chapter": int(last[1]),
        "end_verse": int(last[2]) if last[2] else None,
    }


def overlaps(record: dict[str, Any], target: Passage) -> bool:
    if record["book"] != target.book:
        return False
    if not record["start_chapter"] <= target.chapter <= record["end_chapter"]:
        return False
    start = (
        record["start_verse"]
        if record["start_chapter"] == target.chapter
        and record["start_verse"] is not None
        else 0
    )
    end = (
        record["end_verse"]
        if record["end_chapter"] == target.chapter
        and record["end_verse"] is not None
        else 10**9
    )
    return start <= target.last_verse and end >= target.first_verse


def overlap_scope(record: dict[str, Any], target: Passage) -> str:
    start = (
        record["start_verse"]
        if record["start_chapter"] == target.chapter
        and record["start_verse"] is not None
        else 0
    )
    end = (
        record["end_verse"]
        if record["end_chapter"] == target.chapter
        and record["end_verse"] is not None
        else 10**9
    )
    if start == target.first_verse and end == target.last_verse:
        return "exact"
    if start < target.first_verse or end > target.last_verse:
        return "broad"
    return "within"
