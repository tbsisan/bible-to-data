# Conduct taxonomy v3: summary of changes

2026-11-24. A short account of how the "How to live" teaching taxonomy changed.
The full definitions, the decision key and the known overlaps are in
[`conduct-taxonomy.md`](conduct-taxonomy.md). Every passage edit, with its
reason, is in
[`../gospel-coding/taxonomy-v3-2026-11-24.json`](../gospel-coding/taxonomy-v3-2026-11-24.json).

**Status:** this round was meant as planning, but the changes were applied to
the live coding and explorer. Nothing has been reverted. To undo them:

- restore `gospel-coding/` and `gospel-explorer/data.json` from
  `external-data/derived-untracked/gospel-explorer/pre-taxonomy-v3-20261124/`;
- undo the doc edits by hand.

## The core change

One rule now decides placement: **each teaching gets one home, chosen by the
act it asks of you**. Who is involved and which words appear do not decide it.
When a teaching could fit two places, a fixed order of questions settles it.

For example, "devouring widows' houses" is technically theft. It goes under
Protecting the vulnerable, because the point of the text is the victim's
weakness.

## The compassion space

Previously "love", "mercy", "compassion", "generosity" and "welcome" blurred
together. Now each turns on a different act:

| Category | The act | Example |
|---|---|---|
| **Love for neighbor & enemy** | Goodwill, without a specific need named | Love your neighbor; love, bless, pray for and do good to enemies |
| **Compassion for the suffering** | Being moved by suffering and coming to the sufferer | Jesus "moved with compassion"; visiting the sick and prisoners |
| **Giving to those in need** | Material help | Food, drink, clothing, giving to the poor, lending |
| **Welcome & inclusion** | Receiving people into your home, table or group | Sinners and outcasts, strangers, children, guests who can't repay |
| **Protecting the vulnerable** | Not preying on the weaker | Widows' houses, abusing dependents, leading "little ones" astray |

**Mercy moved out of Love** and into a new **Forgiveness & peace** family. In
the Gospels, "mercy" mostly means sparing and releasing:

- Joseph sparing Mary;
- the forgiven debtor;
- "neither do I condemn you".

Where the text says "mercy" but means relief of suffering, as with the
Samaritan, it is coded as compassion.

## The other families

Four catch-all families were broken up:

- Honesty & integrity;
- Self-mastery;
- Justice & judging others;
- Society, law & authority.

That leaves 9 conduct families:

- **Love & compassion:** the five categories above.
- **Forgiveness & peace:** forgiveness and mercy; not retaliating;
  reconciliation; anger, insults and murder. Matthew 5:21–26 now lands in one
  family instead of three.
- **Honesty & justice:** truthful speech; not stealing or cheating; fair
  judgment; faithfulness and trust; civic duty.
- **Humility & service:** humility; service over status; not judging or
  despising others. This separates "Do not judge", which is about looking down
  on people, from "Judge justly", which is about fair hearings and now sits
  under Honesty & justice.
- **Hypocrisy & religious rules** (new): practicing what you preach; people
  before religious rules (the Sabbath healings, Corban, "weightier matters").
- **Character & self-discipline:** the heart; resisting wrongdoing; pursuing
  goodness.
- **Money & possessions:** greed and attachment; using money well. Giving to
  the poor moved into Love & compassion.
- **Sex, marriage & family:** gained celibacy. Welcoming children moved out, to
  Welcome.
- **Wisdom & discernment.**

## Changes to the underlying coding

**Seven teachings changed sides.**

Five moved into "How to live":

- prayer for persecutors, which is enemy-love;
- the vice-list "blasphemies", which most translations render as slander;
- "faithfulness" (Matthew 23:23);
- celibacy;
- not blaming people who suffer.

Two moved into "God & faith":

- "wisdom is vindicated by her children";
- "interpret this time".

**Three bundled teachings were split:**

- "Do good to those who hate you" is now separate from "love your enemies".
- "Don't keep children from Jesus" is now separate from "receive a child in my
  name".
- "Don't abuse those under your authority" is now separate from "don't exploit
  widows".

**Fourteen passage items were corrected.** The main ones:

- The temple-cleansing scenes no longer count as exploiting the vulnerable,
  because they name no victim.
- Three double counts were removed: Matthew 10:42, Luke 3:11 and Luke 23:34.
- Luke 8:21 no longer counts as "deeds, not words".

**The totals:**

- teaching associations went from 1,036 to 1,031;
- conduct now has 107 teachings and 295 associations;
- Love & compassion has 78 associations.

## Compared with the other model's proposal

This version keeps the proposal's core rule (classify by the act asked) and
most of its passage flags. It differs in four places:

- mercy goes with forgiveness;
- compassion and material giving are separate categories;
- prayer for persecutors moves to enemy-love;
- the money teachings stay in conduct.

## Not changed

**Single home only.** Multi-categorization was not adopted. The teachings with
a strong second home are listed in the known-overlaps table in
`conduct-taxonomy.md`, ready if that changes.

**Three judgment calls were left open:**

- the five feeding miracles are counted as "feed the hungry";
- Mark 14:7 is counted as giving to the poor;
- John 8 is counted as "do not murder" and "speak truthfully".
