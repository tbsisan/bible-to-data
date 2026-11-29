# Extraction Fields Response — deepseek-v4-flash

Model: deepseek-v4-flash-free (via opencode)
Date: 2026-06-26

---

## Evaluation framework

Every suggestion evaluated against the two project use cases from `brief.md`:

1. **Emphasis analysis** — "What does the Bible actually spend its time emphasizing?"
2. **Claim-auditing** — "Does modern Christian rhetoric match the text's actual distribution?"

---

## Fields endorsed from existing proposals (hy3, mimo, big-pickle, gpt5x)

These are strong and should be in any v4 schema.

### Phase 1 — Pilot-ready

| Field | Type | Rationale |
|-------|------|-----------|
| `literary_genre` | string (controlled) | Law, Narrative, Poetry, Prophecy, Wisdom, Gospel, Epistle, Apocalyptic, Parable, Genealogy. Every analysis needs this filter. |
| `audience_implied` | string array | Israelites, Judah, Gentiles, Christians, church leaders, women, slaves, "all". Enables claim-auditing by grounding passages in original recipients. |
| `conditionality` | string | `conditional` (if X then Y), `unconditional` (do X regardless), `mixed`, `not_applicable`. Bad rhetoric often collapses this distinction. |
| `prescriptive_vs_descriptive` | string | `prescriptive` (command/admonition), `descriptive` (what happened or is), `both`, `neither`. The single most common interpretive error is confusing these. |
| `emotional_tone` | string array (1-3) | Lament, Rejoicing, Anger, Love, Fear, Judgment, Mercy, Hope, Urgency, Peace, Contention. Maps what the Bible *feels* like, not just what it says. |

### Phase 2 — Distinctive analysis

| Field | Type | Rationale |
|-------|------|-----------|
| `speech_act` | string (controlled) | What the speaker is *doing with words*: warning, promising, commanding, consoling, condemning, inviting, reassuring, questioning. Distinct from conveyance (literary vehicle) — it's about illocutionary force. |
| `expected_response` | string array | What the passage expects from the hearer: faith, repentance, obedience, action, trust, grief, joy, silence, fear, hope. The counterpart to the teaching itself. |
| `violence_level` | string | `none`, `verbal`, `physical`, `structural`, `divine_judgment`, `war`. Directly serves claim-auditing. |
| `controversy_flags` | string array (controlled) | Sexuality, abortion, violence, wealth/poverty, gender_roles, race/ethnicity, politics/state, divine_judgment, hell, salvation_exclusivity, creation, marriage_divorce. The machinery for quantitative claim testing. |
| `covenant_theme` | string array | Noahic, Abrahamic, Mosaic, Davidic, New. One of the most powerful comparative frameworks in the canon. |
| `intertextuality_references` | string array | Explicit or implicit references to other scripture. Traces how the NT repurposes OT. |

---

## Original additions

These are novel fields I haven't seen fully articulated in the other proposals.

### 1. `authority_claim` — How the passage signals its own authority

What kind of authority backing does the text claim for itself? This is distinct from `speaker` (who speaks) and `conveyance` (literary form).

| Value | Example |
|-------|---------|
| `direct_divine_speech` | "Thus says the Lord" — prophetic oracles |
| `divine_report` | "God saw that it was good" — narrator describing God |
| `messenger_formula` | "The word of the Lord came to X" |
| `foundational_narrative` | Unmarked but structural: "In the beginning" |
| `ipsissima_vox` | "Truly, I say to you" — Jesus's own words |
| `apostolic_authority` | "Paul, an apostle... I command" |
| `inspired_wisdom` | Proverbs — no direct divine speech claim, but timeless-truth framing |
| `community_tradition` | "I received from the Lord what I also delivered to you" |
| `text_without_authority_claim` | Ruth, Esther — no explicit authority signal |

**Why it matters**: Many modern readers collapse all biblical speech into "God said it," but the text itself distinguishes. This field lets you quantify: how much of the Bible presents as direct divine command vs. reported tradition vs. wisdom observation vs. bare narrative? The distribution is analytically powerful.

### 2. `application_locus` — Where the teaching is meant to land

The domain or sphere where the passage locates its application.

