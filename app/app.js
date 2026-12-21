const labels = {observed: '已观测', forecast: '机构预测', research: '历史研究'};
const state = { observations: [], sources: [] };
const $ = (s) => document.querySelector(s);

async function load() {
  const [observations, sources] = await Promise.all([
    fetch('../data/observations.json').then(r => r.json()),
    fetch('../data/sources.json').then(r => r.json())
  ]);
  state.observations = observations;
  state.sources = sources;
  const dimensions = [...new Set(observations.map(x => x.dimension))];
  dimensions.forEach(d => $('#dimension').insertAdjacentHTML('beforeend', `<option value="${escapeHtml(d)}">${escapeHtml(d)}</option>`));
  $('#dimension').addEventListener('change', render);
  $('#status').addEventListener('change', render);
  render();
}
function escapeHtml(value) { return String(value).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c])); }
function render() {
  const dimension = $('#dimension').value;
  const status = $('#status').value;
  const rows = state.observations.filter(x => (dimension === 'all' || x.dimension === dimension) && (status === 'all' || x.status === status));
  $('#count').textContent = `${rows.length} 条记录`;
  $('#cards').innerHTML = rows.map(card).join('') || '<p>没有符合筛选条件的记录。</p>';
  $('#source-list').innerHTML = state.sources.map(source).join('');
}
function card(x) {
  const source = state.sources.find(s => s.id === x.source_id);
  return `<article class="card"><div class="card-top"><span class="dimension">${escapeHtml(x.dimension)}</span><span class="badge ${escapeHtml(x.status)}">${labels[x.status] || escapeHtml(x.status)}</span></div><h3>${escapeHtml(x.summary)}</h3><p class="region">${escapeHtml(x.region)} · 覆盖 ${escapeHtml(x.observed_period)}</p><p class="note">${escapeHtml(x.interpretation_note)}</p><p class="meta">本项目更新时间 ${escapeHtml(x.updated_at)} · <a href="${escapeHtml(source?.url || '#')}" target="_blank" rel="noreferrer">${escapeHtml(source?.name || '来源未登记')}</a></p></article>`;
}
function source(x) { return `<div class="source"><a href="${escapeHtml(x.url)}" target="_blank" rel="noreferrer">${escapeHtml(x.name)}</a><small>${escapeHtml(x.type)} · ${x.published_at ? `发布 ${escapeHtml(x.published_at)} · ` : ''}登记 ${escapeHtml(x.accessed_at || '')}</small></div>`; }
load().catch(error => { $('#cards').innerHTML = `<p>数据加载失败，请使用 README 中的本地 HTTP 服务运行示例。</p>`; console.error(error); });
