# Project: Bible to Data

## Core

### Mission
Teach people about the real Bible: what it actually says, how it teaches, where translations differ, and how its emphasis compares with modern claims about it.

### One-liner
Turn the Bible into structured data by extracting teachings from coherent passages so people can analyze what it actually emphasizes.

### What value does this create?
It makes a large, influential religious text queryable, comparable, and analyzable in a more systematic way. It could help readers, researchers, and Christians test claims about what the Bible focuses on rather than relying on selective cultural framing.

### Target users
- Christians who want a more grounded, comprehensive view of biblical themes
- Religious educators, pastors, and small-group leaders
- Researchers, writers, and curious lay readers interested in thematic analysis
- People investigating whether modern Christian rhetoric matches the text's actual emphasis

### Proposed solution
Build a pipeline that processes Bible passages and extracts structured records such as summary, reusable teaching labels, passage-specific teaching formulations, conveyance method, and possible audience/context. Then aggregate those records into a browsable dataset and analysis layer.
<!-- Topic tags are being reconsidered as a later layer; paused for now because they may overlap with teachings. Previous wording included: "topic tags, sentiment or stance". -->

### Business model hypothesis
A plausible early business model is a hybrid: publish a public dataset / transparency layer to build credibility, while charging for premium analysis tools, visualizations, APIs, or workflow features aimed at pastors, educators, researchers, writers, and serious study groups. Another path is to use the public-good dataset as authority-building infrastructure that later supports paid products such as sermon/study tooling or advanced comparison dashboards.

### Potential moat / defensibility
If this works, defensibility would likely come less from raw Bible text access and more from the accumulated extraction methodology, adjudicated dataset quality, cross-translation comparison layer, and trust built around transparent handling of ambiguity. A distinctive moat could also emerge from becoming the default reference artifact for "what the Bible emphasizes" and "where translations materially diverge," especially if the project develops a strong review process and reusable taxonomy over time.

---

## Shape

### MVP
Process the Bible by **pericopes** using a **multi-version approach**. Candidate starting translations include ESV, NIV, and NLT, but the exact version set is not yet final. For each unit, store: translation/version, book/testament, start/end chapter and verse, speaker/audience context, summary, reusable teaching labels, passage-specific teaching formulations, confidence, notes, and conveyance method/subtype.

### Weird angle
Use the project not just as a study aid but as a claim-auditing tool: compare the Bible's actual thematic distribution with the themes modern Christians most loudly emphasize.

### Variants
- A public dataset and taxonomy of biblical teachings
- A visualization app showing teaching frequency and distribution across books
<!-- Topic-tag visualizations may return later if topics become a distinct broader layer above reusable teachings. -->
- A comparative tool for "what the Bible emphasizes" versus modern church/political rhetoric
- A study tool for pastors, students, and discussion groups

---

## Tensions

### Risks
- The extraction schema may smuggle in subjective assumptions
- Different denominations may dispute categorizations or inferred morals
- Verse-level extraction may be too granular and distort context
- Translation choice may materially affect the dataset; the initial translation set is still a methodological decision, not a settled commitment
- The project could be seen as politically loaded depending on framing

### Open questions
- What is the right unit of analysis: verse, paragraph, story, chapter, or thematic segment?
- Should lessons and morals be extracted separately from reusable teaching labels?
<!-- Topic tags are paused for now; possible future question: should broad tags like Love/Compassion sit above reusable teachings? -->
- How much interpretation should be allowed versus staying close to text-grounded summaries?
- Should the teaching taxonomy be handcrafted first, model-generated first, or hybrid?
- Is the first audience Christians, researchers, or the general public?

---

### Current thesis
This feels like a strong incubator candidate because it combines text analysis, categorization, public-interest framing, and a genuinely interesting question: what does the Bible actually spend its time emphasizing? It has both analytical and cultural value, and it could produce anything from a dataset to a visualization tool to a claim-auditing system. The biggest early uncertainty is methodological: the schema and unit of analysis will determine whether the output feels rigorous or merely another layer of interpretation.

## Translation Stress Test

These passages were selected to show how translation choices directly change what an AI would extract:

### 1 Corinthians 6:9-10 (Sexual ethics / homosexuality)
- **ESV:** "men who practice homosexuality"
  → Extracts as a direct, modern identity-label prohibition.
- **NIV:** "men who have sex with men"
  → Extracts as a clinical act description, slightly more specific.
- **NLT:** Splits into two categories: "male prostitutes" and those who practice homo...
  → Two distinct sins; implies commercial/exploitative context for one.
- **Difference:** The same two Greek words produce 2 or 3 very different extracted "lessons" depending on translation.

### Exodus 21:22-23 (Fetal legal status)
- **ESV:** "her children come out" / footnote implies miscarriage ambiguity
  → Fetal harm treated differently than adult harm.
- **NIV:** "gives birth prematurely"
  → Child is born alive; fine for early birth, not miscarriage.
- **NLT:** "gives birth prematurely"
  → Aligns with NIV on living birth vs. loss.
- **Difference:** Fundamental disagreement on whether the passage describes miscarriage or premature birth.

### Isaiah 7:14 (Virgin / young woman prophecy)
- **ESV:** "the virgin shall conceive"
  → Reads as a miraculous prophecy.
- **NIV:** "The virgin will conceive" with footnote "Or young woman"
  → Acknowledges the ambiguity.
- **NLT:** "Look! The virgin will conceive a child! She will give birth..."
  → Reads definitively, no ambiguity shown.
- **Difference:** Translates a Hebrew word ambiguous in context into a definitive claim in English.
