# Reader taxonomy — live November 26, 2026

[Open Gospel Atlas](http://localhost:8766/?refresh=reader-20261126) · [Full reader directory](reader-directory.md) · [Why these shelves](reader-review.md) · [Exact evidence changes](../gospel-coding/taxonomy-reader-2026-11-26.json)

Each teaching has one **counted** home. Twenty-five “See also” routes lead to the same teaching and source, sometimes from another realm. A route is not a second tile, ranking entry or CSV observation. Book and mode filters govern which routes are available. For a connection specific to one passage, the evidence panel opens on that passage, with controls to show the whole teaching or return to the starting shelf.

## What changed

| Conduct | Claude v3 | Reader navigation only | Published after evidence review |
|---|---:|---:|---:|
| Used teachings | 107 | 107 | 111 |
| Passage–teaching pairs | 295 | 295 | 295 |
| Distinct passages | 140 | 140 | 138 |
| Love: teachings / pairs / passages | 28 / 78 / 49 | 30 / 81 / 50 | 32 / 83 / 50 |

The navigation-only checkpoint matched every original passage record and teaching label/definition before recoding. Final Love branches: Helping people in need **36**, Loving neighbors & enemies **22**, Welcoming people in **15**, Protecting the vulnerable **10** pairs. Percentages divide by the visible pairs, not by 50 distinct passages. No realm moves in this release.

- All seven old mercy occurrences survive: **three general** calls to mercy in neighbor-love; **three sparing** someone disgrace, debt or condemnation; **one restoration** of a family relationship. The last four are under Conflict, violence & forgiveness. Do not assume guilt where a person was spared disgrace.
- **Three pairs removed:** John 11:33–36 shows grief/affection rather than teaching practical relief; Mark 14:7 affirms the opportunity to help the poor without directing a gift here; Luke 6:24–25 pronounces woes, not difficulty entering the kingdom. The passages and their source text remain.
- **Three pairs added:** giving without a specified recipient in Luke 6:38; drunkenness in the direct warning of Luke 21:34 and in the condemned steward's behavior at Luke 12:45–46. Matthew 24:49 says he drinks with drunkards, not that he becomes drunk. Three additions offset three removals numerically, not semantically.
- **Seven feeding items kept:** two general teachings, three commands to disciples in particular events, two narrated examples. The evidence pane distinguishes these. John 8's rebuke about attempted killing and its contrast about truth are marked as a particular dispute. The WEB wording and the interpretive reading of “faith” and “blasphemy” are distinguished in the teaching definitions.
- All non-teaching dimensions, source verses and notes remain unchanged. Named independent instructions still count separately; the separate divorce/adultery counting rule is unchanged. Verification is not a human findability or semantic completeness study.

## Resume or recover

The codebook sections define primary leaf membership. [The navigation config](../gospel-coding/teaching-hierarchy.json) defines the families and alternate routes. The data compiler validates targets and evidence restrictions before publishing. The original proposal in `taxonomy/reader-map.json` is historical; the directory now comes from the published dataset.

Verified pre-release backup: `external-data/derived-untracked/gospel-explorer/pre-reader-20261126.mshmXY/` (coding, full site, scripts, taxonomy and project logs). The earlier pre-Claude snapshot was not modified. Preserve subsequent user changes before any restoration; use the matching site, coding and scripts together.

```sh
python3 external-data/scripts/gospel_coding.py build
python3 external-data/scripts/check_gospel_explorer.py
python3 external-data/scripts/check_gospel_taxonomy.py --baseline external-data/derived-untracked/gospel-explorer/pre-reader-20261126.mshmXY/gospel-explorer/data.json
python3 external-data/scripts/check_gospel_hierarchy.py
python3 external-data/scripts/check_gospel_unbundling.py
python3 external-data/scripts/preview_reader_map.py --check
node external-data/scripts/check_gospel_metrics.js
```
