# Cross-Version Comparison Prompt — Luke Pilot

Use this only after individual single-translation schema-v3 records for the same pericope have passed human review. Do not include source text; compare the reviewed JSON records.

```text
Compare the reviewed schema-v3 records below for the same pericope across translations.

Return valid JSON only with these keys:
- `reference`
- `versions_compared`
- `consensus_teachings`
- `consensus_passage_teachings`
- `divergent_teachings` (object keyed by translation)
- `divergent_passage_teachings` (object keyed by translation)
- `topic_consensus`
- `topic_divergence` (object keyed by translation)
- `theme_consensus`
- `theme_divergence` (object keyed by translation)
- `comparison_notes`

Call a teaching consensus only when it is substantively the same across every supplied record. Do not treat minor wording differences as divergence. Call out material differences in scope, explicitness, implied audience, confidence, or topic selection without declaring one translation correct.

Call a theme consensus only when the records express substantively the same
organizing relationship among passage elements. Similar vocabulary alone is
not enough, and differences in supporting topics or teachings should remain
visible in `theme_divergence`.

## Reviewed records
[Paste reviewed JSON records here.]
```
