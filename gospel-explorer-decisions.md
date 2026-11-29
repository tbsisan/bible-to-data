# Gospel explorer decisions and resume log

Append important decisions and outcomes here. Last implementation status is
recorded in HANDOFF.md; run artifacts are separate from this log.

## 2026-10-04 — first local release

- Goal: ship a local Gospel teaching explorer with a treemap, plus topics and
  themes. A treemap is the proportional-square display described by the user.
- Scope: all four Gospels in a single translation for this release.
- Source choice: World English Bible Protestant Edition from eBible.org,
  public domain; record the downloaded source checksum and retrieval time.
- Unit: coherent passages/pericopes. Preserve source verse boundaries and
  extract complete passages, rather than isolated verses or arbitrary snippets.
- Chart area: unique passage-to-canonical-label associations. A label counts
  once per passage; synonymous wording or repeated model outputs add no weight.
  Percentages sum over label associations, not mutually exclusive passage shares.
- Color: Gospel breadth or explicit-teaching share. Legend and values must be
  visible; color must never substitute for the displayed numeric count.
- Vocabulary caps: teachings 100, topics 500, themes 100. LLM consolidation
  preserves aliases and evidence; no truncation to the most popular entries.
- Delivery choice: plain browser app with a local Python server; no framework
  required. The user's request to get something up settles routine stack and
  visual choices for this release, so design interviews are omitted.
- Visual direction: a data workstation with a large treemap, dense usable
  controls, ranked table, and persistent evidence panel.
- Model pipeline: reuse the project OpenRouter transport and record prompts,
  raw responses, model ID, usage, validation, and consolidation history. API
  credentials stay on the server and never enter the web app.
- Data status: model-derived first pass, visibly marked as awaiting human
  review. Do not claim scholarly consensus or a final taxonomy.

### Extraction implementation decisions

- Whole-book combined partition/extraction requests failed structural checks
  (omitted sections, overlapping ranges and citations outside passages). Those
  responses remain in the run directory and are excluded from the release.
- Revised workflow: partition each complete book first, then extract labels
  from batches of eight complete pericopes. This avoids arbitrary chapter
  cuts while making each extraction request small enough to validate.
- Validated passage maps: Matthew 120, Mark 81, Luke 104, John 73; total 378.
  These are model-proposed boundaries, not a published scholarly segmentation.
- Primary model: `openai/gpt-4.1-mini`. Luke's map exhausted two correction
  attempts; an independent `google/gemini-3.1-flash-lite` map passed validation.
- Formatting normalization: valid evidence ranges expand into source verse IDs;
  a root JSON passage array can be wrapped in a `passages` object. Original
  provider output is retained. Semantic changes require a new model response.
- Every canonical vocabulary must satisfy its cap before publication. Raw
  extraction labels can exceed the cap in staging; publication is blocked
  until the LLM assigns every label exactly once to a bounded family set.
- Port 8765 was occupied by another process. This app uses 8766, bound only to
  localhost, without disturbing that existing server.
- UI: the treemap shows up to 100 families initially; larger topic taxonomies
  get an expandable remainder rectangle and a complete searchable ranking.
- Decision history: this file is the resume log; run prompts/responses live
  under `external-data/derived-untracked/gospel-explorer/runs/`.
- Temporary OpenRouter in-flight budget rejection: reduce extraction response
  budgets to 9,000 tokens and retry this specific transport condition up to
  three times after 30-second delays. Available key credit was sufficient;
  this was a concurrency reservation failure, not exhausted credits.
- Each batch receives bounded correction attempts. An independently generated
  Gemini Flash Lite batch is the fallback when repeated semantic validation
  fails. Save the actual extraction model on every passage.

### Consolidation and delivery decisions

- All 49 extraction batches passed validation: 378 passages covering 3,779
  source verse positions. Raw vocabularies contain 1,070 teaching labels,
  896 topic labels and 403 theme labels.
- Large, single-response membership lists lost or duplicated IDs. Those
  failed outputs were retained and excluded. Consolidation now has two LLM
  stages: define bounded families, then classify original labels in batches
  of 100. Every integer source ID must appear exactly once.
- The account balance became nearly depleted after the paid extraction runs.
  The earlier key allowance was not the account balance. Finish consolidation
  with free OpenRouter models rather than requiring a credit top-up.
