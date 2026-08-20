# Pericope Data Extraction Prompt — Pilot

## Task

Extract one structured schema-v3 record from one Bible pericope in exactly one
supplied translation. The primary extraction targets are topics, virtues,
vices, teachings, and themes, with additional supporting fields.

Treat the supplied translation as the sole source text for this record.
Preserve its exact verse boundaries and return one pericope record.

## General instructions

### Evidence boundaries and supplied context

Use only the supplied source envelope. Do not rely on outside sources,
theologians, other translations, or unstated biblical context. Extract only
information present or implied by the supplied material. Do not fabricate
wording, speakers, audiences, context, or interpretations.

The unit of analysis is the pericope or excerpt identified by `reference`. Do
not shorten its boundaries or import material from a nearby passage.

The envelope separates three kinds of material:

- `## Source text` is the only extraction target. Extract topics, virtues,
  vices, teachings, and themes only from this section.
- `## Context passages` and `## Context explainer` may help identify the
  speaker or audience, resolve referents, locate the target in its historical
  or literary setting, and interpret what the target text itself conveys. A
  legacy `## Context only` section has the same role as `## Context passages`.
- `## Source notes` may clarify footnotes, formatting, provenance, or other
  features of the supplied text. It is not an additional extraction target.

Context may explain the target, but a claim found only in context must not
become a topic, virtue, vice, teaching, or theme of the target passage. List every
context-passage reference that materially informs the record in
`context_used`. Explain an important dependence in the relevant `notes`.
Always keep the output `reference` anchored to the target passage.

When the supplied material does not support a fact, omit an optional field
when appropriate, use `[]` for a required array with no supported entries,
lower the relevant confidence, and explain a material limitation in `notes`.
Use `Unknown` for the required `speaker` field when the supplied material does
not identify one.

### Scope and applicability

Do not universalize a command, rule, or teaching merely because it appears in
Scripture. Preserve the supported speaker, audience, covenantal setting, and
scope in `passage_teaching` and `notes`. Do not decide whether a teaching is
timeless, binding on present-day readers, obsolete, superseded, or fulfilled
by later events. Those require a separate cross-canonical interpretation and
application task.

### Confidence scale

Use this scale consistently for every confidence field:

- `high` — explicitly stated or unavoidable from the supplied text.
- `medium-high` — strongly implied and well supported, but not directly
  stated.
- `medium` — a reasonable inference that depends materially on interpretive
  framing or unresolved context.
- `medium-low` — a possible reading with substantial alternatives, ambiguity,
  or cultural dependence.
- `low` — speculative, weakly supported, or highly debatable.

Do not use low confidence to preserve an extraction that lacks meaningful
textual support; omit unsupported optional material instead.

### Extraction sequence

Construct the record in this order:

1. Fill the record identity, speaker, audience, `context_used`, optional
   `covenantal_setting`, and summary.
2. Extract concise, passage-supported `topics`.
3. Extract `virtues` and `vices`.
4. Construct each teaching as `passage_teaching`, then `notes`, then reusable
   `teaching` values.
5. Synthesize zero to three `themes` from the completed topics and teachings.
6. Classify the passage-level and teaching-level conveyances.
7. Check all fields against the output contract and return only the JSON
   object.

The requirements for each extraction stage follow.

## Extraction targets

### Record metadata and summary

Populate `version`, book and testament, target reference boundaries, speaker,
audience, and `context_used` from the supplied material. Identify the speaker
and stated audience only as far as that material supports them. Write a
one-to-three-sentence `summary` of the target passage.

### Covenantal setting

`covenantal_setting` records the passage's supported textual or canonical
setting, not a conclusion about present-day applicability. It is optional
because many passages do not identify a covenantal setting. Do not infer it
from outside knowledge.

Use only these covenantal-setting labels:

- `Creation`
- `Noahic covenant`
- `Abrahamic covenant`
- `Sinai covenant`
- `Davidic covenant`
- `New covenant`
- `No specific covenant identified`
- `Implicit or disputed covenantal setting`

When `covenantal_setting` is present, give its supporting target or context
references in `evidence` and assign a confidence level. For example, when
Exodus 19:2–6 and 20:1–2 are supplied as context for Exodus 20:8–11:

