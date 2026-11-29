# Extraction Fields Response — mimo-v2-5

Model: opencode/mimo-v2-5-free

---

## What I'd Keep from hy3-preview (with tweaks)

### Strong picks

1. **`literary_genre`** — Law, Narrative, Poetry, Prophecy, Wisdom, Gospel, Epistle, etc. Foundational. Genre shapes how teachings land and lets you answer questions like "does the Bible spend more time on law or narrative?"

2. **`emotional_tone`** — Rejoicing, Lament, Anger, Judgment, Mercy, etc. Great for "what does the Bible *feel* like?" analysis, and for tracking tonal shifts across testaments.

3. **`covenant_theme`** — Noahic, Abrahamic, Mosaic, Davidic, New. One of the most powerful comparative dimensions in the whole Bible and directly supports the claim-auditing angle.

4. **`violence_level`** — None, Verbal, Physical, Systemic, Divine, War. Quantifiable, controversial, analyzable. Perfect for the "what does the Bible actually emphasize?" framing.

5. **`characters_mentioned`** — Enables social-network-style analysis: who appears where, how often, in what roles.

6. **`intertextuality_references` / `quotation_sources`** — How tightly woven is the text? Which passages talk back to which?

### Drop or defer

- `power_dynamics`, `gender_dynamics`, `ethical_reasoning_type` — Interesting but high-interpretation-risk. Could introduce exactly the kind of subjective bias the project is trying to avoid. Defer until you have a solid pilot dataset and can study the extraction reliability.
- `word_count_original_language`, `translation_difference_score`, `thematic_density` — Computable post-hoc from other fields; don't need to be extraction targets.
- `sexual_content_flags` — More distracting than useful at this stage.

---

## My Additional Suggestions

### 1. `speech_acts`

What is the speaker *doing* with words? Promising, warning, commanding, consoling, questioning, condemning, inviting, reassuring. This is different from `conveyance` (which is about literary vehicle) — it's about illocutionary force. A parable might *warn* or *invite*; a direct command might *console*. Extremely rich for cross-passage comparison.

### 2. `expected_response`

What does the passage expect from its hearer? Faith, repentance, obedience, action, trust, grief, joy, silence. This maps directly to "what is the Bible calling people to do/be" and is the natural counterpart to the teaching itself.

### 3. `who_is_excluded` / `who_is_included`

This is the sharp edge of the claim-auditing angle. Many passages implicitly or explicitly define boundaries of community. "Who counts?" is one of the most contested questions in modern Christianity, and tracking it passage-by-passage would be genuinely novel.

### 4. `conditional_structure`

Is the passage conditional (if X then Y), unconditional (it will happen), or mixed? This matters because a huge amount of modern Christian rhetoric collapses conditionals into unconditionals ("God will bless you" vs. "if you obey, God will bless you"). Quantifying this across the Bible would be a powerful analysis.

### 5. `tension_with`

Does this passage create tension with another well-known passage or common belief? This is the most "claim-auditing" field. It flags places where the text is internally contested or where it pushes against popular reading. Keep it optional/low-confidence by default, but it's the field that makes the project genuinely disruptive.

### 6. `concreteness`

Is the teaching abstract principle ("love is patient"), concrete instruction ("do not steal"), or situational ("sell your possessions")? This matters for analyzing how the Bible communicates: does it give rules, principles, or stories that let you figure it out?

### 7. `audience_implied`

Who is the *intended* hearer? Israelites in exile? Greek converts? A specific church? This changes interpretation dramatically and is under-extracted in most Bible study tools. hy3-preview has this too, but I want to elevate it.

### 8. `speaker_identity_matters`

Boolean: does it matter *who* is speaking? ("Jesus said..." vs. "Paul said..." vs. "The narrator reports...") Some modern theology collapses all biblical speech into one voice; this field tracks where source matters.

---

## Priority Ranking

| Phase | Fields |
|-------|--------|
| **Phase 1** (now) | `literary_genre`, `covenant_theme`, `emotional_tone` |
| **Phase 2** (pilot expansion) | `speech_acts`, `expected_response`, `who_is_included`, `conditional_structure` |
| **Phase 3** (post-pilot) | `violence_level`, `intertextuality_references`, `concreteness`, `speaker_identity_matters` |
| **Phase 4** (if warranted) | `tension_with`, `gender_dynamics` — highest insight, highest risk, save for last |

Phase 1 fields are safe, analyzable, and each one generates its own interesting cross-passage comparison. Phase 2 fields are where the project starts saying things nobody else is saying. Phase 3-4 fields are where it gets politically interesting.