- Primary consolidation model: `qwen/qwen3.8-27b:free`, with
  Nemotron Super and Lightning free-provider fallbacks. Disable reasoning for these
  structured-output tasks: unrestricted thinking exhausted response budgets
  without delivering JSON. Raw failed attempts remain available for audit.
- Reject the earlier 32-family Lightning teaching taxonomy: it returned topic
  headings rather than teachings. The revised request requires substantive
  teaching sentences and 70–100 proposed families before assignments begin.
- Topic consolidation targets about 200 useful families (hard ceiling 500);
  teaching/theme consolidation targets their hard ceilings of 100. Empty
  generated families are removed only after every original label is mapped.
- No paid model calls run in the browser. The browser loads the completed
  static dataset, with local D3, and computes filtered counts itself.
- A low-cost `qwen/qwen3-30b-a3b-instruct-2507` fallback also failed bounded
  vocabulary validation. Paid retries stopped when the remaining credit ran
  out on October 4. Consolidation now uses free routes. Cancelled in-flight
  requests may still be billed, so saved usage artifacts can undercount costs.
- Remote teaching vocabulary requests repeatedly copied early Matthew labels
  instead of forming a complete bounded Gospel vocabulary. The assistant
  drafted 100 substantive teaching-family statements in
  `gospel-teaching-families.json`, grounded in the extracted labels. This is
  LLM-authored consolidation, not human review. Original labels are still
  assigned by model in validated integer-ID batches.
- Reuse the already validated 98-family relational theme vocabulary from
  Lightning, preserved in `gospel-theme-families.json`, instead of repeating
  a successful vocabulary-generation step. Topics retain their completed
  117-family model-generated mapping. Actual used families may be fewer if
  no source label maps to a proposed family.

### Delivered and verified

- Local URL: <http://localhost:8766>. Server binds only to localhost and serves
  only `gospel-explorer/`; it remains running for the user. Opened and verified
  the completed page in Chrome, keeping its tab as the deliverable.
- Final vocabulary counts: **100 teachings, 110 topics, 98 themes**. Topic
  generation proposed 117 families; seven received no source assignments.
- Default all-Gospel association totals: teachings 760, topics 889, themes
  407. Parallel accounts remain separate; counts are per passage/family.
- Offline checks passed complete source equality, exact citation boundaries,
  all caps, unique passage/family IDs, and every original label mapped once.
- Browser checks passed selection/evidence, all taxonomy tabs, both teaching
  color modes, Gospel filters, empty/search states, sorting, CSV export,
  method disclosure, keyboard tab navigation and mobile overflow. No page errors.
- Desktop/mobile screenshots are under `.impeccable/review/`. Independent
  finish reviewer returned `ship`, with no material fixes. The design skill
  kept this a code-led data workstation and required the independent review
  and durable design-system documentation.
- Saved usage artifacts include failed runs and omit cancelled or unsaved
  requests. The final assignment calls used free Qwen routes.
- Next step: inspect questionable lesson interpretations and family mappings
  using the evidence panel; record review changes before expanding beyond
  the Gospels. This is a useful first release, not a reviewed doctrinal index.
- Verified a complete rebuild from checkpoints with the live transport
  explicitly disabled. Seed fingerprints invalidate changed vocabularies;
  completed JSON is replaced atomically so reloads cannot see half a file.

## 2026-10-04 — post-release cap and model-routing audit

- User questioned the 100-teaching cap and Super versus Ultra selection.
  A targeted spot check found genuine over-merging: t-20 combines gentleness
  with peacemaking; t-21 combines hunger for righteousness with purity of
  heart; t-79 combines duties to Caesar, temple tax, and non-worldly kingship.
  These are related ideas, not interchangeable teaching statements.
- Also found assignment errors that cannot be blamed solely on the cap:
  Peter's binding/loosing authority is under Jesus' messianic identity (t-1),
  and sanctification in truth is under knowing God as eternal life (t-93).
  The 64-alias passion family t-76 also mixes teaching claims with narrative
  events. Structural validation did not establish semantic equivalence.
- Assessment: 100 was a prototype budget, not an empirically discovered
  number of distinct Gospel teachings. The 1,070 raw strings are not 1,070
  established unique teachings either. No uncapped reviewed baseline exists.
