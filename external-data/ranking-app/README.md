# Blind Teaching-Response Ranker

Build and serve the local ranking app for the current authoritative-teachings comparison run:

```bash
python3 external-data/scripts/build_teaching_ranking_app.py --serve
```

Open the local URL printed by the command (default: `http://127.0.0.1:8787`). The generated app lives in `external-data/derived-untracked/teaching-ranker/`, which is local-only and git-ignored.

The app keeps the passage reference, title, translation, and human-written summary visible above the judging workflow. The complete source passage is available in an expandable section. Passage summaries and source-envelope locations are registered in `external-data/ranking-app/passage-contexts.json`; add an entry there before building a ranker for a new passage.

The app shows one semantic teaching group at a time. Model identities are hidden while you rank each distinct wording by dragging it into rank 1 (best) through the lowest rank. Identical wording is bundled into one card with a model count; every model in that bundle receives the same placement score. Put multiple cards in the same rank to record a tie. Before finishing a group, choose one required assessment for the teaching itself:

- `Mandatory` — 5× weight
- `Very good` — 4× weight
- `Good` — 3× weight
- `Questionable` — 0.5× weight
- `Reject` — 0.25× weight; its response rankings still count, only faintly.
- `Entire teaching invalid` — −50 points for each model that supplied a response in the group. This is a presence penalty, not a negative placement multiplier.

Placement scores soften by 5% per rank: first is 100, second is 95, and third is 90.25 before the teaching weight; a tie receives the score of its average placement. Each card also has **Mark invalid · −50** for a malformed, wrongly grouped, or non-teaching wording inside an otherwise valid group. Flagged models receive no placement points for that group and a −50 penalty. The app also lets you download your saved rankings as JSON.

To build from another generic OpenRouter run, supply its shared output prefix:

```bash
python3 external-data/scripts/build_teaching_ranking_app.py --prefix my-run --serve
```

To refresh the shared interface and passage context in every existing generated ranker without changing its source prefix or browser-saved judging state:

```bash
python3 external-data/scripts/refresh_ranking_app_contexts.py
```
