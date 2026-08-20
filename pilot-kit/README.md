# Luke Pilot Kit

This is the project-specific workflow for the first Bible-to-Data smoke test. It is deliberately separate from the AI Incubator pass system: the Incubator can later assess the findings, but this kit performs the passage-level extraction and review work.

## Scope

Analyze these three pericopes, one record per translation:

1. Luke 10:25–37 — Good Samaritan
2. Luke 12:13–34 — Rich Fool, treasure, and anxiety
3. Luke 15:11–32 — Prodigal Son

The authoritative record shape is [schema-v3.md](../schema-v3.md). The first pilot uses that schema unchanged except where a review finding justifies a proposed revision.

## Kit contents

- `source-manifest.md` — the passages, required source metadata, and local-only input/output locations.
- `extraction-prompt.md` — the prompt to run once for each pericope/translation input; it is strictly single-translation.
- `cross-version-comparison-prompt.md` — the later prompt for comparing human-reviewed records across translations.
- `review-rubric.md` — the human review and pilot decision criteria.
- `../taxonomy/topics.md` — concise, non-exhaustive topic examples included
  automatically in every extraction prompt. Topics themselves are open-ended
  and normalized during post-processing.
- `../taxonomy/conveyance.md` — canonical controlled vocabulary for
  conveyance fields.

## Workflow

1. Choose the pilot translations and obtain their text through an authorized source.
2. Create one input envelope per pericope/translation following `source-manifest.md`; save it to `external-data/raw-untracked/luke-pilot/`. The runner can create the first template:

   ```bash
   python3 external-data/scripts/run_luke_pilot.py --init-envelope luke-10-25-37 --translation WEB
   ```

   Fill in its source URL, license/terms, and complete authorized text before proceeding.
3. Assemble a prompt for each input/model pair with the runner. It is dry-run by default:

   ```bash
   python3 external-data/scripts/run_luke_pilot.py \
     --model deepseek/deepseek-v4-flash \
     --model z-ai/glm-5 \
     --temperature 0.2 \
     --thinking-effort low
   ```

   Add `--run` only after inspecting an assembled prompt. The runner writes one shared prompt per source envelope, sends that exact prompt to every selected model, and saves raw responses, provider payloads, validation metadata, and valid JSON records to `external-data/derived-untracked/luke-pilot/`.

   To use a different prompt, pass `--prompt-file path/to/prompt.md`. The template may use `{{SCHEMA_V3}}`, `{{TEACHING_VALIDITY_RULES}}`, `{{TOPIC_EXAMPLES}}`, `{{CONVEYANCE_TAXONOMY}}`, and `{{SOURCE_ENVELOPE}}`; the runner replaces those markers before sending. The legacy `{{TOPIC_TAXONOMY}}` marker and existing bracketed markers remain supported for older custom prompt templates. `pilot-kit/teaching-validity-rules.md` is the canonical source for the shared teaching-validity section.

   The schema, taxonomy, and source-envelope files are standalone Markdown
   documents. When the runner embeds them, it demotes their headings so they
   nest under the corresponding prompt section instead of introducing
   competing top-level headings.

   After editing the canonical teaching rules, run `python3 external-data/scripts/sync_teaching_validity_rules.py` to refresh prompt artifacts that contain generated copies. Use `--check` to verify that no generated copy has drifted.

   To use the current pricing bundles maintained by Model Labs, replace or supplement individual `--model` arguments with `--tier`, for example `--tier free` or `--tier very_cheap`. The runner reads `~/Projects/model-labs/external-data/derived/model-catalog/generated.json` at runtime, so a refreshed Model Labs catalog is used automatically. List the current bundle membership with:

   ```bash
   python3 external-data/scripts/run_luke_pilot.py --list-models --tier free
   ```

   When the input directory also contains unfinished templates, pass a completed envelope explicitly with `--input-file path/to/envelope.md`.
4. Review validation failures; do not repair a model output silently. Record any repair or rejection in review notes.
5. Review each record with `review-rubric.md`, then compare the records for the same pericope across translations.
6. Produce a short pilot findings document: what worked, where reviewers disagreed, schema changes proposed, and whether to expand to the 30-pericope pilot.

To compare teaching labels without seeing model identity, generate a local-only anonymized file from validated records:

```bash
python3 external-data/scripts/extract_anonymized_teachings.py
```

It writes `teachings-anonymized.json` alongside the local pilot outputs. Each source is represented only by a neutral `response_001`-style ID, reference, translation, and `teachings[].teaching` label arrays.

For an arbitrary non-pericope prompt, use the generic project runner:

```bash
python3 external-data/scripts/query_openrouter.py \
  --prompt-file path/to/prompt.md \
  --output-prefix my-run \
  --tier free,very_cheap
```

This is dry-run by default. Add `--run` to send the same prompt to every model in both selected bundles. You can also repeat the option (`--tier free --tier very_cheap`) or choose individual models with repeated `--model` options. The runner writes one shared `my-run--prompt.md`, a `my-run--manifest.json`, and model-specific files such as `my-run--deepseek_deepseek-v3.2--response.txt`.

## Pilot boundary

This is a smoke test, not a claim about the Bible as a whole. It is intended
to test source handling, extraction consistency, distinctions among topics,
teachings, and passage-level themes, confidence calibration, and translation
comparison.

Do not commit copyrighted source text, raw provider responses, or API credentials. A small, human-reviewed derivative findings summary may later be committed deliberately.

## Topic post-processing

Topic extraction is intentionally open-ended. Preserve every model's raw
labels and provenance, then control vocabulary growth after extraction through
one or more of these strategies:

1. Merge equivalent or near-equivalent labels, preferring a canonical label
   that has already been human-accepted.
2. Ask a separate model pass to consolidate and narrow the combined candidate
   list without losing materially distinct subjects.
3. Map candidates onto a reviewed vocabulary derived from external topical
   reference sources, while retaining unmatched labels for review.

Do not silently discard a raw topic merely because it lacks a current
canonical mapping.