- Proposed, not yet approved or implemented: preserve distinct atomic
  teachings, merge only genuine paraphrases at that level, and use broader
  hierarchical families plus a tile budget for overview display.
- Ultra was tried earlier on an oversized all-memberships request; its
  output failed exact-ID coverage validation. Super later became a fallback
  in the changed batched workflow. There was no same-task quality comparison,
  so this does not support claiming Super was better than Ultra. Model choice
  was expedient routing, not an evaluated quality ranking.
- No model calls or dataset/UI changes were made during this audit.
- User explicitly deferred these shortcomings and asked to finish the first
  release. Delivery is complete; leave the app running and do not start more
  model runs, taxonomy revisions, or UI fixes without a new request.

## 2026-11-16 — v2 resumed from HANDOFF-gospel-v2.md

- New request authorizes the improved version: direct source recoding here,
  no OpenRouter or delegated Bible analysis. Preserve the prior model's
  Matthew 1–4 work and its controlled-code approach.
- Hierarchy is an overview, not a merge: broad conduct family → distinct
  teaching → passage-specific statement and exact verses. Default to conduct;
  retain separate doctrine/devotion and first-class virtues/vices.
- No numerical vocabulary cap. Add a code when an existing code would erase
  a distinction. The Beatitudes' gentleness, peacemaking, righteousness and
  purity are separate codes, even when shown in related parent families.
- Keep v1 archived and available until a validated v2 release is ready.
  Source coverage, not the number of records, determines completion.

### V2 completed and delivered (2026-11-16 local / November 17 UTC)

- Direct reading/coding completed for all four Gospels: **401 pericopes**
  (Matthew 133, Mark 81, Luke 118, John 69), covering **3,779 source
  positions** once, with exact source text/notes preserved.
- Published **247 specific teaching codes / 27 families**, **69 virtues/vices**,
  **102 topics**, **40 themes**. Conduct: 79 codes in 13 families; God &
  faith: 168 codes in 14 doctrine/devotion families. One additional teaching
  and one quality are defined but unused; unused definitions are not tiles.
- Matthew 1–4 retains the previous handoff's Claude Fable 5.2 coding and
  was source-checked by Codex. Codex directly read/coded the remaining
  Gospels. This is sequential assistant work, not independent inter-coder
  review. No OpenRouter calls or delegated Bible analysis in v2; no new
  OpenRouter spend. UI-only review/documentation agents did not analyze data.
- **No caps, no forced merges.** Inline additions were folded into the
  central codebook. Rare distinctions stay separate. Examples and the scope
  of the consistency pass are recorded in `gospel-coding/REVIEW.md`.
- Conduct is the default. Opening a broad family shows its distinct-code
  treemap; selecting a code exposes passage-specific statements, exact
  evidence, source notes, complete passages, and coder/file/line provenance.
  Return via breadcrumb. Virtues/vices have polarity and sphere filters;
  God & faith can separate doctrine from devotion.
- Size is passage/code associations or cited-verse associations. Parent area
  **sums child-code weights**, so it is conserved through drilldown, not
  independently deduplicated at family level. Source-passage counts remain
  separate. Percentages use the visible association denominator, not unique
  Gospel coverage or importance. Default conduct weight: 223 associations.
- Direct/parable/narrative filters apply to teachings and qualities. Gospel
  breadth, direct-mode share, and realm/polarity color encodings have explicit
  legends. CSV exports record visible weights and active filter settings.
- Parallel grouping is **opt-in, approximate and incomplete**. Marked
  key/code pairs count once. Verse weighting takes the largest evidence
  span among accounts rather than assert exact cross-Gospel verse identity.
  All accounts remain in evidence. Many sermon/saying boundaries need a
  reviewed synopsis before claiming comprehensive deduplication.
- `gospel_coding.py build` is the only v2 publisher; it requires complete
  coverage and atomically replaces JSON. Coding-file hashes detect stale
  publications. The legacy API pipeline now refuses to overwrite schema 2
  before source preparation or model calls, even if v1 checkpoints exist.
