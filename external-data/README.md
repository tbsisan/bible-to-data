# External Data

Project external-data layout:

- `raw-untracked/` — raw external downloads or exports. Git-ignored by default.
- `derived/` — small curated/reproducible outputs that may be tracked when useful.
- `derived-untracked/` — large derived outputs, bulky intermediates, and local-only generated files. Git-ignored by default.
- `scripts/` — data acquisition, parsing, cleaning, and regeneration scripts.

See `~/Projects/PROJECT_DATA_CONVENTIONS.md` for the shared convention.

## Topical indexes

Local archival copies of Nave's *Topical Bible* and Torrey's *New Topical
Textbook* are stored in `raw-untracked/topical-indexes/` in both readable plain
text and structured CCEL ThML/XML. The XML is the preferred input for a future
importer because its Scripture citations include machine-readable `passage`,
`parsed`, and `osisRef` attributes. The directory also contains the scored
OpenBible.info topical archive; preserve its scores and treat it as
high-recall, crowd-generated evidence rather than an authoritative index.

Sources retrieved 2026-07-22:

- Nave text: <https://www.ccel.org/ccel/n/nave/bible/cache/bible.txt>
- Nave ThML/XML: <https://www.ccel.org/ccel/n/nave/bible.xml>
- Torrey text: <https://www.ccel.org/ccel/t/torrey/ttt/cache/ttt.txt>
- Torrey ThML/XML: <https://www.ccel.org/ccel/t/torrey/ttt.xml>
- OpenBible.info scored mappings: <https://a.openbible.info/data/topic-scores.zip>

The underlying historical works are public domain. CCEL identifies copyright
in its electronic XML/ThML formatting, so preserve this provenance and review
CCEL's terms before redistributing CCEL-derived normalized data. The local
directory contains `SOURCES.md` and `SHA256SUMS` with exact file-level details.

Build the normalized local reverse index with:

```bash
python3 external-data/scripts/build_reference_topic_index.py
```

This produces one searchable JSONL record per topic citation under
`derived-untracked/topical-indexes/`, plus provenance metadata. Query a passage
without needing to know the source files' internal book spelling:

```bash
python3 external-data/scripts/extract_reference_topics.py \
  --reference 'Luke 6:27-31' \
  --output /tmp/luke-6-27-31-topics.md
```

The JSONL is also directly searchable:

```bash
jq -c 'select(.book == "Luke" and .topic == "GOLDEN RULE")' \
  external-data/derived-untracked/topical-indexes/reference-topic-citations.jsonl
```

## Shared OpenRouter runner

Use one runner for any complete, assembled prompt:

```bash
python3 external-data/scripts/run_openrouter_prompt.py \
  --prompt-file path/to/prompt.md \
  --validation-contract topic-synthesis \
  --tier negligible,very_cheap,cheap
```

The default is a local dry run. It saves the exact prompt and a manifest
without contacting OpenRouter. After reviewing those files, add `--run`.
Interrupted or partial runs can be continued with `--resume --run`.

Every live run ends with a per-model token-and-cost report and a `TOTAL`
line. The runner also saves `<output-prefix>--cost-report.json` and records
its summary in the manifest. Costs use OpenRouter's returned `usage.cost`,
which is the amount billed through OpenRouter; the runner does not mistake a
free route's subsidized upstream inference cost for user spend.

A resumed run reports two scopes:

- `current_invocation` includes only requests sent by that command.
- `selected_outputs` includes saved terminal responses skipped by `--resume`
  as well as newly completed responses.

Failed or timed-out calls that return no usage cannot be included in the
reported total, and BYOK provider charges occur outside OpenRouter. These
limitations are recorded in the JSON report.

Print the selected-output cost table for any previous run without contacting
OpenRouter by passing its saved prompt, manifest, or cost-report artifact:

```bash
python3 external-data/scripts/report_openrouter_costs.py \
  path/to/run--prompt.md
```

For runs created before cost-report artifacts were added, the command rebuilds
the table directly from the per-model metadata. If a saved report exists, add
`--scope current_invocation` to show only the requests made by that report's
latest invocation; the default is the complete selected-output set.

