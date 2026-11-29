---
name: Gospel Atlas
description: A flat, evidence-led visual system for local Bible data tools.
colors:
  bg: "#f4f7f8"
  surface: "#fff"
  ink: "#172b32"
  muted: "#54676d"
  line: "#d4dfe2"
  accent: "#216e63"
  accent-soft: "#e0eee9"
  focus: "#006858"
  data-one: "#d8efdf"
  data-two: "#a3d5bd"
  data-three: "#58ac91"
  data-remainder: "#cedbdd"
  data-text-dark: "#000000"
  filter-border-selected: "#97baad"
  filter-text-selected: "#204d3e"
  badge-bg: "#e5ecee"
  badge-text: "#40565d"
  bar-track: "#e6eeea"
  table-head: "#edf2f3"
  table-line: "#e7edef"
  table-hover: "#f0f6f3"
  share-bar: "#9bc8b3"
typography:
  headline:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "30px"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.025em"
  headline-mobile:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "26px"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.025em"
  title:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "17px"
    fontWeight: 650
    lineHeight: 1.3
  evidence-title:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "22px"
    fontWeight: 650
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  body:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "14px"
    lineHeight: 1.5
  evidence-body:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "13px"
    lineHeight: 1.6
  label:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.5
  button:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.5
  tab:
    fontFamily: '"Segoe UI", Helvetica, Arial, sans-serif'
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.5
rounded:
  control: "6px"
  badge: "4px"
  map: "3px"
  tile: "0"
spacing:
  xs: "4px"
  sm: "8px"
  compact: "12px"
  md: "16px"
  panel: "20px"
  lg: "24px"
  xl: "32px"
components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
  button-hover:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.ink}"
  button-ghost:
    textColor: "{colors.ink}"
    rounded: "{rounded.tile}"
    padding: "0"
  input-search:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 12px"
    height: "39px"
  filter-chip:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
  filter-chip-selected:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.filter-text-selected}"
  tab:
    textColor: "{colors.muted}"
    typography: "{typography.tab}"
    rounded: "{rounded.tile}"
    padding: "12px 0"
  tab-selected:
    textColor: "{colors.ink}"
  count-badge:
    backgroundColor: "{colors.badge-bg}"
    textColor: "{colors.badge-text}"
    rounded: "{rounded.badge}"
    padding: "2px 6px"
  evidence-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  evidence-panel-heading:
    typography: "{typography.evidence-title}"
    padding: "20px"
  tile:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.surface}"
    rounded: "{rounded.tile}"
    padding: "0"
  ranking-table:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  ranking-table-heading:
    backgroundColor: "{colors.table-head}"
    textColor: "{colors.muted}"
    padding: "12px 15px"
  ranking-table-row:
    padding: "10px 15px"
  ranking-table-row-selected:
    backgroundColor: "{colors.accent-soft}"
---

# Design System: Gospel Atlas

## Overview

**Creative North Star: "The Evidence Workstation"**

A cool, flat research interface puts information ahead of decoration. Dark ink, quiet white surfaces, and restrained teal control states make dense content readable without competing with the data. This name describes the implemented world; it is not a commercial positioning claim.

The design uses one workhorse sans-serif stack, hairline divisions, compact controls, and tabular numerals. Color communicates selection or a defined data metric. Durable visual rules belong here; the explorer's task sequence, panel arrangement, and counting strategy remain in `gospel-explorer-surface.md`.

**Key Characteristics:**

- Cool white surfaces with dark, blue-green ink.
- Flat containers separated by borders rather than ambient shadows.
- Compact, gently rounded controls beside square data marks.
- Green data encoding, clear selected states, and aligned numerals.
- Native inputs and disclosures with visible keyboard focus.

## Colors

The palette pairs cool neutrals with a restrained teal accent and a light-to-dark green data sequence. Frontmatter values are normative; sidecar tonal ramps are preview metadata, not additional UI tokens.

### Primary

- **Workstation Teal** (`accent`): links, selected-tab underline, checkbox accent, bar fills, and the darkest data category.
- **Soft Selection Green** (`accent-soft`): selected filters, selected ranking rows, button hover, and the explanatory method surface.
- **Focus Teal** (`focus`): the shared keyboard focus ring; distinct from passive selection.
- **Selected Filter Ink / Border** (`filter-text-selected`, `filter-border-selected`): checked filter legibility and boundary.

