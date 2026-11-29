# Conduct taxonomy v3: how the "How to live" teachings are grouped

**Historical v3, superseded by the [reader release](reader-release.md) on 2026-11-26.** This document defines every
category, the rule that decides where a teaching goes, and the overlaps that
remain. The codebook (`gospel-coding/codebook.txt`) and navigation file
(`gospel-coding/teaching-hierarchy.json`) implement it. Every change from the
previous live version is listed, with reasons, in
`gospel-coding/taxonomy-v3-2026-11-24.json`.

To undo it, restore `gospel-coding/` and `gospel-explorer/data.json` from
`external-data/derived-untracked/gospel-explorer/pre-taxonomy-v3-20261124/`.

## The rule

Each teaching has **one home**, chosen by **the act the hearer is asked to do
or avoid**. Who is involved, which words appear and where it happens do not
decide it. Money can be the gift, the thing stolen or the rival to God. A child
can be welcomed, protected or held up as a model of humility. Those are
different teachings and they live in different places.

When a teaching could fit more than one category, ask these questions in
order and stop at the first yes:

1. Is it about sexual conduct, marriage, or duties to one's own family?
   → **Sex, marriage & family**
2. Does it forbid preying on, mistreating or misleading someone weaker
   (widows, dependents, "little ones")? → **Love & compassion › Protecting the vulnerable**
3. Is it about giving others what they are owed: truth, their property, a
   fair hearing, loyalty, civic dues? → **Honesty & justice**
4. Is it about matching profession and practice, or about religious rules
   overriding doing good? → **Hypocrisy & religious rules**
5. Is it about responding to someone who has wronged or opposed you by
   releasing, sparing, not striking back or reconciling, or about curbing
   anger and violence? → **Forgiveness & peace**
6. Is it about actively doing someone good: goodwill, compassion, giving,
   welcome? → **Love & compassion**
7. Is it about your own rank, or how you regard other people's faults and
   standing? → **Humility & service**
8. Is it about your attitude to wealth, or how you use money?
   → **Money & possessions**
9. Is it about your heart, intentions and self-discipline?
   → **Character & self-discipline**
10. Is it practical wisdom or discernment? → **Wisdom & discernment**

The order settles real overlaps. For example, "devouring widows' houses" is
also a kind of theft (question 3), but question 2 catches it first, because
the text's point is the victim's weakness.

## The compassion space

The old tree blurred five ideas: love, mercy, compassion, generosity and
welcome. Each now has a definition that turns on a different act:

| Category | The act | Belongs here | Does not belong here |
|---|---|---|---|
| **Love for neighbor & enemy** (9 teachings, 19) | Goodwill, without naming a particular need | Love your neighbor, enemies, one another; the Golden Rule; bless, pray for and do good to those who hate you | A specific gift or visit (see below) |
| **Compassion for the suffering** (3, 12) | Being moved by suffering and coming to the sufferer | Passages where the text names compassion (Jesus "moved with compassion", the Samaritan); visiting the sick and prisoners | A healing or a gift where no compassion is named |
| **Giving to those in need** (7, 24) | Material help | Food, drink, clothing, money, loans | Inviting someone because they would not normally be invited (welcome) |
| **Welcome & inclusion** (6, 15) | Receiving someone into your home, table or group | Strangers, sinners and outcasts, children, outsiders doing good, guests who cannot repay | Everything that happens to an outsider. A centurion praised for faith is a faith teaching |
| **Protecting the vulnerable** (3, 8) | Not preying on, mistreating or misleading the weaker | Devouring widows' houses; beating dependents; causing little ones to stumble | Someone who is poor, sick or young but not being harmed |
| **Forgiveness & mercy** (under Forgiveness & peace) (2, 14) | Releasing what someone owes or deserves | Forgive; be merciful: spare, pardon, refuse to condemn | Relief of suffering, even when the text calls it "mercy" |

Counts are teachings, then passage associations.