- Offline checks passed full source equality, citation bounds, taxonomy and
  mode validity, coder-location/hash freshness, compiler/publication equality,
  and specific semantic-distinction regressions. Pure-JS metric tests passed
  synthetic edge cases plus **1,024 live filter combinations**.
- Browser tests passed drilldown/evidence, all dimensions and filters,
  weighting/parallels, CSV, keyboard tabs, empty/reset and failure/retry,
  six viewport widths, with no JS errors or remote requests. Screenshots
  include desktop/mobile overview and detail in `.impeccable/review/`.
- Independent UI finish reviewer: **ship**, no material fixes. Documenter
  confirmed incumbent extension and preserved DESIGN.md/sidecar. Catalog
  drift noted, not silently repaired: new blue/brown semantic encodings and
  compact type roles are not fully cataloged; existing one-offs also remain.
- Local page: <http://localhost:8766>, localhost-only server left running.
  Start with `python3 external-data/scripts/serve_gospel_explorer.py --port 8766`.
  See `gospel-explorer/README.md` for checks/rebuild commands. V1 archive remains
  intact in `external-data/derived-untracked/gospel-explorer/v1-release/`.
- Remaining work is **user-led semantic review**, not unfinished extraction
  or UI implementation. Structural checks and a UI review do not establish
  theological truth, extraction recall, or independent coding agreement.
  No commit, external publication, or further model run was performed.

### Server recovery — 2026-11-16 local

- User reported the page unavailable; confirmed nothing was listening on 8766.
- Restarted the localhost server detached with `setsid -f` so it is not tied
  to the command session. Log: `/tmp/gospel-explorer-8766.log`.
- Verified HTTP 200 for the page and a readable schema-2, 401-passage dataset.
  This is not a boot-time service; a machine restart still requires startup.

## 2026-11-17 — split bundled teachings and correct semantic undercounts

- The user's adultery example exposed a coding error: individual prohibitions
  were hidden under commandments/inner-defilement bundles. Full source
  coverage and structural checks had not established semantic recall.
- **User decision:** split separately named teachings and count each.
  Keep divorce/remarriage applications separate from general adultery.
  This is an analytical boundary, not a change to their source wording.
- Preserved pre-change coding/data under
  `external-data/derived-untracked/gospel-explorer/v2-pre-unbundling-20261117.XHHi0v/`.
- Source-reviewed edits to **42 pericopes** are recorded in
  `gospel-coding/unbundling-2026-11-17.json`. Named commandments and vice-list
  members now have individual teaching codes. Also split concrete care,
  giving/lending, anger/insults, truth/oaths, justice/mercy/faith, prayer,
  civil/God dues and discipleship/baptism/teaching bundles. No automatic
  keyword-to-child expansion or unsupported condition splitting.
- Keep explicit general principles in their own right, but never as
  substitutes for named items or a source of unmentioned instructions.
- Adultery now **6** pericopes; lust **2**; marriage/divorce **4**, unchanged.
  Grouped marked parallels give adultery weight 3 with all six accounts
  retained. No addition from divorce, mere accusations or rejected speakers.
- Adultery and generic sexual wrongdoing have separate vice codes instead
  of being silently collapsed into lust. Other qualities were not fully
  re-audited during this targeted teaching correction.
- Published **287 teaching codes** (101 conduct, 186 God/faith), **71
  qualities**, 102 topics, 40 themes; still 27 teaching families and
  401 pericopes / 3,779 intact source positions. Teaching associations rose
  from 935 to **1,036**, conduct from 223 to **294**. Some narrowed counts
  decrease: ask-in-faith is now 2, with agreement/name-conditioned promises
  represented separately. Counts are not inflated merely to make them larger.
- Compiler metadata includes policy and the review-manifest hash. Source,
  reviewed-assignment/evidence, negative-case and actual metric regressions
  passed, as did 1,024 filter combinations. Browser tests passed the new
  adultery counts, all six evidence accounts, hierarchy, exports, dimensions,
  six widths and error/retry, with no JS errors or remote requests.
- No UI redesign, OpenRouter calls, delegated Bible analysis, external model
  spend, commit or public deployment. The existing server serves rebuilt data
  on port 8766; reload the page. Documentation/state synchronized.
- This targeted correction does not establish an exhaustive second semantic
  audit or independent agreement. Continue reviewing source-supported atomic
  coverage; structural completeness is not extraction recall.

