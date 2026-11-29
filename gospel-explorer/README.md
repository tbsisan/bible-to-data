# Gospel Atlas v2

Local Gospel explorer: **401 pericopes**, all **3,779 WEB source positions**,
294 used specific teaching codes (111 conduct in 9 families, 183 God & faith), 71 virtues/vices, 102 topics,
and 40 themes. These are interpretive coding results, not an independently
reviewed or definitive count of what the Gospels teach.

```bash
cd ~/Projects/bible-to-data
python3 external-data/scripts/serve_gospel_explorer.py --port 8766
```

Open <http://localhost:8766>. The server binds only to localhost and serves
only this folder. No framework, build server, API key, or remote model is
needed. D3 7.9.0 is vendored locally under its ISC license.

The local server sends `Cache-Control: no-store` for HTML, scripts and data;
the changed scripts also have versioned URLs to bypass older cached copies.
After an upgrade, if an already-open tab still shows the previous navigation,
open <http://localhost:8766/?refresh=reader-20261126>. A running tab does
not replace its JavaScript until it navigates or reloads. Restart an older
server process once to pick up the new response headers.

## Explore

- Start with **How to live**: 9 overview families and 111 specific teachings
  ([reader release](../taxonomy/reader-release.md)). Six families open subcategory treemaps;
  **Love & compassion** has four: Loving neighbors & enemies; Helping people
  in need; Welcoming people in; Protecting the vulnerable. Open a subcategory
  to see its specific teachings; select a teaching
  to see passage statements, exact evidence, source notes, and full passages.
- Other families go directly to specific teachings when an extra level would
  add no useful distinction. Use any ancestor breadcrumb to return upward.
  The ranking offers the same
  controls with full labels when rectangles are small.
- “See also” below the map opens related evidence on its counted shelf,
  including links between realms. Passage-specific routes open the referenced
  evidence first. They contribute nothing to weights, ranking or CSV.
- Switch to **God & faith** (183 teaching codes), optionally separating
  doctrine from devotion; or show both realms.
- The overview has 23 families across both realms: 9 conduct and 14 God & faith.
- **Virtues & vices** are a separate dimension, filtered by polarity and
  world-facing/God-facing sphere. Topics are grouped subjects; themes are
  relational motifs rather than additional commands.
- Filter Gospels, labels, and direct/parable/narrative mode. Modes apply to
  teachings and qualities, not topics or themes.
- Size by passage/code associations or cited-verse associations. Color by
  Gospel coverage, direct-mode share, or realm/polarity.
- Optionally group marked parallels. Keys are approximate and incomplete;
  this is **not full harmonization** or a definitive count of unique events.
- Export the visible ranking and its filter settings as CSV, or download the
  complete JSON. No passage statements disappear when parallels are grouped.

## Counting

Named independent duties and wrongdoings are counted individually, even
within one verse or list. General principles cannot replace named items or
generate unspecified children. Review the November 17 corrections in
`gospel-coding/unbundling-2026-11-17.json`.

By user choice, divorce/remarriage applications stay separate from the
adultery prohibition; their source wording is preserved. Adultery now has
six source pericopes (four command passages and two vice lists), with lust
counted separately. These are passage associations, not word occurrences.

Each specific code counts once per passage after filtering, even if it has
several statements. A family sums its children's weights: two different
teachings in one passage count as two associations. Thus a family's weight
is not its number of distinct source passages; both numbers are shown.
Percentages use the currently visible associations, and become within-family
percentages after drilldown. Frequency is not moral importance.

For cited-verse weights, evidence positions are unioned within a specific
code/passage. One verse may support several different codes, so this is not
unique coverage of Gospel text. Grouping parallels counts a marked key/code
once; verse weighting uses the largest evidence span across its accounts,
not a fabricated cross-Gospel verse identity. Direct-mode share uses the
same active weighting, with direct-mode evidence in its numerator.

## Coding and rebuild

The editable source is `gospel-coding/codebook.txt` and
`gospel-coding/passages/*.txt`. The assistant read the local source directly
and added codes when distinctions required them. There was no numeric cap,
post-hoc forced consolidation, OpenRouter call, or delegated passage coding.
Matthew 1–4 retains the previous model's work (Claude Fable 5.2, as attributed
in its handoff), source-checked by Codex; Codex coded the rest. Publication
includes per-passage coder/file/line references and SHA-256 coding-file hashes.

`gospel-coding/teaching-hierarchy.json` controls display depth independently
of the codebook. Each referenced group appears once; unlisted groups keep
their own overview tile. Invalid, duplicated, empty or cross-realm/kind
branches are rejected before publication. The third-tier change does not
change teaching definitions, IDs, passage assignments, evidence or counts.
Parent weights sum descendant teaching weights; source-passage counts are
unions, not sums that would double-count a shared passage. CSV exports include
the current hierarchy level and parent path.

```bash
python3 external-data/scripts/gospel_coding.py check
python3 external-data/scripts/gospel_coding.py stats
python3 external-data/scripts/gospel_coding.py parallels
python3 external-data/scripts/gospel_coding.py build
python3 external-data/scripts/check_gospel_explorer.py
python3 external-data/scripts/check_gospel_unbundling.py
python3 external-data/scripts/check_gospel_hierarchy.py
python3 external-data/scripts/check_gospel_taxonomy.py
python3 external-data/scripts/preview_reader_map.py --check
node external-data/scripts/check_gospel_metrics.js
python3 external-data/scripts/show_teaching_tree.py --codes   # the tree with counts
```

`build` validates complete coverage before atomically replacing `data.json`.
The checks verify source equality, notes, evidence bounds, code references,
modes, dimensions, provenance freshness, additive counting, and filtering.
They **do not establish interpretive truth, exhaustive extraction, or
inter-coder agreement**. See `gospel-coding/REVIEW.md` for review scope and
known limitations.

Optional browser tests use an independently installed Playwright package and
Chrome. Set `GOSPEL_PLAYWRIGHT_DIR` to its containing `node_modules` directory:

```bash
GOSPEL_PLAYWRIGHT_DIR=/path/to/node_modules node external-data/scripts/check_gospel_browser.cjs
```

Cache-transition regression (uses the preserved pre-reader v3 app snapshot;
override its directory with `GOSPEL_LEGACY_DIR` if needed):

```bash
GOSPEL_PLAYWRIGHT_DIR=/path/to/node_modules node external-data/scripts/check_gospel_cache.cjs
```

This warms a real browser cache with the older scripts, reproduces missing
See also routes, then verifies recovery with versioned URLs in that same
browser context and checks the running server's no-store headers.

This tests only localhost and saves desktop/mobile evidence under
`.impeccable/review/`. Default Chrome path is `/opt/google/chrome/chrome`;
override with `GOSPEL_CHROME` if needed.

## Source and previous release

The local source is
`external-data/derived-untracked/gospel-explorer/source.json`, parsed from the
public-domain World English Bible Protestant Edition USFM archive. Original
download provenance/checksum remain in dataset metadata. Source notes,
including Luke 17:36's position without verse text, are preserved; absent text
is not fabricated. No source downloads are needed for a normal rebuild.

The v1 app and data are preserved in
`external-data/derived-untracked/gospel-explorer/v1-release/`. Its old
`build_gospel_explorer.py` API/consolidation pipeline is **not the v2 build**
and refuses to overwrite a schema-2 publication. Do not resume old paid runs
to improve v2. The original `HANDOFF-gospel-v2.md` remains historical context;
`HANDOFF.md`, `state.json`, and `gospel-explorer-decisions.md` hold current status.