### Secondary

- **Data Greens** (`data-one`, `data-two`, `data-three`, then `accent`): the implemented ordered metric sequence. Coverage uses four discrete stops; explicit teaching share uses D3 RGB-basis interpolation through the same sequence.
- **Remainder Grey** (`data-remainder`): the combined remainder cell, visually separate from metric categories.
- **Light Bar Green** (`share-bar`) and **Quiet Track** (`bar-track`): unobtrusive quantitative marks.

### Neutral

- **Cool Workspace** (`bg`): page background and treemap gutters.
- **White Surface** (`surface`): controls, evidence containers, and ranking table; also light data text.
- **Dark Ink** (`ink`): main content and selected-cell outline.
- **Muted Slate** (`muted`): descriptions, metadata, labels, and secondary text.
- **Hairline Grey** (`line`): container borders and section divisions.
- **Badge Grey / Ink** (`badge-bg`, `badge-text`): small count badges.
- **Table Header / Divider / Hover** (`table-head`, `table-line`, `table-hover`): tabular structure and row response.
- **Data Black** (`data-text-dark`): labels on data fills where black reaches the implemented contrast threshold.

**The Metric Color Rule.** Data-fill color belongs to a named metric. Do not assign arbitrary per-family colors or treat the darkest stop as a generic warning.

**The Contrast Switch Rule.** Data text chooses black when its computed contrast exceeds 4.5:1, otherwise white. Preserve this runtime contrast decision rather than hard-coding one foreground for every green.

## Typography

**Headline and Body Font:** "Segoe UI", Helvetica, Arial, sans-serif. No custom font assets are loaded.
**Numeral Treatment:** tabular numerals for counts, percentages, summaries, tables, and bar labels; no separate monospaced family.

**Character:** Workhorse sans typography is deliberately compact and direct. Hierarchy comes from size, weight, spacing, and content roles rather than a decorative display face.

### Hierarchy

- **Headline:** the `headline` role uses a compact, semibold treatment; `headline-mobile` is its smaller counterpart.
- **Title:** the `title` role names chart and ranking sections.
- **Evidence Title:** the `evidence-title` role makes the selected family legible across wrapped lines.
- **Body:** the `body` role is the general reading and control baseline.
- **Evidence Body:** the `evidence-body` role gives verse text more breathing room; descriptions and extraction prose also use compact 13px text with inherited line height.
- **Label / Tab / Button:** use the frontmatter roles for field labels, control text, and navigation. Count badges and summaries use 12px text.

Data labels scale to available cell area: regular labels use `clamp(11px, 1vw, 15px)` with 1.22 line height, large cells use 18px, and small cells use 10px. Large-cell figures use 19px; mobile large labels and figures both use 14px. These are constrained data-mark treatments, not general body-text recommendations. Tiny cells hide their internal text while retaining their accessible name and ranking entry.

**The Aligned Numbers Rule.** Counts and percentages use tabular numerals wherever readers compare values across rows or columns.

## Layout

The spacing scale is compact but not compressed: recurring 4px, 8px, 12px, 16px, 20px, 24px, and 32px steps separate marks, controls, panel content, and major regions. Main content is centered within a 1600px maximum width, with 28px vertical and 32px horizontal padding at the default desktop size. Header padding is 16px by 32px.

The current explorer instantiates a flexible main column and a 340px side panel, with a 24px gap. At 1500px and above, the side panel grows to 390px. At 1000px and below, it becomes 290px with a 16px gap; main padding becomes 24px. At 720px and below, the workspace stacks, main padding becomes 22px by 16px, controls wrap, the ranking heading stacks, and the footer becomes vertical. These are implementation breakpoints, not a requirement that every future surface repeat this topology.

Reading passages and explanatory notes cap line length at approximately 75 characters where the implementation establishes it. Long selected-family titles wrap anywhere rather than forcing horizontal overflow. Evidence and ranking containers use their own bounded scrolling areas; the evidence panel is sticky on desktop and static on mobile.

## Elevation & Depth

