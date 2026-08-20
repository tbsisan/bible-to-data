#!/usr/bin/env node
/**
 * Aggregate blind-teaching ranker exports across pericopes.
 *
 * Each pericope is scored with the same formula as ranking-app/app.js, then
 * model scores are averaged equally across the pericopes in which that model
 * was evaluated. This prevents a longer passage from carrying more weight.
 */

import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DECAY = 0.95;

const defaults = [
  ["Luke 10:25-37", "external-data/derived-untracked/teaching-ranker/data.json", "/mnt/shared/MyFiles/Downloads/luke-10-25-37-authoritative-teachings-run2--human-rankings (2).json"],
  ["Luke 12:13-34", "external-data/derived-untracked/teaching-ranker/luke-12-13-34-temp-0/data.json", "/mnt/shared/MyFiles/Downloads/luke-12-13-34-temp-0-local-clusters--human-rankings.json"],
  ["Luke 15:11-32", "external-data/derived-untracked/teaching-ranker/luke-15-11-32-temp-0/data.json", "/mnt/shared/MyFiles/Downloads/luke-15-11-32-temp-0-local-clusters--human-rankings.json"],
];

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function shuffled(items, seed) {
  const copy = [...items];
  let value = [...seed].reduce((total, char) => ((total * 31) + char.charCodeAt(0)) >>> 0, 7);
  for (let index = copy.length - 1; index > 0; index -= 1) {
    value = ((value * 1664525) + 1013904223) >>> 0;
    const target = value % (index + 1);
    [copy[index], copy[target]] = [copy[target], copy[index]];
  }
  return copy;
}

function prepared(data, savedState) {
  const state = structuredClone(savedState);
  state.invalidCandidates ||= {};
  state.merges ||= [];
  state.moves ||= [];
  state.candidateIds ||= {};
  for (const group of data.groups) {
    group.candidates = shuffled(group.candidates, group.id).map((candidate, index) => {
      const sourceKey = `${group.id}\u001f${candidate.text}\u001f${candidate.models.join("\u001f")}`;
      const id = state.candidateIds[sourceKey] ||= `${group.id}-${index + 1}`;
      return {...candidate, sourceKey, id};
    });
  }
  const byId = (id) => data.groups.find((group) => group.id === id);
  for (const {primaryId, absorbedId} of state.merges) {
    const primary = byId(primaryId);
    const absorbed = byId(absorbedId);
    if (!primary || !absorbed || primary === absorbed) continue;
    primary.candidates.push(...absorbed.candidates);
    data.groups.splice(data.groups.indexOf(absorbed), 1);
  }
  const resolvedId = (id) => {
    const seen = new Set();
    while (!seen.has(id)) {
      seen.add(id);
      const merge = state.merges.find((item) => item.absorbedId === id);
      if (!merge) break;
      id = merge.primaryId;
    }
    return id;
  };
  for (const {sourceKey, targetGroupId} of state.moves) {
    const source = data.groups.find((group) => group.candidates.some((candidate) => candidate.sourceKey === sourceKey));
    const target = byId(resolvedId(targetGroupId));
    if (!source || !target || source === target) continue;
    const index = source.candidates.findIndex((candidate) => candidate.sourceKey === sourceKey);
    target.candidates.push(source.candidates.splice(index, 1)[0]);
    if (!source.candidates.length) data.groups.splice(data.groups.indexOf(source), 1);
  }
  return {data, state};
}