The selectable validation contracts are:

| Contract | Mechanical response check |
| --- | --- |
| `none` | Response is nonempty |
| `topic-analysis` | All eight topic-comparison report headings are present |
| `topic-synthesis` | `Authoritative canonical topics` and `Consolidation note` headings are present |

Use repeatable `--required-section 'Heading text'` arguments to extend a
contract without creating another runner. Validation is deliberately
structural; it does not certify that a model's conclusions are correct.

Both the shared assembled-prompt runner and the schema-v3 extraction runner
can select leaders from a saved score/ranking JSON:

```bash
python3 external-data/scripts/run_luke_pilot.py \
  --assembled-prompt path/to/extraction--prompt.md \
  --model-ranking path/to/model-scores.json \
  --top-models 10 \
  --temperature 0
```

The file may contain an ordered `model_scores` array of objects with `model`
fields or an ordered `models` array. Explicit `--model`, `--model-ranking`,
and `--tier` selections may be combined; duplicate model IDs are removed.

The implementation is layered so new prompt types do not duplicate the
OpenRouter machinery:

- `openrouter_transport.py` owns catalog tiers, supported-parameter filtering,
  HTTP transport, and killable request deadlines.
- `openrouter_validation.py` owns the small named response contracts.
- `openrouter_batch_runner.py` owns prompt preservation, manifests, concurrent
  requests, retries, resume behavior, output files, and contract selection.
- `run_openrouter_prompt.py` is the canonical command. The older
  `query_openrouter.py` and `run_topic_analysis_prompt.py` commands are thin
  compatibility wrappers that choose different defaults.

`run_luke_pilot.py` remains specialized because it also assembles extraction
prompts from source envelopes, schema, and taxonomies and writes validated
schema-v3 JSON record artifacts. It imports the shared transport and catalog
layer rather than maintaining a second copy. Its `--resume` option skips saved
`valid` and `needs_review` responses and retries request failures or models
without outputs. Without `--resume`, live runs refuse to overwrite existing
model artifacts. It emits the same terminal cost summary and saves one
`<prompt-stem>--cost-report.json` per extraction prompt; when a command
processes multiple prompts, it also prints a combined current-invocation
total.

## Topic-analysis prompt packages

Build a complete, self-contained prompt package from a completed extraction
run with one command:

```bash
python3 external-data/scripts/prepare_topic_analysis_prompt.py \
  --passage-id luke-6-27-31 \
  --reference 'Luke 6:27-31' \
  --translation TIB \
  --run-label run-4 \
  --response-dir external-data/derived-untracked/micro-calibration/run-4
```

The command rebuilds the normalized reference index, assembles model topics,
runs local clustering at 0.20, 0.24, 0.26, and 0.30, and writes the prompt,
intermediate JSON files, and a package manifest under
`derived-untracked/micro-calibration/topic-analysis-prompt-packages/`.

Run a prepared topic-analysis prompt against one or more OpenRouter models with:

```bash
python3 external-data/scripts/run_topic_analysis_prompt.py \
  --prompt-file external-data/derived-untracked/micro-calibration/luke-6-27-31--TIB--run-4--topic-analysis-openrouter-prompt.md \
  --run-label cheap-models-1 \
  --model provider/model-a \
  --model provider/model-b
```

That command remains supported as a topic-analysis compatibility wrapper over
the shared runner. The equivalent canonical command adds
`--validation-contract topic-analysis`.

That command is a local dry run: it copies the exact prompt and writes a
manifest but makes no network requests. Inspect currently cataloged models and
price tiers with:

```bash
python3 external-data/scripts/run_topic_analysis_prompt.py \
  --tier negligible,very_cheap,cheap \
  --list-models
```

Add `--run` to the dry-run command only after reviewing its manifest. This
sends the complete prompt, including its embedded source passage, to OpenRouter
and the selected third-party model providers. The runner saves each Markdown
report unchanged alongside raw provider JSON and metadata, checks the eight
required report headings without claiming substantive correctness, continues
past independent model failures, and supports `--resume`.
