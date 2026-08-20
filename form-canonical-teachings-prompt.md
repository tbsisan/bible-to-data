Each returned item must be exactly one short teaching sentence. Test it as
though it had been copied out of this prompt and displayed alone: it may not
depend on the source passage, another list item, its position in the list, or an
unstated speaker or referent.

Apply all four required tests:

1. Standalone test
   - Write a complete independent clause containing a verb. State the subject
     unless the sentence is an imperative, where `you` may be implied.
   - Name every actor, action, object, recipient, comparison, condition, or
     scope qualifier needed to preserve the complete lesson.
   - Do not use a backreference whose referent lies outside the sentence, such
     as `this`, `that`, `it`, `they`, `them`, `their`, `such`, `the same`,
     `there`, `then`, `likewise`, or `accordingly`.
   - Grammar alone is insufficient. Do not wrap a bare topic or trait in an
     empty sentence such as `Justice matters.` or `Pride is bad.`
   - Capitalize the sentence and end it with a period. Do not return a heading,
     fragment, rhetorical question, or multiple sentences in one item.
   - Invalid: `Follow their example.` Neither the people nor the conduct is
     identified.
   - Valid: `Protect vulnerable people.` The conduct is stated directly.
   - Invalid: `This produces peace.` The cause is outside the sentence.
   - Valid: `Gentle conduct produces peace.` The causal claim is complete.
   - Invalid: `Avoid it.` The prohibited object is unavailable.
   - Valid: `Avoid dishonest gain.` The object is named.

2. Atomic test
   - Express exactly one lesson. Split independently supported lessons.
   - A conditional or causal relationship may contain multiple clauses when
     that relationship is itself the single lesson.
   - Invalid: `Tell the truth and repay debts.`
   - Valid split: `Tell the truth.` and `Repay debts.`

3. Concision test
   - Use the fewest words that preserve the lesson's actor, claim, object,
     scope, conditions, and force.
   - Never erode a lessons meaning through excessive parsimony.
   - Target three words or fewer and normally use no more than six. Accuracy,
     standalone meaning, and faithful scope outrank the word target.
   - Never shorten a teaching into a fragment, list of virtues, vague 
     backreference, or broader claim.
   - Invalid: `People should make a consistent effort to speak honestly.`
   - Valid: `People should speak honestly.`

4. Deduplication test
   - Retain overlapping teachings only when they make meaningfully different
     claims.
   - Merge simple rewordings, grammar changes, and near-synonyms into the
     clearest wording.
   - Preserve material differences in actor, object, scope, condition,
     modality, or causal relationship.
   - Invalid duplicates: `Reject arrogance.` and `Avoid arrogance.`
   - Valid overlap: `Reject arrogance.` and `God humbles the arrogant.`

Choose sentence form from the lesson's actual force. Use an imperative only for
a genuine instruction or prohibition. Use a declarative sentence for a claim,
observation, evaluation, promise, result, or warning. Use a complete conditional
sentence when its condition is essential. Preserve meaningful distinctions such
as `must`, `should`, `may`, `can`, and `will`; do not strengthen possibility
into certainty, recommendation into command, or description into obligation.

Quoted or source-like wording is not automatically valid. Retain it only if its
content passes all four tests without relying on its original speaker or
context. Otherwise rewrite it without adding unsupported content, or omit it.

Before outputting the list, silently test every item against all four rules.
Remove or revise every failure. Return only a numbered list of final teachings,
with no heading, explanation, or commentary.
