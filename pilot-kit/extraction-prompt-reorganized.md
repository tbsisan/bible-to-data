# Pericope Data Extraction Prompt — Pilot

## Task

Extract one structured pericope record from exactly one supplied Bible
translation. Use the source input envelope and schema v3 supplied below.

This is a single-translation extraction. Treat the supplied translation as the
sole source text for the record, preserve its exact verse boundaries, and
return one pericope record.

## Source and scope limits

Use only the supplied input envelope. Do not rely on outside sources,
theologians, or other translations. Extract only information that is present
or implied by the supplied wording. Do not fabricate wording, speakers,
audiences, context, or interpretations.

The unit of analysis is the pericope or excerpt stated in the input. Do not
shorten its boundaries or import material from a nearby passage.

The envelope may include `## Context passages` and `## Context explainer`
sections. A legacy `## Context only` section has the same role as `## Context
passages`. Use this material only to:

- understand the target text;
- identify its speaker or audience;
- resolve referents; and
- recognize relevant historical or literary circumstances.

Extract topics, virtues, vices, and teachings only from `## Source text`. Do
not extract a claim merely because it appears in a context passage or
explainer. List every context-passage reference that materially informs the
record in `context_used`, and explain any important dependence in `notes`.

When the supplied material does not support a fact, use the schema's
uncertainty mechanisms: omit an optional field when appropriate, use `[]`,
assign `low` confidence, and explain the limitation in `notes`. Use `Unknown`
for the required `speaker` field when the supplied text does not identify one.

Do not universalize a command, rule, or teaching merely because it appears in
Scripture. Preserve the speaker, stated audience, and supported covenantal
setting in the passage-specific formulation and notes. Use
`covenantal_setting` only when the supplied text or context supports one of its
controlled labels. Do not decide whether a teaching is timeless, applies to
present-day readers, has been superseded, or has been fulfilled by later
events. Those questions require a separate cross-canonical interpretation and
application task.

## Extraction sequence

Complete the moral and teaching portions of the record in this order:

1. Assign broad `topics`.
2. Extract `virtues` and `vices`.
3. For each teaching object, write `passage_teaching`.
4. Immediately after `passage_teaching`, write `notes`.
5. Only then derive the reusable `teaching` values.
6. Classify the passage's and each teaching's conveyance.

The instructions for each stage follow.

## Topics

Use `topics` as broad subject tags, not as a second list of teachings. Assign
only labels from the supplied Topic Taxonomy. If no approved topic fits, leave
it out of `topics` and add a `{ "label": "...", "rationale": "..." }` object
to `taxonomy_proposals.topics`. Do not silently treat a proposal as an approved
topic.

## Virtues and vices

In this prompt, a **moral trait** means either a virtue or a vice: a moral
quality, disposition, or enduring orientation that the target passage
evaluates positively or negatively. A virtue is positively evaluated; a vice
is negatively evaluated.

Extract each supported moral trait into the appropriate `virtues` or `vices`
array. Name one trait per entry, and split combined labels into separate
entries. Do not infer that a trait is approved or condemned merely because a
character displays it.

Construct each trait entry in this order:

1. Write the passage-specific `passage_virtue` or `passage_vice` formulation.
2. Add `applies_to` when the bearer is supported.
3. Write `sense` to clarify what the trait means in this passage.
4. Add `notes` when useful.
5. Derive the reusable `virtue` or `vice` label.
6. Add supported `contrasted_with` relations, `evidence`, and `confidence`.

Use the passage-specific formulation, bearer, and `sense` to disambiguate broad
labels such as `Purity` or `Wisdom`. Do not leave the intended kind of a
qualified trait implicit.

Use `contrasted_with` only when a contrast is directly marked in `## Source
text` or established by the target passage's structure. Set its `basis` to
`explicit` or `contextual` as appropriate. The counterpart may be a virtue,
vice, positive counterpart, or negative counterpart. Do not invent a semantic
antonym merely to fill this optional field; put a useful inferred clarification
in `sense` or `notes` instead.

## Teachings

A teaching is a lesson for humans. For each teaching object, first write
`passage_teaching` as a complete, passage-specific claim or instruction. Then
write `notes` containing concise textual evidence, caveats, or interpretive
qualifications that should constrain the reusable teaching. Omit `notes` only
when there is genuinely nothing useful to add.

Only after writing both fields should you derive `teaching` as one or more
short, reusable, self-contained lessons, claims, or instructions informed by
`passage_teaching` and `notes`.

A virtue or vice label is not, by itself, a teaching. Do not put a bare quality
such as `Holiness`, `Pride`, or a combined list such as `Peace and purity` in
`teachings[].teaching`. A moral trait may appear there only after it has been
transformed into a complete passage-supported lesson, such as `Pursue
holiness.` or `Reject pride.` Do not invent a lesson merely to duplicate every
virtue or vice. No teaching may exactly repeat a `virtue` or `vice` label or
merely join several such labels together.

The following canonical rules are required validity conditions, not stylistic
preferences:

{{TEACHING_VALIDITY_RULES}}

Before returning the record, silently check every `teachings[].teaching` value
against all four tests and remove or revise every failure.

Extract teachings conservatively. A teaching may be implicit. Assign
`medium-high` confidence when it is strongly implied and well supported,
`medium` when it depends materially on interpretation, `medium-low` when
substantial alternatives remain, and `low` only for speculative or weakly
supported readings.

## Conveyance

Set `conveyances_present` to the approved Conveyance Taxonomy categories
materially present in the whole pericope. Give every teaching its own primary
approved `conveyance` and optional `conveyance_subtype`. A teaching may have
several literary supports, but choose the primary method by which it is
conveyed and explain an important ambiguity in `notes`.

If a new category or subtype is genuinely needed, add a `{ "label": "...",
"rationale": "..." }` object to the matching `taxonomy_proposals` array. Do
not use the proposed label in a conveyance field unless and until it is
approved.

## Output requirements

Return only one valid JSON object. The first character of the response must be
`{` and the last must be `}`. The object must conform to schema v3, include
every required field, and contain no Markdown fence, explanation, source
quotation, or extra keys. Use the input's translation and exact verse
boundaries. Do not reproduce more source wording in `notes` than is needed to
identify the evidence.

{{SCHEMA_V3}}

{{TOPIC_TAXONOMY}}

{{CONVEYANCE_TAXONOMY}}

{{SOURCE_ENVELOPE}}
