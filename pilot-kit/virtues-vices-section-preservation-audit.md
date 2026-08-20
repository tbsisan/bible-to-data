# Virtues and Vices Section Preservation Audit

**Status:** Review artifact only. This file is not imported into model prompts.
The active instructions live in `pilot-kit/extraction-prompt.md`.

## Recovered pre-consolidation section

The following is the exact richer bulleted section formerly stored in
`schema-v3.md`:

> ## Virtues and Vices
>
> `virtues` and `vices` record the moral qualities, dispositions, or enduring
> orientations that the target passage positively or negatively evaluates. They
> answer a different question from `topics` (what the passage is about) and
> `teachings` (a short lesson on how to act or think. It is self-contained
> actionable guidance, or nuggets of wisdom).
>
> - Extract virtues and vices before extracting teachings. Within each trait,
>   write fields in this order: passage-specific formulation, `applies_to` when
>   supported, `sense`, `notes` when useful, reusable `virtue` or `vice` label,
>   optional `contrasted_with`, `evidence`, and `confidence`.
> - Require support from `Source text`; context may clarify an evaluation but may
>   not become a separate virtue or vice of the target passage.
> - Use `passage_virtue` or `passage_vice` and `sense` to disambiguate a broad
>   reusable label. For example, do not leave the intended kind, bearer, or sense
>   of a label such as `Wisdom` or `Purity` implicit when the passage qualifies it.
> - `applies_to` identifies the person, group, conduct, disposition, institution,
>   or abstract subject that bears the trait. Do not invent a bearer when the
>   passage leaves it unclear.
> - Record one quality per entry. Split `Peace and purity` into separate `Peace`
>   and `Purity` entries when the passage supports both.
> - Do not infer divine approval or disapproval merely because a character has a
>   trait. The passage must commend, condemn, command, warn against, contrast, or
>   otherwise evaluate it.
> - A bare label such as `Holiness`, `Pride`, or `Peace and purity` is a virtue or
>   vice extraction, not a self-contained teaching.
> - A virtue or vice may inform a teaching only after transformation into a
>   complete passage-supported claim or instruction, such as `Pursue holiness.` or
>   `Reject pride.` Do not create such a teaching automatically merely to repeat
>   every virtue or vice.
> - No `teachings[].teaching` value may exactly repeat a virtue/vice label or only
>   join several extracted virtue/vice labels with punctuation or conjunctions.
> - Use `contrasted_with` only when the target passage directly marks a contrast
>   or establishes one through its structure. Each contrast records a label,
>   polarity, basis, and evidence. A counterpart need not itself be a virtue or
>   vice; it may be a positively or negatively framed alternative such as a false
>   form of the same claimed quality.
> - Do not manufacture a semantic antonym merely to fill `contrasted_with`.
>   Place an inferred clarification such as an unstated opposite in `sense` or
>   `notes`, and leave `contrasted_with` empty or omitted.

## Preservation check

| Recovered requirement | Current location | Result |
|---|---|---|
| Virtues/vices are evaluated qualities distinct from topics and teachings | `### Virtues and vices` | Preserved |
| Extract traits before teachings and use the specified field order | `### Extraction sequence` and the numbered construction steps under `### Virtues and vices` | Preserved and expanded |
| Extract traits only from Source text; context may only clarify | `### Evidence boundaries and supplied context` and `### Virtues and vices` | Preserved |
| Disambiguate labels with passage formulation, bearer, and sense | `### Virtues and vices` | Preserved |
| Define supported bearers and do not invent one | Numbered construction step 2 | Preserved |
| One quality per entry; split combined labels | `### Virtues and vices` | Preserved |
| A displayed trait is not automatically approved or condemned | `### Virtues and vices` | Preserved with broader wording |
| Bare traits are not teachings; transformation must be passage-supported | `### Teachings` | Preserved |
| Teachings may not repeat or merely join trait labels | `### Teachings` | Preserved |
| Contrasts require passage support and structured fields | `### Virtues and vices` | Preserved and expanded |
| Do not invent antonyms | `### Virtues and vices` | Preserved |

## Conclusion

No substantive virtue/vice requirement was omitted. Three bullets concerning
the boundary between traits and teachings moved into `### Teachings`, where
they govern the field they constrain. Extraction order moved into the global
sequence. The remaining bullets were retained or expanded in the active
virtue/vice section.
