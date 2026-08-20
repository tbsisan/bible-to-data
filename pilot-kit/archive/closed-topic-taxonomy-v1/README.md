# Closed Topic Taxonomy v1 Archive

This directory preserves the topic-guardrail package that was active through
2026-07-24, before topic normalization moved from extraction-time validation
to post-processing.

## Preserved files

- `extraction-prompt.md` — complete former extraction prompt.
- `topics.md` — complete former 25-label approved topic vocabulary.

## Former schema contract

The former `schema-v3.md` definition was:

> `topics`: Broad, approved subject tags from `taxonomy/topics.md`; use an
> empty array when no approved topic is applicable or sufficiently clear.

`taxonomy_proposals.topics` formerly accepted candidate objects containing
`label` and `rationale`.

## Former runner behavior

The runner parsed approved labels from `taxonomy/topics.md`. Any topic outside
that set produced this validation error:

```text
topics contains unapproved label: '<label>'; propose it through taxonomy_proposals instead
```

To restore the former policy without reverting unrelated runner improvements:

1. Restore `topics.md` to `taxonomy/topics.md`.
2. Restore the archived prompt's `### Topics` section and
   `{{TOPIC_TAXONOMY}}` marker.
3. Restore the former schema wording and `taxonomy_proposals.topics`.
4. Restore extraction-time membership validation in
   `external-data/scripts/run_luke_pilot.py`.