Surfaces are flat at rest. White fills, subtle grey boundaries, selected green fills, and inset cell outlines create structure without raised-card effects. Only the floating pointer tooltip uses a shadow, keeping transient annotation distinct from persistent content.

### Shadow Vocabulary

- **Pointer Tooltip:** `0 6px 20px #172b322b`; used for the dark, non-interactive hover annotation.

**The Flat Surface Rule.** Persistent containers use tonal separation and hairline borders; keep the existing shadow reserved for the floating tooltip.

## Shapes

Controls and persistent containers share gently curved corners through `rounded.control`. Small badges use `rounded.badge`; the chart boundary uses `rounded.map`. Treemap cells remain square through `rounded.tile`, with 2px page-colored gutters. Data bars are flat, thin rectangles rather than pills.

Borders are generally 1px. Selection is a stronger local signal: the selected cell has a 3px dark-ink outline inset by 5px. The shared keyboard focus ring is 3px with a 3px offset; treemap keyboard focus uses a near-black inset ring so it remains inside clipped chart bounds.

## Components

### Buttons

Compact, outlined, and neutral by default. The standard button uses the frontmatter `button` values and a hairline border. Hover changes to soft green with a teal border; keyboard focus uses the shared ring. Disabled buttons retain their geometry, halve opacity, and use a default cursor. Header buttons reduce to 11px text and 6px by 8px padding on mobile.

Borderless table and sort buttons are the ghost variant. They retain native button behavior without adding a separate filled action hierarchy.

### Inputs / Fields

Native fields remain recognizably editable. Search uses a white surface, hairline border, shared control radius, and the `input-search` dimensions. Placeholder text is muted, caret color is teal, and the label sits above the field. Selects share the control vocabulary with room for the native arrow.

### Chips

Gospel filters are labelled native checkboxes inside compact, bordered controls, not bespoke toggle widgets. Checked filters use the selected green surface, darker green label, and selected filter border. The visible native checkmark carries state alongside color.

### Navigation

Taxonomy tabs are borderless text controls over a shared divider. Active state uses dark ink and a 3px teal lower border; inactive text is muted. Count badges sit beside labels. Mobile tabs spread across the available width. Roving focus and arrow-key navigation are implemented; preserve semantic tab roles and selected attributes.

### Cards / Containers

Evidence and ranking containers use white, a single hairline border, and the shared control radius. Evidence headings have 20px padding at default desktop size, reducing to 16px on smaller layouts. Dividers separate summary from passage evidence; there is no ambient card shadow.

### Treemap Cells

Square, proportional data buttons pair clipped label text with compact numerals. Hover uses brightness at 1.08 and a white border, transitioning the filter over 160ms with ease-out. Selection and keyboard focus remain distinct, stronger outlines. Reduced-motion preference removes that transition. Accessible labels retain the full family, count, and association percentage even when visible text is shortened or hidden.

### Passage Disclosures

Native `details` / `summary` disclosures use border-top divisions and 12px vertical spacing. Summary markers are teal; passage titles are muted and compact. Verse references use small, bold teal text; verse prose uses the evidence-body role. These are functional disclosure marks, not decorative iconography.

### Ranking Table

A white, bordered scrolling table uses a pale sticky header, hairline row separators, right-aligned numeric columns, and left-aligned family names. Selected rows use soft green; hover uses the quieter table-hover surface. Thin share bars support, rather than replace, numeric percentages and are hidden on mobile.

## Do's and Don'ts

### Do:

- Do use the existing sans-serif stack and compact hierarchy for research content.
- Do keep persistent surfaces flat, with white fills and hairline divisions.
- Do reserve data-fill colors for a labelled metric and preserve contrast-aware text.
- Do use tabular numerals for quantitative comparisons.
- Do keep native field, checkbox, tab, and disclosure semantics alongside visible focus.
- Do adapt dense layouts by wrapping controls and stacking panels at the implemented mobile breakpoint.

### Don't:

- Don't introduce decorative gradients, ambient card shadows, or a second display font into this flat workstation system.
- Don't round proportional data cells into cards or pills.
- Don't use metric color alone to convey filter selection or keyboard focus.
- Don't promote tiny-cell label sizes or hidden cell text into a general reading-text rule.
- Don't copy this explorer's panel topology or first-viewport strategy into every future surface.
