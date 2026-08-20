# Handoff: Bible-to-Data Project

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
