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
const locationNotes = {香港:'沿海、湿热与暴雨出行风险',武汉:'梅雨季、江汉流域与高温交替',上海:'沿海降雨、台风外围与闷热',东京:'梅雨、台风外围与高温'};
const localMetrics = {香港:'11 月降雨高于常年 76%',武汉:'优先接入本地降水观测',上海:'优先接入本地降水观测',东京:'优先接入本地降水观测'};
const labels = {observed:'官方观测',forecast:'机构预测',research:'历史研究'};
const state = {sources:[], observations:[], scenario:'rain'};
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const escapeHtml = value => String(value).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
async function load(){
  [state.observations,state.sources] = await Promise.all([
    fetch('../data/observations.json').then(r=>r.json()), fetch('../data/sources.json').then(r=>r.json())
  ]);
  $('#location').value = localStorage.getItem('enso-location') || '香港';
  renderLocation(); renderScenario(); renderSources(); bind(); updateProgress();
}
function bind(){
  $('#location').addEventListener('change', e => { localStorage.setItem('enso-location', e.target.value); renderLocation(); });
  $$('.scenario-tab').forEach(btn => btn.addEventListener('click', () => { state.scenario=btn.dataset.scenario; $$('.scenario-tab').forEach(x=>x.classList.toggle('active',x===btn)); renderScenario(); }));
  $$('.exposure').forEach(btn => btn.addEventListener('click', () => btn.classList.toggle('selected')));
  $$('input[type="checkbox"]').forEach(box => { const saved=localStorage.getItem(`enso-${box.id}`)==='1'; box.checked=saved; box.addEventListener('change',()=>{localStorage.setItem(`enso-${box.id}`,box.checked?'1':'0');updateProgress();}); });
  $$('[data-action]').forEach(btn => btn.addEventListener('click', () => { const box=$(`#${btn.dataset.action}`); box.checked=true; box.dispatchEvent(new Event('change')); btn.textContent='已完成 ✓'; btn.disabled=true; }));
  $('#reset-progress').addEventListener('click',()=>{ $$('input[type="checkbox"]').forEach(box=>{box.checked=false;localStorage.removeItem(`enso-${box.id}`);}); $$('[data-action]').forEach(btn=>{btn.innerHTML='标记为已完成 <span>→</span>';btn.disabled=false;}); updateProgress(); });
}
function renderLocation(){const loc=$('#location').value; $('#location-note').textContent=locationNotes[loc]; $('#location-metric').textContent=loc; $('#watch-location').textContent=loc; $('#local-metric').textContent=localMetrics[loc];}
function renderScenario(){const s=scenarioData[state.scenario]; $('#scenario-content').innerHTML=`<div class="scenario-main"><div class="scenario-block"><span>推演信号</span><strong>${escapeHtml(s.signal)}</strong><p>${escapeHtml(s.basis)}</p></div><div class="scenario-block"><span>落到个人</span><strong>你会先感受到什么</strong><p>${escapeHtml(s.exposure)}</p></div><div class="scenario-block action-block"><span>行动刺激</span><strong>现在就能做</strong><p>${escapeHtml(s.action)}</p></div></div>`;}
function renderSources(){const preferred=['noaa-cpc-enso','noaa-ncei-global-202611','hko-202611','zhang-2020','wen-2020','ensowatch']; $('#source-list').innerHTML=preferred.map(id=>state.sources.find(s=>s.id===id)).filter(Boolean).map(s=>`<div class="source"><a href="${escapeHtml(s.url)}" target="_blank" rel="noreferrer">${escapeHtml(s.name)}</a><small>${escapeHtml(s.type)} · ${s.published_at?`发布 ${escapeHtml(s.published_at)} · `:''}登记 ${escapeHtml(s.accessed_at||'')}</small></div>`).join('');}
function updateProgress(){const boxes=$$('input[type="checkbox"]'); const done=boxes.filter(x=>x.checked).length; const pct=Math.round(done/boxes.length*100); $('#progress-percent').textContent=`${pct}%`; $('#progress-bar').style.width=`${pct}%`; $('#done-label').textContent=`${done} / ${boxes.length} 已完成`;}
load().catch(err=>{$('#scenario-content').innerHTML='<p>数据加载失败，请按 README 使用本地 HTTP 服务。</p>'; console.error(err);});
