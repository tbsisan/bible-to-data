# Topic-to-Verse Source Research

## Working conclusion

There is no single neutral, exhaustive source of truth for biblical topics.
There are, however, several strong topic-to-verse indexes that can be combined
into a useful benchmark.

The best practical starting point is:

1. use **Nave's Topical Bible** as the main open, human-edited index;
2. add the 1910 **Cross-Reference Bible** as a second large public-domain
   topical analysis, while accounting for R. A. Torrey's participation in its
   editorial board;
3. add **Torrey's New Topical Textbook** as a smaller propositionally
   organized source;
4. parse the public-domain 1908 **Thompson Chain-Reference Bible** as another
   large editorial signal after measuring its overlap with the preceding
   sources;
5. add **OpenBible.info** as a modern, scored, high-recall but noisy source;
6. use **Nelson's Topical Bible Index**, the **Dictionary of Bible Themes**,
   and **Logos** for manually checked gold samples rather than wholesale
   ingestion.

This would produce a defensible *silver standard*: human-edited source
agreement plus ranked crowd evidence, followed by human adjudication for a
smaller gold evaluation set.

## Candidate resources

### 1. Nave's Topical Bible

- **Form:** hierarchical topics and subtopics mapped to Scripture references.
- **Scale:** more than 20,000 topics and subtopics and approximately 100,000
  references.
- **Editorial basis:** Orville Nave's multi-year manual classification project,
  first published in the early twentieth century.
- **License/access:** the underlying work is public domain. A downloadable
  public-domain SWORD module is available from CrossWire, and other electronic
  editions are available from CCEL.
- **Strengths:** broad coverage, human edited, reusable, and sufficiently large
  to reverse into a verse-to-topic index.
- **Weaknesses:** old vocabulary, KJV-era framing, one compiler's judgments,
  very uneven granularity, and primarily the 66-book Protestant canon.
- **Best role:** primary open editorial dataset.

Sources:

- https://crosswire.org/sword/modules/ModInfo.jsp?modName=Nave
- https://awmach.org/references/RNV/license
- https://www.ccel.org/ccel/nave/bible.html

### 2. Torrey's New Topical Textbook

- **Form:** approximately 628 organized subjects with propositions,
  subdivisions, and supporting Scripture references.
- **Scale:** more than 20,000 references.
- **Editorial basis:** R. A. Torrey; published in 1897.
- **License/access:** public domain, including a CrossWire SWORD module and
  downloadable electronic editions.
- **Strengths:** independent of Nave, more selective, and often more
  propositionally organized than a flat topic list. Some headings may also
  suggest techniques for later teaching extraction.
- **Weaknesses:** less comprehensive, historically and theologically situated,
  old vocabulary, and the 66-book Protestant canon.
- **Best role:** independent precision check and secondary open dataset.

Sources:

- https://www.crosswire.org/sword/copyright/ModInfoCopyright.jsp?modName=Torrey
- https://webfiles.acu.edu/departments/Library/HR/restmov_nov11/www.mun.ca/rels/restmov/texts/dasc/NTT-00D.HTM

### 3. OpenBible.info Topical Bible

- **Form:** downloadable tab-separated topic, OSIS reference, and quality-score
  records. Raw vote counts are also downloadable.
- **Update cycle:** weekly.
- **License/access:** CC BY.
- **Current inspected archive:** the archive generated 2026-07-20 contains
  71,202 topic-reference rows, 6,711 distinct topic strings, and 14,327
  distinct reference strings. The median topic has 11 references.
- **Editorial basis:** topics and verse suggestions come from user behavior and
  voting; the site's author explicitly does not claim to have authored the
  mappings.
- **Strengths:** immediately machine-readable, contemporary vocabulary,
  relevance scores, raw votes, and broad long-tail coverage.
- **Weaknesses:** very noisy labels, duplicate phrasings, popular-search bias,
  questionable associations, and broad reference ranges that can contaminate
  a reverse verse-to-topic lookup.
