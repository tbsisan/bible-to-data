# Handoff: Gospel explorer v2 (recoding the four Gospels)

> **Completed continuation, 2026-11-16:** This file records the starting
> handoff and is preserved as history. V2 now covers all four Gospels with
> 401 pericopes and a working hierarchical explorer. See `HANDOFF.md`,
> `gospel-explorer/README.md`, and `gospel-coding/REVIEW.md` for current
> implementation, commands, coder provenance, and remaining review limits.

Written 2026-11-16 by Claude Fable 5.2 (Claude Code) for whichever model picks
this up. It is self-contained: you should not need the earlier conversation.
Nothing from this session is committed to git.

## What the user asked for

The user's request, in their words (lightly trimmed):

> I last worked on this project in codex, and had it complete a pass of the
> gospels to produce a dashboard exploring teachings, themes, etc. However, it
> ended up using some mediocre models for the analysis producing bad results.
> I also learned that there's roughly two categories of teaching in the bible,
> one category of which is basically a description of god, statements about
> god's authority, or about the human-god relationship. They don't really
> describe how humans should act. The second type, and one which I am more
> interested describe how humans should engage in the world, for example help
> the poor, love thy neighbor, and don't lie. I also learned that maybe I am
> more interested in virtues/vices than teachings per say, though when the
> bible casts anything as a virtue or vice, it basically amounts to a
> teaching: have the virtues, don't have/do the vices. Anyhow let's redo what
> was done previously but much better this time. And use yourself as the
> model, don't farm anything out to openrouter.

So the job is:

