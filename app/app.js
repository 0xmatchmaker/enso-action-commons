const scenarioData = {
  rain: {
    title: '降雨波动',
    signal: '如果本地雨型出现明显波动',
    exposure: '你的出行、居住和家人安排会先受到影响。',
    action: '今天先准备一条替代路线，并打开官方暴雨提醒。',
    basis: '当前东亚大范围雨型尚未确认 · 以本地官方预警为准'
  },
  heat: {
    title: '湿热累积',
    signal: '如果高温与高湿在几天内叠加',
    exposure: '通勤时间、睡眠、室内降温和家中长者会更需要照顾。',
    action: '检查降温设备、饮水和家人联系安排，记录本地体感变化。',
    basis: '香港 11 月偏暖偏湿为局地观测 · 不能代表整个东亚'
  },
  uncertainty: {
    title: '信息不确定',
    signal: '如果研究信号和本地天气暂时对不上',
    exposure: '最容易出现的是等待、焦虑和错过官方预警，而不是缺少更多图表。',
    action: '固定一个可信的官方来源，每周只复盘一次，不用追逐每条社交媒体消息。',
    basis: '项目只展示原始来源，不自行做归因或可信度评分'
  }
};
const locationNotes = {
  zh: {香港:'沿海、湿热与暴雨出行风险',武汉:'梅雨季、江汉流域与高温交替',上海:'沿海降雨、台风外围与闷热',东京:'梅雨、台风外围与高温'},
  en: {香港:'Coastal heat, humidity and heavy-rain travel exposure',武汉:'Meiyu rain, river-basin exposure and heat',上海:'Coastal rain, typhoon fringes and humidity',东京:'Meiyu rain, typhoon fringes and heat'}
};
const localMetrics = {香港:'11 月降雨高于常年 76%',武汉:'优先接入本地降水观测',上海:'优先接入本地降水观测',东京:'优先接入本地降水观测'};
const labels = {observed:'官方观测',forecast:'机构预测',official_alert:'官方信息',research:'历史研究',experience:'亲历经验',scenario:'情景推演',action:'行动选项'};
const state = {sources:[], observations:[], changes:[], experiences:[], scenario:'rain', language:localStorage.getItem('enso-language') || 'zh'};
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const escapeHtml = value => String(value ?? '').replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
const sourceById = id => state.sources.find(source => source.id === id);
const formatRecord = record => {
  const source = sourceById(record.source_id);
  return `<article class="query-card"><div class="query-card-head"><b>${escapeHtml(record.id)}</b><span class="status-pill ${record.status === 'observed' ? 'observed' : record.status === 'research' ? 'research' : 'action'}">${escapeHtml(labels[record.status] || record.status)}</span></div><h3>${escapeHtml(record.region)}</h3><p>${escapeHtml(record.summary)}</p><small>版本 ${escapeHtml(record.version || '未标注')} · 覆盖 ${escapeHtml(record.coverage || record.observed_period || '未知')} · 新鲜度 ${escapeHtml(record.freshness || '未知')}</small>${record.interpretation_note ? `<small class="query-note">边界 ${escapeHtml(record.interpretation_note)}</small>` : ''}${source ? `<a href="${escapeHtml(source.url)}" target="_blank" rel="noreferrer">${escapeHtml(source.name)} ↗</a>` : '<small>来源记录缺失</small>'}</article>`;
};

async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path} ${response.status}`);
  return response.json();
}

async function load() {
  [state.observations, state.sources, state.changes, state.experiences] = await Promise.all([
    loadJson('../data/observations.json'),
    loadJson('../data/sources.json'),
    loadJson('../data/changes.json'),
    loadJson('../data/experiences.json')
  ]);
  const version = state.observations.map(item => item.version).filter(Boolean).sort().at(-1) || '未标注';
  $('#location').value = localStorage.getItem('enso-location') || '香港';
  $('#data-version').textContent = version;
  $('#loaded-count').textContent = `${state.observations.length} 条观测 · ${state.sources.length} 个来源`;
  renderLanguage();
  renderLocation();
  renderScenario();
  renderSources();
  bind();
  updateProgress();
  renderDraft();
  renderQueryResult({kind:'situation', region:$('#query-region').value});
}

function bind() {
  $('#location').addEventListener('change', event => {
    localStorage.setItem('enso-location', event.target.value);
    $('#query-region').value = event.target.value;
    renderLocation();
  });
  $('#language-toggle').addEventListener('click', () => {
    state.language = state.language === 'zh' ? 'en' : 'zh';
    localStorage.setItem('enso-language', state.language);
    renderLanguage();
    renderLocation();
  });
  $$('.scenario-tab').forEach(button => button.addEventListener('click', () => {
    state.scenario = button.dataset.scenario;
    $$('.scenario-tab').forEach(item => item.classList.toggle('active', item === button));
    renderScenario();
  }));
  $$('.exposure').forEach(button => button.addEventListener('click', () => button.classList.toggle('selected')));
  $$('#actions input[type="checkbox"]').forEach(box => {
    box.checked = localStorage.getItem(`enso-${box.id}`) === '1';
    box.addEventListener('change', () => {
      localStorage.setItem(`enso-${box.id}`, box.checked ? '1' : '0');
      updateProgress();
    });
  });
  $$('[data-action]').forEach(button => button.addEventListener('click', () => {
    const box = $(`#${button.dataset.action}`);
    box.checked = true;
    box.dispatchEvent(new Event('change'));
    button.textContent = '已完成 ✓';
    button.disabled = true;
  }));
  $('#reset-progress').addEventListener('click', () => {
    $$('#actions input[type="checkbox"]').forEach(box => {
      box.checked = false;
      localStorage.removeItem(`enso-${box.id}`);
    });
    $$('[data-action]').forEach(button => {
      button.innerHTML = '标记为已完成 <span>→</span>';
      button.disabled = false;
    });
    updateProgress();
  });
  $('#data-query-form').addEventListener('submit', event => {
    event.preventDefault();
    renderQueryResult({kind:$('#query-kind').value, region:$('#query-region').value.trim(), id:$('#query-id').value.trim()});
  });
  $('#experience-form').addEventListener('submit', event => {
    event.preventDefault();
    const draft = {
      title:$('#experience-title').value.trim(),
      region:$('#experience-region').value.trim(),
      hazard:$('#experience-hazard').value.trim(),
      summary:$('#experience-summary').value.trim(),
      consents:['accuracy','anonymous','translation','agent','redistribution'].filter(name => $(`#consent-${name}`).checked),
      saved_at:new Date().toISOString()
    };
    localStorage.setItem('enso-experience-draft', JSON.stringify(draft));
    renderDraft();
  });
}