- **Best role:** high-recall candidate source, robustness test, and weak-label
  signal. It should not be called authoritative.

Download:

- https://a.openbible.info/data/topic-scores.zip
- https://a.openbible.info/data/topic-votes.txt

Documentation and license:

- https://www.openbible.info/topics/

### Project Gutenberg catalog spike

A complete local search of Gutenberg's 78,951-record catalog found two
additional public-domain works that are materially closer to topic-to-verse
indexes than the site's live keyword search suggested:

- F. C. Holliday's *A Bible Hand-Book* is organized into 375 encoded headings
  under doctrines, the moral law, Christian institutions, duties, privileges,
  and experience. Individual headings such as `Goodness` directly collect and
  quote supporting Bible passages. This is a real topic-to-passage source, but
  its proof-text method and theological viewpoint require evaluation before it
  can receive benchmark weight.
- *Bible Readings for the Home Circle* contains roughly 200 thematic readings
  and nearly 4,000 questions answered with quoted Scripture. Its 245 encoded
  headings cover doctrine, moral life, Christian service, home life, health,
  warnings, prophecy, and other subjects. It is highly structured and directly
  recoverable as topic/question-to-verse data, but it has a pronounced
  Adventist doctrinal organization and should not be treated as neutral.

Three lesser candidates were also inspected:

- *The Expositor's Bible: Index* is a genuine subject index, but it points to
  volumes and page numbers in a commentary series rather than directly to the
  indexed Bible passages. It is potentially useful only with the full series.
- William Evans's *The Great Doctrines of the Bible* is thematically organized
  and Scripture-rich, but it is a doctrinal exposition rather than a general
  topical index.
- Richard Watson's *A Biblical and Theological Dictionary* embeds selective
  Scripture citations in explanatory entries. It may provide contextual
  retrieval hints, but should have zero benchmark voting weight.

The live search spike used only four queries and one result page per query; it
found Watson but produced many false positives. The deeper pass used
Gutenberg's official weekly metadata CSV and Library of Congress subject
headings across the complete catalog. Four records are explicitly cataloged as
`Bible -- Indexes`; two of those are the strong candidates above. This suggests
that Gutenberg was worth searching deeply, but the remaining catalog is
unlikely to contain another broad Nave-equivalent under an obvious catalog
description.

### Google Books catalog spike, including study Bibles

The Google Books spike was deliberately broader than the Gutenberg search. It
used 74 queries, including exact-title, topical index, proof-text, Bible
dictionary, handbook, study Bible, reference Bible, chain-reference Bible,
annotated Bible, self-interpreting Bible, marginal-reference, and
cross-reference searches.

The runner requested up to three result pages per query, cached every response,
and retained only English `filter=full` records whose `accessInfo.publicDomain`
field was true. The active query plan uses 144 cached API result pages:

- 1,879 unique full-view volumes;
- 1,865 volumes marked public domain in the United States;
- 1,524 provisional works after bibliographic grouping;
- 900 records for which the API says a PDF is available;
- only 3 records for which the API says an EPUB is available; and
- only 52 records with any Google Books rating count.

The ratings coverage is too sparse to be a useful quality signal. Search
ranking is also noisy: a loose text filter finds 325 possible study/reference
Bible records, but many are periodicals, histories, teaching manuals, or books
that merely mention a reference Bible. The API output is therefore a discovery
catalog, not a quality ranking.

Eleven additional `intitle` study/reference-Bible queries added only 16 unique
volumes, none of which was a stronger candidate. The 24 records matched by
those queries were mostly dictionaries, bibliographies, and books that mention
study Bibles rather than having those phrases in their own titles. In this
corpus, Google's exact-title operator was markedly less useful than looser
phrase searches followed by local title screening.

The study-Bible branch nevertheless found three unusually strong sources:

