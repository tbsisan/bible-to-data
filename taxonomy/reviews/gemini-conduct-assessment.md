# Clean-Room Conduct Taxonomy Design (Gospel Explorer)

> **Proposal only — no workspace files edited.**  
> **Baseline anchor:** [pre-taxonomy-v3-20261124/data.json](file:///home/tbsisan/Projects/bible-to-data/external-data/derived-untracked/gospel-explorer/pre-taxonomy-v3-20261124/data.json) (101 conduct codes / 294 associations; 186 God & faith codes / 742 associations; 401 pericopes / 3,779 WEB verse positions).  
> **Source text checked:** [source.json](file:///home/tbsisan/Projects/bible-to-data/external-data/derived-untracked/gospel-explorer/source.json) (World English Bible, Protestant Edition).

---

## 1. Diagnosis: Why the Baseline Categories Felt Leaky

The pre-change baseline (13 conduct groups → 11 navigation families) suffered from four structural problems that made browsing surprising and made single-home placement feel forced:

1. **Mixed organizing axes.** Families mixed *topics* (`Money & possessions`, `Society, law & authority`), *traits* (`Honesty & integrity`, `Humility & service`, `Self-mastery`), and *recipients* (`Protecting the vulnerable`, `Welcoming outsiders`). That turned `integrity` into a 19-code catch-all (from oaths and insults to salt & light, corrupt teaching, and keeping commandments) while leaving `society` (3 codes) and `inclusion` (2 codes) as tiny shards, and stuffing almsgiving, theft, extortion, hospitality, and anti-Mammon allegiance into one `wealth` bucket.
2. **A blurred, miracle-inflated "Compassion" space — plus a misleading "Protecting the vulnerable" label.**
   - *Who you welcome* was scattered across three different families: `welcome-strangers` in Love, `welcome-children` in Family, `host-those-who-cannot-repay` in Money, and `welcome-outcasts` in Inclusion.
   - *Concrete material aid* was split between Love (`feed-hungry`, `clothe-needy`) and Money (`give-to-poor`, `give-to-askers`, `lend-*`).
   - *"Protecting the vulnerable"* did not match what readers expect under that name (see Section 3A below): its actual passages are primarily about **elites and overseers abusing authority** and **causing believers to stumble into sin**, not active defense of vulnerable groups.
   - **Biggest count distortion:** In the baseline, `show-compassion` (11) + `feed-hungry` (7) = **18 associations** inside Love, of which **14** come from Jesus's miracle narratives, weeping, prayer-for-workers, or an explicit duplicate (`Matt 10:42`). Four feeding miracles (`Matt 14`, `Matt 15`, `Mark 6`, `Mark 8`) are counted **twice** in the same family (`show-compassion` + `feed-hungry`).
   - **`show-mercy` (7) fused two distinct acts:** general compassionate mercy (`Matt 5:7`, `Matt 23:23`, `Luke 6:36`) vs. sparing/pardoning someone at fault or in debt (`Matt 1:19`, `Matt 18:27–33`, `Luke 15:20–24`, `John 8:10–11`).
3. **Rule-priority arguments sat inside Love.** `mercy-over-ritual` (10 Sabbath/need passages) argues about *what moral duty overrides ritual rules*, not individual compassion stories.
4. **Inconsistent narrative coding.** Passion-plot descriptions (Judas's betrayal ×5, Sanhedrin seeking false witnesses ×2, Judas pilfering from the money box ×1) and Christological polemic (`John 8:37–46`) were counted alongside direct ethical commands.

---

## 2. Single-Home First, Not Multi-Categorization

A treemap's visual promise is that rectangle areas are **mutually exclusive, additive shares of the whole**. Assigning one teaching to two families breaks honest counting and inflates totals.

Most of the urge toward multi-categorization disappears once:
1. Every family answers **one distinct moral question** (never mixing topic, prop, and action).
2. Subcategories are used **only where a family has genuinely distinct sub-domains** (no 2-code shards).
3. A short **ordered decision key** resolves edge cases consistently.

```mermaid
flowchart TD
    Q["Classify a conduct teaching by the core ethical demand"] --> K1["1. Sex, marriage, singleness, or parental duty?"]
    K1 -->|Yes| F7["Sex, marriage & family"]
    K1 -->|No| K2["2. Abusing power/office, taking property, or judging legal/civic rights?"]
    K2 -->|Yes| F3["Justice, fairness & abuse of power"]
    K2 -->|No| K3["3. Curbing violence/anger or forgiving/repairing a breach?"]
    K3 -->|Yes| F2["Forgiveness, peace & nonviolence"]
    K3 -->|No| K4["4. Actively seeking another's good: love/mercy, tangible aid, or welcome?"]
    K4 -->|Yes| F1["Love & compassion"]
    K4 -->|No| K5["5. Alignment of word, truth, motive, trust, or follow-through?"]
    K5 -->|Yes| F4["Honesty, integrity & faithfulness"]
    K5 -->|No| K6["6. Rank, status, serving, or judging/despising others?"]
    K6 -->|Yes| F5["Humility, service & not judging"]
    K6 -->|No| K7["7. Your own attachment to, valuation of, or charging for wealth?"]
    K7 -->|Yes| F6["Money & possessions"]
    K7 -->|No| K8["8. Weighing moral duties above ritual rules, or testing teachers/practical wisdom?"]
    K8 -->|Yes| F9["Moral priorities & discernment"]
    K8 -->|No| F8["9. Inner life & resisting sin (heart, desires, stumbling blocks, self-discipline)"]
```

**Handling the ~6 genuinely dual-natured teachings:** Even with clean boundaries, a few teachings legitimately touch two domains:
- `no-false-accusation` (Truthful speech ↔ Fair judgment)
- `mercy-over-ritual` (Moral priorities ↔ Love/compassion)
- `faithful-stewardship` (Integrity/keeping faith ↔ Money & possessions)
- `no-stumbling-blocks` (Resisting sin / stumbling ↔ Not harming weaker believers)
- `waive-rights-for-peace` (Public/civic duty ↔ Peacemaking)
- `pray-for-persecutors` (Enemy-love ↔ Prayer on God & faith)

If you ever want cross-domain browsing later without distorting counts, add **zero-weight secondary cross-links** in search and the detail panel while keeping one strict primary home in the treemap.

---

## 3. Redesigning the "Compassion" Space

To make **Love & compassion** razor-sharp and effortless to browse, enforce **two structural rules**:

1. **Keep *Love & compassion* 100% positive (active outward good toward others), and retire the misleading *"Protecting the vulnerable"* label** (detailed right below).
2. **Divide *Love & compassion* into exactly 3 non-overlapping branches** — eliminating the artificial split between "compassion" and "material giving":

| Branch | Question it answers | Boundary rule |
|---|---|---|
| **Love, mercy & goodwill** | *Who am I to love and regard with mercy?* | General principles of love (neighbor, friend, enemy), the Golden Rule, blessing persecutors, and general calls to be merciful — **without** naming a specific tangible aid act or social invitation. |
| **Practical care & material aid** | *How do I relieve concrete need or suffering right in front of me?* | Tangible help for physical, material, or bodily distress: hands-on care (`show-compassion`), food, drink, clothing, visiting the sick and imprisoned, giving to the poor/askers, and lending. **Keeps Matthew 25:35–36 unified** (5 direct care acts together) instead of shattering sick/prisoner visits away from food and clothes. |
| **Welcome & inclusion** | *Who do I open my door, table, or community to?* | Hospitality and refusing exclusion across social, moral, age, or group boundaries: strangers, outcasts, children, guests who cannot repay, and outsiders doing good. Turns on **who is admitted**, not material shortage (`Luke 14:12–14` belongs here; `Luke 3:11` belongs in Practical care). |

### 3A. Why Retire "Protecting the vulnerable"?

When a reader clicks a tile called **"Protecting the vulnerable"** inside *Love & compassion*, they expect active advocacy or defense of marginalized groups (the poor, orphans, widows, the sick, children). In the Gospels, **actual care for those groups already lives in *Practical care & material aid* and *Welcome & inclusion***.

By contrast, inspecting the exact WEB wording of every passage placed in the old `vulnerable` bucket shows that the label misrepresented what the texts actually condemn:

| Baseline code & passages | Exact WEB framing | What it is actually about | Proposed clean home |
|---|---|---|---|
| `no-heavy-burdens` (`Matt 23:2–4`; `Luke 11:46`) | *"The scribes and the Pharisees sit on Moses' seat... bind heavy burdens... lay them on men's shoulders; but they themselves will not lift a finger to help them."* / *"Woe to you lawyers also!"* | **Elite/institutional power** — religious and legal authorities piling strict rules on ordinary people without helping. | **Justice, fairness & abuse of power → Abuse of power & economic harm** |
| `do-not-exploit` (`Matt 23:13`; `Mark 12:38–40`; `Luke 20:45–47`) | *"Beware of the scribes, who like to walk in long robes... who devour widows' houses, and for a pretense make long prayers."* | **Status-obsessed elites preying on widows for gain** (the one passage mentioning a genuinely vulnerable group, still framed squarely as elite exploitation). *(The 3 temple-clearing scenes in baseline name no vulnerable victim at all and should be dropped.)* | **Justice, fairness & abuse of power → Abuse of power & economic harm** |
| `no-abusing-dependents` *(split from `do-not-exploit`: `Matt 24:48–51`; `Luke 12:45–46`)* | Overseer set over a household who *"begins to beat his fellow servants"* while the master delays. | **Abuse of delegated authority over subordinates.** | **Justice, fairness & abuse of power → Abuse of power & economic harm** |
| `no-stumbling-blocks` (`Matt 18:6–7`; `Mark 9:42`; `Luke 17:1–2`) | *"Whoever causes one of these little ones who believe in me to stumble..."* | **Leading humble/newer believers into sin** (*skandalizō*) — in both `Matt 18:6–9` and `Mark 9:42–48`, immediately paired with `remove-causes-of-sin` (*cut off hand/foot/eye if it causes you to stumble*, exact same Greek verb). | **Inner life & resisting sin** *(directly beside `remove-causes-of-sin`)* |

**Result:** Retiring **"Protecting the vulnerable"** and replacing it with **`Abuse of power & economic harm`** inside **`Justice, fairness & abuse of power`** reunites every authority/office abuse in the Gospels — scribes devouring widows' houses (`do-not-exploit`), elites loading heavy burdens (`no-heavy-burdens`), overseers beating servants (`no-abusing-dependents`), soldiers extorting by violence (`no-extortion`), tax collectors overcharging (`no-defraud`), theft (`no-theft`), and Zacchaeus's restitution (`restitution`) — under a headline that predicts its contents with zero stretching. And reuniting `no-stumbling-blocks` with `remove-causes-of-sin` keeps the two halves of Jesus's stumbling-block sayings (`Matt 18:6–9`; `Mark 9:42–48`) together.

### 3B. Three Additional Surgical Fixes Inside Compassion
- **Untangle `show-mercy` (7 baseline items):** Split general compassionate mercy — **`be-merciful`** (`Matt 5:7`, `Matt 23:23`, `Luke 6:36`, Greek *eleos*) in **Love, mercy & goodwill** — from **`spare-offenders`** (`Matt 1:19` Joseph sparing Mary, `Matt 18:27–33` pardoning debtor, `Luke 15:20–24` prodigal's father, `John 8:10–11` declining condemnation) in **Forgiveness & reconciliation**. That stops forcing *"Blessed are the merciful"* into a conflict-resolution bucket while keeping sparing/pardoning right beside forgiveness.
- **Stop counting miracles as double-counted conduct:** Move Jesus's compassion-prefaced miracles (5 feedings, 2 healings, 1 raising) onto a dedicated God & faith doctrine code **`jesus-compassionate`** (*"Jesus acts out of compassion for the suffering, sick, hungry, and grieving"*) — preserving 100% of that Gospel evidence where miracle narratives belong, while leaving **Practical care & material aid** with honest, non-duplicated ethical teachings (`Luke 10:33–37` Good Samaritan, `Matt 25:35–36`, `Luke 3:11`, `Matt 5:42`, `Luke 6:30–38`, etc.).
- **Clean money's 3-way boundary:**
  - Helping someone who lacks → **Love & compassion → Practical care & material aid**
  - Your own attachment to or use of wealth → **Money & possessions**
  - Taking what belongs to someone else or abusing office for gain → **Justice, fairness & abuse of power → Abuse of power & economic harm**

---

## 4. Proposed Taxonomy: 9 Families, 16 Leaf Groups

Compare **Stage 1** (navigation-only regrouping of all 101 baseline codes — **0 count changes, 294 items**) against **Stage 2** (applying the recommended splits, missing codes, realm moves, and evidence cleanups — **106 codes, 267 items**). Every leaf group has 3–12 codes and 9–28 items in Stage 2 — zero tiny 2-code shards.

| Family / Leaf Category | Stage 1 (Nav-only on baseline)<br>Codes / Items / Passages | Stage 2 (Recommended cleanups)<br>Codes / Items / Passages | Included codes *(Stage 2; notes for baseline diffs)* |
|---|---:|---:|---|
| **1. Love & compassion** | **23 / 75 / 49** | **26 / 56 / 33** | *Purely positive active outward good* |
| ↳ **Love, mercy & goodwill** | 8 / 22 / 16 | 9 / 19 / 11 | `love-neighbor` (4), `neighbor-without-borders` (1), `golden-rule` (2), `love-one-another` (2), `lay-down-life-friends` (1), `love-enemies` (2), **`do-good-to-enemies`** *(new split, 2)*, `bless-persecutors` (2), **`be-merciful`** *(split from `show-mercy`, 3)* |
| ↳ **Practical care & material aid** | 10 / 38 / 25 | 11 / 22 / 14 | `show-compassion` (11→1), `give-to-poor` (9→7), **`give-generously`** *(new, Luke 6:38, 1)*, `feed-hungry` (7→2), `give-drink` (3), `clothe-needy` (2), `visit-sick` (1), `visit-prisoners` (1), `give-to-askers` (2), `lend-willingly` (1), `lend-without-return` (1) |
| ↳ **Welcome & inclusion** | 5 / 15 / 14 | 6 / 15 / 14 | `welcome-outcasts` (5), `welcome-children` (6→3), **`do-not-hinder-children`** *(new split, 3)*, `accept-outsiders-good` (2), `welcome-strangers` (1), `host-those-who-cannot-repay` (1) |
| **2. Forgiveness, peace & nonviolence** | **9 / 28 / 23** | **10 / 31 / 25** | *Restraining harm/anger and repairing wrongs* |
| ↳ **Nonviolence & curbing anger** | 5 / 15 / 13 | 5 / 14 / 12 | `no-murder` (7→6), `renounce-violence` (3), `no-retaliation` (3), `no-destructive-anger` (1), `no-insults` (1) |
| ↳ **Forgiveness & reconciliation** | 4 / 13 / 12 | 5 / 17 / 15 | `forgive-others` (7), **`spare-offenders`** *(split from `show-mercy`, 4)*, `reconcile-quickly` (2), `restore-offender` (2), `make-peace` (2) |
| **3. Justice, fairness & abuse of power** | **12 / 32 / 27** | **13 / 28 / 23** | *Not abusing authority or taking others' due; fair process & civic duty* |
| ↳ **Abuse of power & economic harm** | 6 / 22 / 19 | 7 / 18 / 15 | `do-not-exploit` (8→3: widows' houses), **`no-abusing-dependents`** *(new split, 2)*, `no-heavy-burdens` (2), `no-extortion` (3), `no-defraud` (2), `no-theft` (6→5), `restitution` (1) |
| ↳ **Fair judgment & civic duty** | 6 / 10 / 10 | 6 / 10 / 10 | `practice-justice` (2), `judge-justly` (1), `hear-before-judging` (1), `refuse-injustice` (2), `render-caesar` (3), `waive-rights-for-peace` (1) |
| **4. Honesty, integrity & faithfulness** | **10 / 39 / 34** | **12 / 38 / 30** | *Alignment of truth, word, motive, trust, and deed* |
| ↳ **Truthful speech** | 5 / 13 / 12 | 6 / 12 / 9 | `speak-truthfully` (3→2), `avoid-oaths` (1), `no-deceit` (1), `no-false-accusation` (7→5), **`no-blasphemy`** *(moved from `god`, relabeled slander, 2)*, `words-accountable` (1) |
| ↳ **Integrity & keeping faith** | 5 / 26 / 25 | 6 / 26 / 24 | `no-hypocrisy` (5), `no-show-piety` (4), `deeds-not-words` (7→6), `no-betrayal` (5, *flagged below*), **`do-not-neglect-faith`** *(moved from `god`, relabeled faithfulness, 1)*, `faithful-stewardship` (5) |
| **5. Humility, service & not judging** | **9 / 27 / 21** | **10 / 29 / 23** | *Refusing status, domination, or moral superiority* |
| ↳ **Humility & servanthood** | 6 / 20 / 17 | 6 / 20 / 17 | `humble-yourself` (4), `childlike-humility` (2), `be-gentle` (2), `duty-without-credit` (1), `serve-others` (6), `no-status-seeking` (5) |
| ↳ **Not judging or despising** | 3 / 7 / 6 | 4 / 9 / 8 | `do-not-judge` (2), `examine-self-first` (3), `do-not-despise` (2), **`suffering-not-guilt`** *(moved from `god`, 2)* |
| **6. Money & possessions** *(flat)* | **9 / 19 / 14** | **7 / 14 / 10** | `no-hoarding` (2), `no-greed` (2), `riches-endanger` (4→3), `renounce-possessions` (4), `be-content` (1), `wealth-for-others` (1), `give-without-payment` (1) *(exits: `cannot-serve-money`, `sacrificial-giving`)* |
| **7. Sex, marriage & family** *(flat)* | **5 / 20 / 11** | **6 / 20 / 10** | `no-adultery` (6), `no-lust` (2), `no-sexual-immorality` (2), `no-divorce` (4), **`celibacy-gift`** *(moved from `god`, 1)*, `honor-parents` (6→5) |
| **8. Inner life & resisting sin** *(flat)* | **12 / 28 / 20** | **12 / 28 / 20** | `heart-source` (6), `pure-heart` (1), `reject-evil-intentions` (2), `no-envy` (2), `sound-spiritual-sight` (2), `good-fruit` (2→1), `remove-causes-of-sin` (3), `no-stumbling-blocks` (3), `stop-wrongdoing` (3), **`avoid-self-indulgence`** *(new, 3)*, `seek-righteousness` (1), `salt-light` (1) *(exit: `keep-commandments`)* |
| **9. Moral priorities & discernment** | **12 / 26 / 24** | **10 / 23 / 21** | *Weighing human need above rules; testing teachers & practical wisdom* |
| ↳ **People before ritual rules** | 3 / 14 / 14 | 3 / 14 / 14 | `mercy-over-ritual` (10), `commands-over-tradition` (2), `weightier-matters` (2) |
| ↳ **Practical wisdom & testing teachers** | 9 / 12 / 11 | 7 / 9 / 8 | `be-shrewd` (2), `be-innocent` (1), `avoid-folly` (1), `test-by-fruits` (1), `beware-corrupt-teaching` (2), `discern-receptivity` (1), `allow-needed-rest` (1) *(exits: `wisdom-vindicated`, `discern-moral-urgency`)* |
| **TOTAL CONDUCT** | **101 / 294 / 144** | **106 / 267 / 120** | *All 101 baseline codes accounted for once in Stage 1* |

### Does *God & faith* need a full reorganization?
**No.** Its 14 doctrine/devotion groups are structurally sound. Only four targeted cleanups are needed:
1. Move `preexistent-glory` (`John 17:5, 24`) from `salvation` → `jesus-identity`.
2. Add a `god/doctrine/god-character` (or `jesus-mission`) code **`jesus-compassionate`** if compassion-motivated miracle narratives exit conduct, so that evidence remains countable on the God & faith side.
3. Review `human-weakness` (10 items — Peter's denial predictions/weeping) in `devotion/endurance`: it is a descriptive narrative motif rather than a devotional instruction.
4. Fix the cosmetic banner bug in [codebook.txt](file:///home/tbsisan/Projects/bible-to-data/gospel-coding/codebook.txt): `spirit-convicts-guides`, `signs-with-mission`, and `spiritual-relapse` sit below the `# TEACHINGS: GOD & FAITH (devotion)` comment even though the parser attaches them to `[T god/doctrine spirit]` (and `discern-receptivity` sat below the `# GOD & FAITH` banner in the baseline).

---

## 5. Teachings on the Wrong Side of the Dividing Line

### Clear moves: `god` → `world` (conduct)
| Code | Baseline home | Proposed home | One-line WEB-grounded reason |
|---|---|---|---|
| `no-blasphemy` (2) | `god/prayer` | `Honesty → Truthful speech` | In `Matt 15:19` & `Mark 7:22`, it sits inside a people-facing vice list (murder, adultery, theft, false testimony, deceit); scholarly/translation consensus renders *blasphēmia* here as **slander / abusive speech**. Relabel; keep ID for continuity. |
| `do-not-neglect-faith` (1) | `god/prayer` | `Honesty → Integrity & keeping faith` | `Matt 23:23` pairs it with justice and mercy (*"justice, mercy, and faith"*); scholarly/translation consensus reads *pistis* here as **faithfulness** (and `prayer` was doubly wrong). |
| `suffering-not-guilt` (2) | `god/god-character` | `Humility → Not judging or despising` | `Luke 13:2–5` & `John 9:2–3` directly reject blaming tragedy or disability on the victim's sin — a rule about how to regard other people. |
| `celibacy-gift` (1) | `god/discipleship` | `Sex, marriage & family` | `Matt 19:10–12` immediately follows `no-divorce` as the Gospel's teaching on marriage vs. singleness (judgment call because of *"for the Kingdom of Heaven's sake"*, but browsers expect it beside marriage). |

### Clear moves: `world` → `god` (God & faith)
| Code | Baseline home | Proposed home | One-line WEB-grounded reason |
|---|---|---|---|
| `wisdom-vindicated` (2) | `world/integrity` | `god/doctrine/jesus-mission` | `Matt 11:16–19` & `Luke 7:31–35` are about this generation rejecting John and Jesus regardless of style, not a conduct command. |
| `discern-moral-urgency` (1) | `world/self` | `god/devotion/repentance` | `Luke 12:54–56` (*"interpret this time"*) is an eschatological wake-up call to recognize God's decisive moment. |
| `sacrificial-giving` (2) | `world/wealth` | `god/devotion/discipleship` (or `prayer`) | WEB `Luke 21:4` explicitly calls the widow's temple-treasury coins **"gifts for God"** — costly devotion to God (parallel to `costly-devotion`), not almsgiving to the poor. |
| `cannot-serve-money` (2) | `world/wealth` | `god/devotion/discipleship` | `Matt 6:24` & `Luke 16:13` (*"You can't serve both God and Mammon"*) explicitly concern undivided allegiance to God as master. |
| `keep-commandments` (2) | `world/integrity` | `god/devotion/discipleship` | `Matt 5:19` & `19:17` state general obedience to God's commandments (parallel to `do-gods-will`); every specifically named conduct command already counts individually. |

### Borderline dividing-line calls (keep unless you want strict realm enforcement)
- **`renounce-possessions` (4) & `riches-endanger` (3 after dropping Luke 6:24–25):** Both sit on the exact seam between wealth ethics (`Money & possessions`) and discipleship/kingdom entry (`god`). Keeping them in `Money & possessions` keeps the Gospel's strong anti-wealth warnings visible on the default view; moving them enforces the secular-readability test strictly (leaving `Money & possessions` at 5 codes / 7 items).
- **`pray-for-persecutors` (3):** Keep in **`god/devotion/prayer`** — the act is explicitly prayer to God, even though its beneficiary is an enemy (and keeping it in Prayer cleanly prevents double-counting `Luke 23:34`).
- **`measure-for-measure` (2: `Matt 7:2`, `Luke 6:38`) & `more-given-more-required` (2: `Luke 12:47–48`, `19:17–26`):** Currently in `god/doctrine/judgment`; defensible there as divine reckoning, though both function closely beside `do-not-judge` and `faithful-stewardship`.

---

## 6. Passage-Level Errors, Double-Counts, and Over-Reads

### Clear errors & double-counts (from baseline)
| Passage | Baseline item | Recommended fix | One-line WEB-grounded reason |
|---|---|---|---|
| `Matt 7:15–20` (`7:16–20`) | `test-by-fruits` + `good-fruit` | Drop `good-fruit` here | Exact same verses counted twice; `7:15` is specifically about testing false prophets (`Luke 6:43–44` keeps `good-fruit`). |
| `Matt 10:40–42` (`10:42`) | `show-compassion` + `give-drink` | Drop `show-compassion` | A cup of cold water given to a disciple names no suffering or compassion; `Mark 9:41` already omits it. |
| `Matt 9:35–38` (`9:36`) | `show-compassion` | Move to `god` (`jesus-compassionate`) | Jesus's compassion for shepherdless crowds leads to *"Pray... send out laborers"* (`workers-needed`), not practical physical relief. |
| `John 11:28–45` (`11:33–36`) | `show-compassion` | Drop from conduct | WEB describes weeping and *"affection"* for Lazarus — grief, not a conduct instruction to relieve suffering. |
| `Matt 14:13–21`, `Matt 15:29–39`, `Mark 6:30–44`, `Mark 8:1–9` | `show-compassion` + `feed-hungry` | Stop double-counting; see Decision 1 | Four feeding miracles each counted **twice** in Love & compassion (and `feed-hungry` mixes `direct` and `narrative` modes inconsistently across the 5 feeding accounts). |
| `Luke 3:1–20` (`3:11`) | `give-to-poor` + `feed-hungry` + `clothe-needy` | Drop generic `give-to-poor` here | WEB `3:11` names two specific acts (spare coat, food); adding a third generic code double-counts them. |
| `Mark 14:3–9` (`14:7`) | `give-to-poor` | Drop `give-to-poor` here | *"Whenever you want to, you can do them good"* defends the anointing rather than issuing an instruction (`Matt 26:11` & `John 12:8` already omit it). |
| `Matt 21:12–17`, `Mark 11:12–19`, `Luke 19:45–48` | `do-not-exploit` | Drop `do-not-exploit`; keep `house-of-prayer` | WEB *"den of robbers"* condemns profaning the temple; none of the cited verses identifies an exploited victim. |
| `Luke 6:20–26` (`6:24–25`) | `riches-endanger` | Drop `riches-endanger`; keep `god-lifts-lowly` | *"Woe to you who are rich! For you have received your consolation"* is a reversal woe, not the camel/needle Kingdom-entry warning. |
| `Luke 8:19–21` (`8:21`) | `deeds-not-words` | Drop `deeds-not-words`; keep `do-gods-will` | *"Those who hear the word of God and do it"* defines Jesus's true family; no empty talk is contrasted with action. |
| `Luke 23:26–43` (`23:34`) | `love-enemies` | Drop `love-enemies`; keep `pray-for-persecutors` | The verse only records Jesus's prayer (*"Father, forgive them"*); coding both double-counts a single act. |

### Narrative / polemical over-reads inflating conduct counts
| Passage | Baseline item | One-line WEB-grounded reason |
|---|---|---|
| `Matt 20:29–34`, `Mark 1:40–45`, `Luke 7:11–17`, plus 5 feeding miracles (`Matt 14, 15`; `Mark 6, 8`; `Luke 9`) | `show-compassion` / `feed-hungry` | Miracles showing Jesus's compassionate character and power — move to `god` (`jesus-compassionate`) rather than mixing miracles with human ethical commands. |
| `Matt 26:57–68` (`26:59–61`), `Mark 14:53–65` (`14:55–59`) | `no-false-accusation` | Trial narration describing the council hunting for false witnesses against Jesus, not ethical teaching. |
| `John 12:1–11` (`12:6`) | `no-theft` | Narrator's parenthetical aside explaining Judas's motive (*"because he was a thief"*). |
| `John 8:31–47` (`8:37–46`) | `no-murder`, `speak-truthfully` | Christological polemic accusing opponents of wanting to kill Jesus and rejecting God's truth, not general ethics commands. |
| `John 19:17–30` (`19:26–27`) | `honor-parents` | Jesus entrusting Mary to the beloved disciple from the cross — no explicit evaluative marker or general rule. |
| `Matt 26:24`, `27:3–4`; `Mark 14:18–21`; `Luke 22:21–22`, `22:48` | `no-betrayal` (all 5 items) | All five come from Judas's Passion betrayal — flag for explicit decision (gives betrayal more weight than `speak-truthfully`). |

---

## 7. Missing Teachings & Atomic Splits Found in WEB

### Clearly missing conduct teachings (no baseline code)
1. **`avoid-self-indulgence` (Avoid drunkenness, carousing, and dissipation — 3 passages):**
   - WEB `Luke 21:34`: *"So be careful, or your hearts will be loaded down with carousing, drunkenness, and cares of this life..."* (baseline coded only `stay-ready` on `god`).
   - WEB `Matt 24:49` (*"eat and drink with the drunkards"*) and `Luke 12:45` (*"eat and drink and to be drunken"*) — explicitly condemned alongside beating servants. (`self-indulgence` already exists in `[V vice/world]`, with no matching conduct teaching.)
2. **`give-generously` (Give generously — 1 passage):**
   - WEB `Luke 6:38`: *"Give, and it will be given to you: good measure, pressed down, shaken together, and running over..."* — an explicit imperative currently coded only as `measure-for-measure` (`god`), while `give-to-askers` cites only `6:30`.

### Atomic splits of bundled baseline codes
3. **`do-good-to-enemies`** (`Matt 5:44`; `Luke 6:27, 33, 35`) — named separately beside love, blessing, and prayer; was bundled inside `love-enemies`.
4. **`be-merciful` vs. `spare-offenders`** — splits general mercy (`Matt 5:7`, `23:23`, `Luke 6:36`) from sparing/pardoning someone at fault (`Matt 1:19`, `18:27–33`, `Luke 15:20–24`, `John 8:10–11`).
5. **`do-not-hinder-children`** (`Matt 19:13–15`, `Mark 10:13–16`, `Luke 18:15–17`) — letting children come to Jesus vs. receiving a child in Jesus's name (`welcome-children`: `Matt 18:5`, `Mark 9:37`, `Luke 9:48`).
6. **`no-abusing-dependents`** (`Matt 24:48–51`, `Luke 12:45–46`) — beating fellow servants under one's authority, distinct from financially preying on widows (`do-not-exploit`: `Matt 23:13`, `Mark 12:40`, `Luke 20:47`).

---

## 8. Seven Judgment Calls for Your Decision

| # | Question | Recommendation | Count impact if flipped |
|---|---|---|---|
| **1** | **Miracles inside Compassion:** Move Jesus's 5 feeding miracles and 3 compassion-prefaced healings/raising to `god` (`jesus-compassionate`), or keep them as `narrative` conduct items? | **Move to `god` (`jesus-compassionate`)** — keeps conduct counts 100% honest while preserving every miracle scene on God & faith. At minimum, eliminate the 4 `show-compassion` + `feed-hungry` double-counts and drop `Matt 9:36`, `Matt 10:42`, `John 11:33–36`. | Keeping non-duplicated miracle compassion adds +7–8 items to *Practical care*. |
| **2** | **Retiring *"Protecting the vulnerable"* & placing `no-stumbling-blocks`:** Replace `Protecting the vulnerable` with **Justice, fairness & abuse of power → Abuse of power & economic harm** (`do-not-exploit`, `no-abusing-dependents`, `no-heavy-burdens` + extortion/fraud/theft/restitution), and move `no-stumbling-blocks` beside `remove-causes-of-sin` in **Inner life & resisting sin**? | **Yes — retire the label.** Every authority/elite abuse sits under an accurate headline, *Love & compassion* stays 100% positive care, and both halves of Jesus's stumbling-block sayings (`Matt 18:6–9`, `Mark 9:42–48`) stay together. *(Alternative: put `no-stumbling-blocks` under Justice if you view corrupting others primarily as harm to a third party.)* | Moving `no-stumbling-blocks` to Justice shifts 1 code / 3 items between *Inner life* and *Justice*. |
| **3** | **Split `show-mercy`?** Split general *be merciful* (Love) from *spare/pardon offenders* (Forgiveness), or keep all 7 together in Love? | **Split into `be-merciful` (3, Love) + `spare-offenders` (4, Forgiveness)** — solves the mercy/forgiveness overlap cleanly. | Keeping unified shifts 4 items from *Forgiveness* into *Love*. |
| **4** | **`pray-for-persecutors` (3):** Keep in `god/prayer` or move to `world/Love, mercy & goodwill`? | **Keep in `god/prayer`** (strict realm rule: prayer is addressed to God; cleanly avoids `Luke 23:34` overlap). | Moving to `world` adds +1 code / +3 items to *Love, mercy & goodwill*. |
| **5** | **`renounce-possessions` (4) & `riches-endanger` (3):** Keep in `Money & possessions` or move to `god` (`discipleship` / `kingdom`)? | **Keep in `Money & possessions`** so Jesus's detachment warnings stay visible on the conduct treemap (while still moving `cannot-serve-money` and `sacrificial-giving` to `god`). | Moving both drops *Money & possessions* from 7/14 to 5/7. |
| **6** | **`no-betrayal` (5 Judas Passion items):** Keep in `Honesty → Integrity & keeping faith` or drop/move to Passion narrative on `god`? | **Drop or narrow to Jesus's direct woe only** (or move out of conduct), since 5× Judas betrayal outweighs `speak-truthfully` (2–3). | Removing all 5 drops *Integrity & keeping faith* from 26 → 21 items. |
| **7** | **Middle-tier depth:** Use 16 leaf groups (6 families with 2–3 branches, 3 families flat) vs. flatten *Forgiveness* and *Humility* too? | **Keep the 16-leaf layout** — every branch has 9–28 items, zero tiny 2-code shards, and flat access for *Money*, *Sex/marriage*, and *Inner life*. | Navigation depth only; zero count change. |
