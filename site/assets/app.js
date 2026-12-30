'use strict';
const byId = id => document.getElementById(id);
const inputs = ['q', 'type', 'region', 'year', 'topic'].map(byId);
const order = byId('order');
const cards = byId('cards');
const state = { items: [], limit: 12, view: 'grid' };
const collator = new Intl.Collator('vi', { sensitivity: 'base' });
const fold = text => text.toLocaleLowerCase('vi').normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g, 'd').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const labels = { academic: 'Học thuật', policy: 'Chính sách' };
const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
};
function icon(id) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  const use = document.createElementNS(svg.namespaceURI, 'use');
  use.setAttribute('href', '#' + id);
  svg.setAttribute('aria-hidden', 'true');
  svg.append(use);
  return svg;
}
function external(url, label, service, glyph, kind) {
  const link = el('a', kind);
  if (new URL(url).protocol !== 'https:') throw new Error('Invalid external URL');
  link.href = url;
  link.target = '_blank';
  link.rel = 'noopener noreferrer';
  link.title = service ? label + ' (' + service + ')' : label;
  link.setAttribute('aria-label', link.title);
  link.append(icon(glyph), label);
  if (service) link.append(el('span','service',' (' + service + ')'));
  link.append(icon('open'));
  return link;
}
function docCard(d) {
  const article = el('article', d.type);
  const meta = el('div', 'meta');
  const kind = el('span', 'kind', labels[d.type]);
  kind.prepend(icon(d.type));
  const region = el('span','region', d.country_or_region);
  region.prepend(icon('pin'));
  meta.append(kind, el('time', '', d.year), region);
  const title = el('h3', '', d.title_vi);
  title.title = d.title;
  title.id = 'title-' + d.id;
  article.setAttribute('aria-labelledby', title.id);
  const authors = el('p', 'authors', d.authors_or_agency.join(', '));
  const tags = el('div','tags');
  for (const topic of d.topic_tags) {
    const tag = el('button','',topic);
    tag.type = 'button';
    tag.title = 'Lọc theo chủ đề ' + topic;
    tag.setAttribute('aria-label', tag.title);
    tag.dataset.topic = topic;
    tag.setAttribute('aria-pressed', String(topic === byId('topic').value));
    tags.append(tag);
  }
  const info = el('div','info');
  info.append(meta, title, authors, tags);
  const notes = el('div','notes');
  const summary = el('h4','','Điểm chính');
  const bullets = el('ul');
  for (const point of d.key_findings) bullets.append(el('li', '', point));
  notes.append(summary, bullets);
  if (d.type === 'policy' && d.policy_recommendations.length) {
    const rec = el('div','recommend');
    const content = el('div');
    content.append(el('strong', '', 'Khuyến nghị'), ' ' + d.policy_recommendations.join(' '));
    rec.append(icon('tip'), content);
    notes.append(rec);
  }
  const links = el('div','actions');
  links.append(external(d.details_url, 'Chi tiết', 'GitHub', 'github', 'detail'),
               external(d.hf_url, 'Xem PDF', 'Hugging Face', 'file', 'pdf'),
               external(d.source_url, 'Nguồn gốc', '', 'link', 'source'));
  article.append(info, notes, links);
  return article;
}
function populate(id, values, numeric = false) {
  const unique = Array.from(new Set(values));
  unique.sort(numeric ? (a,b) => b - a : collator.compare);
  for (const choice of unique) byId(id).add(new Option(choice, choice));
  return unique.length;
}
function readURL() {
  const params = new URLSearchParams(location.search);
  for (const input of [...inputs, order]) {
    const value = params.get(input.id) || '';
    if (input.tagName === 'INPUT') input.value = value;
    else if ([...input.options].some(opt => opt.value === value)) input.value = value;
    else input.selectedIndex = 0;
  }
  render();
}
function updateURL() {
  const url = new URL(location.href);
  for (const input of [...inputs, order]) {
    if (input.value && !(input === order && input.value === 'new')) url.searchParams.set(input.id, input.value);
    else url.searchParams.delete(input.id);
  }
  if (url.href !== location.href) history.replaceState(null, '', url);
}
function render(resetLimit = true) {
  if (resetLimit) state.limit = 12;
  const [raw, type, region, year, topic] = inputs.map(field => field.value.trim());
  const words = fold(raw).split(' ').filter(Boolean);
  const results = state.items.filter(d =>
    (!type || type === d.type) && (!region || region === d.country_or_region) &&
    (!year || year === String(d.year)) && (!topic || d.topic_tags.includes(topic)) &&
    words.every(word => word.length <= 2 ? d.search.split(' ').includes(word) : d.search.includes(word)));
  if (order.value === 'title') results.sort((a,b) => collator.compare(a.title_vi, b.title_vi));
  else results.sort((a,b) => (order.value === 'old' ? 1 : -1) * (a.year - b.year));
  for (const field of inputs) field.parentElement.classList.toggle('chosen', Boolean(field.value));
  const active = Boolean(raw || type || region || year || topic);
  document.querySelector('.tools .reset').hidden = !active;
  byId('heading').textContent = active ? 'Kết quả' : 'Tất cả tài liệu';
  byId('count').textContent = results.length;
  byId('count').setAttribute('aria-label', results.length + ' tài liệu');
  byId('empty').hidden = results.length !== 0;
  byId('more').hidden = results.length <= state.limit;
  const fragment = document.createDocumentFragment();
  for (const d of results.slice(0, state.limit)) fragment.append(docCard(d));
  cards.replaceChildren(fragment);
  cards.setAttribute('aria-busy','false');
}
function update() { render(); updateURL(); }
function setView(view) {
  state.view = view === 'list' ? 'list' : 'grid';
  cards.classList.toggle('rows', state.view === 'list');
  for (const key of ['list', 'grid']) byId(key + 'view').setAttribute('aria-pressed',String(state.view === key));
  try { localStorage.setItem('vault-layout', state.view); } catch { /* No persistent storage. */ }
}
async function start() {
  const response = await fetch('summaries/index.json');
  if (!response.ok) throw new Error('Cannot read summary catalog');
  state.items = await response.json();
  for (const d of state.items) {
    d.search = fold([d.title, d.title_vi, d.id, d.year, d.country_or_region, d.type, labels[d.type],
      ...d.topic_tags, ...d.authors_or_agency, ...d.key_findings, ...d.policy_recommendations].join(' '));
  }
  byId('total').textContent = state.items.length;
  byId('regions').textContent = populate('region',state.items.map(d => d.country_or_region));
  byId('topics').textContent = populate('topic',state.items.flatMap(d => d.topic_tags));
  populate('year',state.items.map(d => d.year),true);
  byId('stats').hidden = false;
  try { setView(localStorage.getItem('vault-layout')); } catch { setView('grid'); }
  byId('filters').addEventListener('submit', event => { event.preventDefault(); update(); });
  for (const field of [...inputs,order]) field.addEventListener(field.id === 'q' ? 'input' : 'change', update);
  for (const button of document.querySelectorAll('.reset')) {
    button.addEventListener('click', () => { byId('filters').reset(); update(); byId('q').focus(); });
  }
  cards.addEventListener('click', event => {
    const tag = event.target.closest('[data-topic]');
    if (!tag) return;
    const topic = byId('topic');
    topic.value = topic.value === tag.dataset.topic ? '' : tag.dataset.topic;
    update();
    topic.focus({ preventScroll: true });
    byId('filters').scrollIntoView({ block: 'start' });
  });
  byId('gridview').addEventListener('click', () => setView('grid'));
  byId('listview').addEventListener('click', () => setView('list'));
  byId('more').addEventListener('click', () => {
    const previous = state.limit;
    state.limit += 12;
    render(false);
    const added = cards.children[previous];
    if (added) { added.tabIndex = -1; added.focus(); }
  });
  window.addEventListener('popstate', readURL);
  window.addEventListener('keydown', event => {
    if (event.key === '/' && !event.metaKey && !event.altKey && !event.ctrlKey && !event.target.matches('input,select,textarea')) {
      event.preventDefault(); byId('q').focus();
    }
  });
  readURL();
}
start().catch(error => {
  console.error(error);
  cards.setAttribute('aria-busy','false');
  byId('error').hidden = false;
  byId('count').textContent = '—';
});