| Value | Example |
|-------|---------|
| `individual_internal` | "Create in me a clean heart" |
| `individual_behavioral` | "Do not steal" |
| `relational_community` | "If your brother sins against you, go and tell him" |
| `family_household` | Household codes (Eph 5:22-6:9) |
| `ecclesial` | Instructions on worship, leadership, church practice |
| `civic_national` | Laws for Israel as a nation (Deuteronomy) |
| `universal_all_humans` | "Go into all the world" / "All have sinned" |
| `cosmic_eschatological` | New creation, final judgment |

**Why it matters**: This maps the domain scope of biblical teaching. Does the Bible primarily address individual behavior, community life, national polity, or universal realities? The answer varies dramatically by testament and genre, and modern application debates often hinge on unstated assumptions about locus. A claim-auditing tool that shows "actually, most of the Bible's instructions are located in the community/ecclesial domain, not the individual domain" would be genuinely novel.

### 3. `implicitly_challenged_view` — What the passage is arguing against

Many passages are polemical — they're correcting something. This field captures the implied opponent.

Controlled list (should grow through pilot work):
- `legalism / self-righteousness`
- `idolatry / false gods`
- `complacency / lack of urgency`
- `despair / hopelessness`
- `ethnic_exclusivism`
- `materialism / anxiety`
- `hypocrisy / performative religion`
- `fear of outsiders`
- `pride / self-sufficiency`
- `apathy toward suffering`
- `ritualism / empty formalism`
- `apostasy / unfaithfulness`
- `none_discernible`

Also store short free-text to capture what's distinctive: e.g. `implicitly_challenged_view: ["hypocrisy"], challenged_view_detail: "Religious leaders who honor God with lips but hearts are far"`

**Why it matters**: A huge fraction of biblical teaching is *corrective* — it only makes full sense in contrast with what it's opposing. This field lets you map "what is the Bible most often arguing against?" The answer is likely illuminating. It also feeds directly into the claim-auditing mission: if modern rhetoric emphasizes X, but the Bible's implicit opponents are mostly Y, that's a mismatch.

### 4. `argument_through_exemplar` — The authority figure or model the passage reasons through

Who or what is held up as the model/authority to ground the teaching?

| Value | Example |
|-------|---------|
| `God_the_Father` | "Be perfect as your Father is perfect" |
| `Jesus` | "Have this mind among yourselves, which is yours in Christ Jesus" |
| `patriarchs_prophets` | "Consider Abraham" / "Remember Moses" |
| `nature_creation` | "Consider the lilies" / "Go to the ant" |
| `negative_example` | "Do not be like the Pharisees" / "as the Gentiles do" |
| `community_example` | "As the churches of God" |
| `scripture_tradition` | "As it is written..." |
| `reason_logic` | "Which of you, having a son..." (reasoning from common experience) |
| `none_explicit` | |

**Why it matters**: Different biblical authors and genres reason through different authorities. Paul uses Christ as exemplar; wisdom literature uses creation; law appeals to God's character; parables reason from common human experience. Mapping this reveals *how* the Bible argues, not just what it says. It lets you answer: what is the Bible's primary mode of persuasion? Divine command? Exemplar modeling? Logical reasoning? Natural observation?

### 5. `instruction_granularity` — What *kind* of instruction is this?

Building on the concreteness idea (mimo) but more structured.

| Value | Description | Example |
|-------|-------------|---------|
| `specific_rule` | Precise action bound, casuistic | "Do not murder" |
| `general_principle` | Open-ended, requires interpretation | "Love your neighbor" |
| `prototype_example` | Case that defines the principle | Good Samaritan parable |
| `virtue_disposition` | Character orientation | "Be kind, compassionate" |
| `meta_attitude` | Way of thinking/being | "Have this mind in you" |
| `ritual_practice` | Ceremony or ordinance | "Do this in remembrance of me" |
| `not_applicable` | Purely descriptive/narrative | Historical account |

**Why it matters**: The Bible's instructions exist on a spectrum from very specific rules to very general dispositions. How the Bible distributes across this spectrum directly affects interpretive authority claims. People who want specific rules find them; people who want general principles also find them. This field quantifies that distribution and lets you compare across books, testaments, and genres.

### 6. `demand_level` — How demanding is the expected response?

