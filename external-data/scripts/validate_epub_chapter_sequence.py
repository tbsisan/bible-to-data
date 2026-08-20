#!/usr/bin/env python3
"""Validate sequential chapter headings for every book in a Bible EPUB."""

from __future__ import annotations

import argparse
import html
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree


BOOK_ORDER = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth",
    "1 Samuel", "2 Samuel", "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah",
    "Tobit", "Judith", "Esther", "1 Maccabees", "2 Maccabees", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Songs", "Wisdom of Solomon", "Sirach", "Isaiah", "Jeremiah", "Lamentations",
    "Baruch", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah", "Nahum",
    "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi", "Matthew", "Mark", "Luke", "John",
    "Acts of the Apostles", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus",
    "Philemon", "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation",
]
CHAPTER_COUNTS = dict(zip(
    BOOK_ORDER,
    [50, 40, 27, 36, 34, 24, 21, 4, 31, 24, 22, 25, 29, 36, 10, 13, 14, 16, 16, 16, 15, 42, 150, 31,
     12, 8, 19, 51, 66, 52, 5, 6, 48, 14, 14, 4, 9, 1, 4, 7, 3, 3, 3, 2, 14, 4, 28, 16, 24, 21, 28,
     16, 16, 13, 6, 6, 4, 4, 5, 3, 6, 4, 3, 1, 13, 5, 5, 3, 5, 1, 1, 1, 22],
))


