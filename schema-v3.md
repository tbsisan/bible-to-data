# Schema v3: Bible-to-Data Extraction

## Pericope Record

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
  "context_used": [],
  "summary": "Jesus tells the parable of the Good Samaritan in response to a lawyer's question about who counts as a neighbor...",
  "teachings": [
    {
      "teaching": ["Love thy neighbor", "Neighbor includes outsiders"],
      "passage_teaching": "Neighborly love requires practical action across ethnic/religious boundaries",
      "confidence": "high",
      "notes": "Explicitly stated in Jesus' closing command: 'Go and do likewise'"
    },
    {
      "teaching": ["Show compassion", "Outsiders can model righteousness"],
      "passage_teaching": "Ethical duty to the outsider can override cultural norms of purity and group loyalty",
      "confidence": "medium",
      "notes": "Implied by the Samaritan (despised group) being the hero; requires some interpretive inference"
    }
  ],
  "conveyance": "Parable/Metaphor",
  "conveyance_subtype": "Reversal of expectations"
}
```

## Field Definitions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | yes | Bible translation: ESV, NIV, NLT, KJV, WEB |
| `book` | string | yes | Canonical book name |
| `testament` | string | yes | "OT" or "NT" |
| `reference` | string | yes | Human-readable reference (e.g., "Luke 10:25-37") |
| `chapter_start` | int | yes | Starting chapter |
| `verse_start` | int | yes | Starting verse |
| `chapter_end` | int | yes | Ending chapter |
| `verse_end` | int | yes | Ending verse |
| `speaker` | string | yes | Who is delivering the teaching (e.g., "Jesus", "Paul", "Narrator", "God", "Unknown") |
| `audience` | string | no | Intended audience if discernible |
| `context_used` | string array | no | Any out-of-pericope context used for speaker/audience or interpretation, e.g. `Luke 15:1-2` for the Prodigal Son audience |
| `summary` | string | yes | 1-3 sentence summary of the pericope |
| `teachings` | array | yes | List of extracted teaching records, each with short reusable teaching labels, passage-specific wording, confidence, and notes |
| `teachings[].teaching` | string array | yes | Short reusable teaching labels likely to recur across the Bible, e.g. `Love thy neighbor`, `Neighbor includes outsiders` |
| `teachings[].passage_teaching` | string | yes | The more specific teaching as conveyed by this pericope/version |
| `teachings[].confidence` | string | yes | `high`, `medium`, or `low` |
| `teachings[].notes` | string | no | Evidence, caveats, or interpretive notes |
| `conveyance` | string | yes | Top-level conveyance category |
| `conveyance_subtype` | string | no | Optional refinement (e.g., "Reversal of expectations") |

## Teaching Granularity

Use two levels of teaching text:

1. **`teaching`** — short reusable labels that can recur across many passages. A single passage-specific teaching may map to multiple short labels.
   - Example: `Love thy neighbor`
   - Example: `Neighbor includes outsiders`
2. **`passage_teaching`** — the fuller, passage-specific formulation that preserves what this pericope uniquely conveys.
   - Example: `Neighborly love requires practical action across ethnic/religious boundaries`

This lets the project count recurring teachings without flattening away the richer pericope-specific interpretation.

## Context Policy

The core unit of analysis is still the pericope, but extraction may use limited out-of-pericope context when it materially improves interpretation. Examples: an immediately preceding setup that identifies the audience, a narrative frame that clarifies the speaker, or a parallel passage that explains a repeated parable. When external context is used, record it in `context_used` and keep the `reference` field anchored to the pericope being analyzed.

## Topic Tags Deferred

Topic tags are being reconsidered as a possible broader layer above short teachings. They are intentionally not active in the schema yet because they may overlap with teachings. If added later, topics should be coarser than `teaching` labels, e.g. `Love`, `Compassion`, `Justice`.

## Conveyance Taxonomy (controlled, expand if needed)

1. **Direct Command** — explicit instruction, law, or imperative
2. **Parable/Metaphor** — story or image illustrating truth
3. **Narrative Example** — story where outcome teaches implicitly
4. **Prophetic Warning/Promise** — declaration of future outcomes
5. **Wisdom/Observation** — general truth about life (Proverbs-style)
6. **Dialogue/Debate** — teaching emerges from argument, question, or exchange
7. **Ritual/Liturgical** — teaching embedded in ceremony, law structure, or ritual

`conveyance_subtype` should prefer a controlled vocabulary, but the vocabulary is allowed to grow during early pilots. Proposed starting subtypes:

- `Reversal of expectations`
- `Character contrast`
- `Question-and-answer`
- `Warning through consequence`
- `Model behavior`
- `Symbolic action`
- `Covenant/ritual pattern`

## Confidence Levels

- **high** — teaching is explicitly stated or unavoidable from the text
- **medium** — teaching is strongly implied but requires some inference
- **low** — teaching is a possible reading but debatable or culturally dependent

## Cross-Version Consensus (computed field)

After extracting from candidate versions, compute:

```json
{
  "consensus_teachings": [
    "Love thy neighbor",
    "Neighbor includes outsiders"
  ],
  "consensus_passage_teachings": [
    "Neighborly love requires practical action across ethnic/religious boundaries"
  ],
  "divergent_teachings": {
    "ESV": ["Version-specific short teaching label"],
    "NIV": ["Version-specific short teaching label"],
    "NLT": ["Version-specific short teaching label"]
  },
  "divergent_passage_teachings": {
    "ESV": ["Version-specific passage-level formulation"],
    "NIV": ["Version-specific passage-level formulation"],
    "NLT": ["Version-specific passage-level formulation"]
  }
}
```

A short `teaching` is "consensus" if it appears in all compared versions with substantively the same meaning. A `passage_teaching` is consensus only if the fuller pericope-specific formulation survives across versions.
