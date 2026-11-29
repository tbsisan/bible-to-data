/* node external-data/scripts/check_gospel_metrics.js */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { aggregate, getView } = require('../../gospel-explorer/metrics.js');
const books = new Set(['Matthew', 'Mark', 'Luke', 'John']);
const definitions = { groups: [{ id: 'g', realm: 'world', kind: 'conduct', label: 'Family' }], codes: [{ id: 'a', group: 'g', label: 'A' }, { id: 'b', group: 'g', label: 'B' }] };
const item = (code, mode, evidence) => ({ code, mode, evidence });
const fixture = { dimensions: { teachings: definitions }, passages: [
  { id: 'm', book: 'Matthew', parallel: 'x', teachings: [item('a', 'direct', ['1:1', '1:2']), item('a', 'narrative', ['1:2', '1:3']), item('b', 'direct', ['1:1'])] },
  { id: 'k', book: 'Mark', parallel: 'x', teachings: [item('a', 'direct', ['1:1', '1:2']), item('b', 'parable', ['1:1'])] },
  { id: 'l', book: 'Luke', parallel: '', teachings: [item('a', 'narrative', ['1:1'])] },
] };
const run = options => aggregate(fixture, { dimension: 'teachings', books, ...options });
let r = run({}); assert.deepEqual(r.codes.map(c => [c.id, c.weight]), [['a', 3], ['b', 2]]);
assert.equal(r.groups[0].weight, 5); assert.equal(r.groups[0].passages, 3);
r = run({ size: 'verses' }); assert.equal(r.codes[0].weight, 6); assert.equal(r.codes[0].direct, 4); // union, not duplicated evidence
r = run({ parallels: true }); assert.equal(r.codes[0].weight, 2); assert.equal(r.codes[0].passages, 3); // retain accounts
r = run({ parallels: true, size: 'verses' }); assert.equal(r.codes[0].weight, 4); assert.equal(r.codes[0].direct, 2); // max across accounts
r = run({ mode: 'narrative' }); assert.equal(r.codes.length, 1); assert.equal(r.codes[0].weight, 2);
assert.equal(run({ realm: 'god' }).groups.length, 0);
assert.equal(run({ books: new Set() }).codes.length, 0);
assert.equal(run({ query: 'no matching label' }).codes.length, 0);