## 2026-11-20 — third-tier navigation beneath Love & compassion

- User requested family → subcategory → specific teaching, following the
  discussion of nesting Welcoming outsiders and Protecting the vulnerable
  under Love & compassion. Implemented a navigation-only tree, not another
  consolidation or Bible recoding.
- Three branches: **Love, mercy & practical care** (16 teachings, 58
  associations), **Welcoming outsiders** (2, 7), **Protecting the vulnerable**
  (3, 13). Parent: **21 teachings / 78 associations**, spanning **57 distinct
  source passages**. Source-passage counts are unions; association weights
  sum children. Original 287 teaching definitions, codebook groups and full
  passage records were verified unchanged against the pre-change snapshot.
- Config is `gospel-coding/teaching-hierarchy.json`; publication validates
  unique group placement, non-empty branches, ids and realm/kind boundaries,
  and fingerprints the config. The 27 original groups remain in the data;
  navigation now has 25 overview families (11 conduct, 14 God/faith).
- Other families retain direct teaching access without a redundant level.
  Ancestor breadcrumbs return to any tier; sidebar shortcuts, keyboard focus,
  hierarchical search, filters, rankings, evidence and CSV parent-path/level
  metadata use the same tree. Hidden/empty filtered branches do not leave
  invalid navigation paths. No individual teaching is duplicated in the tree.
- Added hierarchy validation/baseline tests. All-node additive rollups,
  unique leaf coverage and paths pass across 1,024 metric combinations;
  original structural/unbundling/adultery-count checks remain green. Browser
  tests pass all three branches, breadcrumbs, keyboard/sidebar shortcuts,
  search, hierarchical CSV, original flows and six viewport widths, with
  no JS errors or remote requests. Six overview/subcategory/leaf screenshots
  are under `.impeccable/review/`. Independent UI finish reviewer: **ship**,
  no material fixes. Detector's two inherited container-padding warnings
  were not material rendering defects; no visual redesign was performed.
- Preserved pre-change app/data/codebook in
  `external-data/derived-untracked/gospel-explorer/pre-third-tier-20261120.JoFN0V/`.
  Local server remains on port 8766; refresh for the new navigation. No
  OpenRouter/API calls, delegated Bible analysis, new raster assets, commit
  or public deployment. Updated README, product/surface contract and handoff.
- Final documenter confirmed this is an incumbent extension, with no new
  design drift or reusable visual-system change. DESIGN.md and its sidecar
  were preserved unchanged. Both UI-only review handoffs returned ship.

### 2026-11-20 local / November 21 UTC — stale-script cache recovery

- User reported that Love & compassion still skipped the three subcategories.
  Server inspection showed current data and scripts, but no cache-control
  response headers. Browser-visible behavior could not be inspected in the
  user's existing tab: the connected computer inventory exposed no browsers.
- A real-browser cache fixture reproduced the reported failure: old cached
  app/metrics scripts still showed 13 root families and then 16 teachings,
  despite loading current hierarchy-bearing data. Previous fresh-context
  smoke tests had not covered upgrade from a cached release.
- Versioned both changed script URLs and added no-store/no-cache response
  headers to the localhost server. Restarted only the verified Gospel server
  on 8766, detached as before. Default server port now matches documented 8766.
- The same cached browser recovered 11 root families and 3 Love subcategories
  with the versioned URLs. The live server also passed the three-subcategory
  click and header checks. New regression: `check_gospel_cache.cjs`.
- Fresh-entry URL: <http://localhost:8766/?refresh=three-tier-20261120>.
  Existing tabs must navigate/reload to replace already-executing scripts.
  No teaching data, counts or visual design changed; data/hierarchy checks
  and whitespace validation remain green. No external requests or model calls.

### 2026-11-24 — taxonomy decision draft (not adopted or published)

- Scope: review existing v2 teachings directly, starting with compassion;
  no new multi-categorization. Leave live data and codebook intact pending
  approval per `teaching-taxonomy-brief.md`.
- Proposed organizing rule: one home per teaching, chosen by what the hearer
  is asked to do. Distinguish goodwill/mercy, practical help, welcome and
  protection. Track source corrections separately from regrouping.
