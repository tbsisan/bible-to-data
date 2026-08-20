(() => {
  "use strict";

  const APP = document.querySelector("#app");
  const STORAGE_PREFIX = "bible-to-data-teaching-ranker:v3:";
  const PREVIOUS_STORAGE_PREFIX = "bible-to-data-teaching-ranker:v2:";
  const PRE_RENAME_SOURCE_PREFIX = "luke-12-14-32-authoritative-teachings-run2";
  const RANK_DECAY = 0.95;
  const CANDIDATE_DRAG_TYPE = "application/x-bible-teaching-candidate";
  let data;
  let state;
  let selectedId = null;
  let draggedId = null;
  let jumpBuffer = null;
  let passageExpanded = false;

  const escapeHtml = (value) => String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

  const shuffle = (items, seed) => {
    const copy = [...items];
    let value = [...seed].reduce((total, char) => ((total * 31) + char.charCodeAt(0)) >>> 0, 7);
    for (let index = copy.length - 1; index > 0; index -= 1) {
      value = ((value * 1664525) + 1013904223) >>> 0;
      const target = value % (index + 1);
      [copy[index], copy[target]] = [copy[target], copy[index]];
    }
    return copy;
  };

  const storageKey = () => `${STORAGE_PREFIX}${data.source_prefix}`;
  const groupById = (id) => data.groups.find((group) => group.id === id);
  const currentGroup = () => groupById(state.currentGroup);
  const candidateIds = (group) => group.candidates.map((candidate) => candidate.id);
  const getRating = (groupId) => state.ratings[groupId] || "";
  const ratingInfo = (id) => data.rating_scale.find((rating) => rating.id === id);
  const ratingLabel = (rating) => rating.penalty
    ? `${rating.label} (−${rating.penalty} points/model)`
    : `${rating.label} (${rating.weight}×)`;
  const itemSingular = () => data.ui?.item_singular || "teaching";
  const itemPlural = () => data.ui?.item_plural || "teachings";
  const itemTitle = () => itemSingular().charAt(0).toUpperCase() + itemSingular().slice(1);
  const assessmentLabel = () => data.ui?.assessment_label || "Teaching assessment";
  const headline = () => data.ui?.headline || "Blind teaching-response ranking";
  const lede = () => data.ui?.lede || "Rank the wording without seeing the model. Put equal responses in the same rank. Then rate how important the teaching itself is.";

  function renderPassageContext() {
    const passage = data.passage;
    if (!passage) {
      return `<section class="passage-overview passage-missing"><h2>Passage context unavailable</h2><p>This ranking set must be rebuilt with its source passage before judging.</p></section>`;
    }
    return `
      <section class="passage-overview" aria-labelledby="passage-heading">
        <div class="passage-header">
          <div>
            <p class="passage-reference">${escapeHtml(passage.reference)} · ${escapeHtml(passage.translation)}</p>
            <h2 id="passage-heading">${escapeHtml(passage.title)}</h2>
          </div>
        </div>
        <p class="passage-summary">${escapeHtml(passage.summary)}</p>
        <details class="passage-details" id="passage-details" ${passageExpanded ? "open" : ""}>
          <summary>Read the full passage</summary>
          <div class="passage-copy" role="document" aria-label="${escapeHtml(passage.reference)} passage text">${escapeHtml(passage.text)}</div>
        </details>
      </section>`;
  }

  const invalidCandidatesFor = (group) => state.invalidCandidates[group.id] || {};
  const candidateIsInvalid = (candidate, group) => Boolean(invalidCandidatesFor(group)[candidate.id]);

  function prepareCandidates() {
    for (const group of data.groups) {
      group.candidates = shuffle(group.candidates, group.id).map((candidate, index) => ({
        ...candidate,
        id: state.candidateIds[candidate.sourceKey] ||= `${group.id}-${index + 1}`,
      }));
    }
  }

  function assignCandidateKeys() {
    for (const group of data.groups) {
      for (const candidate of group.candidates) {
        candidate.sourceKey ||= `${group.id}\u001f${candidate.text}\u001f${candidate.models.join("\u001f")}`;
      }
    }
  }

  function freshState() {
    const groups = {};
    for (const group of data.groups) {
      groups[group.id] = { placements: {} };
    }
    return { version: 2, currentGroup: data.groups[0].id, groups, ratings: {}, invalidCandidates: {}, completed: {}, merges: [], moves: [], candidateIds: {} };
  }

  function usableState(value) {
    return value && (value.version === 1 || value.version === 2) && value.groups && value.ratings;
  }

  function readStoredState(key) {
    try {
      return JSON.parse(localStorage.getItem(key));
    } catch (_) {
      return null;
    }
  }

  function loadState() {
    const loaded = readStoredState(storageKey());
    if (usableState(loaded)) {
      loaded.invalidCandidates ||= {};
      loaded.merges ||= [];
      loaded.moves ||= [];
      loaded.candidateIds ||= {};
      loaded.version = 2;
      return loaded;
    }
    const previousKeys = [
      `${PREVIOUS_STORAGE_PREFIX}${data.source_prefix}`,
      `${PREVIOUS_STORAGE_PREFIX}${PRE_RENAME_SOURCE_PREFIX}`,
    ];
    for (const key of previousKeys) {
      const prior = readStoredState(key);
      if (!usableState(prior)) continue;
      prior.invalidCandidates ||= {};
      prior.merges ||= [];
      prior.moves ||= [];
      prior.candidateIds ||= {};
      prior.version = 2;
      localStorage.setItem(storageKey(), JSON.stringify(prior));
      return prior;
    }
    return freshState();
  }

  function saveState() {
    localStorage.setItem(storageKey(), JSON.stringify(state));
  }

  function mergeRawGroups(primaryId, absorbedId) {
    const primaryIndex = data.groups.findIndex((group) => group.id === primaryId);
    const absorbedIndex = data.groups.findIndex((group) => group.id === absorbedId);
    if (primaryIndex < 0 || absorbedIndex < 0 || primaryIndex === absorbedIndex) return false;
    const primary = data.groups[primaryIndex];
    const absorbed = data.groups[absorbedIndex];
    primary.candidates = [...primary.candidates, ...absorbed.candidates];
    primary.description = `Merged local embedding clusters. Rank all wording variants together; review whether they express one ${itemSingular()}.`;
    data.groups.splice(absorbedIndex, 1);
    return true;
  }

  function applySavedMerges() {
    for (const merge of state.merges) mergeRawGroups(merge.primaryId, merge.absorbedId);
  }

  function groupForCandidateKey(sourceKey) {
    return data.groups.find((group) => group.candidates.some((candidate) => candidate.sourceKey === sourceKey));
  }

  function resolvedGroupId(groupId) {
    let resolved = groupId;
    const visited = new Set();
    while (!visited.has(resolved)) {
      visited.add(resolved);
      const merge = state.merges.find((item) => item.absorbedId === resolved);
      if (!merge) break;
      resolved = merge.primaryId;
    }
    return resolved;
  }

  function removeEmptyGroup(group) {
    if (group.candidates.length) return;
    const index = data.groups.indexOf(group);
    if (index >= 0) data.groups.splice(index, 1);
    delete state.groups[group.id];
    delete state.ratings[group.id];
    delete state.invalidCandidates[group.id];
    delete state.completed[group.id];
  }

  function applySavedMoves() {
    for (const move of state.moves) {
      const source = groupForCandidateKey(move.sourceKey);
      const target = groupById(resolvedGroupId(move.targetGroupId));
      if (!source || !target || source === target) continue;
      const index = source.candidates.findIndex((candidate) => candidate.sourceKey === move.sourceKey);
      target.candidates.push(source.candidates.splice(index, 1)[0]);
      removeEmptyGroup(source);
    }
  }

  function groupHasWork(group) {
    return Object.keys(state.groups[group.id]?.placements || {}).length > 0
      || Boolean(state.ratings[group.id])
      || Boolean(state.completed[group.id])
      || Object.keys(state.invalidCandidates[group.id] || {}).length > 0;
  }

  function clearGroupWork(group) {
    state.groups[group.id] = { placements: {} };
    delete state.ratings[group.id];
    delete state.invalidCandidates[group.id];
    delete state.completed[group.id];
  }

  function moveCandidateToGroup(sourceKey, targetGroupId) {
    const source = groupForCandidateKey(sourceKey);
    const target = groupById(targetGroupId);
    if (!source || !target || source === target) return;
    const index = source.candidates.findIndex((candidate) => candidate.sourceKey === sourceKey);
    const candidate = source.candidates.splice(index, 1)[0];
    delete placements(source)[candidate.id];
    delete state.invalidCandidates[source.id]?.[candidate.id];
    target.candidates.push(candidate);
    removeEmptyGroup(source);
    const existingMove = state.moves.find((move) => move.sourceKey === sourceKey);
    if (existingMove) existingMove.targetGroupId = targetGroupId;
    else state.moves.push({ sourceKey, targetGroupId });
    state.currentGroup = targetGroupId;
    selectedId = null;
    saveState();
    render();
  }

  function mergeGroupsById(primaryId, absorbedId) {
    const primary = groupById(primaryId);
    const absorbed = groupById(absorbedId);
    if (!primary || !absorbed) return;
    if ((groupHasWork(primary) || groupHasWork(absorbed))
      && !window.confirm("Merging clears the rankings, assessment, and invalid flags for these two groups so their wording can be ranked together. Continue?")) return;
    if (!mergeRawGroups(primary.id, absorbed.id)) return;
    state.merges.push({ primaryId: primary.id, absorbedId: absorbed.id });
    clearGroupWork(primary);
    delete state.groups[absorbed.id];
    delete state.ratings[absorbed.id];
    delete state.invalidCandidates[absorbed.id];
    delete state.completed[absorbed.id];
    state.currentGroup = primary.id;
    selectedId = null;
    saveState();
    render();
  }

  function mergeGroups(primaryIndex, absorbedIndex) {
    const primary = data.groups[primaryIndex];
    const absorbed = data.groups[absorbedIndex];
    if (!primary || !absorbed) return;
    mergeGroupsById(primary.id, absorbed.id);
  }

  function placements(group) {
    return state.groups[group.id].placements;
  }

  function rankFor(candidateId, group) {
    return placements(group)[candidateId] ?? null;
  }

  function setRank(candidateId, rank, group = currentGroup()) {
    placements(group)[candidateId] = rank;
    selectedId = null;
    saveState();
    render();
  }

  function returnToUnranked(candidateId, group = currentGroup()) {
    delete placements(group)[candidateId];
    selectedId = null;
    saveState();
    render();
  }

  function toggleCandidateInvalid(candidate, group = currentGroup()) {
    state.invalidCandidates[group.id] ||= {};
    if (state.invalidCandidates[group.id][candidate.id]) delete state.invalidCandidates[group.id][candidate.id];
    else state.invalidCandidates[group.id][candidate.id] = true;
    selectedId = null;
    saveState();
    render();
  }

  function groupComplete(group) {
    const allPlaced = candidateIds(group).every((id) => rankFor(id, group) !== null);
    return allPlaced && Boolean(getRating(group.id));
  }

  function completedCount() {
    return data.groups.filter(groupComplete).length;
  }

  function goToGroup(index) {
    if (index < 0 || index >= data.groups.length) return;
    state.currentGroup = data.groups[index].id;
    selectedId = null;
    saveState();
    render();
  }

  function showMessage(message) {
    const target = document.querySelector("#validation");
    if (target) target.textContent = message;
  }

  function createCandidate(candidate, group) {
    const card = document.createElement("div");
    card.className = `candidate-card ${candidateIsInvalid(candidate, group) ? "invalid-candidate" : ""}`;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "candidate";
    button.draggable = true;
    button.dataset.candidateId = candidate.id;
    button.setAttribute("aria-pressed", String(selectedId === candidate.id));
    button.innerHTML = `<span>${escapeHtml(candidate.text)}</span><span class="candidate-count">${candidate.models.length} model${candidate.models.length === 1 ? "" : "s"}</span>`;
    button.title = "Drag to a rank, or select then choose a rank";
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      selectedId = selectedId === candidate.id ? null : candidate.id;
      render();
    });
    button.addEventListener("dblclick", (event) => {
      event.stopPropagation();
      if (rankFor(candidate.id, group) !== null) returnToUnranked(candidate.id, group);
    });
    button.addEventListener("dragstart", (event) => {
      draggedId = candidate.id;
      button.classList.add("dragging");
      event.dataTransfer.effectAllowed = "move";
      event.dataTransfer.setData("text/plain", candidate.id);
      event.dataTransfer.setData(CANDIDATE_DRAG_TYPE, candidate.sourceKey);
    });
    button.addEventListener("dragend", () => {
      draggedId = null;
      button.classList.remove("dragging");
      document.querySelectorAll(".drop-zone.over").forEach((node) => node.classList.remove("over"));
    });
    const invalidButton = document.createElement("button");
    invalidButton.type = "button";
    invalidButton.className = "invalid-toggle";
    invalidButton.setAttribute("aria-pressed", String(candidateIsInvalid(candidate, group)));
    invalidButton.textContent = candidateIsInvalid(candidate, group) ? "Invalid example · −50" : "Mark invalid · −50";
    invalidButton.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleCandidateInvalid(candidate, group);
    });
    card.append(button, invalidButton);
    return card;
  }

  function createDropZone(rank, group) {
    const zone = document.createElement("div");
    zone.className = "drop-zone";
    zone.dataset.rank = String(rank);
    const placed = group.candidates.filter((candidate) => rankFor(candidate.id, group) === rank);
    placed.forEach((candidate) => zone.append(createCandidate(candidate, group)));
    const placeSelected = () => {
      if (selectedId) setRank(selectedId, rank, group);
    };
    const placeButton = document.createElement("button");
    placeButton.type = "button";
    placeButton.className = "place-here";
    placeButton.textContent = selectedId ? "Place selected here" : (placed.length ? "Add a tie here" : "Place a wording here");
    placeButton.addEventListener("click", (event) => {
      event.stopPropagation();
      placeSelected();
    });
    zone.append(placeButton);
    zone.addEventListener("dragover", (event) => {
      event.preventDefault();
      event.dataTransfer.dropEffect = "move";
      zone.classList.add("over");
    });
    zone.addEventListener("dragleave", () => zone.classList.remove("over"));
    zone.addEventListener("drop", (event) => {
      event.preventDefault();
      zone.classList.remove("over");
      const id = event.dataTransfer.getData("text/plain") || draggedId;
      if (id) setRank(id, rank, group);
    });
    return zone;
  }

  function renderResults() {
    const scores = Object.fromEntries(data.models.map((model) => [model, {
      positiveWeighted: 0, rejectWeighted: 0, appearance: 0, coverage: 0, wholeTeachingPenalty: 0,
      wholeTeachingInvalidGroups: 0, invalidExamplePenalty: 0, invalidExamples: 0,
      assessedTeachingGroups: 0, evaluatedWordingBundles: 0,
      wholeTeachingInvalidLabels: [], invalidExampleLabels: [],
    }]));
    let availableWeight = 0;

    for (const group of data.groups) {
      const rating = ratingInfo(getRating(group.id));
      if (!rating) continue;
      const modelsWithTeaching = new Set(group.candidates.flatMap((candidate) => candidate.models));
      for (const model of modelsWithTeaching) scores[model].assessedTeachingGroups += 1;
      if (rating.penalty) {
        for (const model of modelsWithTeaching) {
          scores[model].wholeTeachingPenalty += rating.penalty;
          scores[model].wholeTeachingInvalidGroups += 1;
          scores[model].wholeTeachingInvalidLabels.push(group.title);
        }
        continue;
      }
      if (rating.weight > 0) availableWeight += rating.weight;
      const byRank = new Map();
      for (const candidate of group.candidates) {
        if (candidateIsInvalid(candidate, group)) continue;
        const rank = rankFor(candidate.id, group);
        if (!byRank.has(rank)) byRank.set(rank, []);
        byRank.get(rank).push(candidate);
      }
      const orderedRanks = [...byRank.keys()].sort((a, b) => a - b);
      let ordinalStart = 1;
      const normalized = new Map();
      for (const rank of orderedRanks) {
        const candidates = byRank.get(rank);
        const averagePosition = ordinalStart + ((candidates.length - 1) / 2);
        const score = Math.pow(RANK_DECAY, averagePosition - 1);
        for (const candidate of candidates) normalized.set(candidate.id, score);
        ordinalStart += candidates.length;
      }
      const bestPlacementByModel = new Map();
      for (const candidate of group.candidates) {
        const placement = normalized.get(candidate.id);
        for (const model of candidate.models) {
          scores[model].evaluatedWordingBundles += 1;
          if (candidateIsInvalid(candidate, group)) {
            scores[model].invalidExamplePenalty += 50;
            scores[model].invalidExamples += 1;
            scores[model].invalidExampleLabels.push(`${group.title}: ${candidate.text}`);
            continue;
          }
          if (placement !== undefined) {
            bestPlacementByModel.set(model, Math.max(bestPlacementByModel.get(model) ?? 0, placement));
          }
        }
      }
      for (const [model, placement] of bestPlacementByModel) {
        const weightedPlacement = placement * rating.weight;
        if (rating.weight < 0) scores[model].rejectWeighted += weightedPlacement;
        else scores[model].positiveWeighted += weightedPlacement;
        scores[model].appearance += placement;
        scores[model].coverage += 1;
      }
    }
    const results = data.models.map((model) => {
      const score = scores[model];
      const positive = availableWeight ? (score.positiveWeighted / availableWeight) * 100 : 0;
      const rejectDeduction = availableWeight ? (score.rejectWeighted / availableWeight) * 100 : 0;
      return {
        model,
        positive,
        rejectDeduction,
        overall: positive + rejectDeduction - score.wholeTeachingPenalty - score.invalidExamplePenalty,
        quality: score.coverage ? (score.appearance / score.coverage) * 100 : 0,
        coverage: data.groups.length ? (score.coverage / data.groups.length) * 100 : 0,
        wholeTeachingPenalty: score.wholeTeachingPenalty,
        wholeTeachingInvalidGroups: score.wholeTeachingInvalidGroups,
        invalidExamplePenalty: score.invalidExamplePenalty,
        invalidExamples: score.invalidExamples,
        invalidWordingRate: score.evaluatedWordingBundles ? (score.invalidExamples / score.evaluatedWordingBundles) * 100 : null,
        invalidTeachingRate: score.assessedTeachingGroups ? (score.wholeTeachingInvalidGroups / score.assessedTeachingGroups) * 100 : null,
        evaluatedWordingBundles: score.evaluatedWordingBundles,
        assessedTeachingGroups: score.assessedTeachingGroups,
        penaltyDetails: [
          ...score.wholeTeachingInvalidLabels.map((label) => `${itemTitle()} invalid: ${label}`),
          ...score.invalidExampleLabels.map((label) => `Invalid wording: ${label}`),
        ],
      };
    }).sort((a, b) => b.overall - a.overall || b.quality - a.quality || a.model.localeCompare(b.model));

    return `
      <section class="results" id="results">
        <h2>Aggregate results</h2>
        <p class="formula">Placement scores soften by 5% for each rank: 1st is 100, 2nd is 95, and 3rd is 90.25 before the ${escapeHtml(itemSingular())} weight. Ties share the score of their average position. Each model receives only its best non-invalid wording in a ${escapeHtml(itemSingular())} group, so multiple outputs in the same group do not stack. A Reject assessment applies a −1× deduction to models that supplied it; it adds nothing to the normalization base. An Entire ${escapeHtml(itemSingular())} invalid assessment subtracts 50 points from every model that supplied it. A flagged invalid example receives no positive placement points and subtracts 50 points only from the models in that wording bundle. Invalid-output rates use only groups you have assessed.</p>
        <table>
          <thead><tr><th>Model</th><th>Final score</th><th>Positive score</th><th>Reject deduction</th><th>${escapeHtml(itemTitle())} penalty</th><th>Example penalty</th><th>Invalid outputs</th><th>Penalty details</th><th>Mean placement</th><th>Coverage</th></tr></thead>
          <tbody>${results.map((row) => `<tr><td>${escapeHtml(row.model)}</td><td>${row.overall.toFixed(1)}</td><td>${row.positive.toFixed(1)}</td><td>${row.rejectDeduction.toFixed(1)}</td><td>−${row.wholeTeachingPenalty.toFixed(0)} (${row.wholeTeachingInvalidGroups})</td><td>−${row.invalidExamplePenalty.toFixed(0)} (${row.invalidExamples})</td><td>${row.invalidExamples}/${row.evaluatedWordingBundles} wordings${row.invalidWordingRate === null ? "" : ` (${row.invalidWordingRate.toFixed(0)}%)`}<br>${row.wholeTeachingInvalidGroups}/${row.assessedTeachingGroups} whole groups${row.invalidTeachingRate === null ? "" : ` (${row.invalidTeachingRate.toFixed(0)}%)`}</td><td class="penalty-details">${row.penaltyDetails.length ? row.penaltyDetails.map(escapeHtml).join("<br>") : "—"}</td><td>${row.quality.toFixed(1)}</td><td>${row.coverage.toFixed(0)}%</td></tr>`).join("")}</tbody>
        </table>
        <div class="actions">
          <button class="button secondary" id="download-results" type="button">Download rankings JSON</button>
          <button class="button secondary" id="hide-results" type="button">Hide results</button>
        </div>
      </section>`;
  }

  function downloadResults() {
    const payload = { source_prefix: data.source_prefix, saved_at: new Date().toISOString(), rankings: state, models: data.models };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = `${data.source_prefix}--human-rankings.json`;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  function render(showResults = false) {
    const group = currentGroup();
    const placed = placements(group);
    const unranked = group.candidates.filter((candidate) => rankFor(candidate.id, group) === null);
    const completed = completedCount();
    const candidateCount = group.candidates.length;
    const representedModels = group.candidates.reduce((count, candidate) => count + candidate.models.length, 0);
    const currentIndex = data.groups.indexOf(group);
    APP.innerHTML = `
      <div class="shell">
        <header class="topbar">
          <div><h1>${escapeHtml(headline())}</h1><p class="lede">${escapeHtml(lede())}</p></div>
          <div class="progress"><strong>${completed} / ${data.groups.length} complete</strong><span>All groups must be ranked and rated to reveal results.</span></div>
        </header>
        ${renderPassageContext()}
        <div class="toolbar">
          <div class="group-nav"><button class="button secondary" id="previous" type="button" ${currentIndex === 0 ? "disabled" : ""}>Previous</button><button class="button secondary" id="next" type="button" ${currentIndex === data.groups.length - 1 ? "disabled" : ""}>Next</button><button class="button secondary" id="merge-previous" type="button" ${currentIndex === 0 ? "disabled" : ""}>Merge with previous</button><button class="button secondary" id="merge-next" type="button" ${currentIndex === data.groups.length - 1 ? "disabled" : ""}>Merge with next</button><form class="jump-form" id="jump-form"><label for="jump-number">Go to group</label><input id="jump-number" type="number" min="1" max="${data.groups.length}" value="${currentIndex + 1}" inputmode="numeric"><button class="button secondary" type="submit">Go</button></form></div>
          <div class="actions"><button class="button secondary" id="unrank-selected" type="button" ${selectedId && rankFor(selectedId, group) !== null ? "" : "disabled"}>Return selected</button><button class="button danger" id="reset" type="button">Reset all</button></div>
        </div>
        <nav class="group-tabs" aria-label="${escapeHtml(itemTitle())} groups">${data.groups.map((item, index) => `<button class="group-tab ${groupComplete(item) ? "complete" : ""}" type="button" draggable="true" data-group="${item.id}" aria-current="${item.id === group.id ? "page" : "false"}" aria-label="${escapeHtml(itemTitle())} group ${index + 1}: ${escapeHtml(item.title)}. Drag onto another group to merge.">${index + 1}</button>`).join("")}</nav>
        <section>
          <div class="group-heading">
            <div><h2>${escapeHtml(group.title)}</h2><p class="muted">${escapeHtml(group.description)} · ${candidateCount} distinct phrasings from ${representedModels} model responses</p></div>
            <label class="rating">${escapeHtml(assessmentLabel())}<select id="rating"><option value="">Choose a required rating…</option>${data.rating_scale.map((item) => `<option value="${item.id}" ${getRating(group.id) === item.id ? "selected" : ""}>${ratingLabel(item)}</option>`).join("")}</select></label>
          </div>
          <div class="notice"><strong>How to rank:</strong> Repeated wording is bundled into one card, with its model count shown. On a tablet, tap a wording to select it (it gains an outline), then tap the desired numbered rank. Put multiple cards in one rank to record a tie. Use “Mark invalid · −50” only for a ${escapeHtml(data.ui?.invalid_candidate_help || `malformed, wrongly grouped, or non-${itemSingular()} wording`)} within an otherwise valid ${escapeHtml(itemSingular())} group. The numbering has no gaps after scoring; only the order of occupied ranks matters. <strong>Move or merge:</strong> drag a wording card onto a numbered group tab to move it there; drag one group tab onto another to merge them. <strong>Keyboard:</strong> <kbd>←</kbd>/<kbd>→</kbd> move between groups; press <kbd>G</kbd>, type a group number, then press <kbd>Enter</kbd>.</div>
          <div class="rank-layout">
            <section><div class="panel-title"><h3>Unranked phrasings</h3><span class="muted">${unranked.length} remaining</span></div><div class="candidate-grid" id="unranked"></div><p class="rank-help">You can also select a wording, then click a rank. Double-click a ranked wording to return it here.</p></section>
            <section><div class="panel-title"><h3>Ranking</h3><span class="muted">1 = best</span></div><div class="rank-list" id="rank-list"></div></section>
          </div>
          <p class="selection-status">${selectedId ? "A wording is selected. Tap a rank to place it." : ""}</p>
          <p class="validation" id="validation"></p>
          <div class="toolbar"><span class="muted">${escapeHtml(assessmentLabel())}: ${getRating(group.id) ? ratingLabel(ratingInfo(getRating(group.id))) : "not yet chosen"}</span><div class="actions"><button class="button" id="done" type="button">Mark group done</button><button class="button" id="results-button" type="button" ${completed === data.groups.length ? "" : "disabled"}>Show results</button></div></div>
          ${showResults ? renderResults() : ""}
        </section>
      </div>`;

    const unrankedNode = document.querySelector("#unranked");
    const passageDetails = document.querySelector("#passage-details");
    passageDetails?.addEventListener("toggle", () => { passageExpanded = passageDetails.open; });
    unranked.forEach((candidate) => unrankedNode.append(createCandidate(candidate, group)));
    const rankList = document.querySelector("#rank-list");
    for (let rank = 1; rank <= candidateCount; rank += 1) {
      const row = document.createElement("div");
      row.className = "rank-row";
      row.innerHTML = `<div class="rank-label">${rank}${rank === 1 ? "st" : rank === 2 ? "nd" : rank === 3 ? "rd" : "th"}</div>`;
      row.append(createDropZone(rank, group));
      rankList.append(row);
    }

    document.querySelectorAll("[data-group]").forEach((button) => button.addEventListener("click", () => goToGroup(data.groups.findIndex((item) => item.id === button.dataset.group))));
    document.querySelectorAll(".group-tab").forEach((tab) => {
      tab.addEventListener("dragstart", (event) => {
        event.dataTransfer.effectAllowed = "move";
        event.dataTransfer.setData("text/plain", tab.dataset.group);
        tab.classList.add("dragging");
      });
      tab.addEventListener("dragend", () => document.querySelectorAll(".group-tab").forEach((item) => item.classList.remove("dragging", "drop-target")));
      tab.addEventListener("dragover", (event) => {
        const dragTypes = [...event.dataTransfer.types];
        if (dragTypes.includes("text/plain") || dragTypes.includes(CANDIDATE_DRAG_TYPE)) {
          event.preventDefault();
          event.dataTransfer.dropEffect = "move";
          tab.classList.add("drop-target");
        }
      });
      tab.addEventListener("dragleave", () => tab.classList.remove("drop-target"));
      tab.addEventListener("drop", (event) => {
        event.preventDefault();
        tab.classList.remove("drop-target");
        const candidateKey = event.dataTransfer.getData(CANDIDATE_DRAG_TYPE);
        if (candidateKey) return moveCandidateToGroup(candidateKey, tab.dataset.group);
        const absorbedId = event.dataTransfer.getData("text/plain");
        if (absorbedId && absorbedId !== tab.dataset.group) mergeGroupsById(tab.dataset.group, absorbedId);
      });
    });
    document.querySelector("#previous").addEventListener("click", () => goToGroup(currentIndex - 1));
    document.querySelector("#next").addEventListener("click", () => goToGroup(currentIndex + 1));
    document.querySelector("#merge-previous").addEventListener("click", () => mergeGroups(currentIndex - 1, currentIndex));
    document.querySelector("#merge-next").addEventListener("click", () => mergeGroups(currentIndex, currentIndex + 1));
    document.querySelector("#jump-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const value = Number(document.querySelector("#jump-number").value);
      if (!Number.isInteger(value) || value < 1 || value > data.groups.length) return showMessage(`Enter a group number from 1 to ${data.groups.length}.`);
      goToGroup(value - 1);
    });
    document.querySelector("#rating").addEventListener("change", (event) => { state.ratings[group.id] = event.target.value; saveState(); render(showResults); });
    document.querySelector("#unrank-selected").addEventListener("click", () => { if (selectedId) returnToUnranked(selectedId, group); });
    document.querySelector("#done").addEventListener("click", () => {
      if (unranked.length) return showMessage(`Place all ${unranked.length} remaining response${unranked.length === 1 ? "" : "s"} before finishing.`);
      if (!getRating(group.id)) return showMessage(`Choose a ${assessmentLabel().toLowerCase()} before finishing this group.`);
      state.completed[group.id] = true;
      saveState();
      if (currentIndex < data.groups.length - 1) state.currentGroup = data.groups[currentIndex + 1].id;
      saveState();
      render();
    });
    document.querySelector("#results-button").addEventListener("click", () => render(true));
    document.querySelector("#reset").addEventListener("click", () => {
      if (window.confirm("Reset every ranking, assessment, and merged group in this browser?")) { localStorage.removeItem(storageKey()); window.location.reload(); }
    });
    if (showResults) {
      document.querySelector("#download-results").addEventListener("click", downloadResults);
      document.querySelector("#hide-results").addEventListener("click", () => render(false));
    }
  }

  fetch("data.json")
    .then((response) => {
      if (!response.ok) throw new Error(`Could not load ranking data (${response.status})`);
      return response.json();
    })
    .then((loaded) => {
      data = loaded;
      document.title = data.title || headline();
      state = loadState();
      assignCandidateKeys();
      applySavedMerges();
      applySavedMoves();
      prepareCandidates();
      saveState();
      render();
      window.addEventListener("keydown", (event) => {
        const target = event.target;
        if (event.isComposing || event.ctrlKey || event.metaKey || event.altKey) return;
        if (jumpBuffer !== null) {
          if (/^\d$/.test(event.key)) {
            event.preventDefault();
            jumpBuffer += event.key;
            const input = document.querySelector("#jump-number");
            if (input) input.value = jumpBuffer;
            return;
          }
          if (event.key === "Backspace") {
            event.preventDefault();
            jumpBuffer = jumpBuffer.slice(0, -1);
            const input = document.querySelector("#jump-number");
            if (input) input.value = jumpBuffer;
            return;
          }
          if (event.key === "Escape") {
            event.preventDefault();
            jumpBuffer = null;
            document.querySelector("#jump-number")?.blur();
            return;
          }
          if (event.key === "Enter") {
            event.preventDefault();
            const value = Number(jumpBuffer);
            jumpBuffer = null;
            if (!Number.isInteger(value) || value < 1 || value > data.groups.length) {
              return showMessage(`Enter a group number from 1 to ${data.groups.length}.`);
            }
            goToGroup(value - 1);
            return;
          }
        }
        if (target instanceof HTMLInputElement || target instanceof HTMLSelectElement || target instanceof HTMLTextAreaElement || target?.isContentEditable) return;
        const index = data.groups.indexOf(currentGroup());
        if (event.key === "ArrowLeft") { event.preventDefault(); goToGroup(index - 1); }
        if (event.key === "ArrowRight") { event.preventDefault(); goToGroup(index + 1); }
        if (event.key.toLowerCase() === "g") {
          event.preventDefault();
          jumpBuffer = "";
          const input = document.querySelector("#jump-number");
          input?.focus();
          if (input) input.value = "";
        }
      }, true);
    })
    .catch((error) => {
      APP.innerHTML = `<p class="error"><strong>Unable to load the ranking app.</strong><br>${escapeHtml(error.message)}<br>Run the builder with <code>--serve</code> and open the local URL it prints.</p>`;
    });
})();
