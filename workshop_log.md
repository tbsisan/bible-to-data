# Workshop Log: Bible to Data

## Usage notes
- Append new passes consistently.
- Each pass should have a role, date, and model/agent.
- Raw thoughts can live here before being promoted into `brief.md` or `scorecard.md`.

---

## 2026-05-25 18:43Z — intake-pass — Hermes

### Goal
Capture the initial idea and seed the first incubator project folder.

### Inputs considered
- Tom wants a project that turns the Bible into data
- Focus on extracting lessons, teachings, morals, and categories
- Goal includes seeing what topics the Bible focuses on
- One motivating use case is testing the perception that the Bible is entirely anti-LGBT

### Key observations
- This is partly a dataset-design problem, not just a summarization problem
- The framing has both religious-study and cultural-critique angles
- The methodological choices will matter a lot for credibility

### New ideas / variants
- Build a claim-auditing tool that compares biblical emphasis to modern Christian rhetoric
- Create a topic-frequency explorer by book, testament, speaker, or audience
- Publish the extraction schema separately so people can critique or improve it

### Risks / objections raised
- Interpretive bias may enter through the schema or prompt design
- A politically salient framing may cause people to distrust the analysis before evaluating the method

### Questions surfaced
- What should count as a "lesson" versus a "topic" versus a "moral"?
- Should the first pass aim for exhaustive extraction or just a pilot on a subset of books?
- What is the best initial audience for credibility and usefulness?

### Recommended updates to brief
- Clarify unit of analysis options
- Treat schema design as a first-class part of the project
- Preserve both the public-interest and study-tool framings

### Recommended next action
Run a schema-design / methodology pass to define the fields, taxonomy, and unit of analysis for the MVP.


---

## 2026-06-02 06:57Z — prompt-package-critique — Hermes

### Goal
Incorporate Tom's critique of the dry-run prompt package before continuing pilot extraction.

### Inputs considered
- `/Users/user/Projects/ai-incubator/prompt-package-comments.txt`
- Current `scripts/run_pass.py`, `prompts/run_pass.md`, `incubator.yaml`, and Bible-to-data project docs

### Decisions confirmed
- Out-of-pericope context is allowed when it materially improves analysis; record it in `context_used`.
- `conveyance_subtype` should prefer a controlled vocabulary but expand during early pilots.
- High-confidence teaching labels are acceptable for famous/clear passages; less common passages will test calibration.
- Cross-version divergence is expected to be low overall but may increase as more distinctive translations are added.
- Hold off on the remaining Luke 10–15 pilot pericopes until prompt packaging is cleaned up.

### Prompt-package changes made
- Clarified what the generic `wrapper` is and that the model should adopt the selected persona.
- Put `brief.md` first as the canonical overview.
- Stopped including `workshop_log.md` and `HANDOFF.md` by default to avoid stale-context confusion.
- Stopped injecting all reference-library summaries by default; the prompt now shows a reference index and supports explicit `--include-reference` injection, capped by `--max-references` (default 3).
- Removed stale implication that ESV/NIV/NLT are definitively settled as the version set.
- Updated scorecard next action to prompt-package verification before pilot expansion.

### Recommended next action
Review the new dry-run prompt package shape, then run the Luke 10–15 pilot on a small subset using schema v3.


---

## 2026-06-02 08:01Z — prompt-package-v2-comments — Hermes

### Goal
Incorporate Tom's comments on the v2 dry-run prompt package so raw LLM recipients understand the workflow and task immediately.

### Inputs considered
- `/Users/user/Projects/ai-incubator/prompt-package-v2-comments.txt`
- Generated dry-run prompt package v2
- `scripts/run_pass.py` and `prompts/run_pass.md`

### Changes made
- Rewrote the prompt-package intro to explain the project workflow, what a pass is, and what the selected persona is doing before metadata fields appear.
- Replaced user-facing `Idea slug` with `Project name` plus a separate `Project folder/id`.
- Removed `wrapper` terminology from the generated prompt and renamed that section to `General Instructions`.
- Restated that the markdown output is intended for `workshop_log.md`.
- Changed reference-library guidance to say references are optional and should be opened only when necessary, with a maximum of 3 summaries.
- Added explainer text before project files and renamed `Idea Files` to `Project Files`.
- Renamed the Bible project brief heading from `# Idea: Bible to Data` to `# Project: Bible to Data`.

### Verification
Generated `/tmp/bible-prompt-package-v3.md` successfully and confirmed old confusing strings such as `Wrapper`, `Idea slug`, `Idea Files`, and `not injected unless requested` no longer appear in the inspected sections.

### Recommended next action
Review the v3 prompt package. If it reads clearly, use it as the prompt-package baseline before running the next critique or pilot extraction pass.


---

## 2026-06-02 08:08Z — prompt-package-v3-comments — Hermes

### Goal
Incorporate Tom's comments on the v3 dry-run prompt package, especially confusing file-authority and historical-context rules.

### Inputs considered
- `/Users/user/Projects/ai-incubator/prompt-package-v3-comments.txt`
- Generated dry-run prompt package v3
- `prompts/run_pass.md` and `scripts/run_pass.py`

### Changes made
- Replaced the mysterious `canonical docs` rule with explicit file roles: `brief.md` as overview, `state.json` as workflow state, current schema/spec files for detailed methodology, and `scorecard.md` as assessment/rubric that may lag.
- Clarified that `workshop_log.md` is append-only history whether included up front or opened later; it should not be rewritten.
- Added an example stale log recommendation: an old log might say to define the extraction schema after a later schema file already exists.
- Clarified that persona recommendations for edits should go in the markdown pass output that will be appended to `workshop_log.md`.
- Updated the final task reminder so older logs, handoffs, and stale files are historical context even if the model opens/reads them later.

### Verification
Generated `/tmp/bible-prompt-package-v4.md` successfully and inspected both the operating-rules section and final task reminder.

### Recommended next action
Review the v4 prompt package. If the file-role rules are now clear, use this as the next baseline for running a critique or pilot pass.


---

## 2026-06-02 19:59Z — prompt-package-v4-comments — Hermes

### Goal
Incorporate Tom's v4 dry-run prompt-package comments, especially header placement, General Instructions clarity, and output-format flexibility.

### Inputs considered
- `/Users/user/Projects/ai-incubator/prompt-package-v4-comments.txt`
- `scripts/run_pass.py` prompt assembly logic
- `prompts/run_pass.md` general pass instructions
- Generated dry-run prompt package v5

### Changes made
- Moved the package metadata fields to the top of the prompt package before the introductory explanation.
- Moved the two introductory blurbs into the start of `General Instructions` and joined them into one paragraph.
- Changed the task wording from using project files "below" to using project files "appended below."
- Added an operating-rule bullet explaining that the described project files are appended to the prompt package.
- Simplified the `brief.md`, `state.json`, and schema/spec operating-rule bullets so they read as file definitions rather than commands to read in a particular order.
- Added a rule for resolving contradictory appended-file information by determining which information is more recent and better.
- Clarified that recommended edits to non-log project files should be written into the markdown pass output rather than silently applied.
- Clarified that the required response sections are a default shape, not a rigid limit, and that extra sections are allowed when helpful.
- Changed the `Project Files` intro to say the appended files describe the project's total current state.
- Updated the `brief.md` project-file explainer to say "Use it" rather than "Read it first."
- Removed the final-task sentence that could encourage the model to open older logs, handoffs, or stale files.

### Verification
Generated `/tmp/bible-prompt-package-v5.md` successfully and verified that the metadata appears first, the old "using the project files below" phrase is absent, the `Project Files` intro was updated, the final task only names `brief.md` as the overview, and the output format allows extra sections.

### Recommended next action
Review `/tmp/bible-prompt-package-v5.md`. If the prompt now feels clear to a raw LLM, use v5 as the baseline for the next critique or pilot extraction pass.


---

## 2026-06-02 20:12Z — llm-runner-hookup — Hermes

### Goal
Add the first live LLM execution path for AI Incubator pass packages, moving beyond dry-run prompt assembly and manual result appends.

### Changes made
- Added OpenAI-compatible chat-completions support to `scripts/run_pass.py`.
- Added provider resolution for `openrouter` and `openai`.
- Added CLI flags: `--run-llm`, `--provider`, `--temperature`, `--max-tokens`, `--timeout`, and `--append-output`.
- Kept model selection explicit: pass `--model` or set `AI_INCUBATOR_MODEL`; provider credentials come from `OPENROUTER_API_KEY` or `OPENAI_API_KEY`.
- Preserved dry-run behavior: without `--run-llm`, `--out` still writes the assembled prompt package. With `--run-llm`, `--out` writes the model output.
- Added `append_result_text` so live LLM output can be appended directly to `workshop_log.md` only after the API call succeeds.
- Added unit tests for provider config, missing model guard, chat-completions payload construction, and CLI `--run-llm --out` behavior.
- Updated `README.md` with OpenRouter/OpenAI usage examples.

### Verification
- Ran `python -m unittest tests.test_run_pass_llm -v`: 4 tests passed.
- Generated `/tmp/bible-prompt-package-v6.md` successfully with the existing dry-run path.
- Confirmed `scripts/run_pass.py --help` exposes the new LLM flags.

### Recommended next action
Pick a cheap/free OpenRouter model and run a non-appending smoke test with `--run-llm --out /tmp/result.md`. Review the result before using `--append-output` for live workshop-log appends.


---

## 2026-07-17 — project-specific-pilot-kit — Codex

### Goal
Create a Bible-to-Data-native pilot workflow for the first three Luke pericopes, rather than using the generic AI Incubator pass runner as the extraction workflow.

### Decisions made
- The AI Incubator remains useful for project-level reflection and later synthesis, but not as the primary interface for pericope extraction.
- The first smoke test will use Luke 10:25–37, Luke 12:13–34, and Luke 15:11–32.
- Raw source text and unreviewed model outputs stay local-only under `external-data`; no copyrighted passage text is committed with the kit.
- `topics` is active again in schema v3 as a broad analytical layer distinct from granular teaching labels.

### Artifacts created
- `pilot-kit/README.md` — workflow and scope.
- `pilot-kit/source-manifest.md` — source requirements and input-envelope format.
- `pilot-kit/extraction-prompt.md` — single-record extraction and reviewed cross-version comparison prompts.
- `pilot-kit/review-rubric.md` — review criteria and expansion decision rule.

### Recommended next action
Choose the initial translation set and authorized sources, create the three pericope/translation input envelopes, and run the first non-appending extraction smoke test.


---

## 2026-07-17 — project-specific-pilot-runner — Codex

### Goal
Make the Luke pilot kit executable without relying on the generic AI Incubator pass runner.

### Changes made
- Added `external-data/scripts/run_luke_pilot.py`.
- The runner reads completed local source envelopes, assembles the project-specific extraction prompt, and fans out the same input to one or more OpenRouter model IDs.
- It supports `--temperature`, `--thinking-effort`, `--max-tokens`, and per-request `--timeout`.
- It defaults to dry-run; `--run` is required before any OpenRouter request is sent.
- It saves assembled prompts, raw model text, raw provider JSON, validation metadata, and valid JSON records to the git-ignored derived-output directory.
- It rejects missing source text and marks malformed or schema-incomplete model output for review rather than silently repairing it.

### Related reusable capability
- Created and validated the personal `query-openrouter` Codex skill for reproducible single-prompt or multi-model OpenRouter queries. The Bible pilot runner remains project-specific because it also builds Bible prompts and validates schema-v3 records.

### Verification
- Confirmed both runner CLIs expose the expected options.
- Validated the personal skill structure.

### Recommended next action
Choose authorized source texts and model IDs, create the first Luke source envelope, run a one-model dry run, inspect the generated prompt, then repeat with `--run`.


---

## 2026-07-17 — model-labs-tier-bundles — Codex