- Review artifact: `taxonomy/conduct-proposal.md`; all 101 conduct codes in
  `taxonomy/conduct-proposal.json`. Four proposed exits have 12 current
  associations. Love preview: 27 codes, 89 associations, 59 distinct
  passages; these are *not* recoded totals or a change to the live 78.
- Next decision: review the four boundaries against the five example passages
  before applying any moves. Preserve the separate evidence-correction queue.

### 2026-11-24 — conduct taxonomy v3 adopted (live)

- **The request:** the user found the proposal better but still unclean,
  especially in the compassion space, and said "get to work". The work
  stays single-home; multi-categorization is not yet adopted.
- **The rule:** one home per teaching, chosen by the act asked of the
  hearer. An ordered 10-question key settles overlaps. Love & compassion has
  five categories: goodwill, compassion, giving, welcome and protection.
  Mercy is defined as leniency and moved to Forgiveness & peace. The
  Samaritan's "mercy" (relief of suffering) stays coded as compassion.
- **Where it differs from the proposal:** compassion and material giving
  are split. Prayer for persecutors moves to enemy-love, and its duplicate
  love-enemies item on Luke 23:34 is removed. Money teachings stay in
  conduct. A new Hypocrisy & religious rules family takes Sabbath rule
  priority, Corban, weightier matters and heavy burdens.
- **Data changes:**
  - realm moves into conduct: prayer for persecutors; "blasphemies" read as
    slander; faithfulness; celibacy; not blaming sufferers;
  - realm moves into God & faith: wisdom vindicated; interpret this time;
  - new teachings: do good to haters; do not keep children from Jesus; do
    not mistreat dependents;
  - 14 passage edits, including removing exploitation from the three temple
    scenes and removing three double counts.

  Associations went from 1,036 to 1,031; conduct is 107 teachings and 295
  associations.
- **Records and checks:** `taxonomy/conduct-taxonomy.md` and
  `gospel-coding/taxonomy-v3-2026-11-24.json`. Checks were updated for the
  new tree (`check_gospel_hierarchy.py`, `check_gospel_metrics.js`,
  `check_gospel_browser.cjs`), and `check_gospel_taxonomy.py` was added.
  All of them pass. The pre-change backup is in `pre-taxonomy-v3-20261124/`.
- **Search fix:** category descriptions keep no cross-references ("X is
  under Y"), because search reads them and returned greed teachings for
  "love & compassion".
- **Scope:** no API calls or delegated analysis; this was a single
  reviewer's reading. Open calls are recorded in the manifest.

### 2026-11-24 — Claude/Gemini reader-first comparison (review only)

- Compared Claude's live v3, Gemini's backup-based proposal (preserved in
  `taxonomy/reviews/gemini-conduct-assessment.md`), the earlier Codex draft,
  and the cited WEB evidence. No restoration, rebuild or recoding.
- Recommendation, **not adopted**: four Love shelves; bring material aid and
  visits together, preserve safeguarding with a route from Justice, and give
  a teaching a primary counted home plus explicit “See also” routes.
  General mercy vs. sparing and the three kinds of feeding evidence require
  separate evidence decisions, not changes to treemap arithmetic.
- Full reader directory validated: 107 primary homes, 295 observations from
  140 passages. Recommendation and reader test: `taxonomy/reader-review.md`.
  Recheck with `python3 external-data/scripts/preview_reader_map.py --check`.

### 2026-11-26 — reader taxonomy published

- User authorized implementation. Verified backup of the previous release
  at `external-data/derived-untracked/gospel-explorer/pre-reader-20261126.mshmXY/`.
- Published nine conduct families and four Love shelves. Count canonical
  passage–teaching pairs once; offer 25 secondary routes outside the map,
  rankings and CSV, optionally focusing on a passage. Keep book/mode filters.
- Measured navigation-only and evidence changes separately. Four new specific
  codes; three source associations removed, three added, four recoded. Conduct:
  111 codes / 295 pairs / 138 passages; Love: 32 / 83 / 50. Seven feeding
  items retained with three evidence contexts. No new realm moves, paid API
  calls, delegated interpretation, re-extraction or changes to Gospel text.
- [Release and exact change ledger](taxonomy/reader-release.md). Source,
  hierarchy, metrics, browser and cached-upgrade checks exercise the live build.
