# Schema v3: Bible-to-Data Extraction

This document defines the output shape and field contract. Operational
extraction instructions live in `pilot-kit/extraction-prompt.md`.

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
  "topics": ["Love", "Compassion", "Outsiders", "Justice"],
  "virtues": [
    {
      "passage_virtue": "Compassion expressed through practical care for an injured outsider",
      "applies_to": "the Samaritan",
      "sense": "merciful concern enacted through concrete aid across a social boundary",
      "notes": "The Samaritan's conduct is presented as the behavior to emulate",
      "virtue": "Compassion",
      "contrasted_with": [],
      "evidence": ["Luke 10:33-37"],
      "confidence": "high"
    }
  ],
  "vices": [],
  "taxonomy_proposals": {
    "conveyance_categories": [],
    "conveyance_subtypes": []
  },
  "teachings": [
    {
      "passage_teaching": "Neighborly love requires practical action across ethnic/religious boundaries",
      "notes": "Explicitly stated in Jesus' closing command: 'Go and do likewise'",
      "teaching": ["Love your neighbor.", "Include outsiders as neighbors."],
      "conveyance": "Parable/Metaphor",
      "conveyance_subtype": "Reversal of expectations",
      "confidence": "high"
    },
    {
      "passage_teaching": "Ethical duty to the outsider can override cultural norms of purity and group loyalty",
      "notes": "Implied by the Samaritan (despised group) being the hero; requires some interpretive inference",
      "teaching": ["Show compassion.", "Outsiders can model righteousness."],
      "conveyance": "Parable/Metaphor",
      "conveyance_subtype": "Character contrast",
      "confidence": "medium-high"
    }
  ],
  "themes": [
    {
      "theme": "Neighborly Love Across Social Boundaries",
      "description": "The passage links compassion, outsider inclusion, and practical aid as the substance of neighborly love.",
      "supporting_topics": ["Love", "Compassion", "Outsiders"],
      "supporting_teachings": ["Love your neighbor.", "Include outsiders as neighbors.", "Show compassion."],
      "evidence": ["Luke 10:30-37"],
      "confidence": "high"
    }
  ],
  "conveyances_present": ["Dialogue/Debate", "Parable/Metaphor", "Direct Command"]
}
```

## Field Definitions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | yes | Translation identifier supplied by the source envelope, such as TIB, ESV, NIV, NLT, KJV, or WEB |
| `book` | string | yes | Canonical book name |
| `testament` | string | yes | "OT" or "NT" |
| `reference` | string | yes | Human-readable reference (e.g., "Luke 10:25-37") |
| `chapter_start` | int | yes | Starting chapter |
| `verse_start` | int | yes | Starting verse |
| `chapter_end` | int | yes | Ending chapter |
| `verse_end` | int | yes | Ending verse |
| `speaker` | string | yes | Who is delivering the teaching (e.g., "Jesus", "Paul", "Narrator", "God", "Unknown") |
| `audience` | string | no | Intended audience if discernible |
| `context_used` | string array | no | Supplied context-passage references materially used for speaker, audience, referents, setting, or interpretation, e.g. `Luke 15:1-2` for the Prodigal Son audience |
| `covenantal_setting` | object | no | Evidence-based textual/canonical covenantal setting; records setting, not present-day applicability. Omit when the supplied text and context do not support a determination. |
| `covenantal_setting.labels` | string array | yes when setting is present | One or more controlled labels listed in the extraction instructions |
| `covenantal_setting.evidence` | string array | yes when setting is present | Verse reference(s) in the supplied source text or `context_used` that support the classification |
| `covenantal_setting.confidence` | string | yes when setting is present | `high`, `medium-high`, `medium`, `medium-low`, or `low` |
| `summary` | string | yes | 1-3 sentence summary of the pericope |
| `topics` | string array | yes | Open-ended, concise subject labels materially present in the target passage; labels are normalized, merged, or mapped to reference vocabularies during post-processing; use `[]` when no clear topic is supported |
| `virtues` | object array | yes | Positively valued moral qualities, dispositions, or enduring orientations supported by the target passage; use `[]` when none are supported |
| `virtues[].passage_virtue` | string | yes | Fuller passage-specific formulation of the commended quality before it is normalized to a reusable label |
| `virtues[].applies_to` | string | no | Who or what possesses, displays, or is characterized by the virtue; omit when the passage does not support a clear bearer |
| `virtues[].sense` | string | yes | Concise explanation of what the virtue means in this passage, including any important qualification |
| `virtues[].notes` | string | no | Evidence reasoning, ambiguity, or interpretive qualification that should be retained for later review or consolidation |
| `virtues[].virtue` | string | yes | One concise virtue label; never combine several virtues in one entry |
| `virtues[].contrasted_with` | object array | no | Explicit or structurally contextual counterparts used by the passage to clarify this virtue; use `[]` or omit when none are supported |
| `virtues[].evidence` | string array | yes | One or more target-passage verse references supporting the positive evaluation |
| `virtues[].confidence` | string | yes | `high`, `medium-high`, `medium`, `medium-low`, or `low` |
| `vices` | object array | yes | Negatively valued moral qualities, dispositions, or enduring orientations supported by the target passage; use `[]` when none are supported |
| `vices[].passage_vice` | string | yes | Fuller passage-specific formulation of the condemned quality before it is normalized to a reusable label |
| `vices[].applies_to` | string | no | Who or what possesses, displays, or is characterized by the vice; omit when the passage does not support a clear bearer |
| `vices[].sense` | string | yes | Concise explanation of what the vice means in this passage, including any important qualification |
| `vices[].notes` | string | no | Evidence reasoning, ambiguity, or interpretive qualification that should be retained for later review or consolidation |
| `vices[].vice` | string | yes | One concise vice label; never combine several vices in one entry |
| `vices[].contrasted_with` | object array | no | Explicit or structurally contextual counterparts used by the passage to clarify this vice; use `[]` or omit when none are supported |
| `vices[].evidence` | string array | yes | One or more target-passage verse references supporting the negative evaluation |
| `vices[].confidence` | string | yes | `high`, `medium-high`, `medium`, `medium-low`, or `low` |
| `virtues[].contrasted_with[].label`, `vices[].contrasted_with[].label` | string | yes when contrast is present | Passage-specific name of the contrasting quality, orientation, or counterpart |
| `virtues[].contrasted_with[].polarity`, `vices[].contrasted_with[].polarity` | string | yes when contrast is present | `virtue`, `vice`, `positive counterpart`, or `negative counterpart` |
| `virtues[].contrasted_with[].basis`, `vices[].contrasted_with[].basis` | string | yes when contrast is present | `explicit` for a directly marked contrast or `contextual` for a contrast established by passage structure |
| `virtues[].contrasted_with[].evidence`, `vices[].contrasted_with[].evidence` | string array | yes when contrast is present | Target-passage verse references supporting the contrast |
| `taxonomy_proposals` | object | no | Candidate conveyance-taxonomy additions for human review; never silently treat a proposal as approved vocabulary |
| `taxonomy_proposals.conveyance_categories` | object array | no | Candidate conveyance-category objects: `label` and `rationale` |
| `taxonomy_proposals.conveyance_subtypes` | object array | no | Candidate conveyance-subtype objects: `label` and `rationale` |
| `teachings` | array | yes | List of extracted teaching records, each with short reusable teaching statements, passage-specific wording, confidence, and notes |
| `teachings[].passage_teaching` | string | yes | The more specific teaching as conveyed by this pericope/version |
| `teachings[].notes` | string | no | Concise textual evidence, caveats, or interpretive qualifications used to constrain the reusable teaching statements |
| `teachings[].teaching` | string array | yes | Short, reusable, self-contained grammatical sentences derived from `passage_teaching`; each must express exactly one complete claim or instruction and pass the canonical standalone, atomic, concision, and deduplication tests supplied in the extraction prompt |
| `teachings[].conveyance` | string | yes | Approved primary method by which this specific teaching is conveyed, from `taxonomy/conveyance.md` |
| `teachings[].conveyance_subtype` | string | no | Optional approved refinement of the teaching-level conveyance |
| `teachings[].confidence` | string | yes | `high`, `medium-high`, `medium`, `medium-low`, or `low` |
| `themes` | object array | yes | Zero to three passage-level organizing syntheses that relate at least two semantically distinct extracted topics or teachings; multiple labels or sentences for the same underlying idea count as one element; use `[]` when no theme adds meaning beyond the summary, topics, and teachings |
| `themes[].theme` | string | yes | Concise passage-level title for the organizing relationship, contrast, progression, tension, or integrated emphasis; it must not merely repeat a topic or teaching |
| `themes[].description` | string | yes | One sentence explaining how the cited passage elements cohere as this theme |
| `themes[].supporting_topics` | string array | yes | Exact labels from the record's top-level `topics` array that materially support the theme; use `[]` when the theme relies only on teachings |
| `themes[].supporting_teachings` | string array | yes | Exact sentences from the record's `teachings[].teaching` arrays that materially support the theme; use `[]` when the theme relies only on topics |
| `themes[].evidence` | string array | yes | One or more target-passage verse references supporting the thematic synthesis |
| `themes[].confidence` | string | yes | `high`, `medium-high`, `medium`, `medium-low`, or `low` |
| `conveyances_present` | string array | yes | Approved conveyance categories materially present in the pericope, from `taxonomy/conveyance.md` |