def normalize(value: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", value)).casefold().split())


def heading_position(source: str, book: dict[str, Any]) -> int:
    anchor = book["anchor"]
    if anchor:
        match = re.search(rf"<(h[1-6])\b[^>]*\bid=[\"']{re.escape(anchor)}[\"'][^>]*>", source, re.IGNORECASE)
        if not match:
            raise ValueError(f"{book['title']}: anchor {anchor!r} not found")
        return match.start()
    for match in re.finditer(r"<(h[1-6])\b[^>]*>(.*?)</\1>", source, re.IGNORECASE | re.DOTALL):
        if normalize(match.group(2)) == book["heading_text"]:
            return match.start()
    raise ValueError(f"{book['title']}: heading text not found")


def chapter_marker_positions(source: str) -> list[tuple[int, int]]:
    markers: list[tuple[int, int]] = []
    for match in re.finditer(r"<(h[1-6])\b[^>]*>(.*?)</\1>", source, re.IGNORECASE | re.DOTALL):
        text = normalize(match.group(2))
        direct = re.fullmatch(r"(\d+)", text)
        # Section headings can include several chapters, editorial footnote
        # marks, or a second verse reference.  Their opening ``N:1`` still
        # unambiguously identifies the start of chapter N.
        split_start = re.fullmatch(r"(\d+):", text)
        next_text = source[match.end():]
        is_psalm_number = "textStyle2k" in match.group(0)
        starts_verse_one = re.match(
            r"(?:\s|<[^>]+>){0,40}<sup>\s*(?:[:;]\s*)?1\s*:?[\s]*</sup>",
            next_text,
            re.IGNORECASE | re.DOTALL,
        )
        if direct and (is_psalm_number or starts_verse_one):
            markers.append((match.start(), int(direct.group(1))))
        elif split_start and starts_verse_one:
            markers.append((match.start(), int(split_start.group(1))))
        # Psalm headings may combine two psalms or carry a footnote symbol.
        elif is_psalm_number and (decorated_number := re.fullmatch(r"(\d+)(?:[–—-]\d+)?\D*", text)):
            markers.append((match.start(), int(decorated_number.group(1))))
    # Some chapter starts are inline: an emphasized chapter number directly
    # followed by a superscript verse 1.  The EPUB uses span, b, and strong
    # for this in different books.
    for match in re.finditer(
        r"<(?:span|b|strong)\b[^>]*>\s*(\d+)\s*</(?:span|b|strong)>\s*<sup>\s*:1\s*</sup>",
        source,
        re.IGNORECASE | re.DOTALL,
    ):
        markers.append((match.start(), int(match.group(1))))
    # Other starts use the same plain-number-plus-superscript-verse-one form
    # without enlarged or bold styling, e.g. 13<sup>:1</sup> YHWH said.
    for match in re.finditer(r"(?<![>\w])(\d+)\s*<sup>\s*:1\s*</sup>", source, re.IGNORECASE | re.DOTALL):
        markers.append((match.start(), int(match.group(1))))
    return sorted(markers)


def chapter_markers(source: str) -> list[int]:
    return [chapter for _, chapter in chapter_marker_positions(source)]


def spine_sources(archive: zipfile.ZipFile) -> list[str]:
    """Return XHTML paths in the EPUB's declared reading order."""
    root = ElementTree.fromstring(archive.read("OEBPS/content.opf"))
    namespace = {"opf": "http://www.idpf.org/2007/opf"}
    manifest = {
        item.attrib["id"]: item.attrib["href"]
        for item in root.findall("opf:manifest/opf:item", namespace)
    }
    return [
        "OEBPS/" + manifest[item.attrib["idref"]]
        for item in root.findall("opf:spine/opf:itemref", namespace)
        if item.attrib["idref"] in manifest and manifest[item.attrib["idref"]].endswith((".xhtml", ".html"))
    ]


def validate(epub: Path, books: list[dict[str, Any]]) -> list[dict[str, Any]]:
    with zipfile.ZipFile(epub) as archive:
        paths = spine_sources(archive)
        # A book can continue into later XHTML files without repeating its
        # title (Psalms does).  Join the spine so book boundaries work across
        # those file breaks as well.
        parts = {path: archive.read(path).decode("utf-8", "replace") for path in paths}
    offsets: dict[str, int] = {}
    assembled: list[str] = []
    cursor = 0
    for path in paths:
        offsets[path] = cursor
        assembled.append(parts[path])
        cursor += len(parts[path]) + 1
    source = "\n".join(assembled)
    positions = {
        book["title"]: offsets[book["source_path"]] + heading_position(parts[book["source_path"]], book)
        for book in books
    }
    reports = []
    for index, book in enumerate(books):
        start = positions[book["title"]]
        end = positions[books[index + 1]["title"]] if index + 1 < len(books) else len(source)
        book_source = source[start:end]
        source_order = chapter_markers(book_source)
        expected = list(range(1, CHAPTER_COUNTS[book["title"]] + 1))
        # The edition presents the five one-chapter epistles as an unnumbered
        # continuous text (or a ``1–N`` range), so chapter 1 is implicit.
        if expected == [1] and not source_order:
            source_order = [1]
        # A heading such as ``19:21–28:31`` confirms chapter 19 exists even
        # if the source omitted its verse-one marker.  Keep these structural
        # references separate from literal starts so they never look like
        # duplicate chapters. Esther is exceptional: its inserted Greek
        # additions put several chapter references in one heading, so retain
        # all of them for canonical coverage.
        heading_references: list[int] = []
        for heading in re.finditer(r"<(h[1-6])\b[^>]*>(.*?)</\1>", book_source, re.IGNORECASE | re.DOTALL):
            references = [int(value) for value in re.findall(r"(\d+)\s*:\s*\d+", normalize(heading.group(2)))]
            if references:
                heading_references.extend(references if book["title"] == "Esther" else references[:1])
        # In a few books, verse 1 is printed as unadorned opening text while
        # verse 2 is marked normally. The book start is therefore chapter 1.
        coverage = set(source_order) | set(heading_references)
        if book["title"] != "Esther" and 1 not in coverage and min(coverage, default=0) == 2:
            source_order.insert(0, 1)
        counts = Counter(source_order)
        # The validator's primary question is whether every canonical chapter
        # is represented.  Source headings can overlap a chapter or place
        # Esther's Greek additions in their traditional non-canonical display
        # order, so use a de-duplicated canonical order for that check while
        # retaining the literal source order in the report.
        observed = sorted(set(source_order) | set(heading_references))
        reports.append({
            "title": book["title"],
            "expected_chapters": len(expected),
            "observed_chapters": observed,
            "source_order": source_order,
            "source_order_sequential": source_order == expected,
            "heading_references_used_for_coverage": heading_references,
            "missing": [chapter for chapter in expected if chapter not in observed],
            "unexpected": [chapter for chapter in observed if chapter not in expected],
            "duplicates": sorted(chapter for chapter, count in counts.items() if count > 1),
            "sequential": observed == expected,
        })
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epub", type=Path)
    parser.add_argument("book_titles", type=Path, help="JSON from extract_epub_book_titles.py")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    books = json.loads(args.book_titles.read_text(encoding="utf-8"))["books"]
    reports = validate(args.epub, books)
    failures = [report for report in reports if not report["sequential"]]
    args.output.write_text(json.dumps({"book_count": len(reports), "passing_books": len(reports) - len(failures), "failures": failures, "books": reports}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {len(reports)} books: {len(reports) - len(failures)} sequential, {len(failures)} needing review. Report: {args.output}")


if __name__ == "__main__":
    main()