| Work | What it contributes | Independence/bias caution | Current verdict |
| --- | --- | --- | --- |
| Harold E. Monser, *The Cross-Reference Bible* (1910) | A multi-editor topical analysis with classified topic footnotes, verse-local marginal pointers, and a general index | Evangelical Christian framing; R. A. Torrey was one of several revisers, so it is not wholly independent of Torrey's textbook | Strong new public-domain silver-source candidate |
| Frank C. Thompson, *The Marginal Chain-Reference Bible* (1908) | Verse-local topic labels, chains of selected references, repeated labels on additional relevant verses, and an alphabetical subject index | Explicitly harmonized with the evangelical thought of its period; acknowledges use of commentaries and earlier topical works | Strong public-domain source, but parse and dependency-audit the original edition |
| Orville and Anna Nave, *The Student's Bible* (1907) | More than 30,000 verse-margin annotations plus subject footnotes and an index-concordance; its preface says every verse was topically analyzed | Same compiler and topical tradition as Nave's *Topical Bible* | Excellent reverse-mapping aid, but not an additional independent vote |

Other study-Bible results are less suitable as benchmark votes:

- The 1909 *Scofield Reference Bible* has a connected topical-reference system
  and topical study material, but its doctrinal annotations and dispensational
  framework make it better suited to a bias/robustness audit than to a neutral
  benchmark vote.
- John Brown's *Self-Interpreting Bible* is a substantial public-domain
  commentary and cross-reference resource. It may help construct context
  explainers, but it is not primarily a controlled topic-to-verse index.
- Arno C. Gaebelein's *Annotated Bible* is commentary rather than a broad
  topical index and carries its own strong theological framing.
- Ordinary marginal-reference Bibles provide related-passage graphs without
  naming the relationship. They may support later context retrieval, but they
  do not directly supply topic labels.

The exact 1908 Thompson, 1907 Nave, and 1910 Monser editions all have
downloadable Internet Archive OCR. This matters because the Google Books API
correctly exposed the records but Google's direct PDF endpoint presented a
CAPTCHA during automated download.

The strongest non-study-Bible discovery was Charles Simmons's *A Scripture
Manual, Alphabetically and Systematically Arranged* (inspected 1872 edition).
It contains 750 numbered topics with directly quoted KJV proof texts,
cross-links, and an alphabetical index. Its coverage includes doctrines,
duties, virtues, sins, vices, and social conduct. It is a serious
topic-to-passage source, but its stated purpose is to oppose religious errors
and vices, so its topic selection and proof-text framing need a viewpoint
audit. A valid 539-page, 20 MB public-domain Google Books PDF has been saved
locally.

Local spike artifacts:

- `external-data/scripts/spike_google_books_topical_sources.py`
- `external-data/derived-untracked/topical-indexes/google-books-spike/public-domain-candidates.csv`
- `external-data/derived-untracked/topical-indexes/google-books-spike/public-domain-works.json`
- `external-data/derived-untracked/topical-indexes/google-books-spike/run-metadata.json`

Sources:

- https://developers.google.com/books/docs/v1/using
- https://archive.org/details/marginalchainre00thomgoog
- https://archive.org/details/crossreferencebi00mons
- https://archive.org/details/studentsbible0000orvi

### 4. Dictionary of Bible Themes / The Complete Topical Guide to the Bible

- **Form:** more than 2,000 topics with definitions, hierarchical subtopics,
  key references, additional references, and cross-references.
- **Scale:** more than 120,000 Scripture references.
- **Editorial basis:** Martin H. Manser led a team of about 100 contributors;
  the work had a general editor and multiple consultant editors.
- **Organization:** nine numbered top-level families covering God, Jesus
  Christ, the Holy Spirit, creation, humanity, sin and salvation, God's people,
  the life of the believer, and last things.
- **License/access:** the Scripture index is copyrighted. The hierarchy and
  entries are browsable on Bible Gateway, and the book is commercially
  available.