### Goal
Use the refreshed Model Labs catalog directly in the Luke pilot runner and make cost-tier comparison runs easy to select.

### Changes made
- The runner now loads the current Model Labs generated catalog at runtime, defaulting to `~/Projects/model-labs/external-data/derived/model-catalog/generated.json`.
- Added repeatable `--tier` shortcuts for `free`, `negligible`, `very_cheap`, `cheap`, `moderate`, `pricey`, and `expensive`.
- Added `--list-models`, optionally filtered by `--tier`, to display the resolved model IDs and current input/output pricing.
- The runner uses the same weighted tier calculation as Model Labs: `5 × input $/M + output $/M`.
- Explicit `--model` selections and tier bundles can be combined; duplicate model IDs are removed.

### Verification
- Confirmed the refreshed 39-model catalog is read successfully.
- Confirmed the current free and very-cheap tier bundles list expected model IDs.

### Recommended next action
Create the first authorized source envelope, inspect a one-model dry run, then choose whether to make the first live comparison a single model or a narrowly scoped tier bundle.


---

## 2026-07-17 — taxonomy-externalization — Codex

### Goal
Make topics and conveyance vocabulary separate, canonical, reviewable project artifacts and include them in every single-translation extraction prompt.

### Changes made
- Added `taxonomy/topics.md` with the pilot topic vocabulary and explicit proposal/review rules.
- Added `taxonomy/conveyance.md` with approved conveyance categories and subtypes.
- Updated schema v3 so `topics`, `conveyance`, and `conveyance_subtype` reference those canonical files.
- Added optional `taxonomy_proposals` arrays for candidate topics, conveyance categories, and conveyance subtypes. Each proposal requires a label and rationale; it is not approved merely because a model proposed it.
- Updated the extraction prompt and runner so both taxonomy files are appended automatically to each single-translation request.
- Updated runner validation to reject unapproved topic or conveyance values while preserving structured proposals for review.

### Verification
- Confirmed the runner parses the canonical vocabulary: 25 topics, 7 conveyance categories, and 7 subtypes.

### Recommended next action
Finish the TIB source envelope metadata, generate the first dry-run prompt, and inspect whether the embedded schema and taxonomies make the task clear before making a live request.


---

## 2026-07-17 — teaching-level-conveyance — Codex

### Goal
Represent how each extracted teaching is conveyed without flattening a complex pericope into one passage-wide method.

### Changes made
- Replaced the top-level singular `conveyance` and `conveyance_subtype` fields with required `conveyances_present`, an array of methods materially present in the pericope.
- Added required `teachings[].conveyance` and optional `teachings[].conveyance_subtype` fields.
- Updated the Good Samaritan example, conveyance taxonomy, extraction prompt, and runner validation to use the new shape.
- The extractor must select the primary method for each teaching, explain a material ambiguity in notes, and use the passage-level array as the overall literary-method inventory.

### Verification
- Confirmed a valid teaching-level conveyance record passes validation.
- Confirmed an invented teaching-level conveyance is rejected.

### Recommended next action
Generate the first TIB dry-run prompt and inspect the new teaching-level conveyance instructions before sending the live free-tier comparison.


---

## 2026-07-17 — confidence-calibration — Codex

### Goal
Give extraction confidence enough resolution to distinguish a strong implication from a more contestable inference.

### Changes made
- Expanded teaching confidence from three levels to five: `high`, `medium-high`, `medium`, `medium-low`, and `low`.
- Defined `medium-high` as strongly implied and well supported, but not explicit.
- Updated the Good Samaritan's implied outsider-model teaching to `medium-high`.
- Updated the extraction prompt and runner validation to use the new values.

### Verification
- Confirmed a structurally valid record with `medium-high` confidence passes runner validation.


---

## 2026-07-17 — response-json-normalization — Codex

### Goal
Avoid treating an otherwise valid record as a review failure solely because a model added a Markdown JSON code fence.

### Changes made
- Strengthened the extraction prompt: the response must begin with `{` and end with `}`.
- The runner now mechanically removes exactly one outer Markdown code fence (optionally tagged `json`) before JSON parsing.
- The original model response remains unchanged in `--response.txt` and `--raw-response.json`.
- A valid normalized result is saved as `valid` with `normalizations: ["stripped_outer_json_code_fence"]` in metadata; substantive JSON/schema/taxonomy problems remain `needs_review`.

### Verification
- Confirmed fenced JSON is normalized while unfenced JSON is unchanged.


---

## 2026-07-18 — anonymized-teaching-extraction — Codex

### Goal
Create a blind-review artifact containing only extracted teaching-label arrays, without model identity or run metadata.

### Changes made
- Added `external-data/scripts/extract_anonymized_teachings.py`.
- It scans validated `--record.json` files and writes a local-only `teachings-anonymized.json` file.
- Each record has a neutral sequential `response_id`, reference, translation, and `teachings[].teaching` label arrays only.
- Model/provider names, filenames, request metadata, passage text, summaries, and passage-specific teaching formulations are omitted.

### Verification
- Generated the first anonymized artifact from 30 current validated records.
- Confirmed the artifact contains no OpenAI, NVIDIA, or DeepSeek model identifiers.


---

## 2026-07-18 — authoritative-teaching-consolidation — Codex

### Goal
Consolidate the anonymized Luke 10:25–37 teaching labels into an authoritative, deduplicated set.

### Method
- Reviewed 30 model-generated records containing teaching-label arrays.
- Merged simple rewordings and grammar variants.
- Split compound labels into distinct lessons where appropriate.
- Retained related teachings when they made different claims: for example, outsiders can model righteousness versus religious status does not ensure righteousness.
- Kept each final label self-contained and concise.

### Result
Created `external-data/derived-untracked/luke-pilot/teachings-authoritative.json` with 11 curated teachings and brief consolidation rationales.


## 2026-07-18 — generic-openrouter-runner — Codex

### Goal
Support arbitrary, non-pericope prompts without changing the Luke/pericope runner.

### Changes made
- Added `external-data/scripts/query_openrouter.py` as a separate generic OpenRouter runner.
- Accepts a prompt file, an optional output basename, repeated or comma-separated pricing tiers from the current Model Labs catalog, and repeated individual model IDs.
- Keeps dry-run as the default, writes one shared prompt and manifest, and appends each model ID to its response/metadata filenames.
- Reuses the project OpenRouter client conventions for temperature, reasoning effort, max tokens, timeout, raw provider JSON, usage metadata, and independent request errors.

### Verification
- Dry-run assembled the comparison prompt for 15 models across the `free` and `very_cheap` bundles.
- Confirmed the existing pericope runner still lists the current Model Labs catalog.


## 2026-07-18 — blind-teaching-ranker — Codex

### Goal
Enable blind human evaluation of model-generated authoritative teaching labels and aggregate the results into an evidence-based model ranking.

### Changes made
- Added `external-data/scripts/build_teaching_ranking_app.py`, which reads a generic OpenRouter run's response files, maps each model response to semantic teaching groups, and builds a local-only static web app.
- Added the app source under `external-data/ranking-app/` and usage notes in its README.
- The current 20 responses were grouped into 14 comparable teaching groups. Model names are hidden during ranking and revealed only in aggregate results.
- Supports drag-and-drop ranking, ties through shared rank positions, keyboard placement, local browser persistence, reset, and JSON export.
- Identical normalized wording is bundled into one blinded card with a model count; a small group-specific normalization also merges `wholly` into `fully` for the Love-God wording comparison. Each model in a bundle receives the same placement score.
- Each group requires a human teaching assessment: `Mandatory` (5×), `Very good` (4×), `Good` (3×), `Questionable` (0.5×), `Reject` (0.25×), or `Entire teaching invalid` (−50 points per model response). Positive-weight assessments multiply the group’s contribution to each model’s final score. The whole-teaching-invalid option is a separate presence penalty, rather than an inverted placement score.
- Ranking now uses a 5% per-position decay instead of a linear 100-to-0 spread, so a three-level ranking yields 100, 95, and 90.25 before teaching weight. Teaching weights are now `Mandatory` 5×, `Very good` 4×, `Good` 3×, `Questionable` 0.5×, and `Reject` 0.25×.
- Added a per-wording invalid flag. It removes positive placement points and applies a −50 penalty only to the models represented by that card, while retaining a separate whole-teaching-invalid assessment for invalid groups.

### Verification
- Built the local app successfully from all 20 completed responses.
- Confirmed the generated data contains 14 multi-model groups and the required rating scale.
- Checked JavaScript syntax and repository diff whitespace.

### Follow-up
- Renamed the authoritative-teachings comparison run from the incorrect `luke-12-14-32` prefix to `luke-10-25-37`, including all 62 prompt, response, provider-payload, and metadata files. Updated the ranker default accordingly.


---

## 2026-07-20 — local-teaching-clustering-pilot — Codex

### Goal
Test a local, embedding-based alternative to the Good-Samaritan-specific semantic regex grouping step.

### Changes made
- Added `external-data/scripts/cluster_teachings_local.py`, which exact-bundles anonymized labels, creates local FastEmbed BGE embeddings, and proposes conservative complete-linkage cosine clusters. It preserves labels, response support, and pairwise similarity for review rather than selecting canonical wording.
- Added `external-data/scripts/build_cluster_ranking_app.py`, which turns those local cluster proposals into the existing blind ranking UI while preserving the model-to-response mapping only for post-ranking aggregation.
- Generated a Luke 12 temperature-0 cluster artifact with 210 label occurrences, 111 exact-normalized bundles, and 55 proposed clusters; 27 have competing wording variants.
- Built and served a separate Luke 12 ranking app without overwriting the Luke 10 ranker.

### Verification
- The local clustering run completed without LLM calls after its one-time embedding-model download.
- On the earlier Luke 10 anonymized labels, the same method produced 14 multi-member clusters, recovering strong wording-variant families such as love of God, compassion, neighborliness, and status-versus-righteousness.


---

## 2026-07-20 — inclusive-bible-extraction-debug — Codex

### Goal
Make PDF extraction decisions inspectable and recover chapter starts represented only by range headings.

### Changes made
- Added `--debug-page PAGE` and `--debug-output PATH` to `~/extract-inclusive-bible.py`. The JSON report records each raw PDF text block, bounding box, font size, and classification decision.
- Added a conservative chapter-range rule: a standalone heading beginning `N:1` (for example, `3:1—4:13`) now emits `--- Chapter N ---` without depending on enlarged type.
- Confirmed the TIB EPUB has semantic headings, but `h2.h2k` returns only 46 entries, so it is not a complete all-book selector; the EPUB table of contents will be needed for a full book-title map.

### Verification
- Debugged Luke 3 on PDF page 691: `3:1—4:13` is recognized as a `chapter_range_start` with opening chapter `3`.
- Rendered that page through the extractor and confirmed it produces `--- Chapter 3 ---`.


---

## 2026-07-20 — inclusive-bible-epub-book-titles — Codex

### Goal
Recover all book-title locations from the source EPUB without depending on PDF typography or one heading class.

### Changes made
- Added `external-data/scripts/extract_epub_book_titles.py`, which treats `OEBPS/Text/Toc.xhtml` as authoritative, resolves each canonical book link to its actual XHTML heading, and records the element, class, and source anchor.
- Generated `external-data/derived-untracked/inclusive-bible-epub-book-titles.json`.

### Verification
- Extracted all 73 Catholic-canon Bible books.
- Verified mixed heading structures: Genesis/Psalms use `h3.h3a`, Isaiah uses `h3.h3b`, and John uses `h2.h2k`.
- Handled 1 Maccabees, whose table-of-contents link lacks an anchor, by matching its heading text within the linked XHTML document.


---

## 2026-07-20 — inclusive-bible-epub-chapter-audit — Codex

### Goal
Test whether EPUB chapter markers can be recovered as a complete sequential series for every book.