const data = JSON.parse(fs.readFileSync(path.join(__dirname, '../../gospel-explorer/data.json'), 'utf8'));
let combinations = 0;
for (const dimension of Object.keys(data.dimensions)) for (let mask = 0; mask < 16; mask++) {
  const selected = new Set([...books].filter((_, i) => mask & (1 << i)));
  for (const size of ['passages', 'verses']) for (const parallels of [false, true]) for (const mode of ['all', 'direct', 'parable', 'narrative']) {
    const result = aggregate(data, { dimension, books: selected, size, parallels, mode, realm: 'all', sphere: 'all' });
    assert.equal(result.groups.reduce((n, g) => n + g.weight, 0), result.codes.reduce((n, c) => n + c.weight, 0));
    assert.equal(result.roots.reduce((n, g) => n + g.weight, 0), result.codes.reduce((n, c) => n + c.weight, 0));
    const leafIds = [];
    function checkNode(node) {
      if (node.type === 'code') { leafIds.push(node.id); return; }
      assert.equal(node.weight, node.children.reduce((n, c) => n + c.weight, 0));
      assert.equal(node.codeCount, node.children.reduce((n, c) => n + (c.type === 'code' ? 1 : c.codeCount), 0));
      assert.equal(node.passages, new Set(node.entries.map(e => e.passage.id)).size);
      assert.equal(getView(result, node.path).node.id, node.id);
      node.children.forEach(checkNode);
    }
    result.roots.forEach(checkNode);
    assert.equal(new Set(leafIds).size, result.codes.length);
    assert.equal(leafIds.length, result.codes.length, 'A teaching must not appear twice in the hierarchy');
    for (const g of result.groups) assert.equal(g.weight, g.children.reduce((n, c) => n + c.weight, 0));
    for (const c of result.codes) {
      assert(c.weight > 0 && c.direct >= 0 && c.direct <= c.weight);
      assert(c.entries.every(e => selected.has(e.passage.book)));
      if (['teachings', 'virtues'].includes(dimension) && mode !== 'all') assert(c.entries.every(e => e.items.every(i => i.mode === mode)));
    }
    combinations++;
  }
}
const world = aggregate(data, { dimension: 'teachings', books });
assert.equal(world.roots.length, 9);
assert.deepEqual(new Set(world.roots.map(g => g.id)), new Set(['love', 'peace', 'justice', 'humility', 'money', 'integrity', 'character', 'family', 'wisdom']));
const loveTree = getView(world, ['love']);
assert.deepEqual(loveTree.items.map(n => n.id).sort(), ['help', 'neighbor', 'protect', 'welcome']);
assert.equal(loveTree.node.weight, 83);
assert.equal(loveTree.node.codeCount, 32);
for (const [id, codes, weight] of [['neighbor', 10, 22], ['help', 12, 36], ['welcome', 6, 15], ['protect', 4, 10]]) {
  const view = getView(world, ['love', id]);
  assert.equal(view.items.length, codes, id); assert.equal(view.node.weight, weight, id);
}
assert.equal(getView(world, ['peace', 'repair']).items.length, 7);
assert(getView(world, ['peace', 'repair']).items.some(c => c.id === 'spare-others'), 'Mercy (sparing, releasing) sits with forgiveness');
assert(getView(world, ['wisdom', 'priorities']).items.some(c => c.id === 'mercy-over-ritual'));
assert.equal(getView(world, ['family']).items.length, 6);
assert.deepEqual(getView(world, ['love', 'not-a-category']).path, ['love']);
assert.deepEqual(getView(world, ['not-a-category']).path, []);
const noHierarchy = { ...data, dimensions: { ...data.dimensions, teachings: { ...data.dimensions.teachings, hierarchy: [] } } };
const flat = aggregate(noHierarchy, { dimension: 'teachings', books });
assert.equal(flat.roots.length, 17);
assert.deepEqual(world.codes.map(c => [c.id, c.weight]), flat.codes.map(c => [c.id, c.weight]), 'Navigation must not change teaching counts');
const parentSearch = aggregate(data, { dimension: 'teachings', books, query: 'love & compassion' });
assert.equal(parentSearch.codes.length, 32);
assert.equal(getView(parentSearch, ['love']).items.length, 4);
const childSearch = aggregate(data, { dimension: 'teachings', books, query: 'exploit' });
assert(childSearch.codes.some(c => c.id === 'do-not-exploit'));
const god = aggregate(data, { dimension: 'teachings', books, realm: 'god' });
assert(world.groups.every(g => g.realm === 'world')); assert(god.groups.every(g => g.realm === 'god'));
const both = aggregate(data, { dimension: 'teachings', books, realm: 'all' });
assert.equal(both.codes.length, world.codes.length + god.codes.length);
// Reviewed bundle corrections must survive the exact metrics used by the UI.
const findCode = (result, id) => result.codes.find(c => c.id === id);
assert.equal(findCode(world, 'no-adultery').weight, 6);
assert.equal(findCode(world, 'no-adultery').entries.length, 6);
assert.equal(findCode(aggregate(data, { dimension: 'teachings', books, parallels: true }), 'no-adultery').weight, 3);
const divorceOnly = { ...data, passages: data.passages.filter(p => p.teachings.some(i => i.code === 'no-divorce')) };
assert.equal(findCode(aggregate(divorceOnly, { dimension: 'teachings', books }), 'no-adultery'), undefined);
const richData = { ...data, passages: data.passages.filter(p => p.parallel === 'rich-questioner') };
const richMetrics = aggregate(richData, { dimension: 'teachings', books });
for (const id of ['no-adultery', 'no-murder', 'no-theft', 'no-false-accusation', 'honor-parents']) assert.equal(findCode(richMetrics, id).weight, 3, id);
assert.equal(findCode(richMetrics, 'love-neighbor').weight, 1);
assert.equal(findCode(richMetrics, 'no-defraud').weight, 1);
for (const polarity of ['virtue', 'vice']) {
  const qualities = aggregate(data, { dimension: 'virtues', books, polarity });
  assert(qualities.groups.every(g => g.sphere === 'world' && g.polarity === polarity));
}
console.log(`PASS: synthetic counting regressions + ${combinations} live filter combinations; additive hierarchy, realm/sphere, modes, parallels, evidence unions.`);