- **Strengths:** modern expert editing, definitions, hierarchy, extensive
  references, and especially close alignment with our moral-trait extraction.
- **Weaknesses:** not suitable for bulk copying without permission; contains
  theological synthesis that can go beyond what a passage explicitly says.
- **Best role:** manually sampled gold reference and taxonomy design source.

Its `8200 The character of the believer` branch contains many virtue
candidates, including generosity, gentleness, holiness, honesty, humility,
kindness, patience, purity, self-control, and wisdom. Its `8700 Threats to the
life of faith` branch contains many vice candidates, including dishonesty,
envy, hypocrisy, jealousy, pride, selfishness, and self-justification. Not
every entry in either branch is necessarily a moral trait under our schema, so
the lists still require curation.

Sources:

- https://www.biblegateway.com/resources/dictionary-of-bible-themes/toc
- https://www.biblegateway.com/resources/dictionary-of-bible-themes/8000-life-believer
- https://www.biblegateway.com/blog/2017/08/the-complete-topical-guide-to-the-bible-an-interview-with-martin-h-manser/

### 5. Monser's Cross-Reference Bible

- **Form:** verse-local marginal topic pointers, classified topical footnotes,
  cross-references, and a general index.
- **Scale:** the 1910 edition is 2,414 pages. Its preface says each topical
  footnote contains nearly all important references on its subject, classified
  under headings and subheadings.
- **Editorial basis:** Harold E. Monser was editor-in-chief. Old Testament
  proofs were reviewed by John R. Sampey, F. C. Eiselen, and R. A. Torrey; New
  Testament proofs by A. T. Robertson, Andrew C. Zenos, and Torrey. The
  preface says passages were read and the classification built from the
  material rather than from a predetermined theological outline.
- **License/access:** the 1910 edition is public domain in the United States.
  Internet Archive provides the scan, searchable OCR, EPUB, and PDF.
- **Strengths:** direct topic-to-verse data, multiple named reviewers,
  subtopic structure, verse-local reverse pointers, and the American Standard
  Version rather than the KJV.
- **Weaknesses:** the editors' claim to be undenominational should not be
  mistaken for viewpoint neutrality. The team is historically evangelical,
  Monser retained final classification authority, and Torrey's participation
  creates partial dependence on Torrey's topical textbook.
- **Best role:** a major open silver-standard source with explicit provenance
  and a dependency adjustment when combined with Torrey.

Sources:

- https://archive.org/details/crossreferencebi00mons
- https://books.google.com/books?id=_It7AAAAMAAJ

### 6. Thompson Chain-Reference Bible

- **Form:** verse-local topic tags, forward chains, an alphabetical subject
  index, and collateral parallel-passage references.
- **Scale of the inspected 1908 edition:** its own explanation says it has
  about 100,000 topical and collateral references; topic chains normally
  contain five to twenty selected texts; and about 40,000 additional verse
  locations repeat a topic outside its main chain.
- **Editorial basis:** Frank C. Thompson describes fifteen years of topical
  study and credits Laura Boughton Thompson's continuing collaboration. He
  also acknowledges using major commentaries and many earlier topical
  arrangements.
- **License/access:** the original 1908 edition is public domain in the United
  States and has downloadable OCR, EPUB, and PDF. Current commercial editions
  are expanded and copyrighted, so their advertised topic counts must not be
  projected backward onto the 1908 edition.
- **Strengths:** its margin assignments are almost exactly the verse-to-topic
  mapping we need; its short chains prioritize representative references; and
  the public-domain original can be parsed wholesale.
- **Weaknesses:** Thompson says he aimed to keep the work in harmony with the
  evangelical thought of his age. The labels are intentionally suggestive
  rather than exegetical, and its use of earlier topical works creates unknown
  source dependencies.
- **Best role:** a large open editorial signal after parsing and overlap
  analysis, plus a strong source for verse-local gold samples.

Sources:

