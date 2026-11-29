# Extraction Fields Response — gpt-5.x

Source: later reply in this conversation
Approximate model: gpt-5.x (the longer 18-message-adjacent response you referenced)

---

## Complete Output Schema for Bible-to-Data Project

### A. Core Identification & Structure
1. `reference` - Book, chapter, verse range
2. `pericope_title` - Brief descriptive title
3. `pericope_bounds` - Start/end verses (could span multiple chapters)
4. `literary_genre` - Law, Narrative, Poetry, Prophecy, Wisdom, Gospel, Epistle, Apocalyptic, Parable, Genealogy, etc.
5. `canonical_section` - Torah, Historical Books, Wisdom Literature, Prophets, Gospels, Pauline Epistles, General Epistles, Apocalyptic

### B. Source Text & Translation Analysis
6. `translations_used` - List of which versions informed this extraction
7. `source_text_excerpts` - Actual text from each translation (or hash if copyrighted)
8. `translation_variants` - Key wording differences that affect meaning, if relevant
9. **`translation_similarity_scores`** - Similarity/distance scores between translations for this passage (your idea - see note below)
10. `textual_certainty` - Manuscript certainty: original, disputed, addition, variant
11. `manuscript_notes` - Which early manuscripts have/don't have this passage

### C. Content Extraction
12. `summary` - Concise summary of the passage (1-3 sentences)
13. `teachings` - Extracted principles/lessons/teachings (unified field)
14. `teaching_type` - Ethical, Theological, Practical, Eschatological, Relational, etc.
15. `conveyance` - How teaching was conveyed: Direct Command, Parable, Narrative Example, Legal Code, Prophecy, Poetic Oracle, Pauline Argument, etc.
16. `explicitness` - Explicit vs Implicit teaching
17. **`topics`** - Topic tags (reactivated per your request)
18. `themes` - Broader thematic categories (could overlap with topics but more abstract)

### D. Cultural & Historical Context
19. **`cultural_context`** - Important cultural/historical context (your request)
20. `historical_setting` - When/where the passage is set
21. `audience_original` - Original audience (Israelites, Early Christians, Romans, etc.)
22. `historical_background` - Relevant historical events/customs
23. `honor_shame_dynamics` - If relevant to understanding the passage
24. `patron_client_relationships` - If relevant

### E. Contradictions & Tensions (your excellent suggestion)
25. **`tension_flags`** - Is this passage in tension with other passages?
26. **`tension_passages`** - List of specific passages this is in tension with
27. **`tension_description`** - Nature of the tension (apparent contradiction, different emphasis, contextual difference, etc.)
28. **`tension_resolution_attempts`** - Common interpretive approaches to resolving the tension
29. `apparent_contradictions` - Specific contradictions that appear on surface reading

**Examples of tensions to detect:**
- Faith alone (Romans) vs Faith + works (James)
- Two creation stories (Genesis 1 vs Genesis 2)
- Different genealogies of Jesus (Matthew vs Luke)
- Divorce permitted (Matthew) vs not permitted (Mark/Luke)
- Immediate return of Jesus (early Paul) vs delayed return (later texts)

### F. Characters, Setting & Narrative
30. `characters_mentioned` - List of people/characters
31. `character_roles` - Protagonist, antagonist, witness, etc.
32. `locations_mentioned` - Geographic places
33. `time_references` - When the passage is set or written
34. `narrative_arc` - For longer pericopes: setup, tension, resolution
35. `narrative_point_of_view` - First person, third person, etc.

### G. Literary & Rhetorical Analysis
36. `metaphors_symbols` - Key metaphors or symbols used
37. `rhetorical_devices` - Chiasm, parallelism, repetition, irony, etc.
38. `emotional_tone` - Rejoicing, Lament, Anger, Love, Fear, Judgment, Mercy, etc.
39. `literary_structure` - Chiastic structure, alternating pattern, etc.
40. `wordplay_notes` - Puns or wordplay in original language

### H. Theological & Ethical Content
41. `divine_attributes` - What this passage reveals about God/divine
42. `human_responsibility` - What humans are called to do/be
43. `ethical_reasoning_type` - Deontological, Virtue ethics, Consequentialist, Relational, etc.
44. `sin_mentioned` - What is identified as sin (if anything)
45. `grace_mercy_themes` - Expressions of grace, mercy, forgiveness
46. `justice_themes` - Expressions of justice, righteousness
47. `covenant_theme` - Which covenant (Noahic, Abrahamic, Mosaic, Davidic, New)

### I. Social & Power Dynamics
48. `power_dynamics` - Who has power, who doesn't, power transitions
49. `gender_dynamics` - Gender roles, mentions of women, masculinity/femininity
50. `economic_indicators` - Poverty, wealth, debt, charity, labor, trade
51. `social_status` - Outcasts, elites, foreigners, family structures
52. `inclusion_exclusion` - Who is included/excluded from community
53. `marginalized_groups_mentioned` - Widows, orphans, foreigners, poor, etc.

