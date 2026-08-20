# Model-Calibration Micro-Passage Set

## Purpose

This is a model-comparison benchmark, not the production extraction map. Each
item is a short, coherent unit expected to produce roughly one to three
distinct teaching groups. The smaller units make blinded human ranking
practical while testing a wider range of biblical modes than the three long
Luke pilot pericopes.

The production unit remains the full pericope. Do not use this benchmark to
redefine production boundaries.

## Core set: 12 excerpts

| # | Reference | Primary mode | Expected teaching-group range | Why it belongs |
|---|---|---:|---:|---|
| 1 | Genesis 1:26-28 | Narrative / divine commission | 2-3 | Creation, human vocation, blessing, and dominion language. |
| 2 | Genesis 39:7-12 | Narrative example | 1-2 | Tests whether models infer a bounded teaching from action without inventing moral detail. |
| 3 | Exodus 20:8-11 | Direct law | 1-2 | A self-contained command with rationale. |
| 4 | Leviticus 19:33-37 | Ethical law | 2-3 | Foreigner treatment and economic honesty in one compact legal unit. |
| 5 | Psalm 1:1-3 | Wisdom poetry | 1-2 | Tests metaphor and blessing language without flattening it into commands. |
| 6 | Proverbs 3:5-6 | Wisdom instruction | 1-2 | Brief exhortation, trust language, and promised consequence. |
| 7 | Isaiah 55:6-9 | Prophetic invitation | 2-3 | Repentance, mercy, and divine transcendence in poetic rhetoric. |
| 8 | Amos 5:21-24 | Prophetic judgment | 1-2 | Tests critique of ritual divorced from justice. |
| 9 | Luke 6:27-31 | Direct Jesus teaching | 2-3 | Enemy-love commands plus the reciprocity rule. |
| 10 | Luke 18:9-14 | Parable | 1-2 | Tests narrative implication, humility, and self-righteousness. |
| 11 | John 13:34-35 | Direct Jesus teaching | 1-2 | Compact command and discipleship marker. |
| 12 | James 3:13-18 | Epistle exhortation | 2-3 | Tests contrastive reasoning about wisdom, conduct, and peace. |

The working expectation is about 23-28 review groups total, rather than about
25 groups for each full pericope.

## Translation-sensitive extension

Run these separately from the core model-quality benchmark. Their purpose is
to measure whether extracted teachings change responsibly when translations
or textual/interpretive choices diverge—not merely whether a model writes
well.

1. Exodus 21:22-25
2. Isaiah 7:13-16
3. Luke 17:20-21
4. 1 Corinthians 6:9-11

## Input-boundary rule

For every benchmark item, paste only the designated analysis reference into
`## Source text` and include a concise, neutral `## Context explainer`. The
explainer should say where the excerpt sits in its book's larger narrative,
poetic structure, or argument. It may identify the immediate situation,
speakers, audience, or what precedes and follows when those details materially
help orientation. It must not state the desired teaching or tell the model what
to extract.

If speaker, addressee, a pronoun, or the passage's argument cannot be understood
without additional primary text, also add the minimum needed referenced verses
under `## Context passages`.

These context sections are interpretive scaffolding, not extraction targets:

- The output `reference` must remain the `reference` metadata value.
- Extract teachings only from `## Source text`.
- Use context only to identify speaker, audience, or an otherwise ambiguous
  referent.
- If context materially affects an interpretation, name its reference in
  `context_used` and explain the dependence in `notes`.

Example envelope addition:

```markdown
## Source text

[Only the target excerpt, e.g. Luke 18:9-14.]

## Context passages

Reference: Luke 18:1-8
[Only the minimal preceding setup needed to identify the immediate setting.]

## Context explainer

[A neutral explanation of where the excerpt sits in the book's larger narrative
or argument, without stating the desired teaching.]

## Source notes

[Footnotes, boundary decision, or other source note.]
```

## Suggested execution order

Start with one compact example from each major mode before expanding:

1. Exodus 20:8-11
2. Genesis 39:7-12
3. Psalm 1:1-3
4. Amos 5:21-24
5. Luke 18:9-14
6. James 3:13-18

If the ranking workload remains manageable and leading models are stable, add
the other six core excerpts. Run the translation-sensitive extension only
after that baseline is established.