- https://archive.org/details/marginalchainre00thomgoog
- https://books.google.com/books?id=MWpMsQwiPvAC
- https://www.digitalhumanities.org/dhq/vol/6/2/000137/000137.html

### 7. Nelson's Topical Bible Index

The exact 2010 red-letter edition of *The New Strong's Expanded Exhaustive
Concordance of the Bible* (ISBN 9781418541682) includes a complete topical
index in addition to its word concordance and expanded Hebrew and Greek
dictionaries. That topical material is also published separately as *Nelson's
Topical Bible Index*.

- **Form:** topics and subtopics with Scripture references, context summaries,
  and brief definitions.
- **Scale:** more than 8,000 topics and subtopics covering names, places,
  things, concepts, events, and doctrines.
- **Editorial basis:** attributed to Thomas Nelson and published separately in
  1995/1996. Available evidence does not identify an individual compiler or say
  that it derives from Nave, Torrey, or Manser. Treat it as provisionally
  independent until its preface, acknowledgments, and copyright page have been
  inspected.
- **License/access:** copyrighted. It is available inside Strong's, in print as
  *Nelson's Quick Reference Topical Bible Index*, and as a digital Logos
  Research Edition.
- **Strengths:** substantially larger topic vocabulary than the Dictionary of
  Bible Themes; contextual summaries rather than bare references; topic,
  person, place, event, and doctrine distinctions may help us test extraction
  boundaries.
- **Weaknesses:** no open bulk dataset, unclear editorial lineage, KJV/Thomas
  Nelson study tradition, and the 66-book Protestant canon.
- **Best role:** licensed or manually sampled editorial benchmark. If its
  lineage proves independent, it deserves its own source vote in the silver+
  standard.

Sources:

- https://www.thomasnelson.com/p/strongsconcordance/
- https://www.logos.com/product/1210/nelsons-topical-bible-index
- https://www.everand.com/book/170449161/Nelson-s-Quick-Reference-Topical-Bible-Index

### 8. Logos Bible Study Platform

Logos is probably the expensive, comprehensive study tool being recalled. Its
Topic Guide and Factbook expose concise topic definitions, related topics, and
`Related Verses`, which Logos describes as verses where a topic is prominent
or directly addressed. It can save those results as passage lists. Logos also
collates dictionaries, sermons, journals, media, and other resources from a
user's library.

Logos is a platform and proprietary data ecosystem, not a directly reusable
topic dataset. Results can depend on the user's library, and there is no public
bulk export interface for its controlled vocabulary and related-verse data.
It is therefore better for spot-checking difficult benchmark items than for
constructing the whole benchmark.

Sources:

- https://support.logos.com/hc/en-us/articles/360016688791-Topic-Guide
- https://support.logos.com/hc/en-us/articles/360017893592-How-do-I-use-Guides-in-Logos

### 9. Derived indexes that are not independent evidence

Some newer topical indexes combine the sources above. For example, the Berean
Standard Bible Topical Index says its topics are derived from Nave's and
OpenBible.info. Such resources may be convenient to read, but should not be
counted as an additional independent vote when measuring source agreement.

## What a reverse lookup actually produces

Topic indexes are normally organized as topic to references. Our evaluation
needs the reverse: passage to topics. That inversion is straightforward after
normalizing book names, versification, and ranges, but it is not enough merely
to ask whether two ranges overlap.

An initial reversal of the current OpenBible archive against existing pilot
passages illustrates both its value and its noise:

- Amos 5:21-24 surfaced `justice`, `exploitation`, and `fair`.
- Luke 18:9-14 surfaced `self-righteousness`, `being proud`, `arrogance`, and
  `conceit`.
- James 3:13-18 surfaced `wisdom`, `gentleness`, `jealousy`, `envy`, and
  `selfish ambitions`, but also several weak or inappropriate labels.
- Other pilot passages accumulated popular-query artifacts such as `being
  overweight`, `dancing at a wedding`, and `liberals`.

