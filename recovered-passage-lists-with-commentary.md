# Recovered Passage Lists with Commentary

Recovered from session history on 2026-06-13 (`session_id: 20260613_011005_90c310`).

This file preserves the two relevant candidate lists along with the commentary that was given at the time about why they were chosen.

Note: `pilot-passage-set.md` was left in place as requested.

## 1) Maximally diverse 10-slot starter set

This was introduced after discussing whether roughly 10 Luke-sized sections would be feasible. The framing was that the initial set should be maximally diverse across genre, teaching mode, speaker/context, testament spread, and controversy profile.

Original framing:

- Genre: narrative, law, poetry, wisdom, prophecy, gospel, parable/discourse, epistle, apocalyptic
- Mode of teaching: direct command, story, proverb, lament, oracle, parable, argument, vision
- Speaker/context: God direct speech, Moses, prophets, Jesus, apostles, narrator
- Testament spread: OT + NT
- Controversy profile: mostly ordinary passages, with a few known translation/interpretation stress tests
- Dataset stress: some passages should be easy, some should be genuinely ambiguous

### The 10-slot set

1. `Luke 10–15`
   - Type: Gospel narrative + parables + direct teaching
   - Commentary: kept as a strong anchor section with clear teachings, famous parables, repentance/mercy/wealth themes, narrative context.

2. `Genesis 37–45`
   - Type: Narrative
   - Commentary: long-form story with implied teaching rather than mostly explicit commands; family conflict, providence, betrayal, forgiveness, political/economic power.
   - What it tests: whether the system can extract teachings conveyed through story rather than direct instruction.

3. `Exodus 19–24`
   - Type: Covenant narrative + law
   - Commentary: mixes narrative event, divine speech, covenant, and legal material.
   - What it tests: whether the system can separate historical/narrative frame, covenant structure, and actual commands/principles.

4. `Leviticus 19–20`
   - Type: Law / holiness code
   - Commentary: dense command-heavy material, with ethical, ritual, and social law mixed together.
   - What it tests: direct imperative extraction, grouping commands into teachings, and handling culturally distant material without flattening it.

5. `Psalms 1–8`
   - Type: Poetry / worship / reflection
   - Commentary: radically different surface form; not primarily instruction in the same way, but still rich in worldview and moral emphasis.
   - What it tests: whether the system can extract teachings from poetry, blessing/cursing structure, prayer, praise, and imagery.

6. `Proverbs 1–9`
   - Type: Wisdom discourse
   - Commentary: wisdom literature is didactic but not law-like; recurring themes include discipline, folly, speech, temptation, wisdom personified.
   - What it tests: reusable teaching labels, repeated motifs, and compressed aphoristic instruction.

7. `Isaiah 52–55`
   - Type: Prophecy / salvation oracle / poetic proclamation
   - Commentary: prophetic rhetoric, servant imagery, restoration, invitation, divine transcendence.
   - What it tests: metaphor-heavy language, speaker ambiguity, theological claims in poetic-prophetic form, and translation sensitivity in famous passages.

8. `Amos 1–6`
   - Type: Prophetic judgment / social critique
   - Commentary: strong justice themes, elite critique, worship-vs-righteousness tension, repeated judgment formulas.
   - What it tests: whether the system captures moral emphasis and social critique clearly, especially in passages people often summarize selectively.

9. `James 1–5`
   - Type: Epistle / practical exhortation
   - Commentary: extremely teaching-dense NT material, but unlike Jesus’s parables or Mosaic law; direct teaching on speech, wealth, endurance, favoritism, works.
   - What it tests: dense explicit teaching extraction, reusable label consistency, and comparison with Luke/Amos on ethics.

10. `Translation stress-test bundle`
   - Commentary: this replaced an initial thought of using `Revelation 12–22` as the hardest apocalyptic slot.
   - Reason for swap: Revelation was seen as valuable but potentially noisy too early, while the stress-test bundle was more aligned with the project’s distinctive thesis: testing where translation differences materially alter extracted teachings.

### Commentary on why this set was strong

The earlier commentary explicitly said this gives most of the major “ways the Bible teaches”:

- Story → Genesis
- Law → Exodus, Leviticus
- Poetry → Psalms
- Wisdom → Proverbs
- Prophecy → Isaiah, Amos
- Jesus material → Luke
- Church instruction → James
- Apocalyptic vision → originally Revelation, but later replaced in phase 1 by the stress-test bundle

