# Extraction Fields Response — Big Pickle

Source: opencode agent (big-pickle through OpenCode Zen)
Date: 2026-06-26

---

## Analytical framing

Every suggested field below is evaluated against two core use cases from the project brief:

1. **Emphasis analysis** — "What does the Bible actually spend its time emphasizing?"
2. **Claim-auditing** — "Does modern Christian rhetoric match the text's actual distribution?"

Fields that don't serve at least one of those are cut.

---

## Phase 1 — Pilot-ready (add to v3 schema now)

These are relatively objective to extract and directly serve emphasis analysis.

| Field | Type | Description |
|-------|------|-------------|
| `literary_genre` | string (controlled) | Law, Narrative, Poetry, Prophecy, Wisdom, Gospel, Epistle, Apocalyptic, Parable, Genealogy |
| `audience_implied` | string array | Israelites, Judah, Gentiles, Christians, church leaders, women, slaves, foreigners, "all", unclear |
| `emotional_tone` | string array (1-3) | Lament, Rejoicing, Anger, Love, Fear, Judgment, Mercy, Hope, Urgency, Peace, Contention |
| `conditionality` | string | `conditional` (if X then Y), `unconditional` (do X regardless), `mixed`, `not_applicable` |
| `prescriptive_vs_descriptive` | string | `prescriptive` (command to do/be), `descriptive` (what happened / what is), `both`, `neither` |
| `temporal_orientation` | string array | `past` (remember/recount), `present` (live this way now), `future` (warning/promise), `eternal` (timeless) |

### Rationale for each

- **`literary_genre`** — Essential grouping layer. Comparing a prophetic oracle's "teaching density" to an epistle's is apples/oranges without genre filtering.
- **`audience_implied`** — Many modern proof-texts ignore *who* the original recipient was. This directly enables claim-auditing (e.g., "women should be silent" addressed to a chaotic Corinthian church vs. universally).
- **`emotional_tone`** — Underrated signal for emphasis. A book heavy on Lament vs. Rejoicing tells us something about its purpose.
- **`conditionality`** — Cherry-pickers love quoting conditional promises as unconditional guarantees. Tracking this defangs that move.
- **`prescriptive_vs_descriptive`** — A major source of bad interpretation: reading a descriptive narrative as a prescriptive command, or vice versa. This field makes the distinction explicit and searchable.
- **`temporal_orientation`** — Maps the Bible's emphasis across time horizons. Apocalyptic literature skews future; wisdom literature skews present; Deuteronomy skews past.

---

## Phase 2 — Claim-auditing layer

These directly fuel the "compare modern rhetoric to textual distribution" use case. They require careful taxonomy design before extraction.

| Field | Type | Description |
|-------|------|-------------|
| `controversy_flags` | string array (controlled) | Sexuality, abortion, violence, wealth/poverty, gender_roles, race/ethnicity, politics/state, divine_judgment, hell, salvation_exclusivity, creation, marriage_divorce |
| `economic_indicators` | string array | Poverty, wealth, debt, charity/almsgiving, labor, trade/slavery, taxes, property, inheritance, Sabbath/debt_release |
| `divine_attributes_mentioned` | string array | Love, justice, wrath, mercy, sovereignty, hiddenness, faithfulness, jealousy, patience, omnipotence, omniscience, impassibility |
| `human_responsibility` | string array (short labels) | Believe, obey, love God, love neighbor, repent, give, forgive, proclaim, endure, be holy, fear God |
| `violence_level` | string | `none`, `verbal` (threat/curse), `physical` (harm/killing described), `structural` (systemic oppression), `divine_judgment` (God as agent), `war` (large-scale conflict) |
| `sexual_content_flags` | string array | Marriage, adultery, lust, homosexuality, prostitution, celibacy, purity, divorce, rape/assault, incest |

### Rationale

These are the fields that let you *actually run the analysis* the project exists for. Someone claims "the Bible is mostly about sexuality" — you filter on `sexual_content_flags` and show the actual distribution. Someone claims "the Bible glorifies violence" — you show `violence_level` distribution across genres and testaments.

---

## Phase 3 — Literary & theological depth

Deeper signals that enrich analysis but require more careful extraction and may have lower inter-rater reliability.

