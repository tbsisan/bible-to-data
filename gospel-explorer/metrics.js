/* Pure aggregation shared by the browser and offline regression tests. */
'use strict';
(function (root) {
  const sort = (a, b) => b.weight - a.weight || a.label.localeCompare(b.label);
  function summarize(metadata, children) {
    const f = { ...metadata, type: 'group', children, weight: 0, direct: 0, units: 0, books: {}, entries: [], codeCount: 0 };
    const passageIds = new Set();
    for (const c of children) {
      f.weight += c.weight; f.direct += c.direct; f.units += c.units;
      f.codeCount += c.type === 'code' ? 1 : c.codeCount;
      f.entries.push(...c.entries);
      c.entries.forEach(e => passageIds.add(e.passage.id));
      for (const [book, count] of Object.entries(c.books)) f.books[book] = (f.books[book] || 0) + count;
    }
    f.passages = passageIds.size;
    return f;
  }
  function hierarchyTerms(specs, ancestors = [], terms = new Map()) {
    for (const s of specs) {
      const labels = [...ancestors, s.label];
      if (s.group) terms.set(s.group, [...labels, s.description || ''].join(' '));
      else hierarchyTerms(s.children, labels, terms);
    }
    return terms;
  }
  function navigation(families, specs) {
    const byGroup = new Map(families.map(g => [g.id, g])), claimed = new Set();
    function build(s) {
      if (s.group) {
        claimed.add(s.group);
        const g = byGroup.get(s.group);
        return g ? { ...g, id: s.id, label: s.label, description: s.description || g.description, groupIds: [s.group] } : null;
      }
      const children = s.children.map(build).filter(Boolean).sort(sort);
      if (!children.length) return null;
      return summarize({ id: s.id, label: s.label, description: s.description,
        realm: children[0].realm, kind: children[0].kind, groupIds: children.flatMap(c => c.groupIds) }, children);
    }
    const roots = specs.map(build).filter(Boolean);
    for (const g of families) if (!claimed.has(g.id)) roots.push({ ...g, groupIds: [g.id] });
    roots.sort(sort);
    const nodes = new Map();
    function index(node, path = []) {
      node.path = [...path, node.id]; node.level = path.length ? 'subcategory' : 'family';
      nodes.set(node.id, node);
      for (const child of node.children) {
        if (child.type === 'group') index(child, node.path);
        else child.parentPath = node.path;
      }
    }
    roots.forEach(n => index(n));
    return { roots, nodes };
  }
  function getView(result, requestedPath = []) {
    let items = result.roots, node = null;
    const path = [];
    for (const id of requestedPath) {
      const next = items.find(n => n.type === 'group' && n.id === id);
      if (!next) break;
      node = next; path.push(id); items = next.children;
    }
    return { path, node, items };
  }
  function aggregate(data, filters) {
    const { dimension, realm = 'world', kind = 'all', sphere = 'world', polarity = 'all',
      mode = 'all', size = 'passages', parallels = false, query = '', books } = filters;
    const vocabulary = data.dimensions[dimension];
    const specs = vocabulary.hierarchy || [];
    const terms = hierarchyTerms(specs);
    const groups = new Map(vocabulary.groups.filter(g => {
      if (dimension === 'teachings') return (realm === 'all' || g.realm === realm) &&
        (g.realm !== 'god' || kind === 'all' || g.kind === kind);
      if (dimension === 'virtues') return (sphere === 'all' || g.sphere === sphere) &&
        (polarity === 'all' || g.polarity === polarity);
      return true;
    }).map(g => [g.id, g]));
    const codes = new Map(vocabulary.codes.filter(c => groups.has(c.group) &&
      (!query || [c.label, c.description, groups.get(c.group).label, terms.get(c.group) || ''].join(' ').toLowerCase().includes(query)))
      .map(c => [c.id, { ...c, type: 'code', category: groups.get(c.group), entries: [], buckets: new Map(), books: {} }]));
    const hasModes = dimension === 'teachings' || dimension === 'virtues';
    for (const passage of data.passages) {
      if (!books.has(passage.book)) continue;
      const itemsByCode = new Map();
      for (const item of passage[dimension]) {
        if (!codes.has(item.code) || (hasModes && mode !== 'all' && item.mode !== mode)) continue;
        if (!itemsByCode.has(item.code)) itemsByCode.set(item.code, []);
        itemsByCode.get(item.code).push(item);
      }
      for (const [id, items] of itemsByCode) {
        const c = codes.get(id);
        const key = parallels && passage.parallel ? `parallel:${passage.parallel}` : `passage:${passage.id}`;
        const cited = new Set(items.flatMap(i => i.evidence));
        const direct = new Set(items.filter(i => i.mode === 'direct').flatMap(i => i.evidence));
        const bucket = c.buckets.get(key) || { weight: 0, direct: 0 };
        bucket.weight = Math.max(bucket.weight, size === 'verses' ? cited.size : 1);
        bucket.direct = Math.max(bucket.direct, size === 'verses' ? direct.size : Number(direct.size > 0));
        c.buckets.set(key, bucket);
        c.books[passage.book] = (c.books[passage.book] || 0) + 1;
        c.entries.push({ passage, items });
      }
    }
    const used = [...codes.values()].filter(c => c.entries.length);
    for (const c of used) {
      c.weight = [...c.buckets.values()].reduce((n, b) => n + b.weight, 0);
      c.direct = [...c.buckets.values()].reduce((n, b) => n + b.direct, 0);
      c.units = c.buckets.size;
      c.passages = new Set(c.entries.map(e => e.passage.id)).size;
    }
    used.sort(sort);
    const families = [...groups.values()].map(g => summarize(g, used.filter(c => c.group === g.id))).filter(g => g.weight).sort(sort);
    return { codes: used, groups: families, ...navigation(families, specs) };
  }
  root.GospelMetrics = { aggregate, getView };
  if (typeof module !== 'undefined') module.exports = root.GospelMetrics;
})(globalThis);