**Mercy is the key boundary.** In the Gospels the word covers two different
acts. Most of the mercy passages are about sparing and releasing: Joseph
sparing Mary disgrace (Matthew 1:19), the forgiven debtor who should have had
mercy (Matthew 18:33), and "neither do I condemn you" (John 8:11). The general
calls to "be merciful" sit in the same family. Luke 6:36 follows "he is kind
toward the unthankful and evil". So mercy now lives with forgiveness, not
compassion.

**A word is not a category.** The Samaritan "showed mercy" (Luke 10:37), but
what he did was bind wounds and pay for care. That is coded as compassion,
not mercy. Hosea's "I desire mercy, not sacrifice" (Matthew 9:13; 12:7) is an
argument about which duty comes first. It sits under People before religious
rules.

### Test passages

- **The Samaritan (Luke 10:25–37):** love your neighbor (Love); be a
  neighbor to whoever needs you (Love); his binding of wounds (Compassion). No
  mercy code.
- **Sheep and goats (Matthew 25:31–46):** feeding, drink and clothing
  (Giving); visiting the sick and prisoners (Compassion); taking in the
  stranger (Welcome). That is six named duties in three categories, with no
  extra generic code.
- **The guest list (Luke 14:12–14):** "when you make a feast, ask the poor, the
  maimed, the lame, or the blind" is about who comes to the table, so it is
  Welcome.
  Luke 3:11, sharing a spare coat and food, is Giving.
- **Sabbath healings (e.g. Luke 14:1–6):** the teaching is that human need
  outranks the rule, so it is Hypocrisy & religious rules › People before
  religious rules. A healing counts as compassion only where the text names
  it (Mark 1:41).
- **Enemies (Matthew 5:44; Luke 6:27–28, 35):** love, do good, bless and
  pray are four named duties, all in Love. Not striking back (Matthew
  5:38–42) is restraint, so it is Forgiveness & peace › Not retaliating.
  Jesus' "Father, forgive them" (Luke 23:34) is one act, coded once as prayer
  for persecutors.
- **Children:** "Allow the little children, and don't forbid them to come to
  me" and "whoever receives one such little child in my name" are now two
  teachings, both under Welcome.
  Becoming humble like a child is Humility. Causing "one of these little ones
  to stumble" is Protecting the vulnerable.

## All conduct families

| Family | Categories (teachings / associations) | Total |
|---|---|---:|
| **Love & compassion** | Love for neighbor & enemy 9/19 · Compassion for the suffering 3/12 · Giving to those in need 7/24 · Welcome & inclusion 6/15 · Protecting the vulnerable 3/8 | 28 / 78 |
| **Honesty & justice** | Truthful speech 6/15 · Not stealing or cheating 4/12 · Fair judgment 4/6 · Faithfulness & trust 3/11 · Civic duty 2/4 | 19 / 48 |
| **Forgiveness & peace** | Forgiveness & mercy 2/14 · Not retaliating 2/6 · Reconciliation & peacemaking 3/6 · Anger, insults & murder 3/9 | 10 / 35 |
| **Hypocrisy & religious rules** | Practicing what you preach 3/15 · People before religious rules 4/16 | 7 / 31 |
| **Humility & service** | Humility 4/9 · Service over status 2/11 · Not judging or despising others 4/9 | 10 / 29 |
| **Character & self-discipline** | The heart 6/15 · Resisting wrongdoing 2/6 · Pursuing goodness 3/4 | 11 / 25 |
| **Sex, marriage & family** | (no subcategories) | 6 / 21 |
| **Money & possessions** | Greed & attachment to wealth 6/15 · Using money well 3/4 | 9 / 19 |
| **Wisdom & discernment** | (no subcategories) | 7 / 9 |
| **Total** | | **107 / 295** |

Two boundaries outside the compassion space are worth knowing:

- **"Do not judge" vs. "judge justly."** Condemning or looking down on people
  (Matthew 7:1–5; Luke 18:9) is self-exaltation, so it sits under Humility &
  service. Judging a case fairly (John 7:24, 51) is under Honesty & justice ›
  Fair judgment.
- **Giving vs. money.** Giving to someone in need is under Love &
  compassion. Money & possessions holds what wealth does to you (greed,
  hoarding, serving it) and how to use it (the widow's offering, using wealth
  for others).