### Changes made
- Added `external-data/scripts/validate_epub_chapter_sequence.py`, which uses the EPUB book-title map, expected chapter counts, and chapter-like heading markers to create a book-by-book audit report.
- Generated `external-data/derived-untracked/inclusive-bible-epub-chapter-validation.json`.

### Verification
- Audited all 73 books: 24 have complete sequential heading markers; 49 need review.
- The result establishes that a heading-only EPUB parser is insufficient: many chapters are represented inline or by variant markup, so the production chapter extractor must support more than heading tags.

### Follow-up refinement
- Added support for inline enlarged chapter starts encoded as a `fontsize…` span containing the chapter number immediately followed by superscript `:1`.
- This recovers Genesis 3; Genesis now validates sequentially through chapter 50. The full audit rises from 24 to 25 passing books, leaving 48 books for additional markup-pattern analysis.
- Added the unstyled inline form `N<sup>:1</sup>` after inspecting Exodus 13. This recovers Exodus 13; Exodus now validates through chapter 40, raising the audit to 26 passing books and 47 requiring further pattern analysis.

### Completed refinement
- Extended the audit across the EPUB spine rather than stopping a book at an XHTML-file boundary; this recovers Psalms after Psalm 73.
- Added precise literal-start recognition for ordinary, styled, split, and poetic chapter markers while rejecting a heading followed by `:10` (the false 2 Chronicles 9).
- Kept section-range references separate from literal chapter starts, so structural ranges such as `19:21–28:31` supply coverage without producing false duplicate chapters.
- Accounted for the source's unmarked opening verse in a small number of books, the five unnumbered one-chapter epistles, Malachi's four-chapter presentation, and Esther's non-linear placement of Greek additions.

### Final verification
- Regenerated `external-data/derived-untracked/inclusive-bible-epub-chapter-validation.json`: all 73 books have complete canonical chapter coverage, with zero missing, unexpected, or duplicate literal chapter markers.
- Esther retains its literal display order and the explicit heading references used for canonical coverage in the report, rather than silently treating its inserted material as ordinary sequential markup.

### EPUB text rendering
- Added `external-data/scripts/extract_inclusive_bible_epub.py`, which turns the same EPUB spine, canonical book-title map, and audited chapter logic into marker-formatted plain text.
- Generated `external-data/derived/The Inclusive Bible -- Priests for Equality -- EPUB.txt` without overwriting the earlier PDF-derived output.
- Verified the rendered EPUB text has all 73 canonical `----- BOOK -----` headings and all 1,335 `--- Chapter N ---` headings.

### TIB pericope extraction
- Added `external-data/scripts/extract_tib_pericope.py`, a TIB EPUB pericope extractor that writes clean inline-verse text, an individual verse array, and separate structured footnotes.
- It resolves visible footnote markers to their EPUB footnote text and records the source ID and verse anchor; a Matthew 1:19 test resolved `‡` correctly.
- Generated the third pilot source record at `external-data/derived-untracked/pericopes/luke-15-11-32--TIB.json`: 22 verses, Luke 15:11–32, and no footnotes in this passage.

---

## 2026-07-21 — micro-passage model-calibration plan — Codex

### Goal

Expand model-comparison evidence without requiring human ranking of another full-pericope-sized teaching set for every test.

### Decisions made

- Production extraction remains pericope-based; model calibration will use a separate set of short, coherent excerpts expected to yield one to three teaching groups each.
- Added a 12-excerpt core set spanning narrative, law, poetry, wisdom, prophecy, direct Jesus teaching, parable, and epistle exhortation.
- Kept four translation-sensitive excerpts as a separate extension so ordinary extraction quality is not conflated with translation-variance handling.
- Formalized an optional `## Context only` source-envelope section. It may resolve speaker, audience, or referents, but teachings must be extracted only from `## Source text`.

### Artifacts created or updated

- `model-calibration-micro-passage-set.md`
- `pilot-kit/extraction-prompt.md`
- `pilot-kit/source-manifest.md`

---

## 2026-07-21 — covenantal-setting and scope guardrail — Codex

### Goal

Preserve an extraction passage's covenantal setting without letting a single-pericope model decide later theological applicability.

### Changes made

- Added optional `covenantal_setting` to schema v3: controlled label array, evidence references, and confidence.
- Defined the controlled labels as Creation, Noahic, Abrahamic, Sinai, Davidic, New covenant, no specific setting, or implicit/disputed setting.
- Added an explicit extraction-prompt warning against universalizing a contextual command or deciding present-day binding, supersession, or fulfillment.
- Updated review guidance and runner validation for the optional field.

---

## 2026-07-21 — contextual-passage and explainer separation — Codex

### Goal

Give models enough supplied context to interpret compact target excerpts without allowing surrounding material or editorial explanation to become additional extracted teachings.

### Changes made

- Replaced the simple `Context only` convention with separate `Context passages` and `Context explainer` sections while retaining backward compatibility in the prompt.
- Defined context passages as referenced primary textual evidence and the explainer as concise, neutral human orientation.
- Required teachings to come only from `Source text` and materially used contextual references to appear in `context_used`.
- Made a neutral `Context explainer` mandatory for every model-calibration input so each compact excerpt says where it sits in its book's larger narrative, poetic structure, or argument without pre-solving the extraction.
- Expanded the Amos 5:21–24 envelope with Amos 5:7, 5:10–13, and 5:16–20 plus a neutral explanation of injustice and coming judgment.

---

## 2026-07-21 — reviewed-prompt dispatch support — Codex

### Goal

Allow a reviewed, assembled extraction prompt to be dispatched exactly as
inspected instead of accidentally treating it as a source envelope and nesting
it inside another prompt.

### Changes made

- Added `--assembled-prompt` to the project runner; it recovers source metadata
  for output naming and validation but sends the reviewed prompt text unchanged.
- Made results default to the assembled prompt's directory and derive the run
  label from its filename.
- Removed unused future translation-comparison language from the extraction
  prompt while retaining the single-translation input boundary.
- Removed the unused cross-version consensus computed-field specification from
  active schema v3.
- Regenerated all six unsent micro-calibration run-2 prompts.

---

## 2026-07-21 — virtue/vice extraction and teaching-order guardrail — Codex

### Goal

Capture what a passage morally commends or condemns while preventing bare
virtue and vice labels from being misclassified as teachings.

### Changes made

- Added required, empty-allowed `virtues` and `vices` arrays to schema v3. Each
  entry contains one quality, target-passage evidence references, confidence,
  and optional notes.
- Defined virtues/vices as evaluated qualities or dispositions, distinct from
  broad topics and from complete teaching claims or instructions.
- Reordered teaching construction so `passage_teaching` is formulated before
  its reusable `teaching` array, both in the example JSON and instructions.
- Required models to extract virtues and vices before teachings and to split
  combined trait labels such as `Peace and purity`.
- Added runner validation for virtue/vice structure and for teachings that
  directly repeat, or only conjoin, extracted virtue/vice labels.
- Updated the review rubric and canonical brief. Preserved the completed James
  run-2 prompt unchanged as a record of what was actually sent.

---

## 2026-07-21 — six-passage schema-v3 run-3 prompt package — Codex

### Goal

Rebuild the six micro-calibration prompts with virtue/vice extraction and verify
that the assembled package is complete, ordered, and free of duplicated
sections.

### Changes made

- Built six dry-run prompts under `micro-calibration/run-3`; no OpenRouter
  requests were sent and completed run-2 artifacts were not changed.
- Removed redundant wrapper headings around the embedded schema and taxonomy
  documents.
- Renamed the two generic `Rules` headings to `Topic rules` and `Conveyance
  rules` so exact section titles are unique.
- Deep-audited the James 3:13–18 prompt for substituted placeholders, package
  order, unique headings, one source envelope, virtue/vice-before-teachings
  ordering, `passage_teaching`-before-`teaching` ordering, and absence of the
  retired cross-version section.
- Reordered every teaching object and its generation instructions to
  `passage_teaching` → `notes` → `teaching`, so concise evidence and caveats can
  constrain the reusable teaching labels before the model writes them; rebuilt
  and re-audited all six run-3 prompts.

---

## 2026-07-21 — James virtue/vice blinded comparison — Codex

### Goal

Evaluate model virtue and vice extractions with the same blinded grouping,
ranking, invalid-example penalties, and aggregate scoring workflow used for
teachings.

### Changes made

- Added a moral-trait anonymizer that retains virtue/vice type, evidence,
  confidence, and notes while removing model identity.
- Included 14 valid and 9 parseable `needs_review` James 3 run-3 responses; the
  one missing-content request error was excluded.
- Added local embedding clustering that keeps virtues and vices in separate
  cluster spaces. Selected a `0.25` distance threshold after `0.30` over-grouped
  humility, integrity, and sincerity.
- Produced 25 initial groups from 39 normalized labels: 13 virtue groups and 12
  vice groups.
- Generalized the ranking UI's visible terminology so the same interaction and
  scoring engine can present moral traits without teaching-specific labels.
- Built and served the James 3 run-3 moral-trait ranker locally on port 8795.

---

## 2026-07-21 — passage-specific virtue/vice disambiguation — Codex

### Goal

Make broad moral-trait labels such as `Purity` and `Wisdom` interpretable in
their passage-specific senses without asking models to invent neat antonyms.

### Changes made

- Expanded each virtue and vice record to capture its passage-specific form,
  bearer, contextual sense, optional notes, reusable label, and optional
  passage-grounded contrasts before evidence and confidence.
- Defined structured contrasts with a label, polarity, explicit/contextual
  basis, and target-passage evidence; prohibited manufactured semantic
  antonyms and directed inferred clarification into `sense` or `notes`.
- Updated the extraction prompt, review rubric, runner validation, moral-trait
  anonymizer, and local clustering output for the richer record shape.
- Kept the anonymizer backward-compatible with completed run-3 records.
- Built and audited six unsent micro-calibration run-4 prompt packages. The
  audit confirmed complete substitution, unique James headings, correct field
  and instruction order, one source envelope per prompt, and no retired
  cross-version section.

---

## 2026-07-21 — standalone teaching sentence specification — Codex

### Goal

Make every reusable teaching a concise grammatical sentence whose meaning and
scope survive when it is detached from the passage, record, and neighboring
teaching values.

### Changes made

- Traced the original standalone, atomic, concision, and deduplication rules to
  the Luke 10 consolidation artifact `compile-teachings-prompt.txt`; the full
  rules had not previously been part of first-pass pericope extraction.
- Aligned the consolidation prompt and schema-v3 extraction instructions around
  the same four validity tests, with generic valid/invalid examples.
- Required complete independent clauses, resolved referents, necessary actors,
  objects, conditions, and scope qualifiers, standard capitalization, and one
  sentence per reusable teaching.
- Added explicit protection against backreferences to the passage, notes,
  another array value, or list order, as well as grammatical wrappers around
  bare topics and traits.
- Made accuracy, standalone meaning, scope, and modality outrank the short word
  target; imperatives are now reserved for genuine instructions or
  prohibitions, while declarative and conditional forms preserve other teaching
  forces.
- Updated the review rubric and rebuilt all six unsent run-4 prompts. Each
  assembled prompt contains exactly one full four-test section, one source-text
  section, and no unresolved template markers. No OpenRouter requests were
  sent.

---

## 2026-07-21 — canonical shared teaching-validity rules — Codex

### Goal

Prevent the first-pass extraction prompt and authoritative consolidation prompt
from drifting into different versions of the teaching-validity rules.

### Changes made

- Added `pilot-kit/teaching-validity-rules.md` as the single canonical source
  beginning with `Apply all four required tests:` and continuing through the
  sentence-form, grammar, modality, and quotation guidance.
- Changed the pericope runner to inject that source through the
  `{{TEACHING_VALIDITY_RULES}}` prompt marker.
- Replaced the duplicate schema text with a link to the canonical specification.
- Added a synchronization/check script for the generated copy embedded in
  `compile-teachings-prompt.txt`.