function scorePericope(rawData, savedState) {
  const {data, state} = prepared(structuredClone(rawData), savedState);
  const ratings = new Map(data.rating_scale.map((rating) => [rating.id, rating]));
  const scores = Object.fromEntries(data.models.map((model) => [model, {
    positiveWeighted: 0, rejectWeighted: 0, appearance: 0, coverage: 0,
    wholeTeachingPenalty: 0, wholeTeachingInvalidGroups: 0,
    invalidExamplePenalty: 0, invalidExamples: 0,
    assessedTeachingGroups: 0, evaluatedWordingBundles: 0,
  }]));
  let availableWeight = 0;
  for (const group of data.groups) {
    const rating = ratings.get(state.ratings[group.id]);
    if (!rating) continue;
    const modelsWithTeaching = new Set(group.candidates.flatMap((candidate) => candidate.models));
    for (const model of modelsWithTeaching) scores[model].assessedTeachingGroups += 1;
    if (rating.penalty) {
      for (const model of modelsWithTeaching) {
        scores[model].wholeTeachingPenalty += rating.penalty;
        scores[model].wholeTeachingInvalidGroups += 1;
      }
      continue;
    }
    if (rating.weight > 0) availableWeight += rating.weight;
    const byRank = new Map();
    for (const candidate of group.candidates) {
      const rank = state.groups[group.id]?.placements?.[candidate.id];
      if (state.invalidCandidates[group.id]?.[candidate.id] || rank === undefined) continue;
      if (!byRank.has(rank)) byRank.set(rank, []);
      byRank.get(rank).push(candidate);
    }
    let ordinalStart = 1;
    const placement = new Map();
    for (const rank of [...byRank.keys()].sort((left, right) => left - right)) {
      const candidates = byRank.get(rank);
      const value = DECAY ** (ordinalStart + ((candidates.length - 1) / 2) - 1);
      for (const candidate of candidates) placement.set(candidate.id, value);
      ordinalStart += candidates.length;
    }
    const bestByModel = new Map();
    for (const candidate of group.candidates) {
      const value = placement.get(candidate.id);
      for (const model of candidate.models) {
        scores[model].evaluatedWordingBundles += 1;
        if (state.invalidCandidates[group.id]?.[candidate.id]) {
          scores[model].invalidExamplePenalty += 50;
          scores[model].invalidExamples += 1;
        } else if (value !== undefined) {
          bestByModel.set(model, Math.max(bestByModel.get(model) ?? 0, value));
        }
      }
    }
    for (const [model, value] of bestByModel) {
      const weighted = value * rating.weight;
      if (rating.weight < 0) scores[model].rejectWeighted += weighted;
      else scores[model].positiveWeighted += weighted;
      scores[model].appearance += value;
      scores[model].coverage += 1;
    }
  }
  return Object.fromEntries(Object.entries(scores).map(([model, score]) => [model, {
    final_score: (availableWeight ? (score.positiveWeighted / availableWeight) * 100 : 0)
      + (availableWeight ? (score.rejectWeighted / availableWeight) * 100 : 0)
      - score.wholeTeachingPenalty - score.invalidExamplePenalty,
    positive_score: availableWeight ? (score.positiveWeighted / availableWeight) * 100 : 0,
    invalid_wording_rate: score.evaluatedWordingBundles ? (score.invalidExamples / score.evaluatedWordingBundles) * 100 : null,
    invalid_wordings: score.invalidExamples,
    evaluated_wording_bundles: score.evaluatedWordingBundles,
    invalid_whole_groups: score.wholeTeachingInvalidGroups,
    assessed_groups: score.assessedTeachingGroups,
  }]));
}

const pericopes = defaults.map(([label, dataFile, rankingsFile]) => ({
  label,
  rankingsFile,
  scores: scorePericope(readJson(path.resolve(ROOT, dataFile)), readJson(rankingsFile).rankings),
}));
const models = [...new Set(pericopes.flatMap((pericope) => Object.keys(pericope.scores)))];
const aggregate = models.map((model) => {
  const entries = pericopes.flatMap((pericope) => pericope.scores[model] ? [{pericope: pericope.label, ...pericope.scores[model]}] : []);
  const sum = (key) => entries.reduce((total, entry) => total + (entry[key] ?? 0), 0);
  const wordings = sum("evaluated_wording_bundles");
  return {
    model,
    pericope_count: entries.length,
    mean_final_score: sum("final_score") / entries.length,
    pericope_scores: Object.fromEntries(entries.map((entry) => [entry.pericope, entry.final_score])),
    invalid_wordings: sum("invalid_wordings"),
    evaluated_wording_bundles: wordings,
    invalid_wording_rate: wordings ? (sum("invalid_wordings") / wordings) * 100 : null,
    invalid_whole_groups: sum("invalid_whole_groups"),
    assessed_groups: sum("assessed_groups"),
  };
}).sort((left, right) => right.mean_final_score - left.mean_final_score || left.model.localeCompare(right.model));

const output = {method: "Equal-weight mean of each model's pericope-level final score", pericopes: pericopes.map(({label, rankingsFile}) => ({label, rankings_file: rankingsFile})), aggregate};
const outputFile = path.resolve(ROOT, "external-data/derived-untracked/teaching-ranker/luke-aggregate--human-rankings.json");
fs.writeFileSync(outputFile, `${JSON.stringify(output, null, 2)}\n`);
console.log(`wrote ${outputFile}`);
console.log(JSON.stringify(aggregate, null, 2));