Use `python3 external-data/scripts/show_teaching_tree.py --codes` for every
teaching with its count. Use `--family love` to see the passages too.

## Known overlaps (candidates if multi-categorization is adopted later)

Single-home placement is a choice, not a claim that the other reading is
wrong. These teachings have a strong second home. None is counted twice.

| Teaching | Home | Also plausible |
|---|---|---|
| Love your enemies; bless and pray for persecutors | Love for neighbor & enemy | Forgiveness & peace |
| Be merciful | Forgiveness & mercy | Love & compassion |
| Put human need above Sabbath rules | People before religious rules | Compassion for the suffering |
| Invite those who cannot repay you | Welcome & inclusion | Giving to those in need |
| Welcome and shelter strangers | Welcome & inclusion | Giving (it sits in Matthew 25's list of needs) |
| Do not exploit the vulnerable (widows' houses) | Protecting the vulnerable | Not stealing or cheating |
| Do not load others with burdens | People before religious rules | Protecting the vulnerable |
| Use what you are entrusted with faithfully | Faithfulness & trust | Money & possessions |
| You cannot serve God and money; wealth endangers entry to the kingdom; renounce possessions | Money & possessions | God & faith (allegiance, kingdom entry) |
| Act on what you hear (deeds, not words) | Practicing what you preach | God & faith › do God's will, which is already coded separately where present |
| Restitution (Zacchaeus) | Not stealing or cheating | Reconciliation & peacemaking |

## What changed

**From the live tree of 2026-11-20:**

- **Families:** 11 families become 9. The four catch-alls are dissolved:
  - Honesty & integrity;
  - Self-mastery;
  - Justice & judging others;
  - Society, law & authority.
  "Do not judge" and "judge justly" are separated. Anger, insults and murder
  now sit with forgiveness and peace.
- **Love & compassion:** 3 subcategories become 5. Mercy moves to
  forgiveness. Welcome children moves from Family to Welcome. Hosting those
  who cannot repay moves from Money to Welcome. Giving to the poor moves from
  Money to Giving.
- **Realm moves:** seven teachings change sides. Five become conduct:
  - prayer for persecutors;
  - "blasphemies" in the vice lists, read as slander;
  - faithfulness (Matthew 23:23);
  - celibacy;
  - not blaming sufferers.

  Two become God & faith:
  - wisdom vindicated by her children;
  - "interpret this time".
- **Codes:** three new teachings split out bundled ones:
  - do good to those who hate you;
  - do not keep children from Jesus;
  - do not mistreat those under your authority.
- **Passage fixes:** 14 edits, all listed with reasons in the manifest.
  Among them, the three temple-cleansing scenes no longer count as
  exploitation of the vulnerable, and three double counts are removed
  (Matthew 10:42, Luke 3:11, Luke 23:34).

**From the 2026-11-24 proposal (`conduct-proposal.md`):** this version adopts
its rule (classify by the act asked) and most of its evidence flags. It
differs in four places:

- Mercy goes with forgiveness, not neighbor-love.
- Compassion and material giving are split into separate categories.
- Prayer for persecutors moves to enemy-love.
- The money teachings stay in conduct instead of moving to God & faith.

## Open calls

These are judgment calls left as they are, recorded in the manifest:

- **"Give food to those who lack it" counts five feeding miracles** beside
  Matthew 25:35 and Luke 3:11. The compassion in those scenes is already
  coded under Compassion. Removing them would take the count from 7 to 2.
- **Mark 14:7** ("whenever you want to, you can do them good") is counted
  as giving to the poor, though it is an affirmation, not an instruction.
- **John 8:31–47** is counted as "do not murder" and "speak truthfully".
  Both come from Jesus' polemic about the devil.

## Verify

```sh
python3 external-data/scripts/gospel_coding.py build
python3 external-data/scripts/check_gospel_taxonomy.py
python3 external-data/scripts/check_gospel_hierarchy.py
node external-data/scripts/check_gospel_metrics.js
python3 external-data/scripts/check_gospel_unbundling.py
python3 external-data/scripts/check_gospel_explorer.py
```