| Value | Description | Example |
|-------|-------------|---------|
| `cognitive` | Belief, understanding, consideration | "Believe in the Lord Jesus" |
| `emotional_piety` | Feeling, disposition | "Fear the Lord" / "Rejoice" |
| `specific_action` | One-time or repeatable act | "Do not steal" / "Give to the poor" |
| `habitual_practice` | Ongoing discipline | "Pray without ceasing" / "Forgive 70x7" |
| `life_reorientation` | Total change, conversion | "Repent and be baptized" / "Sell all you have" |
| `suffering_endurance` | Calls to endure | "Take up your cross" / "Endure hardship" |
| `not_applicable` | | |

**Why it matters**: This is the "weight" of the Bible's ask. If the Bible mostly calls for specific actions, that's different from mostly calling for total life reorientation. Different books have starkly different profiles. This also feeds the claim-auditing angle: "Does the Bible really call for total life transformation across the board, or is that emphasis selectively applied to certain passages and books?"

---

## Cuts and deferrals from existing proposals

| hy3/mimo/gpt5x field | Why cut |
|----------------------|---------|
| `power_dynamics`, `gender_dynamics` | Too interpretive. Better captured through `controversy_flags` + `audience_implied` + `implicitly_challenged_view` |
| `ethical_reasoning_type` (deontological/virtue/consequentialist) | Unreliable — different theological traditions code same passage differently |
| `metaphors_symbols` | Unbounded, noisy. Every passage generates many. Low analytical value per extraction cost |
| `narrative_arc` | Reliable only for clear 3-act narrative; fails on most pericopes |
| `time_period` / `historical_background` | Heavily debated; book-level metadata covers most signal; unreliable without scholar-in-loop |
| `word_count_original`, `translation_difference_score`, `thematic_density` | Computable post-hoc from other fields or external tools |
| `narrative_point_of_view` | Too fine-grained; low analytical payoff |
| `theological_speaker_type` (gpt5x) | Overengineered — `speaker` + `authority_claim` cover this better |
| `text_claims_about_itself` (big-pickle) | Overlaps substantially with `authority_claim` |

---

## Priority ranking

| Phase | Fields | Rationale |
|-------|--------|-----------|
| **Phase 1** (Luke 10-15 pilot) | `literary_genre`, `audience_implied`, `conditionality`, `prescriptive_vs_descriptive`, `emotional_tone` | Safest extraction, most directly productive for early analysis |
| **Phase 2** (pilot expansion) | `authority_claim`, `speech_act`, `expected_response`, `application_locus` | Where the project starts producing analysis nobody else has — especially `authority_claim` |
| **Phase 3** (scale) | `instruction_granularity`, `implicitly_challenged_view`, `violence_level`, `controversy_flags` | Claim-auditing mission comes fully online |
| **Phase 4** (depth) | `argument_through_exemplar`, `demand_level`, `intertextuality_references` | Richer analysis, lower extraction priority |

---

## v4 Schema sketch (example record)

```json
{
  "version": "ESV",
  "book": "Luke",
  "testament": "NT",
  "reference": "Luke 10:25-37",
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
  "audience_implied": ["religious_leaders", "Jews"],
  "conditionality": "unconditional",
  "prescriptive_vs_descriptive": "prescriptive",
  "emotional_tone": ["Mercy", "Urgency"],

  "speech_act": ["instructing", "correcting"],
  "expected_response": ["show_mercy", "rethink_neighbor_boundaries"],

  "authority_claim": "ipsissima_vox",
  "application_locus": "relational_community",
  "implicitly_challenged_view": ["ethnic_exclusivism", "hypocrisy"],
  "argument_through_exemplar": "negative_example",
  "instruction_granularity": "prototype_example",
  "demand_level": "specific_action",

  "violence_level": "none",
  "controversy_flags": ["ethnicity", "religious_hypocrisy"],

  "intertextuality_references": ["Leviticus 19:18", "Deuteronomy 6:5"],

  "confidence": "high",
  "notes": ""
}
```

Not every passage will populate every field — sparsity is expected and informative.

---

## Suggested pilot testing

Test Phase 1 + Phase 2 fields on **Luke 15** (lost sheep, lost coin, prodigal son) and **Luke 10:25-37** (Good Samaritan). These passages are dense, contain multiple teaching moves, varied authority claims, and different application loci. Run through ESV, NIV, and NLT to validate field stability across translations before scaling taxonomy.