function renderLanguage() {
  const en = state.language === 'en';
  document.documentElement.lang = en ? 'en' : 'zh-CN';
  const copy = en ? {
    brandTitle:'ENSO Action Commons', brandSubtitle:'Personal Agent action desk', myLocation:'My watchpoint', navCockpit:'Cockpit', navScenarios:'Scenarios', navActions:'Actions', navData:'Public data', navExperience:'Experience draft', lastUpdated:'Last updated', weeklyWindow:'This week', currentSituation:'Current situation'
  } : {
    brandTitle:'厄尔尼诺行动网络', brandSubtitle:'个人 Agent 行动台', myLocation:'我的观察点', navCockpit:'驾驶舱', navScenarios:'推演路径', navActions:'行动清单', navData:'公共资料', navExperience:'经验草稿', lastUpdated:'上次整理', weeklyWindow:'本周行动窗口', currentSituation:'当前态势'
  };
  Object.entries(copy).forEach(([key, value]) => $$(`[data-i18n="${key}"]`).forEach(node => { node.textContent = value; }));
  $('#brand-title').textContent = copy.brandTitle;
  $('#brand-subtitle').textContent = copy.brandSubtitle;
  $('#kicker').textContent = en ? 'ENSO ACTION COMMONS · PERSONAL AGENT NETWORK' : 'ENSO ACTION COMMONS · 个人 Agent 行动网络';
  $('#page-title').textContent = en ? 'Know first, act with care.' : '先知道，再行动。';
  $('#page-intro').textContent = en ? 'Public records stay traceable. Personal decisions stay with you.' : '公共资料保持可核查，个人决定保留在你手中。';
  $('#language-toggle').textContent = en ? '中文' : 'English';
}

function renderLocation() {
  const location = $('#location').value;
  $('#location-note').textContent = locationNotes[state.language][location];
  $('#location-metric').textContent = location;
  $('#watch-location').textContent = location;
  $('#local-metric').textContent = localMetrics[location];
  $('#query-region').value = location;
}

function renderScenario() {
  const scenario = scenarioData[state.scenario];
  $('#scenario-content').innerHTML = `<div class="scenario-main"><div class="scenario-block"><span>推演信号</span><strong>${escapeHtml(scenario.signal)}</strong><p>${escapeHtml(scenario.basis)}</p></div><div class="scenario-block"><span>落到个人</span><strong>你会先感受到什么</strong><p>${escapeHtml(scenario.exposure)}</p></div><div class="scenario-block action-block"><span>行动刺激</span><strong>现在就能做</strong><p>${escapeHtml(scenario.action)}</p></div></div>`;
}

function renderSources() {
  const preferred = ['noaa-cpc-enso','noaa-ncei-global-202611','hko-202611','zhang-2020','wen-2020','ensowatch'];
  $('#source-list').innerHTML = preferred.map(id => sourceById(id)).filter(Boolean).map(source => `<div class="source"><a href="${escapeHtml(source.url)}" target="_blank" rel="noreferrer">${escapeHtml(source.name)}</a><small>${escapeHtml(source.type)} · ${source.published_at ? `发布 ${escapeHtml(source.published_at)} · ` : ''}登记 ${escapeHtml(source.accessed_at || '')}</small></div>`).join('');
}

