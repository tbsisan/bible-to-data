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
