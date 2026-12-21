const $ = selector => document.querySelector(selector);
const escapeHtml = value => String(value ?? '').replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
let observations = [];
let sources = [];
let changes = [];
const sourceById = id => sources.find(source => source.id === id);
function card(record) {
  const source = sourceById(record.source_id);
  return `<article class="english-record"><b>${escapeHtml(record.region)}</b><p>${escapeHtml(record.summary)}</p><small>${escapeHtml(record.id)} · ${escapeHtml(record.status)} · version ${escapeHtml(record.version || 'unknown')} · coverage ${escapeHtml(record.coverage || 'unknown')}</small>${source ? `<br><a class="text-link" href="${escapeHtml(source.url)}" target="_blank" rel="noreferrer">${escapeHtml(source.name)} ↗</a>` : ''}</article>`;
}
function render(records, target = '#english-result') {
  $(target).innerHTML = records.length ? records.map(card).join('') : '<p class="english-note">No direct match. The service does not substitute a nearby or similar region.</p>';
}
async function load() {
  [observations, sources, changes] = await Promise.all([
    fetch('../data/observations.json').then(response => response.json()),
    fetch('../data/sources.json').then(response => response.json()),
    fetch('../data/changes.json').then(response => response.json())
  ]);
  render(observations.filter(record => ['observed','research'].includes(record.status)).slice(0, 5), '#records');
  $('#english-query').addEventListener('submit', event => {
    event.preventDefault();
    const kind = $('#english-kind').value;
    const region = $('#english-region').value.trim().toLowerCase();
    if (kind === 'changes') {
      $('#english-result').innerHTML = changes.map(change => `<article class="english-record"><b>${escapeHtml(change.scope)}</b><p>${escapeHtml(change.summary)}</p><small>${escapeHtml(change.previous_version)} → ${escapeHtml(change.version)} · ${escapeHtml(change.kind)}</small></article>`).join('');
      return;
    }
    let records = observations.filter(record => record.region.toLowerCase().includes(region));
    if (kind === 'history') records = observations.filter(record => record.status === 'research');
    if (kind === 'situation') records = observations.filter(record => record.region.toLowerCase().includes(region) || /global|pacific|east asia/i.test(record.region));
    render(records);
  });
}
load().catch(error => { $('#records').textContent = `Data load failed: ${error.message}`; });
