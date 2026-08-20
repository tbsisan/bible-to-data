Every `teachings[].teaching` value must be exactly one short teaching sentence
and pass all four tests below. Test each value as though it had been copied out
of the JSON by itself: it may not rely on `passage_teaching`, `notes`, the source
passage, another teaching in the array, or the order of the teachings.

1. **Standalone test** — a reader who has not read the passage can understand
   the complete lesson from this sentence alone.
   - Write a complete independent clause containing a verb. State the subject
     unless the sentence is an imperative, where `you` may be implied.
   - Name any actor, action, object, recipient, comparison, condition, or scope
     needed to preserve the lesson. Do not remove a necessary qualifier merely
     to make the sentence shorter or more universal.
   - Do not use a pronoun or backreference whose referent lies outside the
     sentence. Watch especially for `this`, `that`, `it`, `he`, `she`, `they`,
     `them`, `his`, `her`, `their`, `such`, `the same`, `the former`, `the
     latter`, `here`, `there`, `then`, `thus`, `likewise`, and `accordingly`.
     Generic words such as `you`, `people`, `others`, or `neighbors` are allowed
     when their meaning is complete within the sentence.
   - Sentence grammar is necessary but not sufficient. Do not disguise a bare
     topic, virtue, or vice as a teaching with an empty wrapper such as `Justice
     matters.` or `Pride is bad.` The predicate must contribute a substantive,
     passage-supported lesson.
   - Use standard sentence capitalization and end with a period. Do not return a
     heading, noun phrase, infinitive phrase, rhetorical question, or multiple
     sentences in one string.
   - Invalid: `Follow their example.` Neither the people nor the conduct is
     identified.
   - Valid: `Protect vulnerable people.` The conduct is stated directly.
   - Invalid: `This produces peace.` The cause lies outside the sentence.
   - Valid: `Gentle conduct produces peace.` The causal claim is complete.
   - Invalid: `Avoid it.` The prohibited object is unavailable.
   - Valid: `Avoid dishonest gain.` The object is named.
2. **Atomic test** — the sentence expresses exactly one lesson. Split a compound
   when each part is independently supported and meaningful. A conditional or
   causal relationship may contain more than one clause when the relationship
   itself is the single lesson.
   - Invalid: `Tell the truth and repay debts.`
   - Valid split: `Tell the truth.` and `Repay debts.`
   - Valid single relationship: `Dishonesty destroys trust.`
3. **Concision test** — use the fewest words that preserve the lesson's actor,
   action or claim, object, scope, conditions, and force. Target three words or
   fewer and normally use no more than six. Accuracy, standalone meaning, and
   faithful scope outrank the word target; never create a fragment, vague
   backreference, or broadened claim merely to save words. A one-word imperative
   is allowed (very rarely) only when it conveys the complete standalone lesson 
   and is not merely a virtue, vice, or topic label.
   - Invalid: `People should make a consistent effort to speak honestly.`
   - Valid: `People should speak honestly.`
4. **Deduplication test** — compare the teaching against every other reusable
   teaching in the record. Retain overlap only when the sentences make
   meaningfully different claims. Merge simple rewordings, grammar changes, and
   near-synonyms into the single clearest wording. Do not merge differences in
   actor, object, scope, condition, modality, or causal relationship when those
   differences materially change the lesson.
   - Invalid duplicates: `Reject arrogance.` and `Avoid arrogance.`
   - Valid overlap: `Reject arrogance.` and `God humbles the arrogant.`

Choose sentence grammar form from the passage's actual teaching mode:

- Use an imperative for a genuine instruction and a negative imperative for a
  genuine prohibition.
- Use a declarative sentence for a claim, observation, evaluation, promise,
  result, or warning.
- Use a complete conditional sentence when the condition is essential to the
  lesson.
- Preserve meaningful force expressed by words such as `must`, `should`, `may`,
  `can`, and `will`. Do not strengthen possibility into certainty,
  recommendation into command, or description into obligation.

Quoted wording is neither automatically valid nor invalid. Keep it only when
its content passes all four tests without depending on the quotation's speaker
or surrounding passage. Otherwise rewrite it without adding unsupported
content, or omit it.

