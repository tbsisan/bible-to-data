# Luke Pilot Review Rubric

Review each pericope/translation record before using it in any cross-version comparison. Mark every criterion **Pass**, **Revise**, or **Block**, with a brief note and reviewer name/date.

| Criterion | Pass means | Block means |
|---|---|---|
| Source and boundary fidelity | Correct version and exact supplied pericope bounds; no unmarked outside material | Text, version, or bounds are missing or wrong |
| Valid schema-v3 JSON | Parses as one object and contains all required fields with correct types | Cannot be reliably parsed or mapped to the schema |
| Summary fidelity | Concise description matches the supplied passage without imported interpretation | Misstates central events or claims |
| Virtue and vice fidelity | Each entry names one supported quality and preserves its passage-specific form, bearer when discernible, contextual sense, evidence, and any genuine contrast | Traits are combined, unevaluated, ambiguous after normalization, assigned to an unsupported bearer, imported only from context, or inferred merely from a character's presence |
| Trait contrast discipline | `contrasted_with` records only explicit or structurally contextual counterparts with evidence; inferred clarification stays in `sense` or `notes` | An unstated antonym is presented as an extracted contrast or a counterpart is mislabeled as a virtue/vice |
| Teaching construction and order | Each passage-specific formulation is a complete supported claim, notes constrain its normalization, and reusable teachings are derived only afterward | Teachings are fabricated, unsupported, or normalized before passage meaning and qualifications are established |
| Teaching standalone test | Detached from the source, record, and neighboring teachings, each sentence still names the referents, objects, conditions, and scope needed to communicate its complete lesson | A fragment, empty grammatical wrapper, unresolved backreference, omitted object, or erased qualifier makes the teaching dependent or overbroad |
| Teaching atomic test | Each reusable teaching expresses one semantic lesson; coordinated actions, objects, or clauses remain together when their sequence, purpose, comparison, condition, contrast, or causal relationship is essential | Independently supported lessons are bundled without a necessary relationship, or one unified lesson is mechanically split at a conjunction, verb, or object |
| Teaching concision test | Each sentence uses the fewest words that preserve its actor, claim, object, scope, conditions, and force, normally no more than six | Avoidable wording obscures comparison, or shortening creates a fragment, vague reference, or broadened lesson |
| Teaching deduplication test | Overlap is retained only for meaningfully different claims | Simple rewordings, grammar changes, or near-synonyms are returned as separate teachings |
| Teaching grammatical force | Imperatives represent genuine instructions or prohibitions; declarative and conditional teachings preserve observations, promises, possibilities, results, warnings, and meaningful modality | Sentence form changes the passage's force, such as turning an observation into a command or possibility into certainty |
| Topic quality and field distinction | Topics are concise, passage-supported, reusable subject labels at a useful granularity; virtues/vices remain evaluated qualities and teachings remain claims or instructions | Topics are speculative, padded, sentence-like, needlessly compound, unusably broad or narrow, or merely duplicate another extraction field |
| Theme synthesis and field distinction | Each theme relates at least two semantically distinct, exactly cited topics or teachings through a passage-supported organizing relationship, adds meaning beyond the summary and its supporting values, and remains limited to the target passage | A theme is a renamed topic, paraphrased teaching, miscellaneous bundle, imported traditional theme, unsupported synthesis, cites values absent from the record, or counts synonymous formulations as separate support elements |
| Confidence calibration | Explicit claims are not understated; debatable inferences are marked medium/low with notes | Confidence disguises a contested inference as certain |
| Context disclosure | `context_used` is empty or accurately records supplied outside context | Outside context is used without disclosure |
| Covenantal setting and scope | `covenantal_setting`, when present, is supported by supplied evidence and passage wording does not silently universalize a contextual command | Unsupported covenant label, or a present-day binding/supersession conclusion presented as single-passage extraction |
| Conveyance classification | Category/subtype fit how the passage teaches | Category materially mischaracterizes the literary form |
| Copyright hygiene | No unnecessary source-text reproduction in output or notes | Output reproduces substantial source text without authorization |

## Pericope-level comparison review

Once all chosen translations for one pericope pass individual review, compare them and answer:

1. Which reusable teachings are genuinely shared?
2. Which differences are merely wording, and which materially alter scope or implication?
3. Which topic labels are semantically equivalent across translations, which
   differences reflect the source text, and which require post-processing
   normalization?
4. Which themes express the same organizing relationship across translations,
   and which are merely model-specific recombinations of topics or teachings?
5. Are confidence and notes calibrated similarly across versions?
6. Does the schema make the divergence legible without adjudicating theology?

## Pilot decision rule

Proceed to a broader pilot only if all records are valid, no source/boundary or copyright item is blocked, and reviewers can explain every material cross-version difference.

Revise the schema or extraction prompt before expansion if either of the following occurs:

- the same reviewer concern recurs across two or more records; or
- a required field cannot be filled consistently without inventing information or hiding interpretive choices.

Record proposed schema changes separately; do not alter the extraction baseline midway through the three-pericope pilot.
