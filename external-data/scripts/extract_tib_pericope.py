#!/usr/bin/env python3
"""Extract a verse-addressable pericope and its TIB footnotes from the EPUB."""

from __future__ import annotations

import argparse
import json
import re
import textwrap
import zipfile
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

from validate_epub_chapter_sequence import heading_position, spine_sources


VERSE_MARKER = re.compile(r"^:?(\d+):?$")
CHAPTER_HEADING = re.compile(r"^(\d+):?$")
CHAPTER_RANGE_HEADING = re.compile(r"^(\d+)\s*:\s*\d+")


def clean_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def book_source(epub: Path, books: list[dict[str, str]], title: str) -> tuple[str, str]:
    index = next(index for index, book in enumerate(books) if book["title"] == title)
    with zipfile.ZipFile(epub) as archive:
        paths = spine_sources(archive)
        parts = {path: archive.read(path).decode("utf-8", "replace") for path in paths}
    offsets: dict[str, int] = {}
    cursor = 0
    assembled: list[str] = []
    for path in paths:
        offsets[path] = cursor
        assembled.append(parts[path])
        cursor += len(parts[path]) + 1
    full_source = "\n".join(assembled)
    starts = [offsets[book["source_path"]] + heading_position(parts[book["source_path"]], book) for book in books]
    return (
        full_source[starts[index]:starts[index + 1] if index + 1 < len(starts) else len(full_source)],
        parts[books[index]["source_path"]],
    )


def footnote_definitions(source: str) -> dict[str, str]:
    soup = BeautifulSoup(source, "html.parser")
    definitions: dict[str, str] = {}
    for element in soup.find_all(id=True):
        identifier = element["id"]
        if ".ftn." not in identifier or re.search(r"r\.ftn\.", identifier):
            continue
        container = element.find_parent("p") or element
        text = clean_text(container.get_text(" ", strip=True))
        text = re.sub(r"^[*†‡§¶#]+\s*", "", text)
        definitions[identifier] = text
    return definitions


def extract(
    source: str, book: str, chapter_start: int, verse_start: int, chapter_end: int, verse_end: int,
    definitions: dict[str, str] | None = None,
) -> dict[str, object]:
    soup = BeautifulSoup(source, "html.parser")
    definitions = definitions or footnote_definitions(source)
    verses: list[dict[str, object]] = []
    footnotes: list[dict[str, object]] = []
    current_chapter: int | None = None
    current_verse: int | None = None
    current_parts: list[str] = []
    current_markers: list[tuple[str, str]] = []

    def in_range(chapter: int | None, verse: int | None) -> bool:
        if chapter is None or verse is None:
            return False
        return (chapter, verse) >= (chapter_start, verse_start) and (chapter, verse) <= (chapter_end, verse_end)

    def flush() -> None:
        nonlocal current_parts, current_markers
        if not in_range(current_chapter, current_verse):
            current_parts, current_markers = [], []
            return
        text = clean_text("".join(current_parts))
        if not text:
            current_parts, current_markers = [], []
            return
        reference = f"{book} {current_chapter}:{current_verse}"
        verses.append({"chapter": current_chapter, "verse": current_verse, "reference": reference, "text": text})
        for target, marker in current_markers:
            footnotes.append({
                "marker": marker,
                "anchor": reference,
                "source_id": target,
                "text": definitions.get(target, ""),
                "status": "resolved" if target in definitions else "unresolved",
            })
        current_parts, current_markers = [], []

    def walk(node: Tag) -> None:
        nonlocal current_verse
        for child in node.children:
            if isinstance(child, NavigableString):
                current_parts.append(str(child))
                continue
            if child.name == "br":
                current_parts.append("\n")
                continue
            if child.name == "sup":
                marker_text = clean_text(child.get_text("", strip=True))
                verse_match = VERSE_MARKER.fullmatch(marker_text)
                if verse_match:
                    flush()
                    current_verse = int(verse_match.group(1))
                    continue
                link = child.find("a", href=True)
                if link and ".ftn." in link["href"]:
                    target = link["href"].lstrip("#")
                    current_markers.append((target, clean_text(link.get_text("", strip=True))))
                continue
            walk(child)

    for element in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p"]):
        if element.name.startswith("h"):
            heading = clean_text(element.get_text(" ", strip=True))
            if match := CHAPTER_HEADING.fullmatch(heading) or CHAPTER_RANGE_HEADING.match(heading):
                flush()
                current_chapter = int(match.group(1))
                current_verse = None
            continue
        walk(element)
        if current_parts:
            current_parts.append("\n\n")
    flush()

    reference = f"{book} {chapter_start}:{verse_start}" + (f"–{verse_end}" if chapter_start == chapter_end else f"–{chapter_end}:{verse_end}")
    return {
        "translation": "The Inclusive Bible",
        "translation_abbreviation": "TIB",
        "book": book,
        "reference": reference,
        "chapter_start": chapter_start,
        "verse_start": verse_start,
        "chapter_end": chapter_end,
        "verse_end": verse_end,
        "text": "\n".join(f"{verse['verse']} {verse['text']}" for verse in verses),
        "verses": verses,
        "footnotes": footnotes,
    }