- Preserved the concurrent wording refinements that one-word imperatives are
  allowed only very rarely and that sentence grammar must follow the passage's
  teaching mode.
- Defined atomicity as one semantic lesson rather than one verb, action, clause,
  or object. Added a separation test and explicit reasons to retain composite
  actions, coordinated comparisons, and relational teachings as single lessons.
- Rebuilt the six unsent run-4 prompts and verified that the consolidation
  prompt and every extraction prompt contain exactly one byte-identical copy of
  the canonical rules. No OpenRouter requests were sent.

---

## 2026-07-22 — passage context in blinded ranking apps — Codex

### Goal

Keep judges oriented to the source passage while comparing teaching or moral-
trait outputs.

### Changes made

- Added a passage-context data contract containing reference, translation,
  pericope title, human-written summary, and the complete target-passage text.
- Added a tracked catalog of summaries and local source-envelope locations for
  the three Luke pilots and six micro-calibration passages; copyrighted text is
  still read from git-ignored source envelopes and written only to local app
  outputs.
- Added a visible passage heading and summary above the judging controls, plus
  an accessible native disclosure for the full passage. Its expanded state is
  retained across the app's in-page rerenders.
- Updated the teaching-cluster, virtue/vice, and original regex-ranker builders
  so future generated apps require and emit passage context automatically.
- Added a refresh utility and applied it to all eight existing generated
  rankers without changing their `source_prefix` storage keys, preserving
  browser-saved rankings.
- Verified JavaScript and Python syntax, built teaching and moral-trait smoke
  apps, and confirmed all eight refreshed apps contain complete passage context
  and current shared interface assets.

---

## 2026-07-22 — topic-to-verse benchmark source research — Codex

### Goal

Identify authoritative or reusable topic-to-verse indexes that can ground
prompt design and model evaluation for topics, virtues, and vices.

### Findings

- Identified Nave's Topical Bible and Torrey's New Topical Textbook as the most
  useful independent public-domain editorial sources.
- Downloaded and inspected the current CC-BY OpenBible.info topical archive:
  71,202 mappings across 6,711 topic strings. Reverse lookups over the pilot
  passages confirmed valuable coverage but substantial crowd-label noise.
- Identified the copyrighted Dictionary of Bible Themes and Thompson
  Chain-Reference Bible as strong modern sources for manually adjudicated gold
  samples. The former has explicit character and threat hierarchies closely
  aligned with virtue/vice extraction.
- Confirmed that Logos is probably the comprehensive study platform being
  recalled; its Topic Guide and Factbook are useful for spot checks but are not
  an open bulk dataset.
- Documented a source-separated silver-standard design, a human gold-set
  process, reference-range hazards, evaluation measures, and the major coverage
  gap for The Inclusive Bible's deuterocanonical books in
  `topic-index-source-research.md`.

---

## 2026-07-23 — prompt-package section order — Codex

### Goal

Make the active first-pass extraction prompt read as a coherent operational
sequence rather than separating a field's rules from its controlled vocabulary.

### Changes made

- Reorganized the active `pilot-kit/extraction-prompt.md` into explicit Task,
  Source and scope limits, Topics, Moral traits and teachings, Conveyance,
  Output requirements, Schema reference, and Source envelope sections.
- Moved the Topic Taxonomy directly after the topic rules and the Conveyance
  Taxonomy directly after the conveyance rules. The schema is now a clearly
  labeled reference after all operational instructions, so it no longer
  interrupts the topic/conveyance/teaching sequence.
- Rebuilt all six unsent micro-calibration run-4 prompts from the active
  template; no OpenRouter requests were sent.

---

## 2026-07-23 — single-layer extraction prompt consolidation — Codex

### Goal

Eliminate the competing instruction layers in the assembled model prompt while
retaining every useful requirement previously stored in the schema prose,
taxonomy rules, or implied by the source-envelope sections.

### Changes made

- Made `pilot-kit/extraction-prompt.md` the single operational instruction
  layer. Its general rules are now grouped as evidence boundaries, scope and
  applicability, confidence, and extraction sequence. Its extraction targets
  then proceed together as record metadata and summary, covenantal setting,
  topics, virtues/vices, teachings, and conveyance, followed by output
  requirements, field contract, and passage input.
- Migrated the schema's useful prose into the appropriate prompt stages,
  including context-use boundaries, the complete covenant vocabulary and
  non-universalization rule, all five confidence definitions, topic
  granularity, detailed moral-trait construction and contrast rules, teaching
  construction, and passage/teaching conveyance distinctions.
- Added an explicit policy for `Source text`, context material, and `Source
  notes`, and delimited the schema reference and source envelope as contract and
  data blocks rather than additional instruction layers.
- Reduced `schema-v3.md` to the output example and field contract. Reduced the
  taxonomy files to their approved controlled vocabularies because their
  operational rules now live in the extraction prompt.
- Changed the runner to embed standalone Markdown files as nested fragments:
  imported topic and conveyance taxonomies are level-three sections, their
  contents are level four, and the schema and source envelope follow the same
  hierarchy. Human-facing reference-file preambles are omitted from model
  prompts. Updated assembled-prompt parsing to read the delimited nested source
  envelope while retaining compatibility with legacy heading levels.
- Rebuilt and audited all six unsent micro-calibration run-4 prompts. No
  OpenRouter requests were sent.

---

## 2026-07-22 — Strong's embedded topical-index identification — Codex

### Finding

- Confirmed that the 2010 red-letter *New Strong's Expanded Exhaustive
  Concordance* contains a complete topical index in addition to the ordinary
  word concordance and Hebrew/Greek dictionaries.
- Identified the component as the separately published *Nelson's Topical Bible
  Index*: more than 8,000 topics and subtopics with Scripture references,
  context summaries, and brief definitions.
- Added it to the topic-index research as a copyrighted, provisionally
  independent editorial source. Its preface and acknowledgments still need to
  be examined before counting it as an independent silver+ vote.

---

## 2026-07-22 — Nave and Torrey topical-index acquisition — Codex

### Goal

Acquire local, inspectable copies of the two leading public-domain topical
indexes for later topic-to-passage benchmark construction.

### Changes made

- Downloaded Nave's *Topical Bible* and Torrey's *New Topical Textbook* from
  CCEL in both plain-text and structured ThML/XML forms under
  `external-data/raw-untracked/topical-indexes/`.
- Validated both XML files as well-formed. Nave contains 5,322 encoded terms
  and 77,934 Scripture-reference elements; Torrey contains 623 encoded terms
  and 38,572 Scripture-reference elements.
- Recorded exact source URLs, retrieval date, SHA-256 hashes, and the licensing
  distinction between the public-domain historical works and CCEL's electronic
  formatting.

---

## 2026-07-23 — Project Gutenberg topical-reference spike — Codex

### Goal

Determine whether Gutenberg contains additional public-domain works that can
contribute reliable topic-to-verse mappings.

### Findings and changes

- Confirmed that Gutenberg's HTML search must not be scraped and tested its
  supported OPDS search feed. Four shallow queries produced poor relevance but
  identified Richard Watson's explanatory Bible dictionary.
- Downloaded Gutenberg's official weekly metadata CSV and searched all 78,951
  records locally using titles, Library of Congress subjects, and reference-
  work vocabulary.
- Identified and downloaded two serious mapping candidates: F. C. Holliday's
  *A Bible Hand-Book* and *Bible Readings for the Home Circle*. Both directly
  organize substantial sets of Bible passages under thematic headings, though
  both require viewpoint and editorial-quality evaluation.
- Inspected and retained three secondary candidates: *The Expositor's Bible:
  Index*, William Evans's *The Great Doctrines of the Bible*, and Watson's
  dictionary.
- Recorded source URLs and SHA-256 hashes for the catalog and downloaded EPUBs,
  and added the evaluation to `topic-index-source-research.md`.

---

## 2026-07-23 — Google Books and public-domain study-Bible spike — Codex

### Goal

Search Google Books more deeply for public-domain topical/theme indexes and
study Bibles that can supply topic-to-verse or verse-to-topic evidence.

### Findings and changes

- Built a resumable, rate-limited Google Books API runner with 74 search
  queries, raw-response caching, public-domain filtering, provisional work
  grouping, retry handling, and CSV/JSON outputs.
- Completed an active set of 144 cached API result pages without a service
  rate-limit error. The final catalog contains 1,879 unique full-view volumes,
  1,865 marked public domain in the US, and 1,524 provisional works.
- Found and inspected Charles Simmons's 750-topic *Scripture Manual*, a strong
  direct topic-to-proof-text source with an explicit doctrinal purpose.
- Expanded the search to study, reference, chain-reference, annotated, and
  self-interpreting Bibles. The leading discoveries were the original 1908
  Thompson *Marginal Chain-Reference Bible*, the 1910 Monser
  *Cross-Reference Bible*, and Nave's 1907 *Student's Bible*.
- Downloaded unrestricted public-domain OCR for those three original editions
  from Internet Archive. Thompson and Monser are strong candidates for
  machine-parsed silver-standard sources; the Student's Bible is useful
  reverse-mapping evidence but belongs to the same editorial family as Nave's
  topical index.
- Corrected the earlier assumption that Thompson was available only as a
  copyrighted commercial source: the expanded modern editions are
  copyrighted, but the 1908 first edition is public domain and downloadable.
- Documented source lineage, theological cautions, URLs, and SHA-256 hashes in
  `topic-index-source-research.md` and the raw-data provenance files.

---

## 2026-07-24 — Open-ended topic extraction policy — Codex

### Goal

Stop forcing passage topics into a small extraction-time vocabulary and move
topic-sprawl control to a provenance-preserving post-processing stage.

### Changes made

- Archived the complete former extraction prompt and 25-label controlled
  vocabulary under `pilot-kit/archive/closed-topic-taxonomy-v1/`, together
  with rollback notes for the former schema and runner validation.
- Replaced the approved topic taxonomy in the live prompt with ten
  non-exhaustive example labels and explicit permission to produce other
  concise, passage-supported topics.
- Removed `taxonomy_proposals.topics` from schema v3. Conveyance category and
  subtype proposals remain controlled and unchanged.
- Updated the runner to accept any nonempty topic string, detect duplicate
  topic labels case-insensitively, and retain legacy prompt-marker support.
- Documented three post-processing options: canonical merging that favors
  accepted labels, a separate model consolidation pass, and mapping to
  reviewed external topical references while retaining unmatched raw labels.
- Rebuilt all six unsent run-4 micro-calibration prompts. Each contains the
  open policy and examples once, contains no old topic guardrail language,
  and has no unresolved prompt markers.

### Verification

- Confirmed novel James labels `Heavenly Wisdom`, `Jealousy`, and
  `Peacemaking` pass topic validation.
- Confirmed a whitespace/case-equivalent duplicate topic is still rejected.
- The rebuilt James prompt is 193 words and 1,464 characters shorter than the
  archived closed-taxonomy version.

---

## 2026-07-24 — James run-4 topic extraction and reference comparison — Codex

### Goal

Measure how the open-topic run changed James 3:13–18 results relative to the
closed-taxonomy run and to Nave, Torrey, and OpenBible.info.

### Findings and changes

- Added a reusable response-topic assembler and extracted all 24 parseable
  run-4 topic arrays, including four records needing review only for unrelated
  conveyance issues.
- Run 4 produced 118 topic mentions and 26 exact labels, versus the historical
  run-3 snapshot's 100 mentions and 13 labels. Mean topics per response rose
  only from 4.35 to 4.92.
- All 24 run-4 models identified wisdom and either peace or peacemaking.
  Opening the vocabulary surfaced passage-specific jealousy/envy, selfish
  ambition, conflict/strife, purity, and sincerity/hypocrisy concepts that the
  closed taxonomy mostly replaced with broad proxy labels.
