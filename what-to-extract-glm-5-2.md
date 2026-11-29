# Extraction Fields Response — glm-5.2

Source: review of `what-to-extract-hy3-preview.md` against `schema-v3.md`, `brief.md`, and `HANDOFF.md`
Model: openrouter/z-ai/glm-5.2

---

## Principles I'd apply

1. **Text-anchored beats interpretive.** A field a second extractor would produce identically is worth 10× a field that's "interesting interpretation." The brief explicitly warns the schema can smuggle in assumptions.
2. **Aggregation is the point.** If it can't be counted/distributed/compared across books, it's decoration. Free-text fields rarely earn their keep.
3. **Distinguish extract vs compute.** Some of hy3's "quantitative" fields (translation_difference_score, thematic_density) should be *computed downstream* from the v3 consensus layer, not asked of the LLM. Asking the model to score them injects noise.
4. **Beware modern-concern lenses.** `controversy_flags` and `sexual_content_flags` encode today's culture-war map. That's the exact bias the project is trying to counteract. Extract neutrally; compute controversy downstream against whatever comparison set you choose.

## Tier A — add these, high value / low interpretive load

- **`literary_form`** (distinct from `conveyance`) — Parable, Genealogy, Legal code, Oracle, Wisdom saying, Narrative, Epistle section, Apocalyptic vision, Hymn/Psalm, Genealogy. Conveyance = *how the teaching is delivered*; literary form = *what kind of unit it is*. Both aggregate well and they're not the same axis.
- **`intertextuality`** — explicit OT quotes/allusions in NT (with source ref where identifiable). Text-anchored, huge for "what does the Bible emphasize," and central to claim-auditing (how the NT reuses the OT).
- **`primary_actor`** / **`agency`** — God / Israel / individual / Jesus / human agent / enemy / nature. Aggregates to "is the Bible mostly about God's action or human action?" — a genuinely illuminating distribution.
- **`teaching_valence`** — promise/blessing, warning/judgment, instruction/command, observation/wisdom, lament. Crosses conveyance but captures *register*. "How much of the Bible is threat vs promise vs instruction?" is a top-tier claim-audit question.
- **`characters_mentioned`** + **`locations_mentioned`** — text-anchored lists; enable movement maps, character co-occurrence, geographic emphasis.
- **`key_terms`** (ideally with original-language lemma where feasible) — "righteousness," "kingdom," "covenant," "grace," "fear the LORD." Frequency distribution across books *is* the "what does it emphasize" question, answered textually rather than interpretively.

## Tier B — valuable but needs a controlled vocabulary to be worth it

- **`topics`** (yes, reactivate) — but coarse, controlled vocab: Love, Justice, Wealth/Poverty, Sexuality, Violence, Idolatry, Covenant, Worship, Wisdom, Suffering, etc. You need this layer because `teaching` labels are too fine-grained to give clean distribution charts. Could be *derived* from teaching labels post-hoc rather than extracted fresh.
- **`cultural_context`** — as **structured tags**, not free text: `honor_shame`, `patron_client`, `purity`, `kinship`, `agrarian`, `monarchy`, `exile`, `roman_occupation`, `temple_cult`. Tags aggregate; free text doesn't.
- **`economic_indicators`** — strong claim-audit lever (wealth/poverty frequency vs modern rhetoric). Controlled: wealth, poverty, debt, labor, trade, land, charity.
- **`violence_level`** — controlled: none, verbal, physical, systemic, divine-judgment, warfare. Audits the "Bible is violent" claim quantitatively.
- **`emotional_tone`** — controlled multi-label: rejoicing, lament, anger, fear, judgment, mercy, hope. Useful distribution data, accept some interpretation noise.

## My own additions not in hy3

- **`imperative_count` / `indicative_count`** — computable, text-anchored. "How much of the Bible is commands vs statements?" is a great claim-audit question and shouldn't be left to LLM judgment.
- **`divine_speech_proportion`** or a `speaker_is_divine` boolean — already half-implied by `speaker`; finish it for clean aggregation.

## Rejects (with reasons)

- **`ethical_reasoning_type`** (deontological/virtue/consequentialist) — anachronistic modern philosophy imposed on ancient text; low inter-extractor agreement.
- **`narrative_arc`** (setup/tension/resolution) — too interpretive, near-zero aggregation value.
- **`metaphors_symbols`** — inconsistent to extract; better as a free-text `notes` sub-entry.
- **`controversy_flags`**, **`sexual_content_flags`** — modern-concern bias baked into the schema (see principle 4).
- **`cross_reference_suggestions`**, **`translation_difference_score`**, **`thematic_density`**, **`word_count_original_language`** — compute downstream, don't extract.
- **`time_period`** — derivable from book; near-zero marginal value.
- **`divine_attributes_mentioned`**, **`human_responsibility`**, **`gender_dynamics`** — overlap with teachings or with `topics`/`economic_indicators`; adding them fragments the data. Let `topics` cover gender, and let divine-attributes be a tag set under topics if needed.

## Suggested pilot ordering

1. Tier A (literary_form, intertextuality, primary_actor, teaching_valence, characters/locations, key_terms) — all high-signal, mostly text-anchored.
2. `topics` (controlled) + `cultural_context` (structured tags) — unlocks the distribution charts the project exists to produce.
3. `economic_indicators`, `violence_level`, `emotional_tone` — claim-audit levers, only after the controlled vocabs are pinned down.