| Field | Type | Description |
|-------|------|-------------|
| `intertextuality_references` | string array | Book:Chapter:Verse references to other scripture (e.g., Matthew quoting Hosea) |
| `rhetorical_device` | string array | Rhetorical question, hyperbole, irony, direct command, analogy, legal formula, doxology, aphorism, chiasm, inclusio |
| `covenant_theme` | string array | Noahic, Abrahamic, Mosaic, Davidic, New Covenant, unclear |
| `text_claims_about_itself` | string array | Direct divine speech, prophetic vision, human report, proverb/wisdom, song/psalm, legal statute, historical record |
| `contrast_structure` | bool + string | Whether passage sets up an explicit X-vs-Y contrast, and what the poles are (e.g., `old law vs new covenant`, `wise vs foolish`, `Israel vs nations`, `faith vs works`) |
| `characters_mentioned` | string array (proper names) | Named individuals in the passage |
| `social_status_touched` | string array | Outcasts, elites, foreigners/aliens, poor, sick/disabled, prisoners, widows/orphans, children, elders, slaves, women, priests/levites, tax collectors, sinners |

### Rationale

Phase 3 is where the analysis gets *interesting* rather than just *correct*. `intertextuality_references` lets you trace how the NT repurposes OT texts. `rhetorical_device` helps distinguish "the Bible commands X" from "the Bible uses hyperbole about X." `contrast_structure` is a teaching amplifier — passages that set up explicit contrasts are doing heavier pedagogical work.

---

## Explicit cuts from hy3-preview's list

| hy3-preview field | Reason cut |
|---|---|
| `narrative_arc` | Too subjective; low inter-rater reliability for consistent analysis |
| `metaphors_symbols` | Unbounded and noisy; every passage generates many, analysis value doesn't justify extraction cost |
| `time_period` | Heavily debated by scholars; overlaps with book- and testament-level metadata; complex for limited analytical payoff |
| `ethical_reasoning_type` | Interesting but too academic/subjective; different traditions would categorize the same passage differently |
| `word_count_original_language` | Available from external tools (StepBible, Blue Letter Bible); don't burn tokens |
| `translation_difference_score` | Should be computed, not extracted — derive from comparing per-version outputs |
| `thematic_density` | Too squishy to extract consistently |
| `power_dynamics` / `gender_dynamics` | Better handled as structured facets under `controversy_flags` and `social_status_touched` |

---

## Updated full schema (v4 proposal)

Joining Phase 1 fields with the existing v3 schema:

```json
{
  "version": "ESV",
  "book": "Luke",
  "testament": "NT",
  "reference": "Luke 10:25-37",
  "chapter_start": 10,
  "verse_start": 25,
  "chapter_end": 10,
  "verse_end": 37,
  "speaker": "Jesus",
  "audience": "Lawyer / disciples",

  "summary": "Jesus tells the parable of the Good Samaritan...",

  "teachings": [
    {
      "teaching": ["Love thy neighbor", "Neighbor includes outsiders"],
      "passage_teaching": "Neighborly love requires practical action across ethnic/religious boundaries",
      "confidence": "high",
      "notes": "Explicitly stated in Jesus' closing command"
    }
  ],

  "conveyance": "Parable/Metaphor",
  "conveyance_subtype": "Reversal of expectations",

  "literary_genre": "Gospel",
  "audience_implied": ["Jews", "religious_leaders"],
  "emotional_tone": ["Mercy", "Urgency"],
  "conditionality": "unconditional",
  "prescriptive_vs_descriptive": "prescriptive",
  "temporal_orientation": ["present"],

  "controversy_flags": ["ethnicity", "religious_hypocrisy"],
  "economic_indicators": ["charity"],
  "divine_attributes_mentioned": ["mercy"],
  "human_responsibility": ["love neighbor", "show mercy"],
  "violence_level": "none",
  "sexual_content_flags": [],
  "social_status_touched": ["outcasts", "foreigners", "poor"],
  "characters_mentioned": ["Jesus", "Samaritan", "priest", "Levite", "lawyer"],

  "intertextuality_references": ["Leviticus 19:18", "Deuteronomy 6:5"],
  "rhetorical_device": ["rhetorical_question", "narrative_example"],
  "covenant_theme": [],
  "text_claims_about_itself": "parable",
  "contrast_structure": {
    "has_contrast": true,
    "poles": ["religious_elite vs outcast"]
  },

  "confidence": "high",
  "notes": ""
}
```

Not all fields in this example would be populated for every passage — most Phase 3 fields will often be empty, and that's fine. Sparsity is not a problem; it's a signal.

---

## Suggested pilot approach

Test Phase 1 extraction on **Luke 15** (three parables: lost sheep, lost coin, prodigal son) — these are dense, emotionally varied, and include multiple literary features. Run through ESV, NIV, and NLT to validate that the fields remain stable across translations, then iterate the taxonomy before scaling.