- Reverse-mapped the passage to 12 Nave terms, five Torrey terms, and 80
  OpenBible labels. The editorial indexes strongly support the new negative
  topic families; OpenBible adds recall but also conspicuous noise.
- Preserved the OpenBible scored archive under the raw topical-index directory
  with source attribution and a SHA-256 checksum.
- Saved the complete run-4 assembly and a human-readable comparison under
  `external-data/derived-untracked/micro-calibration/`.

---

## 2026-07-24 — Six-passage reference-topic roundup — Codex

- Added `external-data/scripts/extract_reference_topics.py`, a reproducible
  reverse-lookup utility for Nave, Torrey, and the locally archived
  OpenBible.info scored-topic dataset.
- Generated raw, source-separated topic lists for all six micro-calibration
  passages. Each OpenBible label retains its matching citation(s) and highest
  source score, so broad-citation noise remains visible rather than being
  silently filtered.

---

## 2026-07-24 — Preserve parseable needs-review records — Codex

- The OpenRouter runner now writes `--record.json` for every parseable JSON
  object, including `needs_review` responses. Metadata continues to carry the
  validation errors and remains the authority on whether a record is valid.
- Updated the teaching/trait anonymizers and ranking-app record discovery so
  they exclude needs-review record files by default and include them only when
  their existing `--include-needs-review` option is requested.
- Confirmed with an isolated revalidation fixture that a response with an
  unapproved conveyance subtype produces both `demo--record.json` and
  `needs_review` metadata with its validation error.

---

## 2026-07-24 — Psalms 1 run-4 topic analysis and reusable scoring — Codex

- Assembled all 23 parseable Psalms 1:1-3 topic responses, including three
  needs-review records whose errors do not concern their topics. One request
  error remains excluded.
- Added a reviewable topic-family configuration and reusable
  `score_topic_families.py` coverage scorer. It treats semantic families once
  per model and keeps non-candidate families visible.
- Produced a compact Nave/Torrey/OpenBible comparison, provisional six-topic
  canonical set, and coverage ranking. MiniMax M2.7 was the only full 6/6
  coverage response in this passage.
- Installed and validated the global `bible-extraction-analysis` Codex skill,
  which directs future topic and virtue/vice analysis to the local reusable
  workflow and keeps reports Glow-readable at 180 columns.

### Follow-up normalization and embedding experiment

- Revised the Psalm family mapping to normalize case-only variants, combine
  YHWH-law variants and righteous/obedient conduct, and keep meditation on
  God's law distinct from delight in God's law.
- Added `cluster_model_topics_local.py`, which exact-normalizes model topics
  and proposes local FastEmbed complete-linkage clusters without an LLM.
- Tested distance thresholds 0.20, 0.24, 0.26, 0.30, and 0.40. The strict
  0.24 setting is useful for review and flags an ambiguous delight/divine-law
  join; broader settings make clearly unsuitable wisdom/blessedness and
  prosperity merges. The reviewed semantic family table remains necessary.

---

## 2026-07-24 — Amos 5 run-4 topic analysis — Codex

- Assembled all 23 parseable Amos 5:21-24 topic responses, including two
  needs-review records whose errors are outside their topic arrays; one
  rate-limited request remains excluded.
- Produced the four-family candidate analysis, source comparison, and
  reproducible model coverage scores. Justice and worship had unanimous model
  support; righteousness appeared in 22/23, making this passage a weak
  differentiator except for detection of empty/hypocritical worship.
- Ran the local topic clusterer at 0.20, 0.24, 0.30, and 0.40. The 0.24 strict
  output is the default review artifact; 0.30 adds plausible offering and
  social-ethics pairs but cannot resolve target-text scope.

### Follow-up family reconciliation

- Made the raw-label versus semantic-family distinction explicit in the Amos
  report. `Judgment` and `Divine Rejection` now map with `Divine judgment`;
  `Religious hypocrisy` maps with `Hypocrisy`; and `Ritual offerings` plus
  `Sacrifices` map with worship/offerings.
- The 0.24 clusterer agrees on judgment, religious-hypocrisy, and several
  other pairs, but groups `Divine Rejection` with empty-worship rejection;
  the reviewed mapping intentionally overrides that ambiguous proposal.

---

## 2026-07-24 — Genesis 39:7-12 run-4 topic analysis — Codex

- Assembled all 24 parseable topic responses, including one needs-review
  response whose empty virtue/vice fields do not affect its topics.
- Produced a compact Nave/Torrey/OpenBible comparison, a reviewable five-family
  mapping, and reproducible coverage scores. All 24 models identify sexual
  temptation/resistance; 21 identify each of the provisional
  integrity/sexual-ethics and faithfulness/loyalty families.
- Ran the local topic clusterer at the required 0.20, 0.24, 0.26, and 0.30
  thresholds. The report adopts the conservative joins and explicitly records
  source- and passage-based human extensions, including the handling of
  loyalty/fidelity, action labels, and the explicit "sin against God" frame.

### Follow-up normalization safeguard

- Corrected the Genesis report's erroneous display of case-only variants as
  separate topics (`Sexual ethics` / `Sexual Ethics`, and `Sexual purity` /
  `Sexual Purity`). Raw variants remain preserved in the assembled artifact,
  while human-facing counts now use mechanical case/whitespace normalization.
- Extended the topic assembler to emit normalized-frequency rows with raw
  variant provenance. The coverage scorer now rejects duplicate family labels
  that differ only by case or surrounding whitespace.
- Tightened the global extraction-analysis skill: mechanical normalization is
  mandatory before reporting; semantic family merging remains the separately
  reviewable step.

---

## 2026-07-24 — Exodus 20:8-11 run-4 topic analysis — Codex

- Assembled all 24 parseable, valid topic responses and produced a family-first
  report: every normalized raw label is visibly assigned to a reviewed family
  or marked context-only/unmapped.
- The provisional candidate set is Sabbath/sacred time, work and rest,
  creation, and covenantal command/obedience. All models identified Sabbath
  and creation; the less-frequent covenantal-command family provides the only
  modest coverage differentiation.
- Ran the required local clusterer at 0.20, 0.24, 0.26, and 0.30. The strict
  Covenant/Covenant-obedience and Worship/Worship-of-YHWH joins are adopted;
  the report explicitly accepts the secondary Holy-time/Sabbath join and
  declines the Commandment/Holiness suggestion.

---

## 2026-07-25 — Luke 18:9-14 run-4 topic analysis — Codex

- Assembled 22 parseable responses: 19 valid and three needs-review records
  whose errors do not concern topics. Excluded one malformed GLM response and
  one provider rate-limit failure.
- Produced a family-first Nave/Torrey/OpenBible comparison with five
  provisional candidates: humility, self-righteousness/pride/contempt, prayer
  for mercy/repentance, justification before God, and humbling/exaltation.
- Ran local clustering at 0.20, 0.24, 0.26, and 0.30. Accepted the strict
  Divine-justification/Justification join; explicitly declined cluster merges
  that would erase the parable's humility versus self-righteousness contrast.

---

## 2026-07-25 — Second micro-calibration core set: prompt preparation — Codex

- Prepared TIB source envelopes and assembled current run-4 prompt packages
  for Genesis 1:26-28, Leviticus 19:33-37, Proverbs 3:5-6, Isaiah 55:6-9,
  Luke 6:27-31, and John 13:34-35.
- Each envelope has a neutral literary/narrative context explainer; no context
  passage is used as a second extraction target. Passage wording was checked
  against the existing normalized full TIB EPUB text.
- Verified every assembled prompt has exactly one source-text, context, and
  source-notes block; exactly one canonical teaching-validity section; and no
  unresolved template markers. No OpenRouter requests were sent.

---

## 2026-07-25 — John 13:34-35 run-4 topic analysis — Codex

- Analyzed all 22 parseable, valid responses; DeepSeek V4 Flash and Step 3.5
  Flash timed out before returning a response.
- Produced a source-grounded three-family report: love one another, new
  commandment, and discipleship/public witness. Love and discipleship were
  unanimous; 15 models explicitly named the commandment.
- Added a fresh local Nave/Torrey/OpenBible reverse lookup and documented the
  unusually high OpenBible crowd-label noise for this passage.
- Ran local clustering at 0.20, 0.24, 0.26, and 0.30. The commandment wording
  merge is stable and adopted at every threshold; witness joins discipleship
  by the explicit verse-35 relationship rather than embedding similarity.

---

## 2026-07-25 — Luke 6:27-31 run-4 topic analysis — Codex

- Analyzed 21 parseable responses: 19 valid and two needs-review records whose
  errors do not concern topics. Excluded one upstream rate-limit failure and
  two 300-second request timeouts.
- Produced a six-family review map with four provisional candidates:
  enemy-love/blessing/prayer, non-retaliation, generosity/non-possessiveness,
  and Golden Rule/reciprocity. Mercy/forgiveness and broad ethical framing
  remain visible non-candidate output.
- Ran local clustering at 0.20, 0.24, 0.26, and 0.30. Accepted strict wording
  joins, explicitly retained generosity and reciprocity as separate target
  subjects despite their 0.24 embedding join, and declined the secondary
  non-possessiveness/non-retaliation merge.

---

## 2026-07-25 — Luke 6:27-31 topic-analysis refresh — Codex

- Archived the prior report, reference lookup, assembled-topic data, family
  map, coverage scores, and all four clustering outputs before re-running the
  analysis with the cluster-first workflow.
- The late MiniMax M3 response is now included: 22 parseable responses (20
  valid and two needs-review for non-topic issues). Gemma 4 26B Free was
  rate-limited and Step 3.5 Flash timed out, so those two remain excluded.
- Preserved the existing human-reviewed family decisions while updating the
  report and reproducible artifacts with the refreshed counts and coverage.

---

## 2026-07-25 — Normalized topical reference index — Codex

- Added a deterministic builder that converts Nave, Torrey, and OpenBible into
  178,257 searchable citation-level JSONL records with normalized books, verse
  bounds, raw OSIS references, OpenBible scores, source filenames, and
  provenance hashes.
- Refactored the passage lookup to query the normalized index, accept common
  book aliases such as `Luk` and `Luke`, reject unknown books cleanly, and mark
  citations extending outside the target range as broad.
- Updated the `bible-extraction-analysis` skill to rebuild and query this index
  instead of reasoning directly over three raw source formats. Verified
  deterministic rebuilds and matching Luke 6:27–31 results: 16 Nave topics,
  two Torrey topics, and 106 OpenBible topics.

---

## 2026-07-25 — Reproducible topic-analysis prompt packaging — Codex

- Added a passage-agnostic prompt assembler and a one-command orchestration
  script that rebuilds the normalized reference index, assembles run topics,
  clusters at 0.20, 0.24, 0.26, and 0.30, and writes a prompt plus manifest.
- Generated a self-contained Luke 6:27–31 run-4 OpenRouter prompt containing
  the source envelope, 18 mechanically normalized topic rows, all 22 per-model
  submissions, all 124 reference topics, and every non-singleton cluster
  proposal. Existing family maps, scores, and completed reports are excluded.
- Verified deterministic prompt regeneration and audited the expected counts:
  16 Nave, two Torrey, 106 OpenBible, and 4/5/5/7 cluster proposals across the
  four thresholds.

---

## 2026-07-25 — Topic-analysis OpenRouter runner — Codex

- Added `external-data/scripts/run_topic_analysis_prompt.py`, a reusable
  multi-model runner for the self-contained topic-analysis prompt packages.
- Reused the Luke pilot's catalog tiers, parameter compatibility handling,
  concurrent OpenRouter transport, killable deadlines, and missing-content
  retry while replacing its extraction-JSON validation with a non-substantive
  check for the eight required Markdown report sections.
- The runner defaults to a zero-request dry run, preserves the exact prompt
  with a SHA-256 in its manifest, writes separate Markdown reports, untouched
  provider JSON, usage/validation metadata, and supports safe resumptions
  without overwriting completed model outputs.
