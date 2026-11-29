# Brief: rethinking how Gospel teachings are categorized

Written 2026-11-23 for a model with no prior exposure to this project. It
frames the problem; it deliberately does not contain an answer.

## What you are being asked to do

The project owner (referred to as "the user" below) has a dataset of teachings
coded from the four Gospels and an explorer that displays them as a treemap.
The user is not satisfied with how the teachings are categorized: some
categories feel incoherent, and some passages seem to sit in the wrong place.

The user is asking two questions:

1. **Is there a better taxonomy** for grouping the teachings, especially the
   ones about how to live?
2. **Is each coded passage attached to the right teaching**, and is each
   teaching on the right side of the main dividing line (below)?

The user is giving this same problem to more than one model, so an
independent view is the point. Another review exists, but it is deliberately
left out here so it does not anchor you. Form your own view from the data.

**Propose; do not edit.** Report your recommendations and let the user decide
before any coding files change (see "Ground rules").

## The project in one paragraph

"Bible to Data" turns biblical text into structured, countable data, so that
questions like "what do the Gospels actually emphasize?" can be answered with
numbers that trace back to verses. The current scope is Matthew, Mark, Luke
and John in the World English Bible (public domain). The text is split into
401 passages (pericopes), and each passage is hand-coded by an AI model
reading the source directly against a fixed codebook. A local web explorer
(`gospel-explorer/`) shows the results as a treemap: rectangle size is how
many passages carry a teaching, and you can drill down to the verses behind
any number.

## What the user cares about

- **Two kinds of teaching.** The user learned that biblical teachings fall
  roughly into two groups:
  - **How to live:** how humans should treat people and the world. Help the
    poor, love your neighbor, don't lie. **This is the user's main interest**,
    and it is the explorer's default view.
  - **God & faith:** who God and Jesus are, God's authority, and the
    human–God relationship (faith, prayer, repentance, discipleship). These
    do not on their own say how to treat other people.
- **Virtues and vices.** The user sees "be compassionate" and "don't be
  greedy" as teachings in another form, and they are coded as a separate
  dimension. That dimension is out of scope here unless it bears directly on
  the teaching taxonomy.
- **Honest counts.** The numbers are the product. A miracle story silently
  counted as an ethics lesson, or one saying counted twice under two names,
  distorts the picture the user is trying to see.
- **Intuitive browsing.** A family name should predict what is inside it.
  Someone opening a family should not be surprised by its contents.

## Decisions the user has already made (treat as fixed)

- **Atomic teachings, no caps.** Each distinct teaching is its own code, and
  related codes are grouped for display. Never merge distinct teachings to
  hit a target number. (The first version capped teachings at 100 families,
  over-merged them, and was abandoned.)
- **Count named items individually.** When a passage lists several duties or
  sins (e.g. "murders, adulteries, thefts, false testimony"), each counts
  separately. A general principle must not stand in for the named items, and
  must not generate items the text doesn't mention.
- **Double-coding across the line is allowed.** When a passage reads
  naturally both as conduct and as God-directed, it can carry one code from
  each side. Each code itself belongs to exactly one side.
- **"Deeds, not words"** (e.g. "not everyone who says 'Lord, Lord'…") counts
  as a conduct teaching; the user reads it as "talk is cheap".
  **Faithful stewardship** (the talents parable) is also conduct.
- **Divorce and adultery stay separate.** Sayings that restrict divorce and
  remarriage do not add to the adultery count. Their wording is kept intact
  under their own code.
- **Navigation can have a middle tier.** The user already moved "Welcoming
  outsiders" and "Protecting the vulnerable" under Love & compassion as
  subcategories. A family → subcategory → teaching tree is welcome where it
  helps.

## How the data is structured (forest level)

- **Passages:** 401 contiguous passages cover every verse once. Boundaries
  are a coding choice, not a canonical list.
- **Codes:** each passage carries coded **items**. A teaching item names one
  code from the codebook. It also records:
  - a **mode**: *direct* (command or saying), *parable* (or figure), or
    *narrative* (shown by what people do and how the story treats it);
  - **verse evidence**;
  - a short **statement** of what this passage says. The statement is the
    best thing to read when judging whether an item fits its code.
- **Counting:** one association per passage per code. The current totals are
  1,036 teaching associations from 287 codes: **How to live** 294
  associations from 101 codes, **God & faith** 742 from 186.
- **Grouping:** each code sits in one **group** in the codebook. Groups carry
  the side of the line (`world` = how to live, `god` = God & faith), and God &
  faith groups are further marked *doctrine* or *devotion*. There are 13
  conduct groups and 14 God & faith groups.
  `gospel-coding/teaching-hierarchy.json` adds an optional display tier above
  groups; it is how three conduct groups became subcategories of Love.
- **The rule for the dividing line**, as written in the codebook: "would the
  guidance still make sense, as a way of treating people, possessions, power
  or oneself, to a reader who does not share the theology? If yes, it is
  conduct. If its content is who God or Jesus is, what God does, or what a
  person owes God directly, it is God & faith."

## Why this is hard