1. Redo the analysis of Matthew, Mark, Luke and John with much better quality.
2. Separate teachings into two categories, with the conduct category ("how
   humans should engage in the world") as the user's main interest.
3. Treat virtues and vices as a first-class dimension.
4. Rebuild the dashboard on the new data.
5. **The model doing the work does the analysis itself.** No OpenRouter, no
   farming passages out to other models. The OpenRouter account balance also
   went slightly negative during v1 (see `gospel-explorer-decisions.md`).

The user then paused the work and asked for this handoff, so another model
continues from here.

## What v1 was and why it was bad

v1 (2026-10-04, built in Codex) is documented in `gospel-explorer-decisions.md`
and `gospel-explorer/README.md`. In short: `openai/gpt-4.1-mini` and
`google/gemini-3.1-flash-lite` segmented and extracted 378 passages, then free
Qwen routes squeezed 1,070 raw teaching labels into a hard cap of 100 families.

Problems I confirmed by inspecting `gospel-explorer/data.json`:

- The ranking is dominated by Christology. The top families are "Jesus'
  suffering occurs within God's purpose" (43 passages), "Jesus is the Messiah
  and Son of God" (32), "Jesus has authority and compassion to heal" (29).
- Conduct teachings are buried and over-merged. "Speak truthfully without
  manipulative oaths" has 1 passage, "Seek reconciliation and turn away from
  destructive anger" 2, "Gentleness and peacemaking" 2.
- The 2026-10-04 audit in the decisions log already found over-merged families
  and wrong assignments, and proposed atomic teachings under broader
  hierarchical families. v2 implements that proposal.

## The v2 approach

One coder (the model) reads the source text and codes every passage against a
controlled codebook, the way a human qualitative coder would. Canonical codes
are assigned at coding time, so there is no post-hoc consolidation step, which
is where v1 went wrong. There is no cap on the number of codes.

Four dimensions per passage:

| Tag | Dimension | Structure |
|-----|-----------|-----------|
| `T` | Teachings | realm → family → atomic teaching → passage statement |
| `V` | Virtues & vices | polarity (virtue/vice) × sphere (world/god) → named quality |
| `P` | Topics | group → subject label |
| `H` | Themes | flat list of cross-cutting relational motifs |

**Teaching realms** (the user's two categories):

- `world`, "How to live": conduct toward people, possessions, power, speech,
  oneself and society.
- `god`, "God & faith", with two kinds of family:
  - `god/doctrine`: who God and Jesus are, what God does, kingdom, judgment,
    salvation.
  - `god/devotion`: what a person owes God directly, such as faith, prayer,
    repentance, discipleship, mission and readiness.

**Realm test:** would the guidance still make sense, as a way of treating
people, possessions, power or oneself, to a reader who does not share the
theology? If yes, it is `world`. If its content is who God or Jesus is, what
God does, or what a person owes God, it is `god`.

Edge cases I had already decided, so the split stays consistent:

| Teaching | Realm | Reason |
|----------|-------|--------|
| Humility, honesty, generosity, forgiveness, non-retaliation, fidelity | world | Pass the test |
| Sabbath is for doing good; mercy over sacrifice | world (`mercy-over-ritual`) | About treatment of people |
| Do good, pray and fast without display | world (`no-show-piety`) | About sincerity, not prayer itself |
| "Cut off your hand" sayings | world (`remove-causes-of-sin`) | Moral self-discipline |
| Talents and faithful-steward parables | world (`faithful-stewardship`), plus a god code for the reckoning (`judged-by-deeds`, `more-given-more-required`) | Content is responsible use of a trust. User did not object to conduct (2026-11-16) |
| "Not everyone who says Lord, Lord"; two sons; house on rock | world (`deeds-not-words`) **and** god (`do-gods-will`) on the same passage | **User decision 2026-11-16:** they read it as "talk is cheap", a conduct teaching, and are happy for a passage to count under both realms |
| Do not worry about food and clothing | god (`do-not-worry`) | Grounded entirely in trusting God's provision |
| Take up your cross; loyalty above family | god/devotion | Allegiance to Jesus |
| Watchfulness for the Son of Man | god/devotion (`stay-ready`) | Readiness for God's act |
| Enduring persecution; confessing Jesus | god/devotion | Fails the test |
| Love God / love neighbor | split: `love-god` is god, `love-neighbor` is world | Code both |
| John the Baptist's ethics in Luke 3:10–14 | code `repent` (god) and the concrete ethics (world) separately | A passage can carry both |

**Modes** (for `T` and `V`): `d` direct (command, saying, blessing, woe),
`p` parable or figure, `n` narrative example.

**Rule against over-inferring:** code a teaching or virtue/vice in mode `n`
only when the narrative itself marks the behavior evaluatively (praise, blame,
a stated motive, an outcome, or a contrast). Do not read a conduct teaching
into every miracle story. For example, code `compassion` on a healing only
where the text says Jesus was moved with compassion.

**Virtues and vices** each belong to a sphere, `world` or `god`, mirroring the
realm split, so the user can filter to world-facing virtues. Compassion vs
mercy: `compassion` is being moved by suffering and helping; `mercy` is
kindness in place of strict desert (sparing, pardoning). Apply by sense, not
by the English word in the translation.

**Parallel keys:** a passage with a synoptic parallel gets `=key` in its
header, and the same key must be reused in the other Gospels. This lets the
dashboard offer "count parallel accounts once". Keys used so far:
`john-preaching`, `baptism-of-jesus`, `temptation`,
`galilee-preaching-begins`, `call-fishermen`.

**Segmentation:** I am re-segmenting while reading. The v1 boundaries are
shown as hints by the `show` command and are mostly reasonable, but deviate
where a split is better (I split v1's Matthew 2:1–18 / 2:19–23 into 2:1–12 and
2:13–23).

## Files created this session

| Path | What it is | State |
|------|-----------|-------|
| `gospel-coding/codebook.txt` | The codebook: 178 teaching codes in 27 families, 34 virtues, 36 vices, 102 topics, 40 themes | Complete first draft; expected to grow |
| `gospel-coding/passages/matthew-01.txt` | Coding for Matthew 1–4 (10 passages, 90 verses) | Done and validated |
| `external-data/scripts/gospel_coding.py` | Parser, validator, reporter and publisher | Written; see command status below |
| `external-data/derived-untracked/gospel-explorer/v1-release/` | Backup of the v1 `README.md`, `app.js`, `data.json`, `index.html`, `styles.css` | Done (git-ignored directory) |
| `HANDOFF-gospel-v2.md` | This file | |

The v1 backup matters because `gospel-explorer/` has never been committed.
Overwriting its files without the backup would have destroyed v1.

`gospel-explorer/` itself is **untouched**: it still holds the v1 app and v1
`data.json`, and still works as before.

### Passage file format

Files live in `gospel-coding/passages/` and are named `<book>-NN.txt`
(`matthew-01.txt`, `matthew-02.txt`, …). They are read in name order, and
passages must be contiguous and in source order within a book.

```
@ 3:1-12 | John the Baptist preaches repentance | =john-preaching
T repent | d | 2,6 | John calls everyone to repent and be baptized, confessing sins.
V complacency | d | 9 | trusting in descent from Abraham
P john-baptist; repentance 2,6,8; baptism 6,11
H hearing-and-doing 8-10; true-family 9
```

- `@ range | title | =parallel-key`. The key is optional. A range is `5:21-26`
  or, across chapters, `9:35-10:4`.
- `T code | mode | verses | passage statement`. The statement is required.
- `V code | mode | verses | note`. The note is optional and usually says who
  shows the quality.
- `P` and `H` take `code verses` items separated by `;`. With no verses, the
  evidence is the whole passage.
- Verse lists are like `21-22,25`. When a passage spans chapters, write
  `chapter:verse` (`9:35-38,10:1`).
- New codes can be defined inline in a passage file, anywhere:
  `+T <family> | id | Label. | description`,
  `+V virtue/world | id | Label | description`,
  `+P <group> | id | Label`, `+H id | Label | description`.
  This path is implemented but I never exercised it; I edited the codebook
  directly instead, which also works.
- `#` starts a comment line.

### Script commands

Run from the repo root as
`python3 external-data/scripts/gospel_coding.py <command>`.

| Command | Purpose | Status |
|---------|---------|--------|
| `show Matthew 5 7` | Print chapters with verse numbers and v1 boundary hints. Add `--keys` to list parallel keys used so far | Tested |
| `check` | Validate everything coded so far (contiguity, verse refs inside the passage, known codes, modes) | Tested; passes |
| `stats [T\|V\|P\|H]` | Code usage by family | Tested |
| `parallels [--single]` | Show where parallel accounts were coded differently | Runs; not yet meaningful with one Gospel |
| `build` | Require complete coverage, then publish `gospel-explorer/data.json` | Correctly refuses while coverage is incomplete; the publish path has never run |

Current `check` output: 10 passages, 26 teaching items, 15 virtue/vice items,
40 topic items, 8 theme items; Matthew 90 of 1,071 verse positions; Mark,
Luke and John 0.

The source text is `external-data/derived-untracked/gospel-explorer/source.json`
(World English Bible, public domain, 3,779 verse positions: Matthew 1,071,
Mark 678, Luke 1,151, John 879). Luke 17:36 is a verse position with a note
and no text.

## How far I got

- Done: read v1 and diagnosed it; designed the scheme; wrote the codebook and
  the script; archived v1; coded and validated Matthew 1–4.
- In progress when stopped: I had printed and read Matthew 5–7 (the Sermon on
  the Mount) but had **not** written its coding. Start there with
  `matthew-02.txt`.
- Not started: everything below.

About 2% of the verses are coded. The remaining coding is the bulk of the
work: roughly 110K tokens of source text to read and perhaps 60–70K tokens of
coding to write.

## Remaining plan

### 1. Code the rest of the Gospels

The loop I was using, one chunk of 2–4 chapters at a time:

1. `show <Book> <first> <last>` and read the text.
2. Write the next `gospel-coding/passages/<book>-NN.txt`.
3. `check`, fix any errors, continue.

Planned chunks: Matthew 5–7, 8–10, 11–13, 14–17, 18–20, 21–23, 24–25, 26–28;
then Mark in about 5 chunks, Luke in about 8, John in about 7. Use
`show ... --keys` at the start of each new Gospel so parallel keys match.

Keep the first passage file's level of detail: a short passage statement per
teaching, a short note per narrative virtue or vice, 1–5 topics, 0–2 themes.
Every passage needs at least one topic; teachings may be empty.

Add codes when nothing fits rather than forcing a poor match. I added three
this way already (`do-not-test-god`, `not-by-bread-alone`,
`no-presuming-heritage`). The codebook's draft lists are my best forecast, not
a constraint. John in particular will need more doctrine codes.

### 2. Consolidation review

After all four Gospels are coded:

- `stats`: look at codes used once or never. Merge true paraphrases; leave
  distinct teachings alone even if rare. Split any code that turned into a
  catch-all.
- `parallels`: reconcile parallel accounts that were coded differently without
  a textual reason.
- Spot-check the realm split against the edge-case table above.
- If inline `+` definitions were used, fold them into `codebook.txt`.

### 3. Rebuild the explorer

`build` writes a schema-2 `data.json` that the v1 `app.js` **cannot read**
(v1 expects `vocabularies` and `family_id`). Update the app before or together
with the first successful build. Output shape:

```
meta:       schema, generated_at, coder, review_status, source, books, modes, counting
dimensions: teachings|virtues|topics|themes -> { groups: [...], codes: [...] }
            teaching groups carry realm and kind; virtue groups carry polarity and sphere
passages:   id, book, reference, title, start, end, parallel, verses,
            teachings/virtues: [{code, mode, evidence, text}],
            topics/themes:     [{code, evidence}]
```

UI plan (static HTML/CSS/JS with the vendored D3, as now; see `DESIGN.md`,
`PRODUCT.md` and `gospel-explorer-surface.md` for the existing design system):

- Tabs: Teachings, Virtues & vices, Topics, Themes.
- Teachings has a realm filter that **defaults to "How to live"**, with
  "God & faith" and both available. With both on, the treemap shows the
  balance between the two realms, which is itself a finding.
- Virtues & vices filter by polarity and by sphere.
- Nested treemap: family as the outer cell, code as the leaf. Keep the ranked
  table and the evidence panel (passage statement, cited verses, full passage).
- Color options: Gospel coverage, share taught directly (replaces v1's
  explicit/inferred), realm, and virtue vs vice.
- "Size by" passages or cited verses, and a "count parallel accounts once"
  toggle using the parallel keys.
- Nice to have: in the evidence panel, show the other codes on the same
  passage as links.

The `impeccable` and `dataviz` skills are available in Claude Code and were
used for v1's design; I intended to load both before touching the UI.

### 4. Checks and docs

- Rewrite `external-data/scripts/check_gospel_explorer.py` for schema 2. It
  currently asserts v1 structure (`vocabularies`, caps, alias mappings) and
  will fail on v2 data.
- Verify the app in a browser: filters, selection, exports, empty states,
  mobile width. Serve with
  `python3 external-data/scripts/serve_gospel_explorer.py --port 8766`.
- Per `AGENTS.md`: update `gospel-explorer/README.md`, `AGENTS.md`,
  append to `gospel-explorer-decisions.md` and `workshop_log.md`, and bring
  `state.json` up to date. Add a short method note in `gospel-coding/`
  (the realm test, modes, the over-inference rule) so the codebook stands on
  its own.
- `external-data/scripts/build_gospel_explorer.py` is the v1 OpenRouter
  pipeline. Leave it as history and say in the docs that it is superseded.

## Things to be careful about

- **Do not overwrite `gospel-explorer/` files casually.** They are untracked.
  The v1 backup exists, but nothing I wrote this session is backed up
  anywhere, and nothing is committed. The user has not asked for a commit.
- **Describe the result honestly in the UI and docs.** It is a single-coder
  LLM pass, not human-reviewed scholarship. The script already writes that
  into `meta.review_status`.
- **Passage boundaries and verse citations must match the WEB text**, so read
  the text with `show` instead of coding from memory. The validator catches
  out-of-range citations but not wrong ones.
- **Counting is per passage and code**, as in v1. A code counts once per
  passage however many statements carry it.
- **Double-coding across realms is approved by the user.** When a passage
  reads both as conduct and as God-directed, give it one code from each realm
  instead of agonizing over a single choice. Each code still belongs to
  exactly one realm.
- Settled with the user on 2026-11-16: `deeds-not-words` and
  `faithful-stewardship` are conduct (see the edge-case table).
- Still open: whether `fear` and `anxiety` should stay separate vices. Revisit
  in the consolidation review.
