/* Local data only. Source evidence and distinct codes remain intact at every level. */
'use strict';
const $ = id => document.getElementById(id);
const BOOKS = ['Matthew', 'Mark', 'Luke', 'John'];
const COLORS = ['#d8efdf', '#a3d5bd', '#58ac91', '#216e63'];
const CATEGORY = { world: '#216e63', god: '#345f8c', virtue: '#216e63', vice: '#a85b25', mixed: '#586c74' };
const state = { dimension: 'teachings', path: [], selected: null, query: '', color: 'breadth',
  realm: 'world', kind: 'all', sphere: 'world', polarity: 'all', mode: 'all', size: 'passages', parallels: false, ascending: false };
let data, results, currentView, visible = [], total = 0, via = null;
const percent = n => `${(n * 100).toFixed(1)}%`;
const hasModes = () => ['teachings', 'virtues'].includes(state.dimension);
const unitLabel = () => state.size === 'verses' ? 'cited-verse associations' : state.parallels ? 'grouped code associations' : 'passage × code associations';
function el(tag, text, className) { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (className) n.className = className; return n; }
function selectedBooks() { return new Set([...document.querySelectorAll('#books input:checked')].map(n => n.value)); }
function levelName() {
  if (!state.path.length && state.dimension !== 'themes') return 'families';
  if (visible.some(f => f.type === 'group')) return 'subcategories';
  return state.dimension === 'teachings' ? 'teachings' : state.dimension === 'themes' ? 'themes' : 'codes';
}
function childKind(f) { return f.children.some(c => c.type === 'group') ? 'subcategories' : state.dimension === 'teachings' ? 'specific teachings' : 'specific codes'; }
function categoryOf(f) { const g = f.category || f; return state.dimension === 'teachings' ? g.realm : state.dimension === 'virtues' ? g.polarity : 'mixed'; }
function colorOf(f) {
  if (state.color === 'category') return CATEGORY[categoryOf(f)];
  if (state.color === 'direct') return d3.interpolateRgbBasis(COLORS)(f.direct / f.weight);
  return COLORS[Math.max(0, Object.keys(f.books).length - 1)];
}
function foreground(color) {
  const c = d3.color(color).rgb();
  const v = [c.r, c.g, c.b].map(n => { n /= 255; return n <= .04045 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4; });
  return (v[0] * .2126 + v[1] * .7152 + v[2] * .0722 + .05) / .05 >= 4.5 ? '#000000' : '#ffffff';
}
function activate(f, focusMap = false) {
  via = null;
  $('tooltip').hidden = true;
  if (f.type === 'group') { state.path = [...f.path]; state.selected = null; render(); if (focusMap) $('map-title').focus(); }
  else {
    state.selected = f.id;
    document.querySelectorAll('[data-code]').forEach(n => { const active = n.dataset.code === f.id; n.setAttribute('aria-pressed', String(active)); n.classList.toggle('selected', active); });
    renderEvidence();
    if (innerWidth <= 720) $('evidence').scrollIntoView({ block: 'start' });
  }
}
function renderMap() {
  const map = $('treemap'); map.replaceChildren();
  if (!visible.length) {
    const box = el('div', undefined, 'empty'); box.append(el('h2', 'No matching associations'), el('p', 'Select a Gospel, change the analysis filters, or clear your search.'));
    const reset = el('button', 'Reset filters'); reset.addEventListener('click', resetFilters); box.append(reset); map.append(box); return;
  }
  const tree = d3.hierarchy({ children: visible }, d => d.type ? null : d.children).sum(d => d.type ? d.weight : 0).sort((a, b) => b.value - a.value);
  d3.treemap().tile(d3.treemapSquarify.ratio(1.3)).size([map.clientWidth, map.clientHeight]).padding(0).round(false)(tree);
  for (const leaf of tree.leaves()) {
    const f = leaf.data, w = leaf.x1 - leaf.x0, h = leaf.y1 - leaf.y0;
    const b = el('button', undefined, `tile ${w * h > 23000 ? 'large' : w < 115 || h < 75 ? 'small' : ''} ${w < 42 || h < 28 ? 'tiny' : ''}`);
    const color = colorOf(f);
    b.style.cssText = `left:${leaf.x0}px;top:${leaf.y0}px;width:${w}px;height:${h}px;background:${color};--tile-color:${color};color:${foreground(color)}`;
    b.setAttribute('aria-label', `${f.label}. ${f.weight} ${unitLabel()}, ${percent(f.weight / total)}. ${f.type === 'group' ? `Open ${f.children.length} ${childKind(f)}.` : 'Show source evidence.'}`);
    if (f.type === 'group') b.dataset.node = f.id;
    if (f.type === 'code') { b.dataset.code = f.id; b.setAttribute('aria-pressed', String(f.id === state.selected)); b.classList.toggle('selected', f.id === state.selected); }
    const inner = el('span', undefined, 'tile-inner'); inner.append(el('span', f.label, 'tile-label'), el('span', `${percent(f.weight / total)} · ${f.weight}`, 'tile-figure')); b.append(inner);
    b.addEventListener('click', event => activate(f, event.detail === 0));
    b.addEventListener('pointermove', event => {
      const tip = $('tooltip'); tip.replaceChildren(el('strong', f.label), el('span', `${f.weight} ${unitLabel()} · ${percent(f.weight / total)} · ${Object.keys(f.books).length}/4 Gospels${f.type === 'group' ? ` · ${f.children.length} ${childKind(f)}` : ''}`));
      tip.hidden = false; tip.style.left = `${Math.max(8, Math.min(event.clientX + 14, innerWidth - 315))}px`; tip.style.top = `${Math.max(8, Math.min(event.clientY + 14, innerHeight - 110))}px`;
    });
    b.addEventListener('pointerleave', () => $('tooltip').hidden = true); b.addEventListener('blur', () => $('tooltip').hidden = true); map.append(b);
  }
  // A proportional cell may be too small for a full sentence. Clip at whole
  // lines, retaining the full accessible name, hover text and ranking label.
  const marks = [...map.querySelectorAll('.tile:not(.tiny)')].map(b => {
    const label = b.querySelector('.tile-label'), figure = b.querySelector('.tile-figure');
    const inner = getComputedStyle(label.parentElement);
    const available = b.clientHeight - parseFloat(inner.paddingTop) - parseFloat(inner.paddingBottom)
      - figure.getBoundingClientRect().height - parseFloat(getComputedStyle(figure).marginTop);
    return { label, figure, lines: Math.max(0, Math.floor(available / parseFloat(getComputedStyle(label).lineHeight))),
      narrow: figure.scrollWidth > figure.clientWidth };
  });
  for (const {label, figure, lines, narrow} of marks) {
    if (!lines) label.hidden = true;
    else { label.style.webkitLineClamp = String(lines); label.style.display = '-webkit-box'; label.style.webkitBoxOrient = 'vertical'; }
    if (narrow) figure.textContent = figure.textContent.split(' · ')[1];
  }
}
function addVerse(parent, v) {
  const p = el('p', undefined, 'verse'); p.append(el('span', v.id, 'verse-number'), document.createTextNode(v.text || '[No verse text in this edition; see source note.]')); parent.append(p);
  (v.notes || []).forEach(note => parent.append(el('p', note, 'source-notes')));
}
function focusEvidence() {
  const heading = $('evidence').querySelector('h2');
  if (heading) { heading.tabIndex = -1; heading.focus(); }
}
function renderRelated() {
  const box = $('related'); box.replaceChildren(); box.hidden = true;
  if (state.dimension !== 'teachings' || !currentView.node) return;
  const links = data.dimensions.teachings.also_find.filter(l => l.from === currentView.node.id);
  if (!links.length) return;
  // Separate lookup: related items must never enter visible, the totals, ranking, or CSV.
  const pool = GospelMetrics.aggregate(data, { ...state, realm: 'all', kind: 'all', books: selectedBooks(), query: '' });
  const list = el('ul');
  for (const link of links) {
    const target = pool.codes.find(c => c.id === link.code);
    if (!target || (link.only_in && !target.entries.some(e => link.only_in.includes(e.passage.reference)))) continue;
    const row = el('li'), button = el('button', target.label);
    button.dataset.related = target.id;
    const trail = target.parentPath.map(id => pool.nodes.get(id).label);
    if (currentView.node.realm !== target.category.realm) trail.unshift(target.category.realm === 'world' ? 'How to live' : 'God & faith');
    row.append(button, el('span', trail.join(' › '), 'related-path'));
    button.addEventListener('click', () => {
      via = { link, label: currentView.node.label, sourcePath: [...state.path], realm: state.realm,
        kind: state.kind, search: $('search').value, selected: state.selected };
      if (state.realm !== 'all' && state.realm !== target.category.realm) state.realm = target.category.realm;
      $('realm').value = state.realm; state.query = ''; $('search').value = '';
      state.path = [...target.parentPath]; state.selected = target.id;
      render(); focusEvidence();
    });
    list.append(row);
  }
  if (!list.children.length) return;
  box.hidden = false;
  box.append(el('h3', 'See also'), el('p', 'Related teachings counted on other shelves.'), list);
}
function returnFromRelated() {
  const origin = via; via = null;
  Object.assign(state, { realm: origin.realm, kind: origin.kind, query: origin.search.trim().toLowerCase(),
    path: origin.sourcePath, selected: origin.selected });
  $('realm').value = state.realm; $('kind').value = state.kind; $('search').value = origin.search;
  render(); ($('related').querySelector('[data-related="' + origin.link.code + '"]') || $('map-title')).focus();
}
function renderEvidence() {
  const panel = $('evidence'); panel.replaceChildren(); panel.scrollTop = 0;
  const f = visible.find(f => f.id === state.selected);
  if (!f) { panel.append(el('p', 'No code selected. Adjust the filters to find passage evidence.', 'empty')); return; }
  const top = el('div', undefined, 'evidence-top'); top.append(el('h2', f.label));
  const stats = el('div', undefined, 'evidence-stats');
  for (const [value, label] of [[f.weight, state.size === 'verses' ? 'verse weight' : 'associations'], [f.passages, 'source passages'], [Object.keys(f.books).length + '/4', 'Gospels']]) {
    const stat = el('div'); stat.append(el('strong', String(value)), el('span', label)); stats.append(stat);
  }
  top.append(stats, el('p', f.description || (f.type === 'group' ? 'Open this family to explore its distinct codes.' : 'Read the passage-level statement alongside its source.'), 'definition'));
  const category = f.category || f;
  if (category.realm) top.append(el('p', `${category.realm === 'world' ? 'How to live' : 'God & faith'} · ${category.kind}`, 'classification'));
  if (category.polarity) top.append(el('p', `${category.polarity === 'virtue' ? 'Virtue' : 'Vice'} · ${category.sphere === 'world' ? 'world-facing' : 'God-facing'}`, 'classification'));
  if (hasModes()) top.append(el('p', `${percent(f.direct / f.weight)} of this weight has direct-mode evidence.`, 'definition'));
  if (state.parallels) top.append(el('p', 'Weights group marked parallels; all source accounts remain below.', 'definition'));
  panel.append(top);
  let entries = f.entries;
  if (via && via.link.code === f.id) {
    const related = el('div', undefined, 'route-context'), back = el('button', 'Back to ' + via.label);
    back.addEventListener('click', returnFromRelated);
    related.append(back, el('p', via.link.why));
    if (via.link.only_in && !via.showAll) {
      entries = f.entries.filter(e => via.link.only_in.includes(e.passage.reference));
      related.append(el('p', 'Showing the linked passage evidence below. Totals above cover the whole teaching.'));
      if (entries.length < f.entries.length) {
        const all = el('button', 'Show all ' + f.entries.length + ' source passages');
        all.addEventListener('click', () => { via.showAll = true; renderEvidence(); focusEvidence(); }); related.append(all);
      }
    }
    top.append(related);
  }
  if (f.type === 'group') {
    const children = el('div', undefined, 'family-children');
    children.append(el('h3', `${f.children.length} ${childKind(f)}${f.children.some(c => c.type === 'group') ? ` · ${f.codeCount} teachings` : ''}`));
    for (const c of f.children) {
      const button = el('button', c.label); button.append(el('span', String(c.weight)));
      if (c.type === 'group') button.dataset.node = c.id;
      button.addEventListener('click', event => {
        if (c.type === 'group') activate(c, event.detail === 0);
        else {
          state.path = [...f.path]; state.selected = c.id; render();
          if (event.detail === 0) { const heading = $('evidence').querySelector('h2'); heading.tabIndex = -1; heading.focus(); }
          if (innerWidth <= 720) $('evidence').scrollIntoView({ block: 'start' });
        }
      }); children.append(button);
    }
    panel.append(children); return;
  }
  const modes = new Map(); f.entries.forEach(e => e.items.forEach(i => { if (i.mode) modes.set(i.mode, (modes.get(i.mode) || 0) + 1); }));
  if (modes.size) top.append(el('p', [...modes].map(([k, n]) => `${k}: ${n} coded statement${n === 1 ? '' : 's'}`).join(' · '), 'definition'));
  const list = el('div', undefined, 'passage-list'); list.append(el('h3', 'Passage statements & source evidence'));
  const contexts = state.dimension === 'teachings' ? data.dimensions.teachings.evidence_contexts?.[f.id] : null;
  if (contexts) {
    const notes = Object.entries(contexts).map(([label, refs]) => [label, entries.filter(e => refs.includes(e.passage.reference)).length]).filter(([, n]) => n);
    if (notes.length) list.append(el('p', notes.map(([label, n]) => label + ': ' + n).join(' · '), 'definition'));
  }
  entries.forEach(({ passage, items }, index) => {
    const detail = el('details', undefined, 'passage'); detail.open = index === 0;
    const summary = el('summary', passage.reference); summary.append(el('span', passage.title, 'passage-title')); detail.append(summary);
    if (passage.parallel) detail.append(el('p', `Marked parallel: ${passage.parallel}`, 'source-notes'));
    const original = el('div', undefined, 'extracted');
    const context = Object.entries(contexts || {}).find(([, refs]) => refs.includes(passage.reference));
    if (context) original.append(el('p', context[0], 'classification'));
    for (const item of items) { const line = el('p', item.text || f.label); line.append(el('br'), el('small', `${item.mode ? `${item.mode} · ` : ''}${item.evidence.join(', ')}`)); original.append(line); }
    detail.append(original);
    const evidence = new Set(items.flatMap(i => i.evidence)); passage.verses.filter(v => evidence.has(v.id)).forEach(v => addVerse(detail, v));
    const full = el('details', undefined, 'read-full'); full.append(el('summary', `Read full passage (${passage.verses.length} verse positions)`)); passage.verses.forEach(v => addVerse(full, v)); detail.append(full);
    detail.append(el('p', `Coding: ${passage.coding.coder}. ${passage.coding.file}:${passage.coding.line}`, 'source-notes coding-location')); list.append(detail);
  }); panel.append(list);
}
function renderTable() {
  const body = $('ranking-body'); body.replaceChildren();
  for (const f of state.ascending ? [...visible].reverse() : visible) {
    const row = el('tr'), label = el('td'), b = el('button', f.label);
    if (f.type === 'code') { b.dataset.code = f.id; b.setAttribute('aria-pressed', String(f.id === state.selected)); }
    b.addEventListener('click', event => activate(f, event.detail === 0)); label.append(b);
    const share = el('td'), bar = el('span', undefined, 'share-bar'); bar.style.setProperty('--share-width', `${Math.max(1, f.weight / visible[0].weight * 55)}px`); share.append(bar, document.createTextNode(percent(f.weight / total)));
    row.append(label, el('td', String(f.weight)), share, el('td', `${Object.keys(f.books).length}/4`)); body.append(row);
  }
  if (!visible.length) { const td = el('td', 'No results for these filters.'); td.colSpan = 4; const tr = el('tr'); tr.append(td); body.append(tr); }
  $('label-column').textContent = { families: 'Family', subcategories: 'Subcategory', teachings: 'Specific teaching', themes: 'Theme', codes: 'Specific code' }[levelName()];
  $('ranking-summary').textContent = `${visible.length} visible ${levelName()} · same weights as the treemap`;
}
function rootTitle() { if (state.dimension === 'teachings') return { world: 'How to live', god: 'God & faith', all: 'Both teaching realms' }[state.realm]; return { virtues: 'Virtues & vices', topics: 'Topics', themes: 'Themes' }[state.dimension]; }
function renderLegend() {
  const legend = $('legend'); legend.replaceChildren(); let entries;
  if (state.color === 'breadth') entries = COLORS.map((c, i) => [c, `${i + 1} Gospel${i ? 's' : ''}`]);
  else if (state.color === 'direct') entries = [0, .5, 1].map(n => [d3.interpolateRgbBasis(COLORS)(n), `${percent(n)} direct`]);
  else entries = state.dimension === 'teachings' ? [[CATEGORY.world, 'How to live'], [CATEGORY.god, 'God & faith']] : [[CATEGORY.virtue, 'Virtue'], [CATEGORY.vice, 'Vice']];
  for (const [color, label] of entries) { const part = el('span', undefined, 'legend-block'), swatch = el('span', undefined, 'swatch'); swatch.style.background = color; part.append(swatch, document.createTextNode(label)); legend.append(part); }
}
function render() {
  if (!data) return; const modes = hasModes();
  $('realm-control').hidden = state.dimension !== 'teachings'; $('kind-control').hidden = state.dimension !== 'teachings' || state.realm === 'world';
  $('sphere-control').hidden = $('polarity-control').hidden = state.dimension !== 'virtues'; $('mode-control').hidden = !modes;
  $('color').options[1].disabled = $('color').options[2].disabled = !modes;
  if (!modes && state.color !== 'breadth') { state.color = 'breadth'; $('color').value = 'breadth'; }
  results = GospelMetrics.aggregate(data, { ...state, books: selectedBooks() });
  currentView = GospelMetrics.getView(results, state.path); state.path = currentView.path;
  visible = state.dimension === 'themes' ? results.codes : currentView.items;
  total = d3.sum(visible, f => f.weight);
  if (!visible.some(f => f.id === state.selected)) state.selected = visible[0]?.id || null;
  $('map-title').textContent = currentView.node?.label || rootTitle(); $('map-summary').textContent = `${visible.length} ${levelName()} · ${total.toLocaleString()} ${unitLabel()}`;
  const crumbs = $('breadcrumbs'); crumbs.replaceChildren();
  if (state.path.length) {
    const trail = [null, ...state.path];
    trail.forEach((id, index) => {
      if (index) crumbs.append(el('span', '/', 'crumb-separator'));
      const label = id ? results.nodes.get(id).label : rootTitle();
      if (index === trail.length - 1) { const current = el('span', label); current.setAttribute('aria-current', 'page'); crumbs.append(current); }
      else {
        const back = el('button', label); back.dataset.depth = String(index);
        back.addEventListener('click', () => { state.path = state.path.slice(0, index); state.selected = null; render(); $('map-title').focus(); }); crumbs.append(back);
      }
    });
  } else crumbs.append(el('span', state.dimension === 'themes' ? 'Select a theme to read its evidence' : 'Family → subcategory → specific teaching → evidence'));
  $('distribution').setAttribute('aria-labelledby', `${state.dimension}-tab`); $('area-label').textContent = `Area = ${unitLabel()}`;
  $('treemap').setAttribute('aria-label', `Treemap. Area is proportional to ${unitLabel()}. The full ranking below offers the same controls.`);
  $('dimension-note').textContent = state.dimension === 'themes' ? 'Themes are relational motifs, not additional commands. Their descriptions and evidence remain interpretive.' : levelName() === 'subcategories' ? 'Open a subcategory to see its specific teachings. Percentages are within this family; child weights sum to the family total.' : state.path.length ? 'Select a specific teaching for its statements and source verses. Percentages are within this category and these filters.' : 'Open a family, then a subcategory where present, to reach specific teachings. Area sums teaching associations, not unique passages. The ranking provides the same controls with full labels.';
  $('tooltip').hidden = true; renderMap(); renderEvidence(); renderTable(); renderLegend(); renderRelated();
}
function resetFilters() {
  via = null;
  Object.assign(state, { path: [], selected: null, query: '', realm: 'world', kind: 'all', sphere: 'world', polarity: 'all', mode: 'all', size: 'passages', parallels: false, color: 'breadth', ascending: false });
  $('search').value = ''; document.querySelectorAll('#books input').forEach(n => n.checked = true);
  for (const key of ['realm', 'kind', 'sphere', 'polarity', 'mode', 'size', 'color']) $(key).value = state[key];
  $('parallels').checked = false; $('sort-count').textContent = 'Weight ↓'; $('count-column').setAttribute('aria-sort', 'descending'); render();
}
document.querySelectorAll('[data-dimension]').forEach(button => {
  button.addEventListener('click', () => { state.dimension = button.dataset.dimension; state.path = []; state.selected = null; document.querySelectorAll('[data-dimension]').forEach(n => { const active = n === button; n.setAttribute('aria-selected', String(active)); n.tabIndex = active ? 0 : -1; }); render(); });
  button.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return; event.preventDefault(); const tabs = [...document.querySelectorAll('[data-dimension]')]; let i = tabs.indexOf(button);
    i = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (i + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length; tabs[i].click(); tabs[i].focus();
  });
});
// Explicit navigation or a changed filter leaves the alternate-route evidence lens.
for (const id of ['breadcrumbs','books','search','realm','kind','sphere','polarity','mode','size','color','parallels']) {
  $(id).addEventListener(id === 'breadcrumbs' ? 'click' : id === 'search' ? 'input' : 'change', () => { via = null; }, true);
}
document.querySelector('.tabs').addEventListener('click', () => { via = null; }, true);
$('books').addEventListener('change', render);
$('search').addEventListener('input', () => { state.query = $('search').value.trim().toLowerCase(); state.path = []; render(); });
for (const key of ['realm', 'kind', 'sphere', 'polarity', 'mode', 'size', 'color']) $(key).addEventListener('change', () => { state[key] = $(key).value; if (['realm', 'kind', 'sphere', 'polarity'].includes(key)) { state.path = []; state.selected = null; } render(); });
$('parallels').addEventListener('change', () => { state.parallels = $('parallels').checked; render(); });
$('reset').addEventListener('click', resetFilters);
$('sort-count').addEventListener('click', () => { state.ascending = !state.ascending; $('sort-count').textContent = state.ascending ? 'Weight ↑' : 'Weight ↓'; $('count-column').setAttribute('aria-sort', state.ascending ? 'ascending' : 'descending'); renderTable(); });
$('method-toggle').addEventListener('click', () => { $('method').hidden = !$('method').hidden; $('method-toggle').setAttribute('aria-expanded', String(!$('method').hidden)); });
$('export').addEventListener('click', () => {
  if (!data) return; const quote = value => `"${String(value).replaceAll('"', '""')}"`;
  const csv = [['dimension', 'level', 'id', 'label', 'weight', 'share', 'metric', 'source_passages', 'gospels', 'mode_filter', 'parallel_grouping', 'books_filter', 'realm_filter', 'kind_filter', 'sphere_filter', 'polarity_filter', 'search', 'definition', 'parent_path', 'parent_labels'], ...visible.map(f => [state.dimension, f.level || 'code', f.id, f.label, f.weight, f.weight / total, unitLabel(), f.passages, Object.keys(f.books).join('; '), hasModes() ? state.mode : 'not applicable', state.parallels, [...selectedBooks()].join('; '), state.realm, state.kind, state.sphere, state.polarity, state.query, f.description, state.path.join('/'), state.path.map(id => results.nodes.get(id).label).join(' / ')])].map(row => row.map(quote).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' })), a = el('a'); a.href = url; a.download = `gospel-v2-${state.dimension}${state.path.length ? `-${state.path.join('-')}` : ''}.csv`; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
});
let resizeTimer; new ResizeObserver(() => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => data && renderMap(), 100); }).observe($('treemap'));
async function load() {
  $('export').disabled = true;
  try {
    const response = await fetch('data.json', { cache: 'no-cache' }); if (!response.ok) throw new Error(`Dataset unavailable (HTTP ${response.status})`); const candidate = await response.json();
    if (candidate.meta?.schema !== 2 || !candidate.passages?.length || !candidate.dimensions?.virtues) throw new Error('Expected a complete v2 dataset'); data = candidate;
    $('coverage').textContent = `${data.passages.length} passages · ${data.meta.books.reduce((n, b) => n + b.verses, 0).toLocaleString()} verse positions\nWorld English Bible · interpretive draft`;
    for (const dim of ['teachings', 'virtues', 'topics', 'themes']) $(`${dim}-count`).textContent = data.dimensions[dim].codes.length;
    $('provenance').textContent = `${data.meta.coder} ${data.meta.review_status}. Published ${new Date(data.meta.generated_at).toLocaleDateString()}. Source archive SHA-256: ${data.meta.source.sha256.slice(0, 16)}…. No OpenRouter calls were used for v2 coding.`;
    $('export').disabled = false; render();
  } catch (error) {
    data = undefined; const box = el('div', undefined, 'error'); box.append(el('h2', 'The dataset could not load'), el('p', `${error.message}. Check that the local server is running and rebuild the v2 data if needed.`)); const retry = el('button', 'Try again'); retry.addEventListener('click', load); box.append(retry); $('treemap').replaceChildren(box); $('coverage').textContent = 'Data unavailable';
  }
}
load();
