# Extracting Bible Text from PDFs and EPUBs

This guide records the methods used in the project's early Bible-translation
intake work (June–July 2026). The source documents may be copyrighted; retain
raw files under `external-data/raw-untracked/` and put derived text under
`external-data/derived/` or `external-data/derived-untracked/` as appropriate.

## What we tried

The first work on *The Inclusive Bible* PDF tested two Python PDF packages:

- **borb** — installed and explored, but not retained as the working route.
- **pypdf** — installed and used in early `extract.py` experiments, but also
  superseded.

The durable extractor was **PyMuPDF** (`fitz`), driven by custom Python
scripts. We did not use `pdftotext`, OCRmyPDF, Tesseract, or a comparable
command-line text-extraction tool in this work. The PDFs and EPUBs already had
an accessible text layer, so OCR was neither required nor adopted.

Calibre and Foliate were used to visually inspect source files and verify
suspect passages; they were not the extraction pipeline.

## The extraction modes

For EPUBs opened through PyMuPDF, we kept several output variants. The names
describe the intent of the run, rather than a guarantee that every version is
meaningfully different.

| Output | Method | Purpose |
| --- | --- | --- |
| `*-raw.txt` | `page.get_text()` | Basic, fast text dump in the reader's supplied order. Useful as a baseline and for diagnosing how the file itself exposes text. |
| `*-default.txt` | Structured `page.get_text("dict", sort=True)` traversal | Reads text blocks, then lines and spans, while normalizing whitespace and preserving some inline style/superscript information. |
| `*-blocks.txt` | Block-oriented structured traversal | Intended as the more layout-aware comparison artifact, retaining paragraph/block grouping for inspection. |

The maintained `~/extract-epub.py` script produces both `default` and `blocks`
outputs. Its current implementations are the same, so some later pairs are
identical. That is expected, not independent confirmation from two engines.

The historical commands were of the form:

```bash
python ~/extract-epub-raw.py INPUT.epub
python ~/extract-epub.py INPUT.epub
```

## PDF layout-aware extraction: The Inclusive Bible

The custom script `~/extract-inclusive-bible.py` used PyMuPDF's structured
page dictionary and page geometry. It was designed for the difficult PDF
edition of *The Inclusive Bible*, which needs more than a linear text dump.
It:

- reads text blocks, lines, spans, positions, and font sizes;
- removes running headers and page numbers;
- recognizes and merges decorative drop caps;
- reconstructs chapter markers and section titles;
- treats small lower-page text as footnotes;
- orders material in centered, left-column, right-column, then footnote bands;
- can emit page-level diagnostic JSON with `--debug-page`.

Its normal command was:

```bash
python ~/extract-inclusive-bible.py INPUT.pdf [OUTPUT.txt]
```

This was a deliberately document-specific reconstruction, not a generic
PDF-to-text solution. Validate sample passages in the rendered PDF/EPUB after
every meaningful change to its heuristics.

## EPUB structural extraction: the preferred later approach for TIB

For the later *The Inclusive Bible* pipeline, we stopped treating the EPUB as
pages. Instead, the repo scripts open it as a ZIP archive, follow the EPUB
spine, and parse XHTML with BeautifulSoup:

- `external-data/scripts/extract_inclusive_bible_epub.py` assembles a
  marker-formatted full text with canonical book and chapter boundaries.
- `external-data/scripts/validate_epub_chapter_sequence.py` provides the book
  map and chapter-recognition validation used by that renderer.
- `external-data/scripts/extract_tib_pericope.py` extracts a verse-addressable
  pericope, resolves EPUB footnote links, and can make a Markdown source
  envelope for an extraction run.

This structural approach is preferable whenever the EPUB's XHTML carries
reliable headings, verse anchors, and footnote links: it preserves the source
semantics directly instead of inferring them from visual page layout.

## Practical decision rule

1. Inspect the file in Foliate or Calibre and determine whether it is a PDF
   with usable text or an EPUB with usable XHTML.
2. For an EPUB, start with structural spine/XHTML parsing; use PyMuPDF raw and
   structured outputs only as diagnostics or fallbacks.
3. For a simple text-layer PDF, make both raw and structured/block outputs,
   then compare several passages around columns, notes, poetry, and chapter
   transitions.
4. For a visually complex PDF, use a document-specific PyMuPDF layout pass and
   retain the raw output for comparison.
5. If the text layer is absent or corrupt, evaluate OCR separately; do not
   silently mix OCR-derived text with text-layer extraction.
6. Before using a passage as model input, manually verify its verse sequence,
   boundaries, and footnotes against the source reader.