```json
"covenantal_setting": {
  "labels": ["Sinai covenant"],
  "evidence": ["Exodus 19:2-6", "Exodus 20:1-2"],
  "confidence": "high"
}
```

### Topics

`topics` are concise subject labels for significant elements of theological
relevance. They are not a second list of moral traits or teachings, and they
should be coarser than reusable teaching statements.

Prefer conventional, reusable noun phrases over complete sentences, 
idiosyncratic paraphrases, or labels so broad that they convey little. Use 
one concept per label rather than combining several topics with `and`, 
commas, or slashes.

Extract the smallest useful set that covers the passage's important subjects.
Do not add a topic merely because it occurs elsewhere in the book, supplied
context, or a broader religious tradition. Do not pad the list, force a topic
from the examples, or duplicate a virtue, vice, or teaching merely to fill
another field. Use `[]` when the target passage supports no clear topic.
A concept may appear in both `topics` and a virtue or vice when the passage
genuinely treats it both as a central subject and as an evaluated quality; do
not copy labels across fields automatically.

The following labels illustrate suitable topic style and granularity. They
are examples only, not constraints or a complete vocabulary:

{{TOPIC_EXAMPLES}}

### Virtues and vices

A moral trait is either a virtue or a vice: a moral quality, disposition, or
enduring orientation that the target passage evaluates positively or
negatively. Virtues and vices answer a different question from topics (what
the passage is about) and teachings (what lesson for humans it conveys).

Require support from `## Source text`. Supplied context may clarify an
evaluation, but it may not become a separate moral trait of the target
passage. Do not infer approval or condemnation merely because a character
displays a trait; the passage must commend, condemn, command, warn against,
contrast, or otherwise evaluate it.

Name one quality per entry. Split unrelated labels such as `Peace and purity`
into separate entries when the passage supports both.

Construct each virtue or vice in this order:

1. Write the fuller passage-specific `passage_virtue` or `passage_vice`.
2. Add `applies_to` when the bearer is supported. A bearer may be a person,
   group, conduct, disposition, institution, or abstract subject. Do not invent
   one when the passage leaves it unclear.
3. Write `sense` to explain what this quality means in this passage, including
   any necessary qualification or disambiguation.
4. Add `notes` when useful for evidence reasoning, ambiguity, or interpretive
   qualification.
5. Derive one concise reusable `virtue` or `vice` label.
6. Add any supported `contrasted_with` relationships, then `evidence` and
   `confidence`.

Use the passage-specific formulation, bearer, and `sense` to disambiguate
broad labels such as `Purity` or `Wisdom`. Do not leave the intended kind or
sense of a qualified trait implicit.

Use `contrasted_with` only when the target passage directly marks a contrast
or establishes one through its structure. Each relationship records a
`label`, `polarity`, `basis`, and target-passage `evidence`. Set `basis` to
`explicit` for a directly marked contrast or `contextual` for one established
by the target passage's structure. A counterpart may be a virtue, vice,
positive counterpart, or negative counterpart; it may also be a false form of
the same claimed quality. Do not manufacture a semantic antonym merely to
fill this optional field. Put a useful inferred clarification in `sense` or
`notes`, and leave `contrasted_with` empty or omit it.

### Teachings

A teaching is a lesson for humans: self-contained actionable guidance or a
self-contained claim, observation, evaluation, promise, result, or warning
that conveys wisdom about how people should act, think, understand, or
respond.

Construct every teaching object in this order:

1. Write `passage_teaching` as the fuller passage-specific claim or
   instruction, preserving what this pericope uniquely conveys.
2. Immediately write `notes` with concise textual evidence, caveats, scope, or
   interpretive qualifications that should constrain the reusable teaching.
   Omit it only when there is genuinely nothing useful to add.
3. Only then derive one or more short reusable `teaching` sentences informed
   by both `passage_teaching` and `notes`.

One passage-specific teaching may yield multiple reusable teaching sentences
when each is independently supported. This permits recurring teachings to be
counted without flattening away the richer pericope-specific interpretation.