- Verified syntax, CLI help, current negligible-tier catalog discovery,
  byte-identical prompt copying, a two-model local dry run, and complete versus
  incomplete report-contract validation. No OpenRouter requests were sent.

---

## 2026-07-25 — Cheap-model canonical-set similarity — Codex

- Extracted provisional candidate canonical topics from 22 usable Luke
  6:27–31 topic-analysis reports; StepFun 3.7 Flash lacked the candidate-set
  section and StepFun 3.5 Flash returned no report.
- Added a reusable report-section extractor that preserves raw labels and
  mechanically normalizes case, whitespace, and Unicode dash variants.
- Found strong conceptual convergence but weak formulation/granularity
  agreement: non-retaliation, generosity, prayer, and the Golden Rule appear
  in all 22 sets, while exact-label pairwise Jaccard similarity has a median
  of only 0.294.
- Confirmed that no report merged enemy love, blessing, and prayer into one
  family. Prayer remains separate in every set; blessing appears in nine sets
  as a source-grounded, usually zero-support candidate.

---

## 2026-07-25 — Preferred canonical-set ranking sensitivity — Codex

- Encoded the user-selected Luke 6:27–31 target as six separate families:
  love of enemies, prayer for mistreaters, non-retaliation, generosity, the
  Golden Rule, and non-possessiveness.
- Added a reusable one-to-one family scorer that uses reviewed semantic
  eligibility rules, penalizes unmatched extra topics, and sums normalized
  Levenshtein similarity across every accepted family match.
- Ranked all 22 usable cheap-model candidate sets at text-similarity weights
  of 1×, 2×, 3×, 4×, 5×, and 10×, and added a reusable cross-profile
  comparison report. At 3× the top five all retain six-family coverage; at 4×
  a cleaner five-family set enters fifth place, showing the narrow point at
  which naming becomes strong enough to compensate for a missing family
  elsewhere in the score.
- Added an extra-penalty override and repeated the six weight profiles with
  unmatched extras carrying zero penalty. Rankings are identical from 1×
  through 5×; all seven six-family responses remain ahead of every five-family
  response. The first cross-coverage reversal occurs just above 5×, while 10×
  moves three cleanly named five-family sets ahead of several six-family sets.
- Removed extra count from tie-breaking when the configured penalty is zero,
  so surplus topics now have no effect on either score or rank. Added a
  self-contained workflow summary tracing the normalized reference index,
  prompt package, OpenRouter runner, returned-report extraction, family review,
  and final score-sensitivity artifacts.
- Replaced the ambiguous union-of-top-five sensitivity table with a fixed
  ten-model roster defined by the 2× ranking. The report now shows those same
  ten models' plain ranks at every tested multiplier and states explicitly
  that the zero extra-topic penalty also applies to tie-breaking.
- Added a reusable anonymized synthesis-prompt builder. Its Luke artifact
  presents the 2× top ten in reverse rank order as Models A–J, exposes only
  their proposed topic lists, and asks a final reviewer to produce an
  authoritative set while preserving semantic boundaries and splitting
  inappropriate compound labels.

---

## 2026-07-25 — Shared OpenRouter runner architecture — Codex

- Replaced separate generic and topic-report implementations with one
  concurrent, resumable assembled-prompt engine and thin compatibility
  wrappers.
- Isolated model-catalog and request transport concerns in
  `openrouter_transport.py` and named structural response checks in
  `openrouter_validation.py`.
- Added `none`, `topic-analysis`, and `topic-synthesis` validation contracts
  plus repeatable custom required headings, so a new report shape normally
  requires a contract rather than another runner.
- Kept the Luke extraction runner specialized for source/schema prompt
  assembly and schema-v3 record artifacts, while removing its duplicate
  catalog, parameter, transport, and deadline code.
- Verified syntax, all three dry-run defaults, shared catalog discovery,
  contract validation, concurrent execution, safe resume behavior, and Luke
  prompt assembly without making live OpenRouter requests.

---

## 2026-07-25 — Topic-synthesis agreement analysis — Codex

- Parsed all 24 completed Luke 6:27–31 compilation-of-compilation responses
  into 198 topic mentions and 61 mechanically normalized formulations.
- Added reusable extraction and agreement scripts, refreshed the local topical
  reference index, clustered the new labels at 0.20, 0.24, 0.26, and 0.30,
  encoded a fully mapped reviewed-family file, and scored all responses with
  the existing family scorer.
- Compared the same ten models selected by the prior 2× ranking before and
  after synthesis. Their mean list size fell from 13.8 to 8.1, distinct
  formulations fell from 82 to 40, and median exact-label Jaccard increased
  from 0.083 to 0.231; reviewed-family median Jaccard is 0.700.
- Found a strong eight-family synthesis signal: love for enemies,
  doing good to enemies, blessing those who curse, prayer for mistreaters,
  non-retaliation, generosity, non-possessiveness, and the Golden Rule.
  Non-possessiveness remains the weakest boundary.
- Recorded explicit rejection of clusters that join love, blessing, or prayer
  merely through a shared enemy recipient, and clusters that join generosity
  with non-possessiveness through shared material objects or adjacency.

---

## 2026-07-26 — Ranked model selection and extraction resume — Codex

- Added reusable `--model-ranking` and `--top-models` options to the shared
  OpenRouter and schema-v3 extraction runners. Ranking files may expose ordered
  `model_scores` objects or a direct ordered `models` array.
- Added safe extraction `--resume` behavior: valid and needs-review responses
  are retained, request failures and absent outputs are retried, prompt hashes
  are checked for new metadata, and ambiguous artifacts are refused.
- Changed live extraction runs without `--resume` to refuse existing model
  artifacts instead of silently overwriting them.
- Verified the Luke 2× ranking resolves the intended ten models, confirmed an
  Isaiah dry run makes zero requests, and tested request-error retry followed
  by terminal-response skipping with a local mock.
- Regenerated the current Isaiah 55:6–9 run-4 prompt in a temporary directory
  and confirmed it is byte-identical to the prompt used for the existing
  extraction run (SHA-256
  `9607549acd9c721d0a12e3594ea3cda1c780be3c0b7815883649f1d7f4160664`).

---

## 2026-07-26 — OpenRouter cost reporting — Codex

- Added shared per-model token and billed-cost reporting to every OpenRouter
  runner, with a final USD sum based on OpenRouter's returned `usage.cost`.
- Added machine-readable `--cost-report.json` artifacts containing both
  current-invocation spend and cumulative selected-output cost, so resume runs
  do not count skipped requests as newly spent or hide the saved batch total.
- Kept zero-cost free routes distinct from nonzero upstream inference costs,
  and made missing-usage and BYOK limitations explicit.
- Verified shared assembled-prompt and schema-v3 extraction runs with local
  mocked responses, including paid, free, failed, and resume cases; no live
  OpenRouter requests were made.
- Added a read-only `report_openrouter_costs.py` command that prints the table
  for an existing prompt, manifest, or cost report. It falls back to legacy
  per-model metadata when the run predates cost-report artifacts and always
  makes zero network requests.

---

## 2026-07-26 — Isaiah 55:6–9 returned candidate-set extraction — Codex

- Mechanically extracted section 4, “Provisional candidate canonical set,”
  from all 20 returned cheap-model topic-analysis reports.
- All 20 reports contained a usable candidate section: 17 were structurally
  complete and three were `needs_review` only for missing report sections
  outside the extracted candidate list.
- Preserved each raw label and model provenance while normalizing only case,
  whitespace, Unicode, and dash variants. The artifact contains 54 normalized
  formulations; no semantic family assignments or canonical judgments were
  made.
- Four request errors had no response files and therefore could not contribute
  candidate sets.

### Local cluster review

- Ran `cluster_model_topics_local.py` over the returned candidate sets at
  cosine-distance thresholds 0.20, 0.24, 0.26, and 0.30 using the local
  `BAAI/bge-small-en-v1.5` embedding model; no LLM requests were made.
- Added `render_topic_cluster_review.py`, a reusable cross-threshold renderer
  that shows all strict 0.20 proposals, only newly introduced merges at each
  looser threshold, review checkboxes, preserved raw variants, and a complete
  label-to-cluster inventory.
- The Isaiah worksheet covers 53 cluster-normalized labels and 24 distinct
  review proposals. It explicitly warns that shared explanatory boilerplate
  can produce false joins and treats every cluster as a proposal rather than
  automatic canonicalization.

### Candidate-label formatting smoke test

- Traced the Isaiah candidate-label contamination to StepFun 3.7 Flash. The
  model complied with an ambiguous instruction by writing unbolded
  `Topic: grounding status` entries, while the extractor recognized only
  bold labels, spaced dashes, and opening parentheses.
- Made one narrow prompt-template change: section 4 now requires each numbered
  item to begin with only the canonical label in bold, followed by an em dash;
  all grounding and confidence information remains outside the label.
- Preserved the original Isaiah package and completed-run prompt unchanged and
  assembled a separately named smoke-test prompt whose only diff is that
  formatting instruction.
- Queried only `stepfun/step-3.7-flash`. It returned a structurally complete
  report whose 14 section-4 items all followed the requested format. The
  unchanged extractor produced 14 clean labels with no embedded grounding,
  reference, confidence, or zero-support prose.
- The live smoke test used 31,131 tokens and cost $0.03071055.

### StepFun response replacement

- At the user's request, replaced the original Isaiah cheap-model StepFun
  response with the successful formatting-smoke response. Preserved the
  superseded response as `--response.pre-format-smoke.md`, which is excluded
  from the normal `--response.md` discovery glob, and recorded both response
  hashes plus the smoke-test provenance in the paired metadata.
- Refreshed the deterministic candidate extraction, all four local cluster
  artifacts, and the manual-review worksheet. The extraction still covers 20
  reports and now contains 46 normalized formulations; the cluster worksheet
  contains 45 cluster-normalized labels and 23 review proposals.
- Confirmed that StepFun now contributes 14 clean candidate labels and that no
  candidate label contains grounding, reference-support, confidence, or
  zero-support prose. No additional OpenRouter request was made.

### Isaiah clustering with the Luke-ranked top ten

- Generated a separate Isaiah 55:6–9 cluster-review set restricted to the
  fixed Luke top-ten roster from the 2× Levenshtein, zero-extra-penalty
  ranking. All ten models had parseable Isaiah candidate sections.
- Added a repeatable exact `--model` filter to
  `extract_report_candidate_topics.py`. The renderer now records the selected
  model roster, report statuses, candidate counts, and the rationale for
  retaining parseable `needs_review` reports.
- Retained DeepSeek V4 Pro and Xiaomi Mimo V2.5 Pro despite their
  `needs_review` state because their missing required headings were outside
  the candidate-set section. StepFun is not part of the Luke-derived top ten
  and therefore does not contribute to this subset.
- The subset contains 38 mechanically normalized formulations, 37
  cluster-normalized labels, and 19 distinct review proposals across the
  0.20, 0.24, 0.26, and 0.30 worksheets. No LLM or network request was made.

### Isaiah cluster-only topic-synthesis package

- Added `build_cluster_topic_synthesis_prompt.py`, a reusable builder that
  combines a source envelope's passage and context explainer with one local
  cluster artifact.
- Built an Isaiah 55:6–9 synthesis prompt from the Luke-ranked top-ten
  distance-0.20 artifact. It includes all 21 groups—11 multi-topic clusters
  and ten singletons—while omitting model identities, occurrence counts,
  support totals, similarity scores, and validation metadata.
- The prompt makes every cluster a fallible proposal, allows merging across
  groups and splitting within them, and preserves the safeguard against
  merging topics merely because they are adjacent or share a participant,
  object, action, result, or scenario.
- Verified the assembled prompt with `run_topic_analysis_prompt.py` and its
  `topic-synthesis` response contract in a temporary dry run. The copied
  prompt was byte-identical and no OpenRouter request was made.

