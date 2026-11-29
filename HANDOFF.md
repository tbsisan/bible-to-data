# Handoff: Bible-to-Data Project

> **Current release — 2026-11-26.** The [reader taxonomy](taxonomy/reader-release.md)
> is live: four Love shelves, nine conduct families, 111 conduct teachings,
> 295 passage–teaching pairs and 25 uncounted “See also” routes. [Directory](taxonomy/reader-directory.md).
> Try Helping people in need → See also → Be a neighbor to whoever needs you.
> The release note contains the recoverable snapshot, evidence ledger and checks.
> The November 24 entries below describe earlier stages, not today's tree.

> **Reader-first comparison, 2026-11-24 — review only.** Claude's v3 below
> is still live. See [the Claude/Gemini synthesis](taxonomy/reader-review.md)
> and [the complete proposed reader directory](taxonomy/reader-directory.md).
> Gemini's original assessment was saved outside the repo; a verified local
> copy is linked in the synthesis. The directory keeps the same 107 conduct
> codes / 295 associations / 140 passages and demonstrates secondary ways
> to find one teaching without enlarging the treemap. No evidence, production
> taxonomy or multi-categorization decision changed. Next: try the proposed
> shelves with readers; approve navigation separately from evidence edits.

> **2026-11-24 — conduct taxonomy v3 is live.** The How-to-live teachings
> were regrouped into **9 families / 26 categories, 107 teachings, 295
> associations**, one home per teaching, chosen by the act asked of the
> hearer (ordered decision key). Love & compassion now has five
> subcategories: Love for neighbor & enemy; Compassion for the suffering;
> Giving to those in need; Welcome & inclusion; Protecting the vulnerable.
> Mercy (sparing, pardoning) sits under Forgiveness & peace.
>
> - **Taxonomy:** [conduct-taxonomy.md](taxonomy/conduct-taxonomy.md) has
>   the definitions, test passages, known overlaps and open calls.
> - **Changes:** seven realm moves, three split teachings and 14 passage
>   corrections (1,036 → 1,031 associations), each with its reason, in
>   `gospel-coding/taxonomy-v3-2026-11-24.json`.
> - **Backup:** `external-data/derived-untracked/gospel-explorer/pre-taxonomy-v3-20261124/`.
> - **Checks:** all offline checks and the browser test pass. That includes
>   the new `check_gospel_taxonomy.py`; the browser test was run with
>   `GOSPEL_PLAYWRIGHT_DIR=~/Projects/brainstorm-lab/node_modules`.
> - **Not adopted:** multi-categorization. The earlier proposal
>   (`taxonomy/conduct-proposal.md`) is superseded. Inspect the tree with
>   `python3 external-data/scripts/show_teaching_tree.py --codes`.
> - **Next:** the user reviews the new groupings in the explorer, then
>   decides the open calls (the feeding miracles counted as "feed the
>   hungry", Mark 14:7, John 8) and whether to adopt multi-categorization.

> **Earlier release — 2026-11-20 (tree superseded by v3 above): three-tier teaching navigation implemented.** The four Gospels have been
> directly recoded and the explorer rebuilt: **401 pericopes / 3,779 source
> positions**, 287 used teachings (101 conduct, 186 God/faith) in 27 original
> codebook groups, 71 virtues/vices, 102 topics, 40 themes. The overview has
> 25 navigation families (11 conduct, 14 God/faith). No numeric vocabulary
> caps or OpenRouter calls. Conduct is the default. Love & compassion opens
> three subcategories, then specific teachings and passage evidence. Other
> families go directly to their teachings when no extra subdivision is needed.
>
> Start: `python3 external-data/scripts/serve_gospel_explorer.py --port 8766`
> → <http://localhost:8766>. The coding source is `gospel-coding/`; rebuild
> with `python3 external-data/scripts/gospel_coding.py build`, **not** the
> legacy API pipeline. Run `check_gospel_explorer.py` and
> `node external-data/scripts/check_gospel_metrics.js` for offline checks.
> Also run `python3 external-data/scripts/check_gospel_unbundling.py`.
> Run `python3 external-data/scripts/check_gospel_hierarchy.py` for navigation
> validation. Config: `gospel-coding/teaching-hierarchy.json`.
> Browser smoke tests pass including adultery 6 / grouped 3 with all six
> evidence accounts. The original v2 independent UI review returned **ship**.
> Incumbent design-system preservation check completed. These are UI checks,
> not independent Bible analysis. Details in `gospel-explorer/README.md`.
>
> Coder provenance: the handoff's Matthew 1–4 retained/source-checked;
> Codex directly coded everything else. This is **not independent semantic
> or human review**. Read `gospel-coding/REVIEW.md` for safeguards and limits,
> especially incomplete/approximate parallel keys. Next work is user-led
> evidence review, not more automatic model extraction. V1 remains archived
> at `external-data/derived-untracked/gospel-explorer/v1-release/`.
> `HANDOFF-gospel-v2.md` is the original historical handoff, not current status.
>
> **November 17 counting correction:** a source-backed audit of 42 pericopes
> split named commandments, wrongdoings and other instruction bundles.
> Manifest: `gospel-coding/unbundling-2026-11-17.json`; rationale and limits:
> `gospel-coding/REVIEW.md`. Adultery = 6 pericopes, lust = 2, divorce/remarriage
> = 4. User explicitly keeps divorce/remarriage applications out of the
> adultery count; source wording and conditions stay intact. Generic
> principles cannot imply unmentioned teachings. This is a targeted
> correction, not an exhaustive second semantic audit.
>
> **November 20 navigation-only change:** Welcoming outsiders and Protecting
> the vulnerable sit under Love & compassion, alongside Love, mercy & practical
> care. The parent totals 78 associations across 21 teachings; its branches
> total 58 (16 teachings), 7 (2), and 13 (3). It spans 57 distinct source
> passages; passage counts use unions, not child sums. Breadcrumbs return to
> any ancestor. Search, filters, rankings, evidence and CSV respect the tree.
> Baseline comparison verified all original groups, code definitions and
> complete passage records unchanged. No new extraction or model calls.
> Third-tier browser/data checks pass; independent UI review and incumbent
> design-system preservation check both returned **ship**, with no material
> fixes or design-file rewrites.
>
> **Cache recovery, November 20 local:** a browser with pre-third-tier scripts
> cached could still skip subcategories. Added versioned app/metrics URLs,
> server no-store headers and a same-cache upgrade regression. Restarted the
> local server. Fresh entry: <http://localhost:8766/?refresh=three-tier-20261120>.
> Run `check_gospel_cache.cjs` with the same Playwright environment as the
> browser checks; it reproduces the old failure and verifies recovery.

> **Current work — 2026-10-04:** The user requested a working local Gospel
> explorer centered on a treemap, with LLM consolidation limits of 100
> teachings, 500 topics and 100 themes. See `gospel-explorer-decisions.md` for
> important decisions and resume details, and `gospel-explorer/README.md` for
> startup and data rebuild commands. The new app lives in `gospel-explorer/`;
> the extraction pipeline is `external-data/scripts/build_gospel_explorer.py`.
> Model artifacts are resumable under
> `external-data/derived-untracked/gospel-explorer/`. Older planning-stage
> descriptions below do not govern this implementation.
>
> **Delivered:** <http://localhost:8766>, opened in Chrome. Covers 378 passages
> and 3,779 WEBP verse positions; 100 teaching families, 110 topics, 98 themes.
> Start again with `python3 external-data/scripts/serve_gospel_explorer.py --port 8766`.
> Offline data checks: `python3 external-data/scripts/check_gospel_explorer.py`.
> Browser checks passed filters, selection, colors, exports, keyboard tabs,
> empty states, and mobile overflow. Independent UI review: `ship`.
> Interpretations and family assignments remain an **unreviewed LLM first pass**.
> Next meaningful work is reviewing evidence and mappings, not restarting UI planning.
> Teaching/theme vocabulary seeds live in `gospel-teaching-families.json` and
> `gospel-theme-families.json`; every original label is retained in the dataset.
> Do not resume paid retries without checking the account: the balance became
> slightly negative during failed consolidation attempts. Free routes completed
> the final assignments; the browser itself makes no model calls.

> **Current addendum — 2026-07-24:** The detailed handoff below is historical
> and substantially stale. Schema v3 and the project-local pilot kit are now
> active. Topic extraction has changed from a closed 25-label vocabulary to
> open-ended, passage-supported labels with ten non-exhaustive examples.
> Topic merging, canonicalization, and mapping to Nave, Torrey, OpenBible, or
> other reviewed reference vocabularies now happen during post-processing.
> The former guarded prompt and vocabulary are preserved under
> `pilot-kit/archive/closed-topic-taxonomy-v1/`.

> **Theme experiment — 2026-08-03:** Schema v3 and the canonical extraction
> prompt now include zero to three structured passage-level themes after
> topics and teachings. Themes must synthesize at least two semantically
> distinct extracted elements and cite exact topic/teaching values plus verse
> evidence. A three-model Isaiah 55:6–9 smoke test passed mechanical validation
> and found promising but imperfect topic–teaching–theme separation; see
> `external-data/derived-untracked/micro-calibration/theme-extraction-tests/`.

**Created:** 2026-05-27
**Status:** Active — moving to new Discord channel
**Project location:** `~/Projects/ai-incubator/ideas/bible-to-data/`

---

## What this project is

Turn the Bible into structured data by extracting teachings/principles from coherent narrative chunks (pericopes), then analyze what topics the Bible actually emphasizes. One motivating use case: testing the perception that the Bible is "entirely anti-LGBT" by looking at its actual thematic distribution.

---

## Key decisions already made

| Decision | What we chose | Why |
|----------|---------------|-----|
| **Unit of analysis** | Pericopes (coherent narrative/story units) | Avoids verse-level noise; preserves context |
| **"Lessons/teachings/morals"** | Single concept — call it **teaching** or **principle** | Tom views these as different words for the same thing (e.g. "Don't lie") |
| **Topic tags** | **Deferred** | Overlaps too much with teachings; may reintroduce later |
| **Bible versions** | Multi-version approach: **ESV, NIV, NLT** | Triangulate underlying concepts across translation philosophies; spot consensus vs variance |
| **Copyright strategy** | Use online versions (Bible Gateway, etc.) for analysis | Full-text dataset publication is restricted for NIV/ESV/NLT, but extracted *lessons* are original output |
| **Public domain fallback** | KJV, WEB available if needed | KJV = public domain worldwide; WEB = public domain modern English |

---

## Schema v2 (current)

Each pericope becomes one structured record:

```json
{
  "version": "ESV",
  "reference": "Luke 10:25-37",
  "summary": "Jesus tells the parable of the Good Samaritan...",
  "teachings": [
    "Neighborly love requires practical action",
    "Ethical duty to the outsider overrides cultural norms"
  ],
  "conveyance": "Parable"
}
```

### Conveyance taxonomy (controlled list)
- `Direct Command` — explicit instruction or law
- `Parable/Metaphor` — story or image illustrating truth
- `Narrative Example` — story where outcome teaches implicitly
- `Prophetic Warning/Promise` — declaration of future outcomes
- `Wisdom/Observation` — general truth about life (Proverbs-style)

---

## Project files

```
~/Projects/ai-incubator/ideas/bible-to-data/
  brief.md         — full project framing, users, MVP, risks
  workshop_log.md  — intake pass + methodology notes
  scorecard.md     — rubric scores + verdict: Pursue
  state.json       — orchestration state
```

### Current state.json
- `stage`: intake
- `next_action`: run_schema_design_pass
- `verdict`: pursue
- `priority`: 4

---

## What we've already discussed

1. **Schema evolution** — moved from separate lesson/teaching/moral fields to a single `teachings` array; added `conveyance` field; dropped topic tags
2. **Translation debates as stress tests** — discussed Psalm 22:16 ("pierced" vs "like a lion") and Revelation 20:5 (millennialism debate) as examples where translation/interpretation drastically changes extracted teachings
3. **AI extraction risks** — model may inject interpretive bias; footnotes and textual variants matter; different translations yield different "lessons"
4. **Multi-version advantage** — consensus teachings vs translation-specific variance becomes analyzable

---

## Open questions / next steps

1. **Schema design pass** — refine exact fields and conveyance taxonomy (state.json says this is next)
2. **Pericope mapping** — need a clean mapping of which verse ranges define each narrative unit
3. **Pilot extraction** — run on a small sample (few chapters) to test output quality
4. **Extraction prompt refinement** — iterate based on pilot results
5. **Translation API / scraping** — decide how to fetch ESV/NIV/NLT text programmatically
6. **Copyright check** — confirm extracted lessons dataset is legally distinct from source text

---

## How to resume in the new channel

1. Make the new channel a **free-response channel** (append channel ID to `DISCORD_FREE_RESPONSE_CHANNELS` in `~/.hermes/.env` and `discord.free_response_channels` in `~/.hermes/config.yaml`, then restart gateway)
2. Reference this handoff file: `~/Projects/ai-incubator/ideas/bible-to-data/HANDOFF.md`
3. Current next action from state.json: **run_schema_design_pass**

---

## Key constraints to remember

- **Copyright:** ESV/NIV/NLT are restricted for full-text redistribution. Extracted teachings are fine, but don't publish full verses without checking limits.
- **Public domain alternatives:** KJV, WEB, ASV if we need unrestricted datasets.
- **Bias guard:** The extraction schema itself can smuggle in assumptions. Keep method transparent.
- **Context preservation:** Pericope-level analysis is non-negotiable — verse-level loses narrative context.
