#!/usr/bin/env python3
"""Extract canonical Bible-book titles from an EPUB table of contents.

The Inclusive Bible EPUB uses several heading classes for book starts, so this
uses Toc.xhtml links as the authority and resolves each linked XHTML anchor.
"""

from __future__ import annotations

import argparse
import html
import json
import posixpath
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path


BOOK_TITLES = {
    "genesis": "Genesis",
    "exodus": "Exodus",
    "leviticus": "Leviticus",
    "numbers": "Numbers",
    "deuteronomy": "Deuteronomy",
    "joshua": "Joshua",
    "judges": "Judges",
    "ruth": "Ruth",
    "1 samuel": "1 Samuel",
    "2 samuel": "2 Samuel",
    "1 kings": "1 Kings",
    "2 kings": "2 Kings",
    "1 chronicles": "1 Chronicles",
    "2 chronicles": "2 Chronicles",
    "ezra": "Ezra",
    "nehemiah": "Nehemiah",
    "tobit": "Tobit",
    "judith": "Judith",
    "esther": "Esther",
    "1 maccabees": "1 Maccabees",
    "2 maccabees": "2 Maccabees",
    "job": "Job",
    "psalms": "Psalms",
    "proverbs": "Proverbs",
    "ecdesiastes": "Ecclesiastes",
    "ecclesiastes": "Ecclesiastes",
    "the song of songs": "Song of Songs",
    "the wisdom of solomon": "Wisdom of Solomon",
    "sirach": "Sirach",
    "isaiah": "Isaiah",
    "jeremiah": "Jeremiah",
    "lamentations": "Lamentations",
    "baruch": "Baruch",
    "ezekiel": "Ezekiel",
    "daniel": "Daniel",
    "hosea": "Hosea",
    "joel": "Joel",
    "amos": "Amos",
    "obadiah": "Obadiah",
    "jonah": "Jonah",
    "micah": "Micah",
    "nahum": "Nahum",
    "habakkuk": "Habakkuk",
    "zephaniah": "Zephaniah",
    "haggai": "Haggai",
    "zechariah": "Zechariah",
    "malachi": "Malachi",
    "matthew": "Matthew",
    "mark": "Mark",
    "luke": "Luke",
    "john": "John",
    "acts of the apostles": "Acts of the Apostles",
    "romans": "Romans",
    "1 corinthians": "1 Corinthians",
    "2 corinthians": "2 Corinthians",
    "galatians": "Galatians",
    "ephesians": "Ephesians",
    "philippians": "Philippians",
    "colossians": "Colossians",
    "1 thessalonians": "1 Thessalonians",
    "2 thessalonians": "2 Thessalonians",
    "1 timothy": "1 Timothy",
    "2 timothy": "2 Timothy",
    "titus": "Titus",
    "philemon": "Philemon",
    "hebrews": "Hebrews",
    "james": "James",
    "1 peter": "1 Peter",
    "2 peter": "2 Peter",
    "1 john": "1 John",
    "2 john": "2 John",
    "3 john": "3 John",
    "jude": "Jude",
    "the revelation of jesus christ": "Revelation",
}


def normalize(value: str) -> str:
    return " ".join(html.unescape(value).casefold().split())


class TocLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str]] = []
        self.href: str | None = None
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data: str) -> None:
        if self.href is not None:
            self.parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.href is not None:
            self.links.append({"href": self.href, "title": "".join(self.parts)})
            self.href = None
            self.parts = []


def resolve_entry(toc_path: str, href_path: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(toc_path), href_path))


def heading_at_anchor(source: str, anchor: str) -> dict[str, str]:
    match = re.search(
        rf"<(h[1-6])\b([^>]*\bid=[\"']{re.escape(anchor)}[\"'][^>]*)>(.*?)</\1>",
        source,
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        raise ValueError(f"anchor {anchor!r} is not an h1-h6 heading")
    class_match = re.search(r"\bclass=[\"']([^\"']*)[\"']", match.group(2), re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", match.group(3))
    return {
        "element": match.group(1).lower(),
        "class": class_match.group(1) if class_match else "",
        "heading_text": normalize(text),
    }


def heading_matching_text(source: str, title: str) -> dict[str, str]:
    for match in re.finditer(r"<(h[1-6])\b([^>]*)>(.*?)</\1>", source, re.IGNORECASE | re.DOTALL):
        text = normalize(re.sub(r"<[^>]+>", "", match.group(3)))
        if text != title:
            continue
        class_match = re.search(r"\bclass=[\"']([^\"']*)[\"']", match.group(2), re.IGNORECASE)
        return {
            "element": match.group(1).lower(),
            "class": class_match.group(1) if class_match else "",
            "heading_text": text,
        }
    raise ValueError(f"no h1-h6 heading matching {title!r}")


def extract_titles(epub: Path, toc_path: str) -> list[dict[str, str]]:
    with zipfile.ZipFile(epub) as archive:
        parser = TocLinks()
        parser.feed(archive.read(toc_path).decode("utf-8", "replace"))
        titles: list[dict[str, str]] = []
        seen: set[str] = set()
        for link in parser.links:
            toc_title = normalize(link["title"])
            canonical = BOOK_TITLES.get(toc_title)
            if canonical is None or canonical in seen:
                continue
            href_path, separator, anchor = link["href"].partition("#")
            entry = resolve_entry(toc_path, href_path)
            source = archive.read(entry).decode("utf-8", "replace")
            heading = heading_at_anchor(source, anchor) if separator else heading_matching_text(source, toc_title)
            titles.append({
                "title": canonical,
                "toc_title": toc_title,
                "source_path": entry,
                "anchor": anchor,
                **heading,
            })
            seen.add(canonical)
    return titles


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epub", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--toc-path", default="OEBPS/Text/Toc.xhtml")
    args = parser.parse_args()
    titles = extract_titles(args.epub, args.toc_path)
    payload = {"source": str(args.epub), "count": len(titles), "books": titles}
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted {len(titles)} book titles to {args.output}")
    if len(titles) != 73:
        raise SystemExit(f"warning: expected 73 Bible books, found {len(titles)}")


if __name__ == "__main__":
    main()