### Isaiah preferred-set synthesis ranking

- Extracted all ten completed Luke-top-ten Isaiah synthesis responses: 67
  topic mentions, 32 mechanically normalized formulations, and no parse
  errors.
- Generalized `extract_topic_synthesis_topics.py` so it derives the passage
  reference from either supported synthesis-prompt heading and emits the
  scorer-compatible `records` representation instead of hardcoding Luke.
- Encoded the user's five-family Isaiah target as Divine Transcendence, Divine
  Forgiveness, Urgency of Seeking God, Repentance, and Human Wickedness. The
  apparent punctuation typo in `Divine. Forgiveness` was normalized, and
  reviewed passage-specific eligibility rules preserve one-to-one family
  matching.
- Ranked all ten responses with zero extra-topic penalty at Levenshtein
  weights 1×, 2×, 3×, 4×, 5×, and 10×. Minimax M3, Nemotron 3 Ultra, and Hy
  3 Preview covered all five families and held ranks 1–3 in every profile;
  ranks 1–5 were completely stable across all weights.
- Wrote each machine-readable score profile and a ten-model weight-sensitivity
  report with expanded 2× assignments. No model or network request was made
  during extraction or scoring.

### Isaiah constrained canonical-form selection package

- Extended `build_cluster_topic_synthesis_prompt.py` with a
  `canonical-form-selection` mode and added a matching reusable OpenRouter
  validation contract.
- Built a forced-choice Isaiah prompt containing only the 11 multi-topic
  groups at distance 0.20; all ten singleton groups are omitted. The retained
  groups contain 27 supplied formulations.
- Required each model to select exactly one existing label per group, copied
  character for character, with no omissions, rejections, rewrites, new
  formulations, merged groups, or split groups. The prompt explicitly treats
  this as a wording-agreement experiment rather than validation of the
  clusters or topic inclusion.
- Verified the prompt and the same Luke-ranked ten-model roster through the
  existing runner in a temporary dry run. The captured prompt was
  byte-identical and no OpenRouter request was made.

### Isaiah abstention-enabled canonical-form selection package

- Added opt-in `--allow-none-of-the-above` and
  `--normalize-option-style` controls to the reusable cluster prompt builder;
  the original canonical-form mode still regenerates byte-for-byte.
- Generated a new Isaiah prompt with the same 11 multi-topic groups and an
  explicit `None of the Above` response in every group. Every group still
  requires one response, keeping abstentions distinct from malformed
  omissions.
- Mechanically title-capitalized the 27 candidate labels and normalized every
  slash to have surrounding spaces. This changed presentation only, not group
  membership or semantics.
- Validated 11 ordered groups, 11 abstention choices, 38 total displayed
  choices, unique choices within each group, and consistent slash spacing. No
  model or network request was made.

### Isaiah cross-group-deduplicating form-selection package

- Added the opt-in `--prefer-none-for-cross-group-overlap` builder control,
  which requires explicit abstentions and leaves both earlier form-selection
  prompt variants byte-for-byte reproducible.
- Generated a new Isaiah prompt instructing models to review all groups as one
  set, retain only the best supplied form when groups express substantially
  the same underlying topic, and select `None of the Above` in redundant
  groups.
- Preserved the semantic-boundary safeguard: proximity and shared speakers,
  participants, objects, actions, results, or scenarios do not by themselves
  make groups redundant. The selection note must name the retained group that
  supersedes each redundancy-based abstention.
- Validated the same 11 groups and 38 displayed choices, then assembled the
  same Luke-ranked ten-model roster through the existing runner in a temporary
  dry run. The captured prompt was byte-identical and no network request was
  made.

### Isaiah tighter-overlap wording-sensitivity package

- Parameterized the cross-group equivalence standard with
  `--cross-group-overlap-standard`; the existing
  `substantially-similar` behavior remains the default and all earlier prompt
  variants still regenerate byte-for-byte.
- Generated a controlled `nearly-the-same` variant. Its only substantive diff
  from the preceding deduplication prompt is the tighter cross-group
  equivalence language in the preamble, two selection rules, and selection
  note.
- Preserved the same source passage, context, 11 groups, 38 choices, normalized
  labels, abstention mechanism, output structure, and distinct-concept
  safeguard.
- Validated the package and assembled the same Luke-ranked ten-model roster
  through the existing runner in a temporary dry run. The captured prompt was
  byte-identical and no network request was made.

### Isaiah 0.24 grouping-sensitivity package

- Generated a new canonical-form selection prompt from the Luke-top-ten
  distance-0.24 cluster artifact while holding the latest normalized-option,
  explicit-abstention, and `nearly-the-same` cross-group rules constant.
- The 0.24 artifact contains 17 groups: ten multi-topic groups included in the
  prompt and seven omitted singletons. The prompt exposes 30 candidate labels
  plus ten `None of the Above` choices.
- Relative to 0.20, the broader grouping joins divine
  nature/nearness/transcendence with divine thoughts/ways, consolidates several
  forgiveness labels, adds `Pardon` to the mercy/pardon group, and brings
  `Human Sinfulness` with `Human Wickedness` into a multi-topic group.
- Validated all ten ordered groups, 40 displayed choices, normalized slash
  spacing, and the tighter overlap language. A dry run assembled the same
  Luke-ranked ten-model roster with a byte-identical captured prompt; no
  network request was made.

### Isaiah 0.26 forced-choice form-selection package

- Generated a normalized canonical-form selection prompt from the
  Luke-top-ten distance-0.26 artifact with no `None of the Above` choices and
  no cross-group deduplication instruction. Every model must select one of the
  30 supplied labels across all ten multi-topic groups.
- Confirmed mechanically that the 0.24 and 0.26 artifacts have identical
  membership across all 17 clusters. This run therefore isolates forced choice
  versus abstention rather than a real grouping change.
- Validated ten ordered groups, 30 unique within-group choices, normalized
  slash spacing, and the absence of abstention language. A dry run assembled
  the same Luke-ranked ten-model roster with a byte-identical captured prompt;
  no network request was made.

### Isaiah diagnostic 0.32 clustering

- Ran the same local BAAI/bge-small-en-v1.5 embedding and complete-linkage
  agglomerative pipeline over the same 37 exact-normalized Luke-top-ten Isaiah
  labels at distance 0.32.
- Produced 12 clusters: eight multi-topic groups and four singletons. The only
  change from 0.30 was `God (General)` / `God's ways` joining the existing
  prayer/seeking group.
- `Seeking YHWH` remained a singleton despite its 0.1137 distance from
  `Seeking God/YHWH`; its complete-linkage distance to the expanded
  prayer/seeking/God group is 0.4229. `Sin` also remained a singleton: its
  distances to `Human Sinfulness` and `Human Wickedness` are 0.2332 and
  0.3215, respectively, placing the latter just above the 0.32 cutoff.
- Treated this above-0.30 sweep as an over-clustering diagnostic only, not as
  canonical-family evidence. No model or network request was made.

### Isaiah linkage and pairwise-distance diagnostic

- Traced the complete-linkage dendrogram to explain why the 0.1137 pair
  `Seeking YHWH` / `Seeking God/YHWH` is separated at cutoff 0.32.
  `Seeking God/YHWH` first joins `Seeking God` at 0.0614, urgency at 0.1450,
  and the prayer pair at 0.2725; that last merge raises the complete-link
  distance from `Seeking YHWH` beyond the cutoff.
- Confirmed that using every pairwise edge at or below 0.32 as transitive
  membership is unusable: single linkage connects 36 of the 37 labels through
  semantic chains.
- Compared linkage methods locally. Average linkage at 0.32 makes both expected
  joins but yields only seven broad clusters. At 0.28 it yields nine clusters,
  including a six-label prayer/seeking/YHWH group and a three-label
  sin/sinfulness/wickedness group, while still requiring review of broad
  mercy/forgiveness and repentance/salvation joins.
- No model or network request was made and no alternative-linkage artifact was
  promoted as canonical evidence.

### Isaiah average-linkage threshold sweep

- Added a reproducible `--linkage` option to the local clustering script while
  retaining complete linkage as its default. A regression run reproduced the
  prior complete-linkage 0.30 artifact apart from its generation timestamp.
- Generated average-linkage artifacts for cutoffs 0.26, 0.28, and 0.30 from
  the same 37 exact-normalized Luke-top-ten Isaiah labels. All outputs contain
  every label exactly once.
- The 0.26 cutoff produced 12 groups. The 0.28 cutoff produced nine groups by
  joining mercy with forgiveness, prayer with seeking, and `Sin` with human
  sinfulness/wickedness. The 0.30 memberships were identical to 0.28.
- These groupings remain similarity proposals for review rather than
  automatically established canonical topic families. No model or network
  request was made.

### Isaiah average-0.28 singleton-abstention form-selection package

- Extended the reusable cluster prompt builder with
  `--allow-none-for-singletons`. Existing form-selection behavior remains
  unchanged when the option is omitted, as confirmed against the prior 0.26
  forced-choice prompt.
- Built a prompt from all nine average-linkage 0.28 groups. The six multi-topic
  groups require one supplied label; the three singleton groups (`Conversion`,
  `God (General)`, and `Human Limitation`) offer their label or
  `None of the Above`.
- Retained mechanical title capitalization and slash spacing, prohibited new
  formulations, and required a response for every group. A dry run assembled
  the same Luke-ranked ten-model roster under the topic-form-selection
  validation contract; no network request was made.

### Isaiah average-0.28 singleton-abstention vote analysis

- Added a reusable constrained-selection analyzer that reads candidate options
  from the captured prompt, accepts only exact in-group selections, exposes
  missing/invalid choices, and reports both raw and cross-passage-rank-weighted
  tallies.
- Analyzed all ten completed responses with the established
  `10 - average(Luke rank, Isaiah rank)` weighting. Six responses conformed in
  all nine groups; the run contained 84 valid exact selections out of 90.
  DeepSeek V3.1 and Gemma improperly abstained in non-singleton groups E/F,
  Minimax selected a group-C label in F, and GPT-5.4 Nano invented a compound
  group-C label in addition to omitting the required headings.
- Strong form agreement favored `Divine Thoughts and Ways`,
  `Repentance / Return`, and `Human Wickedness`. Group A tied 5-5 raw between
  `Divine Mercy / Pardon` and `Divine Mercy and Forgiveness`; group C split
  among three seeking formulations.
- Singleton voting rejected `God (General)` decisively (9-1) and `Human
  Limitation` moderately (6-4). `Conversion` narrowly survived raw and
  weighted voting (6-4; 24-21 weighted) but several abstention notes treated
  it as redundant with repentance/return.
- Comparison with the 0.26 forced-choice run showed that average-0.28 groups A,
  C, and D suppress previously distinct mercy/forgiveness, prayer/seeking, and
  repentance/salvation choices. The result is useful as evidence of
  over-grouping, not as automatic support for merged canonical families.

### Same-pass structured-theme schema experiment

- Added required `themes` arrays to schema v3 after teachings. Each of zero to
  three theme objects contains a concise title, one-sentence description,
  exact supporting topic and teaching values, target-passage evidence, and
  confidence.
- Updated the canonical extraction prompt, review rubric, cross-version
  comparison prompt, pilot README, and schema example. Themes are defined as
  organizing relationships among at least two semantically distinct extracted
  elements, not broader topic tags or paraphrased teachings.
- Extended the schema-v3 runner validator to check theme structure, exact
  support references, duplicate titles/supports, evidence, confidence, the
  three-theme cap, and a minimum of two mechanically valid supports. Local
  positive and negative validation fixtures passed.
- Ran an Isaiah 55:6–9 smoke test with Nemotron 3 Ultra, Tencent HY3 Preview,
  and DeepSeek V4 Pro. All three records passed mechanical validation. They
  converged on seeking/repentance/mercy and divine–human contrast themes, but
  one output was broad and another mostly restated one topic and parallel
  teachings.