Broad source references also create false matches. A topic attached to all of
Exodus 20 overlaps the target Exodus 20:8-11 even when its actual concern is a
different commandment. The importer therefore needs to preserve reference
specificity and distinguish:

- an exact verse or range inside the target;
- a source range equal to the target;
- a source range that contains much more than the target; and
- a partial boundary overlap.

## Proposed benchmark design

### Phase 1: open silver dataset

1. Ingest Nave, Torrey, and OpenBible while preserving source, original label,
   hierarchy, reference, and any source-provided score.
2. Normalize all references to one canonical verse-ID system.
3. Invert each index into passage-to-topic candidates.
4. Record source agreement rather than flattening the sources into one list.
5. Map source labels to the project's controlled topic taxonomy using an
   explicit alias table; never discard the original labels.
6. Down-weight OpenBible's low-score labels and mappings whose source range is
   much broader than the target passage.

### Phase 2: human-adjudicated gold set

For a stratified set of passages:

1. start from the union of open-source candidates;
2. consult Nelson's Topical Bible Index, the Dictionary of Bible Themes,
   Thompson, and Logos;
3. mark each normalized topic as `required`, `acceptable`, `too broad`,
   `unsupported`, or `context-only`;
4. record narrower/broader relationships rather than treating every wording
   difference as a disagreement; and
5. allow a human reviewer to add a clearly supported topic missed by every
   index.

Keep prompt-development passages separate from a final held-out test set. If
we rewrite the extraction prompt while looking at all benchmark answers, the
benchmark will measure prompt memorization rather than general extraction
quality.

### Phase 3: model and prompt comparison

Measure at least:

- recall of required topics;
- precision after counting unsupported topics;
- hierarchical credit for a valid parent or child topic;
- label-normalization accuracy;
- proposal quality when no controlled label fits;
- cost, latency, invalid-JSON rate, and output stability.

This lets us test prompt techniques such as separating passage comprehension
from taxonomy normalization, requiring evidence before label selection, or
giving models a constrained candidate list.

## Virtue and vice evaluation

The Dictionary of Bible Themes offers an excellent starting vocabulary, but a
topic's placement under `character` or `threats` is not itself enough to make a
valid passage-level trait extraction. The model still has to establish that:

- the target passage actually supports the quality;
- the passage evaluates it positively or negatively;
- the bearer and sense are correctly identified; and
- the label is a quality, disposition, or enduring orientation rather than a
  person, event, object, doctrine, or isolated act.

Thus an index can provide candidate labels and verse evidence, while our richer
trait objects remain a separate evaluation task.

## Limits and canon coverage

Topical classification is interpretive. Source agreement is evidence of a
stable conventional reading, not proof that every label is objectively
correct. Sources also differ in theology, historical vocabulary, granularity,
and whether they index explicit subject matter or broader doctrinal relevance.

The Inclusive Bible includes deuterocanonical books. Nave, Torrey, and the
OpenBible archive appear oriented around the 66-book Protestant canon, so they
cannot provide whole-corpus coverage for this project. We will need a separate
human-curated sample or a licensed Catholic/academic reference source for the
deuterocanonical books. Logos/Verbum may help with manual research, but it does
not solve the open-dataset gap.

## Recommended next experiment

Build a small importer for the current OpenBible archive and the public-domain
Nave and Torrey editions, then produce source-separated topic candidates for
the twelve micro-calibration passages. Human-adjudicate perhaps four diverse
passages first. That is enough to determine:

- how much the three indexes agree;
- how much taxonomy normalization work is needed;
- whether topic extraction meaningfully separates the cheaper models; and
- whether the resulting prompt lessons transfer to virtue, vice, and teaching
  extraction.

Topic extraction is a useful proxy for passage comprehension and controlled
label selection. It will not by itself validate teaching extraction, because
teachings additionally require proposition formation, scope preservation,
atomicity, and deduplication.
