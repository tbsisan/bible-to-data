# V2 coding: method, review scope, and limitations

**Current, 2026-11-26:** see the [reader release](../taxonomy/reader-release.md)
for today's primary homes, secondary routes, 10 reviewed item changes, and
passage-specific reading notes. Previous audit results below are historical.

## What was done

The resumed assistant directly read the existing WEB text for Matthew 5–28,
Mark, Luke, and John, and wrote passage-level coding with exact citations.
Matthew 1–4 was retained from the earlier handoff's Claude Fable 5.2 coding
and subsequently read against the source by Codex. This was sequential work,
not two independent coders or human review. No OpenRouter/model API calls
or delegated passage analysis were used in the resumed v2 work.

All 401 contiguous pericopes cover all 3,779 source positions once: Matthew
133, Mark 81, Luke 118, John 69. The segmentation is a coding choice, not a
canonical inventory of pericopes. V1 boundaries were visible as hints; its
model-produced teaching classifications were not reused as the v2 analysis.

After the November 17 unbundling audit, the codebook has 288 defined teaching
codes, 287 used. The unused anticipated
`withdraw-to-pray` code remains defined rather than infer a normative teaching
from every prayer narrative. There are 101 used conduct codes in 13 broad
families and 186 God/faith codes in 14 doctrine/devotion families. Seventy-two
qualities were defined, 71 used; 102 topics and 40 themes are used.

## Atomic instruction audit — 2026-11-17

The user's adultery example exposed a coding error: explicit individual
prohibitions were hidden under commandments and inner-defilement bundles.
Full verse coverage and valid references did not establish teaching recall.
Source-reviewed corrections to **42 pericopes** are recorded statement by
statement in `unbundling-2026-11-17.json`. They split named commandments,
condemned wrongdoings, acts of care, giving/lending, anger/insults, truth/oaths,
justice/mercy/faith, prayer requests/conditions, civil/divine dues and the
discipleship/baptism/teaching commission.

General principles remain when actually taught in their own right, but must
not substitute for named items or generate unmentioned children. Genuinely
joint conditions must not become unsupported independent promises.

**User counting decision:** divorce/remarriage applications do not contribute
to the adultery code. This is an analytical boundary, not a claim about the
meaning of the source wording, which remains intact under `no-divorce`.

- Adultery: **6 pericopes** — Matthew 5:27–30, 15:1–20, 19:16–26;
  Mark 7:1–23, 10:17–27; Luke 18:18–27. Four command passages plus two
  condemned vice lists. Marked-parallel grouping yields 3 associations while
  retaining all six source accounts.
- Lust: **2 pericopes**, Matthew 5:27–30 and Mark 7:1–23.
- Divorce/remarriage restrictions: **4 pericopes**, unchanged.

Metaphorical adulterous generations, the rejected Pharisee's self-description
and John 8's accusation are not automatically endorsed adultery prohibitions.
Adultery and generic sexual wrongdoing also have separate vice codes, rather
than being silently classified as lust. Other qualities were not exhaustively
re-audited here. Specific positive/negative regressions protect the reviewed
assignments, evidence, exclusions and actual UI counts. This targeted audit
does not prove global semantic completeness or independent agreement.

## Conduct taxonomy v3 — 2026-11-24

The conduct teachings were regrouped into 9 families and 26 categories by one
rule: each teaching has one home, chosen by the act asked of the hearer.
The compassion space was redefined: love (goodwill), compassion (response to
suffering), giving (material help), welcome (admission) and protection (not
preying on the weaker). Mercy, meaning sparing and pardoning, moved under
Forgiveness & peace. Seven teachings changed realm, three bundled teachings
were split, and 14 passage items were corrected (net −5 associations: 1,036 →
1,031). Every change and reason is in `taxonomy-v3-2026-11-24.json`;
definitions are in `../taxonomy/conduct-taxonomy.md`. This was a single
reviewer's direct reading, not independent agreement. The Nov 20 navigation
note below describes the superseded three-branch tree.

## Interpretive safeguards

Navigation update, 2026-11-20: Love & compassion now contains Love, mercy &
practical care; Welcoming outsiders; and Protecting the vulnerable. This is
a display tree in `teaching-hierarchy.json`, not a new semantic extraction or
consolidation. All original code definitions, groups and passage assignments
were verified unchanged against the pre-change snapshot. The 27 original
groups produce 25 top-level navigation families (11 conduct, 14 God/faith).
Atomic counts and evidence remain the basis of every rollup.

- A parent groups related teachings without declaring them interchangeable.
  No counts were reduced to meet a cap. Rare codes remain available.
- Gentleness vs peacemaking; purity vs seeking righteousness; compassion vs
  mercy; binding/loosing vs Jesus' identity; sanctification vs knowing God;
  ransom vs life laid down; enduring law vs fulfilling law; and old/new
  treasury vs new wine remain distinct.
- Conduct vs God/faith follows the handoff's realm test. Deeds-not-words and
  doing God's will can both apply without conflating their claims. Stewardship
  and final accountability likewise have separate codes. Worry grounded in
  divine provision, cross-bearing, and readiness remain devotion.
- Narrative moral coding requires an evaluative marker, not merely a good
  outcome or a healing. The Matthew leper's unpraised request was not retained
  as a faith teaching, matching the conservative treatment of Mark and Luke;
  Mark's explicitly stated compassion remains distinctive.
- Gospel-specific conditions remain in statements: Matthew's divorce
  exception is not silently read into Mark or Luke. John 6 retains flesh/blood
  language without settling sacramental interpretation. Luke's kingdom
  within/among language is not forced into one disputed reading.
- Arrest-scene sword refusal is not labeled an unrestricted rule about every
  possible use of force. Luke 22's preparation instructions preserve their
  difficult setting, rather than become a blanket command to arm oneself.
- Empty verse positions and textual notes are retained from this edition.
  Gospel claims, speaker claims, and coding statements should be read beside
  that evidence, not treated as the coder's doctrinal endorsement.

## Consolidation/consistency pass actually performed

All inline definitions were folded into the central codebook. Code usage and
parallel differences were examined. A John 9 topic incorrectly naming Jesus'
family was corrected to family (the healed man's parents). John-forerunner
citations were added where Matthew/Luke explicitly apply Isaiah. Distinctions
that would otherwise hide inside older codes received their own codes.

The parallel report is deliberately not an instruction to make accounts match.
Matthew's centurion/outsider praise, Mark's leper compassion, Luke's ethical
instructions to soldiers, and John-specific doctrine have textual reasons to
differ. Textual differences remain; not every apparent discrepancy has been
independently adjudicated.

## Known limits and next review

This is an improved, source-grounded **interpretive draft**, not a validated
reference taxonomy. There is no independent semantic audit, human adjudication,
measured precision/recall, or claim that every supportable teaching was found.
Some families remain broad, codes can overlap, topics sometimes cite their
whole pericope, and direct/figure/narrative decisions can be contestable.
Cross-Gospel consistency is not fully established by using one codebook.

Parallel keys are approximate and incomplete, especially for sayings split
across sermon/discourse boundaries. Some keys encompass different amounts of
material in different Gospels. Optional grouping is exploratory, not a
harmonized unique-event/saying count. Do not compare its result as though it
were a reviewed synopsis. Evidence still includes all accounts.

The clearest next step is a user-led evidence review of conduct teachings and
qualities: record accepted/rejected/edited statements, reasons, and codebook
changes before expansion to another translation or Biblical book. Better
parallel alignment and an independently coded sample would provide evidence
of reliability that structural/source tests cannot.