- **There are several legitimate ways to organize conduct teachings:** by
  virtue (humility, honesty), by area of life (money, family, civic duty), by
  who is affected (the poor, enemies, outsiders), or by the Gospels' own
  emphases. Mixing principles produces catch-all families. Picking one
  principle strictly can split things a reader expects to find together.
- **The dividing line is interpretive.** Religious vocabulary can mislead in
  both directions. A prayer can be about how to treat enemies. A word
  translated "blasphemy" or "faith" may mean something people-facing in
  context. A parable about servants and their master may really be about God.
- **One passage often teaches several things.** The question is not only
  "which family" but also "which teachings is this passage really making".
- **Narrative over-reading.** Stories (especially miracles) are easy to turn
  into moral lessons the text never draws. The codebook's rule is that a
  narrative item needs an evaluative marker: praise, blame, a stated motive,
  or a contrast.
- **Parallel accounts.** The same saying often appears in two to four
  Gospels. Consistency across them matters, but the Gospels also really do
  differ, and some differences are deliberate.
- **The God & faith side is large partly because miracle reports are coded
  as teachings about Jesus's authority.** That fits the user's definition,
  but keep it in mind when judging balance.

## History, briefly

- **v1:** inexpensive models extracted free-text labels, then squeezed about
  1,000 of them into 100 families. Results were poor: themes were
  over-merged, and doctrine dominated. Archived and superseded.
- **v2 (current):** one controlled codebook. One model coded Matthew 1–4 and
  drafted the codebook; another model coded the rest. A later audit split
  bundled lists into individual teachings, and a later change added the
  three-level Love tree. Nobody has independently checked how the teachings
  are categorized. Read `gospel-coding/REVIEW.md` for the safeguards and
  known limits.

## Ground rules

- **Do the reading yourself.** Do not send passages to other models or APIs.
  The project's earlier OpenRouter pipeline is retired.
- **Ground every claim in the source text**, not in memory of other
  translations. Quote the World English Bible wording when it matters. Where
  scholarly or translation consensus matters (for example, what a Greek term
  means in context), say so and mark it as such.
- **There is no git safety net.** These files have never been committed, so
  do not modify `gospel-coding/` or `gospel-explorer/` without the user's
  approval. If you are later asked to apply changes, back up first.
- **Separate what is clearly wrong from what is a judgment call**, and
  present the judgment calls to the user as decisions, with your
  recommendation.

## What a useful answer contains

1. A diagnosis: what is wrong with the current grouping, at the level of
   principles rather than a list of every code.
2. A proposed taxonomy for How to live (families, and subcategories where
   they help), with counts and the organizing principle stated. Briefly say
   whether the God & faith side needs similar work.
3. Teachings that sit on the wrong side of the dividing line, each with a
   one-line reason.
4. Individual passage items attached to the wrong teaching, double-counted,
   or over-read, each with a one-line reason.
5. Teachings the text clearly contains that no code captures, if you find
   them.
6. The judgment calls the user should make, each with your recommendation.

## Where things are

| Path | What it is |
|---|---|
| `gospel-coding/codebook.txt` | All codes and their groups. Read the header comments first; they define the line format and the rules |
| `gospel-coding/passages/*.txt` | The coding itself, one file per chunk of a Gospel. `@` lines start a passage; `T` lines are teaching items |
| `gospel-coding/teaching-hierarchy.json` | The display tier above codebook groups |
| `gospel-coding/REVIEW.md` | How v2 was coded, the audits done, and known limits |
| `gospel-coding/unbundling-2026-11-17.json` | The record of the audit that split bundled lists into individual teachings |
| `external-data/scripts/gospel_coding.py` | Parser and validator. Commands: `show <Book> <ch> [ch]` prints source text with verse numbers; `check` validates; `stats T` lists teaching usage by group; `parallels` compares coding of parallel accounts |
| `external-data/derived-untracked/gospel-explorer/source.json` | The source text (World English Bible) |
| `gospel-explorer/` | The web explorer. Serve with `python3 external-data/scripts/serve_gospel_explorer.py --port 8766` |

To read every teaching statement grouped by side, group and code (the most
efficient way to see the whole picture), run from the repo root:

```bash
python3 - <<'EOF'
import sys; sys.path.insert(0, 'external-data/scripts')
import gospel_coding as g
from collections import defaultdict
_, cb, passages, _ = g.load_coding()
items = defaultdict(list)
for p in passages:
    for it in p['teachings']:
        items[it['code']].append(f"{p['reference']} [{it['mode'][0]}] {it['text']}")
for realm in ('world', 'god'):
    for gid, grp in cb.groups['T'].items():
        if grp['realm'] != realm:
            continue
        print(f"\n#### {realm} / {grp['kind']} / {gid}: {grp['label']}")
        for code in (c for c in cb.codes['T'].values() if c['group'] == gid):
            print(f"\n== {code['id']} ({len(items[code['id']])}): {code['label']}")
            print('\n'.join('   ' + line for line in items[code['id']]))
EOF
```

The output is about 1,700 lines.