function renderQueryResult(query) {
  const region = (query.region || '').toLowerCase();
  let html = '';
  if (query.kind === 'coverage') {
    const matches = state.observations.filter(record => record.region.toLowerCase().includes(region));
    const regions = [...new Set(state.observations.map(record => record.region))];
    html = matches.length ? `<div class="query-summary"><b>已找到 ${escapeHtml(query.region)}</b><span>支持 ${matches.length} 条记录，来源 ${new Set(matches.map(record => record.source_id)).size} 个，当前没有单独的缺测报告。</span></div>${matches.map(formatRecord).join('')}` : `<div class="empty-state">没有找到“${escapeHtml(query.region)}”的直接记录。系统不会自动套用邻市或相似地区。当前可查询地区包括 ${escapeHtml(regions.join('、'))}。</div>`;
  } else if (query.kind === 'situation') {
    const matches = state.observations.filter(record => record.region.toLowerCase().includes(region) || /全球|太平洋|东亚/.test(record.region));
    html = matches.length ? `<div class="query-summary"><b>态势结果 · ${escapeHtml(query.region || '未指定地区')}</b><span>全球背景、区域观测和研究记录分开展示。没有记录的部分不会被补写成结论。</span></div>${matches.map(formatRecord).join('')}` : `<div class="empty-state">没有匹配的态势记录。请确认地区名称或查看覆盖查询。</div>`;
  } else if (query.kind === 'history') {
    const records = state.observations.filter(record => record.status === 'research' || /历史|经验/.test(record.dimension));
    const experiences = state.experiences.filter(item => !region || item.region.toLowerCase().includes(region));
    html = `<div class="query-summary"><b>历史与经验</b><span>经验记录必须保留适用条件，不能自动变成概率或科学归因。当前经验 ${experiences.length} 条，研究入口 ${records.length} 条。</span></div>${records.map(formatRecord).join('')}${experiences.map(item => `<article class="query-card"><div class="query-card-head"><b>${escapeHtml(item.id)}</b><span class="status-pill research">合成样例</span></div><h3>${escapeHtml(item.title)}</h3><p>${escapeHtml(item.summary)}</p><small>地区 ${escapeHtml(item.region)} · 灾种 ${escapeHtml(item.hazard)} · 授权 ${escapeHtml(item.authorization)}</small></article>`).join('')}`;
  } else if (query.kind === 'changes') {
    html = state.changes.length ? `<div class="query-summary"><b>变化查询 · 版本游标 2026.12.21</b><span>同一记录和版本只提醒一次。撤回和来源失败需要在下一次同步中显式呈现。</span></div>${state.changes.map(change => `<article class="query-card"><div class="query-card-head"><b>${escapeHtml(change.id)}</b><span class="status-pill ${change.kind === 'new' ? 'action' : 'wait'}">${escapeHtml(change.kind)}</span></div><h3>${escapeHtml(change.scope)}</h3><p>${escapeHtml(change.summary)}</p><small>从 ${escapeHtml(change.previous_version)} 到 ${escapeHtml(change.version)} · ${escapeHtml(change.updated_at)}</small></article>`).join('')}` : '<div class="empty-state">当前没有变化记录。</div>';
  } else if (query.kind === 'lookup') {
    const record = state.observations.find(item => item.id === query.id);
    html = record ? `<div class="query-summary"><b>记录回查成功</b><span>当前允许公开的正文如下。若状态为 withdrawn，系统不应返回正文。</span></div>${formatRecord(record)}` : `<div class="empty-state">没有找到记录“${escapeHtml(query.id || '未填写')}”。请使用记录编号，例如 hong-kong-rain-2026-11。</div>`;
  }
  $('#data-query-result').innerHTML = html;
}

function renderDraft() {
  const preview = $('#draft-preview');
  const status = $('#draft-status');
  const raw = localStorage.getItem('enso-experience-draft');
  if (!raw) { preview.hidden = true; status.textContent = '尚未保存'; return; }
  const draft = JSON.parse(raw);
  preview.hidden = false;
  preview.innerHTML = `<div class="draft-head"><b>本地草稿</b><span>${escapeHtml(draft.saved_at)}</span></div><h3>${escapeHtml(draft.title)}</h3><p>${escapeHtml(draft.summary)}</p><small>${escapeHtml(draft.region)} · ${escapeHtml(draft.hazard)} · 已确认字段 ${escapeHtml((draft.consents || []).join('、') || '无')}</small><div class="draft-warning">草稿仍只在本机保存，尚未提交社区审核。</div>`;
  status.textContent = '已保存到本机';
}

function updateProgress() {
  const boxes = $$('#actions input[type="checkbox"]');
  const done = boxes.filter(box => box.checked).length;
  const percent = boxes.length ? Math.round(done / boxes.length * 100) : 0;
  $('#progress-percent').textContent = `${percent}%`;
  $('#progress-bar').style.width = `${percent}%`;
  $('#done-label').textContent = `${done} / ${boxes.length} 已完成`;
}

load().catch(error => {
  $('#scenario-content').innerHTML = '<p>数据加载失败，请按 README 使用本地 HTTP 服务。</p>';
  $('#data-query-result').innerHTML = `<div class="empty-state">公共资料加载失败。${escapeHtml(error.message)}</div>`;
  console.error(error);
});