def parse_reference(value: str) -> tuple[str, int, int, int, int]:
    match = re.fullmatch(r"(.+?)\s+(\d+):(\d+)[–-](?:(\d+):)?(\d+)", value.strip())
    if not match:
        raise ValueError("reference must look like 'Luke 15:11–32' or 'Luke 15:11–16:4'")
    book, chapter_start, verse_start, chapter_end, verse_end = match.groups()
    return book, int(chapter_start), int(verse_start), int(chapter_end or chapter_start), int(verse_end)


def wrap_verse(verse: int, text: str, width: int) -> str:
    """Hard-wrap prose for the LLM input while retaining source paragraph breaks."""
    prefix = f"{verse} "
    continuation = "  "
    rendered: list[str] = []
    for paragraph in text.split("\n\n"):
        source_lines = paragraph.splitlines() or [""]
        for line_index, line in enumerate(source_lines):
            initial = prefix if not rendered else continuation
            wrapped = textwrap.wrap(
                line,
                width=width,
                initial_indent=initial,
                subsequent_indent=continuation,
                break_long_words=False,
                break_on_hyphens=False,
            ) or [initial.rstrip()]
            rendered.extend(wrapped)
        rendered.append("")
    while rendered and not rendered[-1]:
        rendered.pop()
    return "\n".join(rendered)


def markdown_envelope(record: dict[str, object], passage_id: str, title: str, accessed_on: str, wrap_width: int) -> str:
    footnotes = record["footnotes"]
    notes = "No footnotes occur in this passage."
    if footnotes:
        notes = "Footnotes are retained in the companion JSON pericope record."
    return (
        "# Pilot source input\n\n"
        f"id: {passage_id}\n"
        f"reference: {record['reference']}\n"
        f"pericope_title: {title}\n"
        f"translation: {record['translation_abbreviation']}\n"
        "source_url: Unknown\n"
        f"accessed_on: {accessed_on}\n"
        "license_or_terms: Copyrighted\n\n"
        "## Source text\n\n"
        f"{'\n\n'.join(wrap_verse(int(verse['verse']), str(verse['text']), wrap_width) for verse in record['verses'])}\n\n"
        "## Source notes\n\n"
        f"{notes}\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epub", type=Path)
    parser.add_argument("book_titles", type=Path)
    parser.add_argument("reference")
    parser.add_argument("output", type=Path)
    parser.add_argument("--markdown-output", type=Path, help="Optional pilot source-envelope destination")
    parser.add_argument("--passage-id", help="Required with --markdown-output, e.g. luke-15-11-32")
    parser.add_argument("--pericope-title", default="", help="Title used in the optional Markdown envelope")
    parser.add_argument("--accessed-on", default="07/21/2026", help="Date used in the optional Markdown envelope")
    parser.add_argument("--wrap-width", type=int, default=80, help="Maximum source-envelope line width (default: 80)")
    args = parser.parse_args()
    if args.wrap_width < 40:
        parser.error("--wrap-width must be at least 40")
    book, chapter_start, verse_start, chapter_end, verse_end = parse_reference(args.reference)
    books = json.loads(args.book_titles.read_text(encoding="utf-8"))["books"]
    if book not in {item["title"] for item in books}:
        parser.error(f"book is not in the TIB title map: {book}")
    source, source_document = book_source(args.epub, books, book)
    result = extract(
        source,
        book,
        chapter_start,
        verse_start,
        chapter_end,
        verse_end,
        footnote_definitions(source_document),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.markdown_output:
        if not args.passage_id:
            parser.error("--passage-id is required with --markdown-output")
        args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_output.write_text(
            markdown_envelope(result, args.passage_id, args.pericope_title or "Untitled", args.accessed_on, args.wrap_width),
            encoding="utf-8",
        )
    print(f"Wrote {len(result['verses'])} verses and {len(result['footnotes'])} footnotes to {args.output}")


if __name__ == "__main__":
    main()