There was also a phase split suggested at the time:

Phase 1A: broad, mostly non-crazy passages
- Luke 10–15
- Genesis 37–45
- Exodus 19–24
- Psalms 1–8
- Proverbs 1–9
- James 1–5

Phase 1B: harder / more controversial / more interpretive
- Leviticus 19–20
- Isaiah 52–55
- Amos 1–6
- stress-test bundle

The one-sentence advice in the session was:

“Use one anchor gospel block, then deliberately cover every major literary mode of biblical teaching, and reserve one slot for explicit translation-divergence stress tests.”

## 2) Compact stress-test bundle (~500 words)

This came next, after the question of whether the initial smaller bundle was good enough.

The recovered recommended bundle was:

1. `1 Corinthians 6:9–11`
2. `Exodus 21:22–25`
3. `Isaiah 7:13–16`
4. `Romans 1:26–27`
5. `Luke 17:20–21`
6. `Deuteronomy 22:28–29`
7. `Psalm 22:14–18`

Recovered commentary on why that bundle was chosen:

- It was optimized for different kinds of translation-sensitive meaning changes, not just famous controversial verses.
- `1 Corinthians 6:9–11` was valued for moral-category extraction where wording can shift identity-focused vs act-focused vs exploitation-focused readings.
- `Exodus 21:22–25` was valued because translation can change inferred legal/moral teaching around miscarriage/premature birth/harm.
- `Isaiah 7:13–16` was preferred over just 7:14 because it keeps enough historical context to show that the lexical choice is also interpretive.
- `Romans 1:26–27` complemented 1 Corinthians 6 without being redundant and stressed created-order / ethical-argument extraction.
- `Luke 17:20–21` was included as a short but high-value case where “the kingdom of God is ...” can lead to significantly different extracted teachings.
- `Deuteronomy 22:28–29` was included as a difficult legal-sexual passage where translation and framing strongly affect what readers think the passage teaches.
- `Psalm 22:14–18` was preferred over `1 Timothy 3:16` because it added poetry, messianic reading pressure, and famous wording divergence in a real literary passage rather than only an isolated doctrinal variant.

The commentary also said this bundle covered divergence across:
- Law
- Prophecy
- Poetry
- Jesus saying
- Pauline vice list
- Pauline theological-ethical argument

## 3) Expanded “more-passages version” / stress-test bundle v2

After the smaller bundle, there was a later push for a larger many-passage version. This is likely the best match for the memory of “10 or 20 different passages” and of longer passages / fuller pericopes / short regions.

It was explicitly introduced as:

“Suggested stress-test bundle v2”
“19 passages, ~5,127 words total (using WEB as a sizing proxy)”

### The 19-passage list

1. `Genesis 1:26–28` — 108 words
2. `Genesis 2:18–25` — 208 words
3. `Genesis 3:1–19` — 531 words
4. `Exodus 21:22–36` — 389 words
5. `Leviticus 18:22–30` — 211 words
6. `Deuteronomy 22:5–12` — 195 words
7. `Deuteronomy 22:13–30` — 548 words
8. `Psalm 22:1–18` — 300 words
9. `Isaiah 7:10–16` — 129 words
10. `Isaiah 52:13–53:12` — 451 words
11. `Matthew 19:3–12` — 250 words
12. `Luke 17:20–21` — 35 words
13. `John 1:1–18` — 304 words
14. `Acts 2:1–21` — 396 words
15. `Romans 1:18–32` — 334 words
16. `1 Corinthians 6:9–11` — 73 words
17. `1 Timothy 2:8–15` — 119 words
18. `1 Timothy 3:14–16` — 80 words
19. `Revelation 20:1–15` — 466 words

### Commentary that accompanied the 19-passage version

The previous commentary said this version was better for the stated preference because it offered:

- more individual stress points
- more genre spread
- less dependence on a few long passages
- easier swapping of pieces in and out later

## 4) Best interpretation of the history

The recovered progression was:

1. `Luke 10–15` discussed as a feasible anchor block.
2. A 10-slot maximally diverse starter set proposed.
3. A compact ~500-word stress-test bundle proposed for the dedicated stress-test slot.
4. A later expanded 19-passage “more-passages version” proposed when the ask shifted toward a larger pool of varied passages.

So if the remembered object is “a suggestion of 10 or 20 different passages,” the strongest match is the 19-passage list above.