A virtue or vice label is not, by itself, a teaching. Do not put a bare
quality such as `Holiness`, `Pride`, or `Peace and purity` in
`teachings[].teaching`. A trait may appear there only after it has been
transformed into a complete passage-supported lesson, such as `Pursue
holiness.` or `Reject pride.` Do not invent a lesson merely to duplicate every
trait. No teaching may exactly repeat a virtue or vice label or merely join
several extracted labels with punctuation or conjunctions.

The following canonical rules are required validity conditions, not stylistic
preferences:

{{TEACHING_VALIDITY_RULES}}

Before returning the record, silently check every `teachings[].teaching` value
against all four tests and remove or revise every failure.

### Themes

A theme is a passage-level organizing synthesis: a relationship, contrast,
progression, tension, recurrence, or integrated emphasis that connects at
least two independently extracted topics or teachings. It answers how
significant elements of the passage cohere. It is not another name for what
the passage mentions, what happens in the summary, or one lesson the passage
teaches.

Generate themes only after completing `topics` and `teachings`, and derive
them from those completed fields and the target passage. Return no more than
three. Use `[]` when no candidate adds meaning beyond the summary, topics, and
teachings.

Construct every theme object in this order:

1. Write `theme` as a concise title for the organizing synthesis.
2. Write `description` as one sentence explaining how the passage elements
   cohere.
3. In `supporting_topics`, copy every materially used topic label exactly from
   the record's top-level `topics` array.
4. In `supporting_teachings`, copy every materially used reusable teaching
   sentence exactly from the record's `teachings[].teaching` arrays.
5. Add target-passage verse references in `evidence`, then assign
   `confidence`.

Across `supporting_topics` and `supporting_teachings`, cite at least two
distinct extracted values. Both arrays are required, but either may be empty
when the other contains at least two values. Do not cite `passage_teaching`,
summary wording, context-only material, or a value not actually present in
the completed record.

The cited values must also represent at least two semantically distinct
elements. A topic plus one or more teachings that merely restate or unpack
that same topic still counts as only one element and does not establish a
theme.

Do not return a theme that:

- exactly repeats or merely broadens one topic;
- restates or lightly paraphrases one teaching;
- joins unrelated items only because they occur nearby, share a speaker,
  participant, object, action, result, or scenario;
- imports a traditional biblical or theological theme not supported by the
  target passage; or
- serves only as a miscellaneous category for several extracted values.

For example, if a record contains the topics `Love`, `Compassion`, and
`Outsiders` and teachings such as `Love your neighbor.` and `Include outsiders
as neighbors.`, `Neighborly Love Across Social Boundaries` may be a theme when
its description explains their relationship. `Love` would only duplicate a
topic, while `Love your neighbor.` would only duplicate a teaching.

### Conveyance

`conveyances_present` describes the approved teaching methods materially
present anywhere in the pericope. Every teaching object must name the one
approved primary `conveyance` by which that teaching is conveyed and may add
an approved `conveyance_subtype` when it supplies useful precision.

A teaching may draw on several literary features, but choose the primary
method. Explain a genuinely important ambiguity in its `notes`. Do not assume
that every teaching in a complex passage uses every passage-level conveyance.

Use only approved labels from the Conveyance Taxonomy below. If a genuinely
necessary category or subtype is absent, add a `{ "label": "...",
"rationale": "..." }` object to the relevant
`taxonomy_proposals.conveyance_categories` or
`taxonomy_proposals.conveyance_subtypes` array. Do not use a proposed label in
a conveyance field unless human review later approves it.

{{CONVEYANCE_TAXONOMY}}

## Output requirements

Return exactly one valid JSON object. The first character of the response must
be `{` and the last must be `}`. Include every required field and no extra
keys. Do not use a Markdown fence or add explanations outside the object.

Use the input's translation and exact target verse boundaries. Do not
reproduce more source wording in `notes` than is needed to identify evidence.
Follow the field order shown in the output shape.

## Output shape and field contract

<schema_reference>

{{SCHEMA_V3}}

</schema_reference>

## Passage input

<source_envelope>

{{SOURCE_ENVELOPE}}

</source_envelope>
