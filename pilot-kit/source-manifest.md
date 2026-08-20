# Luke Pilot Source Manifest

## Status

**Open decision:** the initial translation set and licensed source for each text have not yet been selected. Do not begin a live extraction until this table is completed.

| ID | Pericope | Required text | Translation(s) | Source URL / license | Status |
|---|---|---|---|---|---|
| `luke-10-25-37` | Luke 10:25–37 | Full pericope, including the framing question and closing command | pending | pending | pending |
| `luke-12-13-34` | Luke 12:13–34 | Full pericope, including both parabolic and direct-exhortation portions | pending | pending | pending |
| `luke-15-11-32` | Luke 15:11–32 | Full pericope, including the older brother section | pending | pending | pending |

## Input envelope

Create one Markdown file per pericope and translation under `external-data/raw-untracked/luke-pilot/`, named like `luke-10-25-37--WEB.md`.

```markdown
# Pilot source input

id: luke-10-25-37
reference: Luke 10:25–37
pericope_title: Good Samaritan
translation: WEB
source_url: https://example.org/source-page
accessed_on: YYYY-MM-DD
license_or_terms: Public domain / licensed use / terms reviewed

## Source text

[Paste the complete authorized text here.]

## Context passages

[Optional. Include referenced verses that materially help interpret the target text. Models may use these verses as contextual evidence but must extract teachings only from Source text.]

## Context explainer

[Required for model-calibration inputs; optional elsewhere. Add a concise, neutral, human-written explanation of where the excerpt sits in its book's larger narrative, poetic structure, or argument. Do not state the desired teaching or introduce claims unsupported by the source or reliable contextual knowledge.]

## Source notes

[State any heading, footnote, variant note, or boundary decision that materially affects extraction.]
```

The prompt may analyze only material included in its envelope. It may use supplied context passages and the explainer to interpret the target, but it must extract teachings only from `## Source text` and list materially used context-passage references in `context_used`.

## File handling

- Raw passages and source exports: `external-data/raw-untracked/luke-pilot/`
- Raw model results and intermediate comparison data: `external-data/derived-untracked/luke-pilot/`
- Reviewed derivative findings suitable for sharing: consider `external-data/derived/` after a deliberate copyright and quality review.

Use a separate input for each translation. Do not merge translations before extraction; comparison happens after individual records exist.