### J. Intertextuality & Cross-References
54. `intertextuality_references` - Explicit/implicit references to other scripture
55. `ot_quotes_in_nt` - If NT passage quotes OT
56. `cross_reference_suggestions` - Related passages (AI-generated)
57. `influence_on_later_theology` - How this passage influenced later Christian thought

### K. Controversial/Debated Topics Flags
58. `controversy_categories` - Topics that generate theological debate
59. `sexuality_related` - Mention of marriage, sexuality, gender
60. `violence_level` - None, Verbal, Physical, Systemic, Divine judgment, War
61. `abortion_related` - Passages relevant to abortion/fetal status debates
62. `political_power` - Relations to political authority
63. `exclusivity_claims` - Claims about exclusive access to truth/salvation

### L. Quantitative Fields for Analysis
64. `thematic_density` - How many distinct topics/themes (1-5 scale)
65. `teaching_clarity` - How clear vs ambiguous the teaching is (1-5)
66. `translation_agreement_score` - 0-1 score of how much translations agree
67. `textual_certainty_score` - 0-1 score of manuscript certainty
68. `word_count_original` - Approximate word count in original language
69. `teaching_count` - Number of distinct teachings extracted

### M. Metadata & Quality
70. `confidence` - AI confidence in extraction (0-1 or low/medium/high)
71. `extraction_timestamp` - When this extraction was done
72. `model_used` - Which AI model did the extraction
73. `human_reviewed` - Whether a human has reviewed/corrected
74. `notes` - Free-form notes

## Special Artifacts to Generate (Separate from Per-Passage Data)

### Translation Similarity Matrix (your idea)
This should be a separate computed artifact, not a field in each record:

```json
translation_similarity_matrix.json
{
  "passage": "Romans 1:1-7",
  "translations": ["ESV", "NIV", "NLT", "NRSV", "CEB"],
  "similarity_scores": {
    "ESV-NIV": 0.87,
    "ESV-NLT": 0.62,
    "ESV-NRSV": 0.91,
    ...
  },
  "similarity_metrics": {
    "lexical_overlap": 0.78,
    "semantic_similarity": 0.82,
    "teaching_extraction_similarity": 0.71
  }
}
```

**Possible similarity metrics:**
- **Lexical/string similarity**: Levenshtein distance, Jaccard similarity on words
- **Semantic similarity**: Embedding-based similarity of the passage
- **Teaching similarity**: Do different translations lead to different extracted teachings?
- **Thematic similarity**: Do the topic tags match across translations?

This could be computed:
1. **Per passage**: How similar are translations for THIS passage?
2. **Global**: Overall similarity matrix between all translation pairs
3. **By genre**: Similarity scores broken down by literary genre
4. **By controversy**: Similarity scores for contested passages vs uncontested

### Contradiction/Tension Map
Another separate artifact:

```json
tension_map.json
{
  "passage": "James 2:24",
  "tension_with": ["Romans 3:28", "Galatians 2:16"],
  "tension_type": "apparent_contradiction",
  "tension_topic": "faith_vs_works",
  "common_resolutions": [
    "James emphasizes works as evidence of faith",
    "Paul emphasizes initial justification, James emphasizes ongoing faith"
  ]
}
```

This could be used to:
- Generate a network graph of tensions
- Identify clusters of contested topics
- Show which passages are most "controversial"

## My Recommendations for Priority Implementation

**Phase 1 (Pilot):**
- Core identification (1-5)
- Source text & translation (6-11)
- Content extraction (12-18)
- Cultural context (19-24)
- Contradictions/tensions (25-29)
- Theological content (41-47)
- Controversy flags (58-63)
- Confidence & metadata (70-74)

**Phase 2:**
- Characters & setting (30-34)
- Literary analysis (36-40)
- Social dynamics (48-53)
- Intertextuality (54-57)

**Phase 3:**
- Translation similarity matrix (computed artifact)
- Tension map (computed artifact)
- Quantitative analysis fields (64-69)

**Questions for you:**

1. **Topics taxonomy** - Do you want controlled vocabulary or free-form tags? I'd recommend starting with free-form, then building a controlled vocab from what emerges.

2. **Cultural context format** - Structured fields or narrative? I'd suggest structured for analysis but narrative for rich context. Maybe both?

3. **Tension detection** - Should we pre-compute known tensions (like faith vs works) or have the AI detect novel tensions? Both would be ideal.

4. **Translation similarity** - Do you want this computed at passage level, globally, or both?

Want me to create a proper schema document with JSON schema format and example records?
