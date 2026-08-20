#!/usr/bin/env python3
"""Render The Inclusive Bible EPUB as marker-formatted plain text.

This uses the canonical book map and chapter-recognition rules used by the
EPUB audit, rather than relying on the PDF's visual typography.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

from bs4 import BeautifulSoup

from validate_epub_chapter_sequence import (
    CHAPTER_COUNTS,
    chapter_marker_positions,
    heading_position,
    spine_sources,
)


def heading_references(source: str, *, all_references: bool) -> list[tuple[int, int]]:
    """Return chapter references carried by structural XHTML headings."""
    found: list[tuple[int, int]] = []
    for match in re.finditer(r"<(h[1-6])\b[^>]*>(.*?)</\1>", source, re.IGNORECASE | re.DOTALL):
        text = BeautifulSoup(match.group(2), "html.parser").get_text(" ", strip=True)
        references = [int(value) for value in re.findall(r"(\d+)\s*:\s*\d+", text)]
        if references:
            found.extend((match.start(), number) for number in (references if all_references else references[:1]))
    return found


def marker_positions(book_source: str, title: str) -> list[tuple[int, int]]:
    """Combine literal starts and structural ranges into one marker per chapter."""
    candidates = chapter_marker_positions(book_source)
    candidates += heading_references(book_source, all_references=title == "Esther")
    expected = set(range(1, CHAPTER_COUNTS[title] + 1))
    first_positions: dict[int, int] = {}
    for position, chapter in sorted(candidates):
        if chapter in expected:
            first_positions.setdefault(chapter, position)
    # The edition leaves chapter 1 unadorned in a few books and presents the
    # one-chapter letters as continuous text. Their book opening is chapter 1.
    if 1 not in first_positions:
        first_positions[1] = 0
    return sorted((position, chapter) for chapter, position in first_positions.items())


def render_html(source: str, markers: list[tuple[int, int]]) -> str:
    """Insert marker sentinels before converting the XHTML fragment to text."""
    pieces: list[str] = []
    cursor = 0
    for position, chapter in markers:
        pieces.append(source[cursor:position])
        pieces.append(f"\n\n@@@CHAPTER:{chapter}@@@\n\n")
        cursor = position
    pieces.append(source[cursor:])
    soup = BeautifulSoup("".join(pieces), "html.parser")
    for element in soup(["script", "style", "head"]):
        element.decompose()
    # ``space1`` immediately after a break is a typesetting continuation
    # indent, not a meaningful poetic line break (e.g. ``great things for /
    # me``). Join only this specific pattern and retain all other <br> lines.
    for space in soup.find_all("span", class_=re.compile(r"\bspace\d+\b")):
        previous = space.previous_sibling
        whitespace: list[object] = []
        while isinstance(previous, str) and not previous.strip():
            whitespace.append(previous)
            previous = previous.previous_sibling
        if getattr(previous, "name", None) == "br":
            previous.replace_with(" ")
            for item in whitespace:
                item.replace_with("")
            space.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    # Preserve authored paragraph/poetry breaks, but do not put a newline
    # between inline elements. In particular, <sup>2</sup> is a verse anchor,
    # not a line of text by itself.
    for element in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"]):
        element.append("\n\n")
    text = soup.get_text("")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    compact: list[str] = []
    for line in lines:
        if line:
            compact.append(line)
        elif compact and compact[-1]:
            compact.append("")
    text = "\n".join(compact).strip()
    text = re.sub(r"@@@CHAPTER:(\d+)@@@", r"--- Chapter \1 ---", text)
    # The source marker itself is often still present immediately afterward.
    text = re.sub(
        r"(?m)(--- Chapter (\d+) ---)\n+(?:\2\s*)?[:;]?\s*1:?",
        r"\1\n1",
        text,
    )
    return text


def strip_opening_book_heading(text: str, heading_text: str) -> str:
    """Avoid repeating the XHTML's book heading after our canonical marker."""
    lines = text.splitlines()
    expected = " ".join(heading_text.casefold().split())
    for index, line in enumerate(lines):
        if not line:
            continue
        if " ".join(line.casefold().split()) == expected:
            del lines[index]
        break
    return "\n".join(lines).lstrip()


def extract(epub: Path, book_titles: Path) -> str:
    books = json.loads(book_titles.read_text(encoding="utf-8"))["books"]
    with zipfile.ZipFile(epub) as archive:
        paths = spine_sources(archive)
        parts = {path: archive.read(path).decode("utf-8", "replace") for path in paths}
    offsets: dict[str, int] = {}
    assembled: list[str] = []
    cursor = 0
    for path in paths:
        offsets[path] = cursor
        assembled.append(parts[path])
        cursor += len(parts[path]) + 1
    source = "\n".join(assembled)
    starts = [offsets[book["source_path"]] + heading_position(parts[book["source_path"]], book) for book in books]

    rendered: list[str] = []
    for index, book in enumerate(books):
        fragment = source[starts[index]:starts[index + 1] if index + 1 < len(starts) else len(source)]
        body = strip_opening_book_heading(
            render_html(fragment, marker_positions(fragment, book["title"])),
            book["heading_text"],
        )
        rendered.append(f"----- {book['title'].upper()} -----\n\n{body}")
    return "\n\n".join(rendered).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epub", type=Path)
    parser.add_argument("book_titles", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(extract(args.epub, args.book_titles), encoding="utf-8")
    print(f"Wrote marker-formatted TIB EPUB text to {args.output}")


if __name__ == "__main__":
    main()
