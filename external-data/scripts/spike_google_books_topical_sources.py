#!/usr/bin/env python3
"""Search Google Books for public-domain Bible topical-reference candidates.

The script deliberately:

- sends requests sequentially;
- spaces requests at a configurable interval;
- caps the total number of network attempts;
- honors Retry-After and uses exponential backoff with jitter;
- caches every raw response so a rerun does not repeat successful requests;
- retains only volumes explicitly marked public-domain for the candidate set.

Google Books API documentation:
https://developers.google.com/books/docs/v1/using
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import shlex
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


API_URL = "https://www.googleapis.com/books/v1/volumes"
DEFAULT_KEY_ENV = "GOOGLE_BOOKS_API_KEY"
DEFAULT_RAW_DIR = Path(
    "external-data/raw-untracked/topical-indexes/google-books-spike"
)
DEFAULT_OUTPUT_DIR = Path(
    "external-data/derived-untracked/topical-indexes/google-books-spike"
)

# These overlap intentionally. Google Books search ranking is opaque, and a
# work missed by one title formulation may surface under another.
DEFAULT_QUERIES = [
    'intitle:"topical bible"',
    'intitle:"topical index" bible',
    'intitle:"bible index"',
    'intitle:"scripture index"',
    'intitle:"bible handbook"',
    'intitle:"bible hand-book"',
    'intitle:"biblical encyclopedia"',
    'intitle:"biblical cyclopedia"',
    'intitle:"bible dictionary"',
    'intitle:"scripture dictionary"',
    'intitle:"bible subjects"',
    'intitle:"scriptural subjects"',
    'intitle:"bible themes"',
    'intitle:"scripture themes"',
    'intitle:"bible doctrines"',
    'intitle:"scripture doctrines"',
    'intitle:"bible readings"',
    'intitle:"scripture readings"',
    '"proof texts" bible',
    '"proof texts" scripture',
    'subject:Bible intitle:index',
    'subject:Bible intitle:handbook',
    'subject:Bible intitle:dictionary',
    'subject:Bible intitle:concordance',
    # Looser phrase searches compensate for Google Books' unexpectedly sparse
    # handling of exact intitle searches, while public-domain post-filtering
    # still keeps the candidate output in scope.
    '"topical bible"',
    '"topical index" bible',
    '"bible index"',
    '"scripture index"',
    '"bible handbook"',
    '"bible hand book"',
    '"biblical encyclopedia"',
    '"biblical cyclopedia"',
    '"bible dictionary"',
    '"scripture dictionary"',
    '"bible subjects"',
    '"scriptural subjects"',
    '"bible themes"',
    '"scripture themes"',
    '"bible doctrines"',
    '"scripture doctrines"',
    '"bible readings"',
    '"scripture readings"',
    '"scripture manual"',
    '"bible manual"',
    '"scripture references"',
    '"biblical topics"',
    'Nave "topical bible"',
    'Torrey "topical textbook"',
    '"study bible"',
    '"bible study helps"',
    '"reference bible"',
    '"chain reference bible"',
    '"annotated bible"',
    '"teachers bible"',
    '"self interpreting bible"',
    '"marginal references" bible',
    '"cross references" bible',
    '"bible helps"',
    '"bible companion"',
    '"bible students companion"',
    '"scripture treasury"',
    '"treasury of scripture knowledge"',
    '"parallel passages" bible',
    # Keep appended discovery queries at the end: cache filenames include the
    # query position, so preserving earlier positions makes resumed spikes
    # reuse the existing request cache.
    'intitle:"study bible"',
    'intitle:"reference bible"',
    'intitle:"chain reference bible"',
    'intitle:"chain-reference bible"',
    'intitle:"annotated bible"',
    'intitle:"self interpreting bible"',
    'intitle:"self-interpreting bible"',
    'intitle:"student bible"',
    'intitle:"students bible"',
    'intitle:"teacher bible"',
    'intitle:"teachers bible"',
]


@dataclass
class RequestStats:
    attempts: int = 0
    successful: int = 0
    cache_hits: int = 0
    retries: int = 0


class RequestLimitReached(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run a conservative, cached Google Books search for public-domain "
            "Bible topical-reference works."
        )
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Send requests. Without this flag, print the request plan only.",
    )
    parser.add_argument(
        "--query",
        action="append",
        dest="queries",
        help="Use this query instead of the defaults; repeat for multiple queries.",
    )
    parser.add_argument(
        "--pages-per-query",
        type=int,
        default=3,
        help="Maximum 40-result pages per query (default: 3).",
    )
    parser.add_argument(
        "--delay-seconds",
        type=float,
        default=1.25,
        help="Minimum delay between sequential requests (default: 1.25).",
    )
    parser.add_argument(
        "--max-requests",
        type=int,
        default=72,
        help="Hard cap on all network attempts, including retries (default: 72).",
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=5,
        help="Retries for 429 and transient 5xx responses (default: 5).",
    )
    parser.add_argument(
        "--api-key-env",
        default=DEFAULT_KEY_ENV,
        help=f"Environment variable containing the API key (default: {DEFAULT_KEY_ENV}).",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=Path(".env.local"),
        help=(
            "Local environment file consulted if the key is not already in "
            "the environment (default: .env.local)."
        ),
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DIR,
        help=f"Raw-response directory (default: {DEFAULT_RAW_DIR}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Normalized-output directory (default: {DEFAULT_OUTPUT_DIR}).",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignore cached raw responses and request them again.",
    )
    args = parser.parse_args()
    if args.pages_per_query < 1:
        parser.error("--pages-per-query must be at least 1")
    if args.delay_seconds < 0:
        parser.error("--delay-seconds cannot be negative")
    if args.max_requests < 1:
        parser.error("--max-requests must be at least 1")
    if args.max_retries < 0:
        parser.error("--max-retries cannot be negative")
    return args


def read_env_file_value(path: Path, key: str) -> str | None:
    if not path.is_file():
        return None
    last_raw_value: str | None = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").lstrip()
        name, separator, raw_value = line.partition("=")
        if not separator or name.strip() != key:
            continue
        raw_value = raw_value.strip()
        if not raw_value:
            continue
        # Match normal shell/dotenv behavior: a later declaration overrides an
        # earlier one. This also makes recovery safe if an incorrect value was
        # appended before the real key.
        last_raw_value = raw_value
    if last_raw_value is None:
        return None
    try:
        parsed = shlex.split(last_raw_value, comments=True, posix=True)
    except ValueError as exc:
        raise ValueError(f"cannot parse the final {key} in {path}: {exc}") from exc
    if len(parsed) != 1:
        raise ValueError(f"the final {key} in {path} must contain exactly one value")
    return parsed[0]


def slugify_query(query: str, index: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")
    return f"{index + 1:02d}-{slug[:72]}"


def normalized_title(value: str) -> str:
    value = value.casefold()
    value = re.sub(r"\b(volume|vol|edition|ed)\b\.?\s*[ivxlcdm\d-]*", " ", value)
    value = re.sub(r"\b(revised|expanded|illustrated|complete|new)\b", " ", value)
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def work_key(item: dict[str, Any]) -> str:
    info = item.get("volumeInfo", {})
    title = normalized_title(info.get("title", ""))
    authors = info.get("authors") or []
    author = re.sub(r"[^a-z0-9]+", " ", authors[0].casefold()).strip() if authors else ""
    return f"{title}::{author}"


def relevance_score(item: dict[str, Any], query_count: int) -> int:
    info = item.get("volumeInfo", {})
    title = " ".join(
        [info.get("title", ""), info.get("subtitle", "") or ""]
    ).casefold()
    categories = " ".join(info.get("categories") or []).casefold()
    score = min(query_count, 10) * 3
    if re.search(r"\b(topical|topics?)\b", title):
        score += 18
    if re.search(r"\b(bible|biblical|scripture|scriptural)\b", title):
        score += 12
    if re.search(r"\b(index|concordance)\b", title):
        score += 12
    if re.search(r"\b(hand-?book|dictionary|cyclop.dia|encyclop.dia)\b", title):
        score += 9
    if re.search(r"\b(themes?|subjects?|doctrines?|readings?|proof[- ]?texts?)\b", title):
        score += 7
    if re.search(r"\b(bible|biblical|scripture|scriptural)\b", categories):
        score += 4
    rating_count = info.get("ratingsCount") or 0
    if rating_count >= 100:
        score += 5
    elif rating_count >= 20:
        score += 3
    elif rating_count >= 5:
        score += 1
    return score


class GoogleBooksClient:
    def __init__(
        self,
        api_key: str,
        delay_seconds: float,
        max_requests: int,
        max_retries: int,
    ) -> None:
        self.api_key = api_key
        self.delay_seconds = delay_seconds
        self.max_requests = max_requests
        self.max_retries = max_retries
        self.stats = RequestStats()
        self.last_attempt_at: float | None = None

    def _wait_for_spacing(self) -> None:
        if self.last_attempt_at is None:
            return
        remaining = self.delay_seconds - (time.monotonic() - self.last_attempt_at)
        if remaining > 0:
            time.sleep(remaining)

    def _request_once(self, params: dict[str, str | int]) -> dict[str, Any]:
        if self.stats.attempts >= self.max_requests:
            raise RequestLimitReached(
                f"hard request cap reached ({self.max_requests} attempts)"
            )
        self._wait_for_spacing()
        request_params = dict(params)
        request_params["key"] = self.api_key
        url = f"{API_URL}?{urllib.parse.urlencode(request_params)}"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "bible-to-data-google-books-source-spike/1.0",
            },
        )
        self.stats.attempts += 1
        self.last_attempt_at = time.monotonic()
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
        self.stats.successful += 1
        return payload

    def request(self, params: dict[str, str | int]) -> dict[str, Any]:
        for retry_index in range(self.max_retries + 1):
            try:
                return self._request_once(params)
            except urllib.error.HTTPError as exc:
                retryable = exc.code == 429 or 500 <= exc.code <= 599
                if not retryable or retry_index >= self.max_retries:
                    body = exc.read().decode("utf-8", "replace")
                    raise RuntimeError(
                        f"Google Books HTTP {exc.code}: {body[:500]}"
                    ) from exc
                self.stats.retries += 1
                retry_after = exc.headers.get("Retry-After")
                try:
                    retry_after_seconds = float(retry_after) if retry_after else 0.0
                except ValueError:
                    retry_after_seconds = 0.0
                backoff = min(60.0, 2.0**retry_index + random.uniform(0.25, 1.0))
                time.sleep(max(retry_after_seconds, backoff))
            except (urllib.error.URLError, TimeoutError) as exc:
                if retry_index >= self.max_retries:
                    raise RuntimeError(f"Google Books request failed: {exc}") from exc
                self.stats.retries += 1
                time.sleep(min(60.0, 2.0**retry_index + random.uniform(0.25, 1.0)))
        raise AssertionError("retry loop exited unexpectedly")


def extract_record(
    item: dict[str, Any], matched_queries: list[str]
) -> dict[str, Any]:
    info = item.get("volumeInfo", {})
    access = item.get("accessInfo", {})
    sale = item.get("saleInfo", {})
    pdf = access.get("pdf") or {}
    epub = access.get("epub") or {}
    identifiers = {
        value.get("type", ""): value.get("identifier", "")
        for value in info.get("industryIdentifiers") or []
    }
    return {
        "google_volume_id": item.get("id"),
        "work_key": work_key(item),
        "title": info.get("title"),
        "subtitle": info.get("subtitle"),
        "authors": info.get("authors") or [],
        "publisher": info.get("publisher"),
        "published_date": info.get("publishedDate"),
        "description": info.get("description"),
        "categories": info.get("categories") or [],
        "language": info.get("language"),
        "page_count": info.get("pageCount"),
        "average_rating": info.get("averageRating"),
        "ratings_count": info.get("ratingsCount"),
        "identifiers": identifiers,
        "public_domain": access.get("publicDomain") is True,
        "access_view_status": access.get("accessViewStatus"),
        "viewability": access.get("viewability"),
        "country": access.get("country"),
        "embeddable": access.get("embeddable"),
        "pdf_available": pdf.get("isAvailable") is True,
        "pdf_download_link": pdf.get("downloadLink"),
        "epub_available": epub.get("isAvailable") is True,
        "epub_download_link": epub.get("downloadLink"),
        "web_reader_link": access.get("webReaderLink"),
        "preview_link": info.get("previewLink"),
        "info_link": info.get("infoLink"),
        "saleability": sale.get("saleability"),
        "matched_queries": sorted(matched_queries),
        "query_match_count": len(matched_queries),
        "relevance_score": relevance_score(item, len(matched_queries)),
    }


def write_csv(path: Path, records: list[dict[str, Any]]) -> None:
    fields = [
        "relevance_score",
        "query_match_count",
        "title",
        "subtitle",
        "authors",
        "publisher",
        "published_date",
        "categories",
        "average_rating",
        "ratings_count",
        "public_domain",
        "access_view_status",
        "pdf_available",
        "epub_available",
        "google_volume_id",
        "identifiers",
        "matched_queries",
        "web_reader_link",
        "info_link",
        "description",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            row = dict(record)
            for field in ("authors", "categories", "matched_queries"):
                row[field] = " | ".join(row.get(field) or [])
            row["identifiers"] = json.dumps(
                row.get("identifiers") or {}, ensure_ascii=False, sort_keys=True
            )
            writer.writerow(row)


def main() -> int:
    args = parse_args()
    queries = args.queries or DEFAULT_QUERIES
    planned_requests = len(queries) * args.pages_per_query
    print(f"Queries: {len(queries)}")
    print(f"Pages per query: {args.pages_per_query}")
    print(f"Maximum planned search requests: {planned_requests}")
    print(f"Hard network-attempt cap: {args.max_requests}")
    print(f"Minimum spacing: {args.delay_seconds:.2f} seconds")
    print("Requests are sequential; cached pages do not consume quota.")
    if not args.run:
        print("\nDry run only. Add --run after configuring GOOGLE_BOOKS_API_KEY.")
        for index, query in enumerate(queries, 1):
            print(f"{index:2}. {query}")
        return 0

    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        api_key = read_env_file_value(args.env_file, args.api_key_env)
    if not api_key:
        print(
            f"error: {args.api_key_env} is not set in the environment or "
            f"{args.env_file}; Google requires an API key or access token for "
            "public Books API requests",
            file=sys.stderr,
        )
        return 2

    args.raw_dir.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    client = GoogleBooksClient(
        api_key=api_key,
        delay_seconds=args.delay_seconds,
        max_requests=args.max_requests,
        max_retries=args.max_retries,
    )
    items_by_id: dict[str, dict[str, Any]] = {}
    matched_queries: dict[str, set[str]] = defaultdict(set)
    errors: list[dict[str, Any]] = []
    started_at = datetime.now(timezone.utc)

    stop_all = False
    for query_index, query in enumerate(queries):
        query_slug = slugify_query(query, query_index)
        start_index = 0
        for page_index in range(args.pages_per_query):
            raw_path = args.raw_dir / f"{query_slug}--start-{start_index:03d}.json"
            try:
                if raw_path.exists() and not args.refresh:
                    payload = json.loads(raw_path.read_text(encoding="utf-8"))
                    client.stats.cache_hits += 1
                else:
                    payload = client.request(
                        {
                            "q": query,
                            "filter": "full",
                            "langRestrict": "en",
                            "printType": "books",
                            "projection": "full",
                            "maxResults": 40,
                            "startIndex": start_index,
                        }
                    )
                    raw_path.write_text(
                        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8",
                    )
            except RequestLimitReached as exc:
                errors.append(
                    {"query": query, "start_index": start_index, "error": str(exc)}
                )
                stop_all = True
                break
            except Exception as exc:  # preserve progress from other queries
                errors.append(
                    {"query": query, "start_index": start_index, "error": str(exc)}
                )
                print(
                    f"warning: {query!r}, start={start_index}: {exc}",
                    file=sys.stderr,
                )
                break

            page_items = payload.get("items") or []
            for item in page_items:
                volume_id = item.get("id")
                if not volume_id:
                    continue
                items_by_id[volume_id] = item
                matched_queries[volume_id].add(query)
            print(
                f"{query_index + 1:02d}/{len(queries):02d} "
                f"start={start_index:03d}: {len(page_items):2d} items"
            )
            if not page_items:
                break
            total_items = payload.get("totalItems")
            if isinstance(total_items, int) and start_index + len(page_items) >= total_items:
                break
            # Google may return fewer than the requested 40 records even when
            # more results exist. Advance by the actual page size so we neither
            # stop early nor skip records.
            start_index += len(page_items)
        if stop_all:
            break

    all_records = [
        extract_record(item, sorted(matched_queries[volume_id]))
        for volume_id, item in items_by_id.items()
    ]
    all_records.sort(
        key=lambda record: (
            -record["relevance_score"],
            -(record.get("ratings_count") or 0),
            (record.get("title") or "").casefold(),
        )
    )
    public_domain_records = [
        record for record in all_records if record["public_domain"]
    ]
    works: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in public_domain_records:
        works[record["work_key"]].append(record)
    work_records = [
        {
            "work_key": key,
            "preferred_volume": editions[0],
            "edition_count_in_results": len(editions),
            "editions": editions,
        }
        for key, editions in works.items()
    ]
    work_records.sort(
        key=lambda work: (
            -work["preferred_volume"]["relevance_score"],
            (work["preferred_volume"].get("title") or "").casefold(),
        )
    )

    (args.output_dir / "full-view-volumes.json").write_text(
        json.dumps(all_records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "public-domain-volumes.json").write_text(
        json.dumps(public_domain_records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "public-domain-works.json").write_text(
        json.dumps(work_records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_csv(
        args.output_dir / "public-domain-candidates.csv",
        public_domain_records,
    )
    completed_at = datetime.now(timezone.utc)
    metadata = {
        "started_at": started_at.isoformat(),
        "completed_at": completed_at.isoformat(),
        "api": API_URL,
        "access_country": sorted(
            {
                record["country"]
                for record in all_records
                if record.get("country")
            }
        ),
        "api_key_environment_variable": args.api_key_env,
        "api_key_recorded": False,
        "queries": queries,
        "filter": "full",
        "language": "en",
        "pages_per_query": args.pages_per_query,
        "delay_seconds": args.delay_seconds,
        "max_requests": args.max_requests,
        "max_retries": args.max_retries,
        "request_stats": vars(client.stats),
        "unique_full_view_volumes": len(all_records),
        "public_domain_volumes": len(public_domain_records),
        "provisional_public_domain_works": len(work_records),
        "errors": errors,
    }
    (args.output_dir / "run-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        "\nFinished: "
        f"{len(all_records)} unique full-view volumes; "
        f"{len(public_domain_records)} public-domain volumes; "
        f"{len(work_records)} provisional works."
    )
    print(f"Output: {args.output_dir}")
    if errors:
        print(f"Completed with {len(errors)} query/page errors.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