- Tightened the prompt and review rule so synonymous labels or teachings count
  as one semantic element. Preserved that post-test version as an unrun
  `themes-v2` assembled prompt.
- The smoke test reported 47,749 total tokens and `$0.04509699`. Prompt tokens
  were about 14% higher than the earlier Isaiah runs for the same models;
  completion differences were dominated by variable hidden reasoning and are
  not a controlled estimate of theme overhead.

### Isaiah themes-v2 batch extraction and 0.26 clustering

- Added a reusable structured-theme extractor that preserves each title,
  description, supporting topics, supporting teachings, evidence, confidence,
  model provenance, status, and validation errors while exposing title strings
  through a clustering-adapter field.
- From 27 attempted models, included all 25 parseable records and 39 theme
  mentions. Four `needs_review` records were retained because their errors
  concerned virtues, vices, or conveyance rather than themes. Recorded and
  excluded the repeated Kimi K2.6 and Mimo V2.5 Pro timeouts.
- Mechanical case/whitespace normalization reduced 39 exact theme titles to 38
  displayed titles by bundling two capitalization variants of `Repentance as
  the Path to Mercy`; no semantic merge was performed at this stage.
- Clustered the 38 titles with BAAI/bge-small-en-v1.5 embeddings and average
  linkage at cosine-distance cutoff 0.26. The result contained four clusters:
  one 33-title cluster supported by all 25 responses, two two-title clusters,
  and one singleton.
- The dominant cluster mixes repentance/mercy, divine transcendence/human
  limitation, and seeking/urgency formulations. This confirms broad thematic
  agreement but makes average-linkage 0.26 too coarse to serve as an automatic
  canonicalizer for these compound relational titles.

### Isaiah themes-v2 average-linkage threshold sensitivity

- Reclustered the same 38 normalized theme titles at cosine-distance cutoffs
  0.22 and 0.24, retaining average linkage and the same embedding model.
- The cluster counts were seven at 0.22, five at 0.24, and four at 0.26. All
  38 titles remained present exactly once, and the successive joins were
  properly nested.
- Moving from 0.22 to 0.24 made exactly two joins: the 20-title transcendence
  group absorbed a three-title return/distance/accessibility group, and the
  nine-title repentance/mercy group absorbed `Divine Mercy Transcends Human
  Failure`.
- At 0.26 those two large groups merge, producing the previously observed
  33-title cluster. Of the tested thresholds, 0.22 is the most useful for
  review, although its 20-title cluster is still broad and one two-title
  pardon group appears semantically questionable.
- Generated a comparison report and separate JSON artifacts for the 0.22 and
  0.24 clusterings. No model or network calls were made.

## 2026-08-18 — extraction-methods documentation

### Goal

Record the Bible PDF/EPUB text-extraction methods used in the early source
intake work, including the raw versus structured/layout-aware modes.

### Result

- Added `extract-bible-text-guide.md` as the reusable reference.
- Documented the exploratory borb and pypdf attempts, the PyMuPDF (`fitz`)
  extraction scripts, and the later EPUB ZIP/XHTML/BeautifulSoup workflow.
- Distinguished raw `page.get_text()` output from structured/block traversal,
  and recorded that the current `default` and `blocks` implementations may
  produce identical outputs.
- Recorded that Calibre and Foliate were verification tools, not the text
  extractors, and that no `pdftotext` or OCR tool was used in these runs.

## 2026-10-04 — local Gospel Atlas first release

### Goal

Ship a data-first local Gospel explorer with a treemap, a second color metric,
and LLM-consolidated vocabularies bounded at 100 teachings, 500 topics and
100 themes. Keep important decisions for resuming.

### Result

- Built `gospel-explorer/`: static local app, vendored D3, book filters,
  searchable taxonomy tabs, proportional treemap, full ranking, original
  labels and exact verse evidence, CSV export and complete JSON download.
- Source: public-domain World English Bible Protestant Edition. Parsed USFM
  with source notes and checksum; partitioned all four Gospels, then extracted
  in eight-pericope batches with full coverage and citation validation.
- Published 378 passages and 3,779 verse positions. Preserved 1,070 teaching,
  896 topic and 403 theme source labels in 100, 110 and 98 canonical families.
- Changed unreliable whole-vocabulary consolidation to separate family
  definitions and exact-ID assignment batches. The assistant authored the
  teaching seed; remote models produced topic/theme vocabularies and all
  label assignments. No original labels were truncated to satisfy caps.
- Primary extraction used GPT-4.1 Mini, with Gemini Flash Lite fallbacks.
  Free Qwen routes completed assignments. Paid consolidation failures and
  cancellations depleted the account; stopped paid retries and recorded that
  saved usage artifacts are not a complete invoice.
- Offline structural/source checks and desktop/mobile browser interactions
  passed. Independent UI review returned `ship` without material fixes.
- Opened <http://localhost:8766> in Chrome; localhost-only server left running.
- Added `gospel-explorer-decisions.md`, product/surface/design documentation,
  startup/rebuild README, and synchronized state/HANDOFF/AGENTS instructions.
  Next work is evidence-led human review, not further first-release planning.

## 2026-11-16 — v2 direct recoding and hierarchical explorer

### Goal

Resume `HANDOFF-gospel-v2.md`, replace cap-driven classifications with direct
source coding, separate conduct from God/faith, add first-class virtues/vices,
and implement broad-family → specific-teaching → passage-evidence exploration.

### Result

- Completed all four Gospels: 401 pericopes and 3,779 source positions.
  The handoff's Matthew 1–4 was retained and source-checked; Codex directly
  read/coded Matthew 5–28, Mark, Luke, and John. No OpenRouter calls, external
  model spend, or delegated Bible analysis; no numeric code caps.
- Published 247 specific teachings in 27 families (79 conduct, 168 God/faith),
  69 virtues/vices, 102 topics and 40 themes, with exact evidence, narrative/
  direct/parable modes, retained source notes and per-file coder provenance.
- Rebuilt the static D3 app for hierarchy, conduct default, realm/kind and
  quality sphere/polarity filters; additive passage/code or evidence-verse
  weights; opt-in approximate parallel grouping; full-label ranking and CSV.
- Source-integrity/compiler/provenance checks passed, as did synthetic
  counting regressions and 1,024 filter combinations. Browser smoke tests
  passed all main flows, errors/empty states, keyboard tabs and six widths.
  No JS errors or remote browser requests. Independent UI review: ship.
- Preserved the existing visual world and design files. Documenter reported
  uncataloged semantic colors/small type roles without changing the system.
- Preserved the complete v1 archive. Guarded its old publisher from replacing
  schema-2 data. Updated README, HANDOFF, original handoff status banner,
  decisions log, AGENTS, and state. Local server remains on port 8766.
- Recorded semantic safeguards, actual consistency-pass scope, incomplete
  parallel keys and lack of independent/human semantic review in
  `gospel-coding/REVIEW.md`. Next step is evidence-led user review, not another
  automatic extraction run or continued UI planning.

## 2026-11-17 — atomic instruction counting correction

### Goal

Split bundled teachings into individually counted instructions. Keep
divorce/remarriage applications outside adultery per the user's choice.

### Result

- Recorded source-backed corrections to 42 pericopes in
  `gospel-coding/unbundling-2026-11-17.json`: commandments, vice lists,
  care duties and additional instruction bundles. General principles cannot
  substitute for named items or imply unspecified commands.
- Adultery now 6 source pericopes, lust 2, marriage/divorce 4 unchanged.
  Original source statements remain. Separate adultery/sexual-wrongdoing
  vice codes replace their conflation with lust.
- Published 287 teachings (101 conduct, 186 God/faith), 71 qualities,
  102 topics and 40 themes. Still 401 pericopes / 3,779 source positions;
  teaching associations 1,036 and conduct associations 294.
- Added source/assignment/evidence and negative-case regressions, including
  actual UI metrics. Offline checks, 1,024 filter combinations and browser
  flows passed. Preserved pre-change snapshot and updated resume documents.
- No API calls, delegated analysis, UI redesign or commit. This targeted
  correction is not proof of exhaustive semantic coverage or agreement.

## 2026-11-20 — third-tier teaching navigation

### Goal

Nest welcoming outsiders and protecting the vulnerable under Love &
compassion, with subcategory treemaps before individual teachings.

### Result

- Added validated display-tree config and generic hierarchical aggregation
  and navigation. Love & compassion has three branches and 21 teachings;
  its 78 association weight equals 58 + 7 + 13. The overview now has 11
  conduct families, without changing any atomic count or code assignment.
- Baseline comparison verified all original groups, code definitions and
  entire passage records unchanged. Source unions and additive weights work
  at every node; duplicate/invalid branches are rejected before publication.
- Breadcrumbs, keyboard/sidebar navigation, filtering, search, rankings,
  evidence and CSV respect the third tier. Other families need no extra step.
- Data/unbundling/hierarchy checks, 1,024 metric combinations and local
  browser tests passed. Independent UI review: ship, no material fixes.
  Preserved incumbent styling and pre-change snapshot; no API calls,
  delegated Bible analysis, semantic recoding or commit.

## 2026-11-20 local — browser cache upgrade correction

- Investigated user's report that Love & compassion still bypassed subcategories.
  Found missing development cache headers; reproduced the failure with actual
  cached pre-upgrade scripts, not request interception or a fresh browser.
- Versioned app/metrics URLs, added server no-store headers, aligned the default
  port with 8766 and restarted the verified local server detached.
- Same-context cache regression and live page/header checks passed. Preserved
  all data/counts/design; updated README, decisions and handoff. Existing user
  browser was not exposed to connected computer tools, so a fresh-entry URL
  is provided rather than claiming that their particular tab was refreshed.

## 2026-11-24 — conduct taxonomy review, proposal only

- Read the 294 conduct statements and inspected source passages on disputed
  boundaries. Drafted a one-home crosswalk and reproducible read-only preview
  covering every currently used conduct code. Documented four Love branches,
  representative counterexamples, proposed realm transfers and evidence flags.
- Live codebook, evidence, counts and explorer unchanged. See
  `taxonomy/conduct-proposal.md` and the decision log for the approval step.

## 2026-11-24 — conduct taxonomy v3 applied

- Redesigned the How-to-live taxonomy: 9 families and 26 categories, one
  home per teaching by the act asked, with an ordered decision key. The
  compassion space is split into goodwill, compassion, giving, welcome and
  protection, with mercy under forgiveness.
- Applied the design to the codebook and navigation, along with 7 realm
  moves, 3 split teachings and 14 source-checked passage corrections. All of
  them are recorded with reasons. Rebuilt the explorer and updated the checks;
  offline and browser checks pass.
- The user should next review the groupings in the explorer and decide the
  open calls and whether to adopt multi-categorization.

## 2026-11-24 — multi-review synthesis and reader directory, not a release

- Located Gemini's out-of-repo assessment and verified the in-repo copy
  against it. Compared its backup-based counts with Claude's live v3 files
  and source-checked disputed placements. Drafted a complete reader-facing
  directory and a findability test. The default proposed partition preserves
  every live conduct observation; alternate routes carry no treemap weight.
- No change to the codebook, passage data, site or backup. The live release
  remains v3; judgment calls and file links are in `taxonomy/reader-review.md`.

## 2026-11-26 — reader taxonomy implemented

Published the reader directory, alternate routes and reviewed evidence after
verifying a pre-release backup and an unchanged-evidence navigation checkpoint.
Five evidence-context buckets distinguish situational and general readings
across feeding, truth and murder. The coding ledger accounts for every changed
pair; verse positions, notes, topics, themes and virtues remain intact. UI tests
exercise both directions of the Samaritan route, scoped evidence, prayer
across realms, mobile labels, cache recovery and ordinary primary paths.
Independent UI review scored the mobile label correction resolved. See
`taxonomy/reader-release.md` for the final numbers, recovery path and checks.
