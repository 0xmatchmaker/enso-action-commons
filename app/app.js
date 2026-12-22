import { Earth } from './globe.js'
import { agentPanel, infer, monitor } from './watch.js'
import { stories, startDraft } from './stories.js'
export const $ = (s) => document.querySelector(s)
export const e = (s) =>
  String(s ?? '').replace(
    /[<>&"']/g,
    (c) =>
      ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&#39;' })[
        c
      ],
  )
export const en = new URLSearchParams(location.search).get('lang') === 'en'
export const lang = en ? 'en' : 'zh',
  t = (zh, eng) => (en ? eng : zh)
document.documentElement.lang = t('zh-CN', 'en')
document.title =
  t('全球厄尔尼诺个体行动网络', 'Global El Niño network') +
  ' · ENSO Action Commons'
export const repo = 'https://github.com/0xmatchmaker/enso-action-commons'
export const layers = {
  sea: t('海温距平', 'SST anomaly'),
  land: t('陆地气温', 'Air temperature'),
  rain: t('降水', 'Rainfall'),
  water: t('干旱与洪水', 'Drought & floods'),
  eco: t('农业与生态', 'Agriculture & ecology'),
  impact: t('灾害与人道影响', 'Human impacts'),
}
export const types = {
  observed: t('实测', 'Observed'),
  forecast: t('机构预测', 'Forecast'),
  research: t('历史研究', 'Research'),
  official_alert: t('官方信息', 'Official'),
  experience: t('亲历经验', 'Experience'),
  scenario: t('情景推演', 'Scenario'),
  action: t('行动选项', 'Options'),
}
const paths = {
  next: 'M5 12h14m-6-6 6 6-6 6',
  up: 'M6 18 18 6M6 6h12v12',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  globe:
    'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
  ai: 'M10 4Q10 13 2 14Q10 14 10 22Q10 14 18 14Q10 13 10 4ZM19 2v7M15.5 5.5h7',
  close: 'm5 5 14 14M5 19 19 5',
  layers: 'm2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
  compass: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M8 16l2-6 6-2-2 6z',
  focus: 'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v5m0 12v5M1 12h5m12 0h5',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v6M12 7v.5',
  download: 'M12 2v13m-5-5 5 5 5-5M3 15v6h18v-6',
  play: 'M7 4v16l13-8Z',
  pause: 'M8 4v16M16 4v16',
  down: 'm6 9 6 6 6-6',
  pin: 'M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
  lock: 'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 14v2',
  copy: 'M8 8h12v13H8zM4 16V3h12',
  book: 'M12 6Q8 3 2 5v15q6-2 10 1 4-3 10-1V5q-6-2-10 1v15',
  clock: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
}
export const icon = (name, size = 18) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`
export const state = {
  regions: [],
  records: [],
  layer: 'sea',
  old: false,
  idx: null,
}
export const place = (id) => state.regions.find((r) => r.id === id)
export const options = (obj, value) =>
  Object.entries(obj)
    .map(
      ([k, v]) =>
        `<option value="${e(k)}" ${value === k ? 'selected' : ''}>${e(v)}</option>`,
    )
    .join('')
export const areas = (value, excludeWorld = false) =>
  options(
    Object.fromEntries(
      state.regions.slice(+excludeWorld).map((r) => [r.id, r[lang]]),
    ),
    value,
  )
export const link = (href, name) =>
  `<a class="out" href="${e(href)}" target="_blank" rel="noopener noreferrer">${e(name)} ${icon('up', 14)}</a>`
export const empty = (text) => `<p class="empty">${e(text)}</p>`
export const gap = t('暂无匹配资料', 'No matching data')
export async function api(op, params = {}, post = false) {
  const res = await fetch(
    '/api/' +
      op +
      (post
        ? ''
        : '?' + new URLSearchParams({ channel: 'web', ...params, lang })),
    post
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-ENSO': '1' },
          body: JSON.stringify(params),
        }
      : {},
  )
  if (!res.ok) throw Error(String(res.status))
  return res.json()
}
let toastTimer
export function notify(text) {
  const el = $('#notice')
  const sheet = $('#sheet')
  ;(sheet.open ? sheet : document.body).append(el)
  el.textContent = text
  el.classList.add('on')
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => el.classList.remove('on'), 3900)
}
export function panel(title, content) {
  let el = $('#sheet')
  document.body.append($('#notice'))
  el.innerHTML = `<div class="panel-head"><h2>${e(title)}</h2><button class="circle" id="close" aria-label="${t('关闭', 'Close')}">${icon('close')}</button></div><div class="body">${content}</div>`
  if (!el.open) el.showModal()
  el.scrollTop = 0
  $('#close').onclick = () => el.close()
  el.onclick = (ev) => {
    if (ev.target.closest('a[href^="#"]')) el.close()
  }
}
export function bind(sel, handler) {
  document.querySelectorAll(sel).forEach((b) => (b.onclick = () => handler(b)))
}
export const stamp = (d) =>
  d ? new Date(d).toLocaleString(t('zh-CN', 'en-GB'), { hour12: false }) : '—'
export function record(r, channel = 'web') {
  if (channel !== 'agent') channel = 'web'
  const expired =
    r.freshness === 'expired' ||
    (r.expires && Date.parse(r.expires) <= Date.now())
  return `<article class="record"><div class="row"><small>${e(types[r.type])} · ${e(place(r.region)?.[lang])}</small>${r.synthetic ? `<b class="badge">${t('合成示例', 'Synthetic')}</b>` : ''}${expired ? `<b class="badge warn">${t('已过期', 'Expired')}</b>` : ''}</div>
 <p>${e(r[lang] || r.zh || r.en)}</p>${r.original && !expired ? `<details><summary>${t('官方原文', 'Official statement')}</summary><p>${e(r.original)}</p>${e(r.effective)} → ${e(r.until || t('官方未注明结束时间', 'No published expiry'))}</details>` : ''}
 <div class="meta">${e(r.coverage)}${r.unit && r.unit !== '—' ? ' · ' + e(r.unit) : ''}${r.basis && r.basis !== '—' ? ' · ' + e(r.basis) : ''} · ${link(r.url, r.publisher)}</div>
 <button class="ref" data-channel="${channel}" data-ref="${e(r.id)}" data-v="${e(r.version)}">${e(r.id)} / ${e(r.version.slice(0, 8))} ${icon('info', 13)}</button></article>`
}
document.addEventListener('click', async (ev) => {
  const b = ev.target.closest('[data-ref]')
  if (!b) return
  const d = await api('lookup', {
    channel: b.dataset.channel || 'web',
    id: b.dataset.ref,
    version: b.dataset.v,
  })
  const r = d.current
  panel(
    t('资料回查', 'Source record'),
    r
      ? record(r, b.dataset.channel) +
          `<dl>${Object.entries({
            [t('版本', 'Version')]: r.version,
            [t('回查状态', 'Lookup')]: d.status,
            [t('单位 / 基准', 'Unit / baseline')]: r.unit + ' / ' + r.basis,
            [t('发布', 'Published')]: r.published || '—',
            [t('获取', 'Retrieved')]: stamp(r.retrieved),
            [t('检查', 'Checked')]: stamp(d.checked),
            [t('审核 / 时效', 'Review / freshness')]:
              r.review + ' · ' + r.freshness,
            [t('有效至 / 复查', 'Expiry / review')]: stamp(r.expires),
          })
            .map(([a, b]) => `<dt>${e(a)}</dt><dd>${e(b)}</dd>`)
            .join(
              '',
            )}</dl><a href="#region/${r.region}">${t('所在区域', 'View region')} →</a> · ${link(d.feedback, t('纠错', 'Feedback'))}`
      : empty(t('记录已撤回或不可见', 'Record withdrawn or unavailable')),
  )
})
const earth = new Earth($('#earth'), (id) => (location.hash = 'region/' + id))
let playTimer,
  serial = 0
function header(page) {
  const nav = {
    home: t('全球观测', 'Globe'),
    history: t('历史对照', 'History'),
    region: t('地区资料', 'Regions'),
    stories: t('亲历经验', 'Experiences'),
    skill: t('Agent 技能', 'Agent Skill'),
  }
  $('#header').innerHTML =
    `<a class="brand" href="#home"><img src="assets/mark.svg" width="38" height="38" alt=""><strong>ENSO</strong><span>Action Commons</span></a><nav>${Object.entries(
      nav,
    )
      .map(
        ([id, v]) =>
          `<a href="#${id}" class="${id === page ? 'active' : ''}">${v}</a>`,
      )
      .join(
        '',
      )}</nav><div class="row"><a class="lang" href="?lang=${en ? 'zh' : 'en'}${e(location.hash)}">${icon('globe', 17)}${t('EN', '中文')}</a><button id="mine" class="ghost">${icon('ai')} ${t('我的 Agent', 'My Agent')}<i hidden></i></button></div>`
  $('#mine').onclick = () => agentPanel()
  $('#footer').innerHTML =
    `<span>ENSO Action Commons · v${state.version} · ${t('观测资料仅供核查，预警请查当地官方。', 'Consult local authorities for warnings.')}</span>${link(repo, 'GitHub')} ${link('https://www.ncei.noaa.gov/products/optimum-interpolation-sst', 'NOAA OISST')} ${link('https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/', 'NASA Blue Marble')}`
}
function home() {
  const diagnosis = state.records.find((r) => r.id === 'cpc-diagnosis')

  $('#intro').innerHTML =
    `<button class="eyebrow" data-ref="cpc-diagnosis" data-v="${diagnosis.version}"><i></i>${t('太平洋观测', 'PACIFIC OBSERVATORY')}<span>/</span> NOAA CPC ${icon('info', 14)}</button>
 <h1>${t('厄尔尼诺', 'El Niño')}</h1>
 <p class="lead"></p>
 <div class="metrics"><div id="weekly"></div><div id="reading"></div><small id="week-date"></small></div>
 <form id="ask"><label for="goal">${icon('ai', 19)} ${t('让个人 Agent 持续关注', 'Ask your personal Agent')}</label>
 <div class="compose"><textarea id="goal" rows="2" maxlength="350" placeholder="${t('关注香港的降雨，周五接孩子前提醒我。', 'Watch Hong Kong rainfall before school pickup on Friday.')}"></textarea><button aria-label="${t('生成简报', 'Create brief')}" class="primary square">${icon('next', 22)}</button></div>
 </form><div class="under"><button id="try">${t('试试示例', 'Try example')} ↗</button><a href="#skill">${icon('download', 15)} ${t('安装', 'Install')} enso-watch</a></div>`
  $('#try').onclick = () => {
    $('#goal').value = $('#goal').placeholder
    $('#goal').focus()
  }
  $('#ask').onsubmit = (ev) => {
    ev.preventDefault()
    const goal = $('#goal').value.trim() || $('#goal').placeholder
    if (
      /整理.{0,6}(经验|经历)|投稿|分享.{0,6}(经历|经验)|(?:draft|share|write).{0,16}(?:experience|story)/i.test(
        goal,
      )
    ) {
      startDraft(goal, infer(goal))
    } else agentPanel(goal)
  }
  $('#layers').innerHTML =
    `<label>${icon('layers', 17)}<select id="layer" aria-label="${t('图层', 'Layer')}">${options(layers, state.layer)}</select>${icon('down', 15)}</label>`
  $('#layer').onchange = (ev) => {
    state.layer = ev.target.value
    earth.look()
    renderView()
  }
  $('#tools').innerHTML = [
    ['plus', t('放大', 'Zoom in')],
    ['minus', t('缩小', 'Zoom out')],
    ['focus', t('复位', 'Reset')],
  ]
    .map(
      ([k, v]) =>
        `<button title="${v}" aria-label="${v}" id="${k}">${icon(k)}</button>`,
    )
    .join('')
  $('#plus').onclick = () =>
    earth.look(earth.center, earth.tilt, earth.scale + 0.25)
  $('#minus').onclick = () =>
    earth.look(earth.center, earth.tilt, earth.scale - 0.25)
  $('#focus').onclick = () => earth.look()
  $('canvas').setAttribute(
    'aria-label',
    t('拖动或用方向键旋转地球', 'Drag or use the arrow keys to rotate'),
  )
  renderView()
}
function renderView() {
  const tiles = state.ocean.tiles.filter((r) =>
    r.day.startsWith(state.old ? '19' : '20'),
  )
  state.idx ??= tiles.length - 1
  const tile = tiles[state.idx],
    day = tile.day
  // The latest view can receive a new weekly observation before the next daily map.
  const latest = !state.old && state.idx === tiles.length - 1
  const live = state.records.find((r) => r.id === 'nino34')
  const [week, value, sst] = latest
    ? [live.coverage, live.value, live.sst]
    : state.ocean.series.filter(([d]) => d <= day).at(-1)
  const expired =
    latest &&
    (live.freshness === 'expired' || Date.parse(live.expires) <= Date.now())
  const weekLabel = t('周中心日', 'Week centred on') + ' · ' + week
  $('#week-date').innerHTML = latest
    ? `<button data-ref="nino34" data-v="${e(live.version)}">${e(weekLabel)} ${icon('info', 13)}</button>${expired ? `<b class="badge warn">${t('已过期', 'Expired')}</b>` : ''}`
    : e(weekLabel)
  $('.lead').textContent = state.old
    ? t(
        '回看 1997–98 年的海温变化，了解当时哪些地区经历了干旱和洪涝。',
        'Explore the 1997–98 ocean record and the droughts and floods observed during that event.',
      )
    : t(
        'NOAA 12 月 10 日报告显示，厄尔尼诺仍在持续。你所在的地区有哪些变化？',
        'On 10 December 2026, NOAA reported ongoing El Niño conditions. What does that mean for your region?',
      )
  $('#weekly').innerHTML =
    `<div class="metric">${sst?.toFixed(1) ?? '—'}<em> °C</em></div>${link(state.sources.weekly.url, 'Niño 3.4 · ' + t('周海温', 'Weekly SST'))}`

  $('#reading').innerHTML =
    `<div class="metric orange">${value > 0 ? '+' : ''}${value.toFixed(1)}<em> °C</em></div>${link(state.sources.weekly.url, 'Niño 3.4 · ' + t('周距平', 'Weekly anomaly'))}`
  const sea = state.layer === 'sea'
  const same = state.records.filter(
    (r) =>
      r.layer === state.layer &&
      !r.synthetic &&
      r.type !== 'experience' &&
      (state.old ? r.type === 'research' : r.type !== 'research') &&
      !r.grid,
  )
  const ids = sea
    ? ['hk', 'id', 'pacific', 'pe']
    : [...new Set(same.map((r) => r.region))]
  const pins = ids.map((id) => ({
    ...place(id),
    name: id === 'pacific' ? 'Niño 3.4' : place(id)[lang],
  }))
  earth
    .load(tile, sea, pins)
    .catch(
      () =>
        ($('#legend').innerHTML = empty(
          t('海温网格加载失败', 'Grid unavailable'),
        )),
    )
  $('#legend').innerHTML = sea
    ? `<div class="legend-row"><span>−4</span><b></b><span>+6 °C</span></div><button data-ref="oisst-${day}" data-v="${state.records.find((r) => r.id === 'oisst-' + day)?.version}">OISST · ${day}${tile.preliminary ? t(' 初步', ' prelim.') : ''} · 1971–2000 ${icon('info', 13)}</button>`
    : `<button id="inspect">${t('区域记录', 'Regional records')} · ${same.length} ${icon('info', 14)}</button>`
  if (!sea && same[0]) {
    const primary = place(same[0].region)
    earth.look(primary.lon, primary.lat)
  } else if (!sea) earth.look()
  if (!sea)
    $('#inspect').onclick = () =>
      panel(layers[state.layer], same.map(record).join('') || empty(gap))
  $('#timeline').innerHTML =
    `<div class="period"><button class="${!state.old ? 'selected' : ''}" data-time="0">${t('当前事件', 'Current')}</button><button class="${state.old ? 'selected' : ''}" data-time="1">1997–98</button></div>
 <button id="play" class="circle" aria-label="${t('播放或暂停', 'Play or pause')}">${icon(playTimer ? 'pause' : 'play')}</button>
 <div class="rail" style="--step:${(state.idx * 100) / Math.max(1, tiles.length - 1)}%">${tiles.map(({ day }, i) => `<button class="${i === state.idx ? 'current' : ''}" data-i="${i}" title="${day}"><i></i><span>${state.old ? day.slice(0, 7).replace('-', '.') : day.slice(5).replace('-', '.')}</span></button>`).join('')}</div>
 <a class="compare" href="#history">${t('历史对照', 'Compare')} ${icon('next', 16)}</a>`
  bind('[data-time]', (b) => {
    stop()
    state.old = b.dataset.time === '1'
    state.idx = state.old ? 3 : null
    renderView()
  })
  bind('[data-i]', (b) => {
    stop()
    state.idx = Number(b.dataset.i)
    renderView()
  })
  $('#play').onclick = () => {
    if (playTimer) stop()
    else {
      const next = () => {
        state.idx = (state.idx + 1) % tiles.length
        renderView()
      }
      playTimer = setInterval(next, 2000)
      state.idx = (state.idx + 1) % tiles.length
    }
    renderView()
  }
  $('#content').innerHTML =
    `<div class="sectiontitle"><div><small>${t('资料核查', 'SOURCE LIBRARY')}</small><h2>${layers[state.layer]} · ${state.old ? '1997–98' : '2026'}</h2></div><a href="#region">${t('按地区查询', 'Find a region')} →</a></div>
 <p class="muted">${sea ? t('图层为当日海温距平，灰色为陆地或缺测。周指数采用 1991–2020 基准，独立于日图。', 'Daily SST anomaly. Grey areas lack ocean samples. The weekly index uses a separate 1991–2020 baseline.') : t('区域图层按事件展示全部记录，时间轴仅切换海温与周指数。未标示区域缺测。', 'Regional layers cover the entire selected event. Timeline steps change SST only. Unmarked areas lack data.')}</p>
 <div class="grid">${(sea ? [state.records.find((r) => r.id === 'oisst-' + day), ...same.filter((r) => r.id !== 'nino34')] : same).map(record).join('') || empty(gap)}</div>`
}
function stop() {
  clearInterval(playTimer)
  playTimer = null
}
export const pageHead = (k, title, subtitle, button = '') =>
  `<div class="page-title"><div><small>${k}</small><h1>${title}</h1><p>${subtitle}</p></div>${button}</div>`
function history() {
  const r = state.records.filter((r) => r.type === 'research')
  const chart = (yr, color) => {
    const points = state.ocean.series
      .filter(([day]) => day.startsWith(yr))
      .map(([day, v]) => [
        ((Date.parse(day) - Date.parse(yr + '-01-01')) / 86400000) * 2,
        150 - v * 29,
      ])
    return `<polyline points="${points.map((a) => a.join(',')).join(' ')}" fill="none" stroke="${color}" stroke-width="2.6"/>`
  }
  $('#content').innerHTML =
    pageHead(
      '1997–1998 / 2026',
      t('两次厄尔尼诺', 'Two El Niño events'),
      t(
        '对照同一观测区的升温过程。历史后果不能直接用作今天的预测。',
        'Compare the same region. Past impacts do not predict today’s local outcomes.',
      ),
      `<button class="primary" id="replay">${icon('play')}${t('在地球上回放', 'Replay on globe')}</button>`,
    ) +
    `<div class="split"><div class="box"><h3>Niño 3.4 · ${t('周海温距平', 'Weekly SST anomaly')} (°C)</h3>
 <div class="row"><b class="orange">━ &nbsp;2026</b><b class="ice">━ &nbsp;1997</b></div>
 <svg viewBox="-40 0 790 240" class="chart">${[-2, 0, 2, 4].map((v) => `<g transform="translate(0 ${150 - v * 29})"><path d="M0 0 H730" stroke="#374654"/><text x="-32" y="6">${v}</text></g>`).join('')}${chart('1997', '#7ed8ee')}${chart('2026', '#ffac52')}${[1, 3, 5, 7, 9, 11].map((m, i) => `<text x="${i * 122}" y="237">${m}${t('月', '')}</text>`).join('')}</svg>
 ${link(state.sources.weekly.url, 'NOAA CPC · 1991–2020')}</div><div class="box"><h3>${t('相似信号与差异', 'What differs')}</h3><p>${t('两年都从年初偏冷转为年内偏暖。1997 年 12 月 17 日当周为 +2.3°C，2026 年 12 月 16 日当周为 +3.6°C。指数差异不能换算成灾害等级。', 'Both years turned from cool to warm. The weekly anomalies were +2.3°C on 17 Dec 1997 and +3.6°C on 16 Dec 2026. The difference cannot be read as local risk.')}</p><h3>${t('当时可以观察什么', 'Windows for review')}</h3><p>${t('春季可留意海温转向，雨季前可核查当地预案。实际行动时机取决于当时的地方信息。这是复盘情景。', 'Scenario for reflection: check spring ocean changes and review plans before the wet season. Only local information can establish an action window.')}</p></div></div><div class="sectiontitle"><h2>${t('历史时间线与影响', 'Timeline & impacts')}</h2></div><div class="grid">${r.map(record).join('')}</div>`
  $('#replay').onclick = () => {
    state.old = true
    state.layer = 'sea'
    state.idx = 0
    earth.look()
    location.hash = 'home'
    setTimeout(() => {
      if (!$('#home').hidden) $('#play').click()
    }, 1500)
  }
}

async function region(id = 'hk') {
  const s = serial,
    area = place(id)
  $('#content').innerHTML =
    pageHead(
      'REGIONAL INDEX',
      t('地区资料', 'Regional records'),
      t(
        '按城市或区域查找覆盖范围。没有本地资料时会明确标出。',
        'Search by city or region. Unavailable data stays visible.',
      ),
      '<a class="ghost" href="#skill">' + icon('download') + ' enso-watch</a>',
    ) +
    `<form id="search" class="bar"><input required aria-label="${t('地区', 'Region')}" list="places" placeholder="${t('搜索城市或地区', 'Search regions')}" value="${e(area?.[lang] || '')}"><datalist id="places">${state.regions.map((r) => `<option value="${r[lang]}">`).join('')}</datalist><select id="hazard" aria-label="${t('指标', 'Layer')}">${options({ '': t('全部指标', 'All layers'), ...layers })}</select><button class="primary">${icon('search')} ${t('查询', 'Search')}</button></form>
 <div class="chips">${state.regions.map((r) => `<a class="chip ${r.id === id ? 'selected' : ''}" href="#region/${r.id}">${r[lang]}</a>`).join('')}</div><div id="results"></div>`
  let request = 0
  const run = async (q) => {
    const n = ++request
    const layer = $('#hazard').value
    const [cover, d] = await Promise.all(
      ['coverage', 'situation'].map((op) => api(op, { region: q, layer })),
    )
    if (s !== serial || n !== request) return
    if (!d.region) {
      $('#results').innerHTML = empty(
        t(
          '没有匹配的地区，未使用邻市数据。',
          'No matching region. Nearby data was not substituted.',
        ),
      )
      return
    }
    const r = d.region,
      rows = d.records.filter((item) => !item.grid && !item.synthetic)
    const local = rows
      .filter((x) => r.id === 'world' || x.region === r.id)
      .sort(
        (a, b) =>
          Number(b.type === 'official_alert' && b.freshness === 'valid') -
          Number(a.type === 'official_alert' && a.freshness === 'valid'),
      )
    $('#results').innerHTML =
      `<div class="sectiontitle"><div><h2>${r[lang]} · ${r.zone}</h2>${r.official ? link(r.official, t('当地官方入口', 'Local authority')) : ''}</div><div class="row"><button class="ghost" id="refresh">${t('刷新公开来源', 'Refresh public sources')}</button><button class="ghost" id="assign">${icon('ai')}${t('委托 Agent', 'Ask Agent')}</button></div></div>
 ${d.failures.map((f) => empty((state.sources[f.source]?.name || f.source) + ' · ' + t('暂时无法访问，上次成功', 'Unavailable. Last success') + ' ' + stamp(f.success))).join('')}
 <p class="muted">${t('最近获取', 'Retrieved')} · ${stamp(cover.last_success)}　${t('缺少', 'Missing')} · ${cover.gaps.map((k) => types[k]).join(' / ') || '—'}</p>
 <div class="grid">${local.map(record).join('') || empty(gap)}</div><h3>${t('全球与太平洋背景', 'Global & Pacific background')}</h3><div class="grid">${rows
   .filter((x) => r.id !== 'world' && x.region !== r.id)
   .map(record)
   .join('')}</div>`
    $('#refresh').onclick = async (ev) => {
      const btn = ev.currentTarget
      btn.disabled = true
      btn.textContent = t('正在刷新…', 'Refreshing…')
      try {
        const results = await api('refresh', {}, true)
        await catalogue()
        if (s === serial) await run(q)
        notify(
          results.some((x) => x.failed)
            ? t('部分来源暂时不可用', 'Some sources are unavailable')
            : t('公开来源已核查', 'Public sources checked'),
        )
      } finally {
        btn.disabled = false
      }
    }
    $('#assign').onclick = () =>
      agentPanel(r[lang] + ' ' + (layers[layer] || ''), false, {
        region: r.id,
        layer,
      })
  }
  $('#search').onsubmit = (ev) => {
    ev.preventDefault()
    run($('#search input').value)
  }
  await run(id)
}
async function skill() {
  const s = serial,
    d = await api('skill')
  if (s !== serial) return
  const zip = location.origin + d.url
  $('#content').innerHTML =
    pageHead(
      'AGENT SKILLS / MIT',
      'enso-watch',
      t(
        '把地区核查、历史对照和变化提醒交给你的个人 Agent。',
        'Give your Agent the tools to compare local records, history and updates.',
      ),
      `<a class="primary" download href="${d.url}">${icon('download')} ${t('下载', 'Download')} v${d.version} · ZIP</a>`,
    ) +
    `<div class="split"><section class="box"><small>01 / INSTALL</small><h2>${t('安装到个人 Agent', 'Install for your Agent')}</h2><p>${t('下载固定版本，核对 SHA-256。解压到支持 Agent Skills 的宿主技能目录，启用 enso-watch。运行仓库内的本地服务后试用。', 'Verify the pinned archive and extract it to your host’s skills directory. Enable enso-watch and start this repository’s local service.')}</p>
 <code>SHA-256<br>${d.sha256}</code><button class="ghost" id="copy">${icon('copy')} ${t('复制本机下载地址', 'Copy local URL')}</button>
 <h3>${t('试着这样问', 'Try asking')}</h3><blockquote>${t('关注武汉降雨，周五接送前只提醒与出行有关的变化。', 'Monitor Wuhan rainfall and flag travel changes before Friday pickup.')}</blockquote>
 <p>${t('当前没有武汉本地观测。可以查看全国气象入口，暂时无法判断对接送的影响。', 'No local Wuhan observations are available. Check the national portal. Effects on pickup remain unknown.')}</p></section>
 <section class="box"><small>02 / COMPATIBILITY</small><h2>${t('兼容与权限', 'Compatibility & access')}</h2><p>ENSO Action Commons · MIT · v${d.version} · 中文 / English</p><p>${t('本地 Python 3.10+ 与浏览器支持授权调度。其他 Agent Skills 宿主须能执行脚本、访问本地服务，兼容性待验证。页面关闭后网页复查停止。', 'Python 3.10+ and the open browser tab support opt-in checks. Other hosts require script and local network access and are untested. Closing the page stops browser checks.')}</p>
 ${['read:public-climate', 'read:public-experience', 'read:user-location', 'read:user-context', 'write:user-draft', 'notify:user', 'submit:community'].map((name, i) => `<div class="line"><span>${name}</span><span class="ice">${[t('只读', 'Read only'), t('仅授权记录', 'Consented only'), t('手动指定', 'Manual'), t('默认关闭', 'Off'), t('本地确认', 'On save'), t('单独授权', 'Opt in'), t('每次确认', 'Confirm each')][i]}</span></div>`).join('')}
 <p>${t('保留上一版压缩包可回退。卸载前取消关注，删除技能目录。地区分支只包含公开规则与合成示例。', 'Keep the previous ZIP for rollback. Cancel watches before uninstalling. Fork public rules and synthetic examples only.')}</p>
 ${link(repo + '/tree/main/skills/enso-watch', t('源代码与使用说明', 'Source & usage'))}　${link(repo + '/fork', 'Fork')}</section></div>`
  $('#copy').onclick = async () => {
    await navigator.clipboard.writeText(zip)
    notify(t('已复制', 'Copied'))
  }
}
export async function router() {
  serial++
  stop()
  const [page, id] = location.hash.slice(1).split('/')
  const current = ['history', 'region', 'stories', 'skill'].includes(page)
    ? page
    : 'home'
  $('#home').hidden = current !== 'home'
  header(current)
  monitor()
  if (current === 'history') history()
  else if (current === 'region') await region(id)
  else if (current === 'stories') await stories(id)
  else if (current === 'skill') await skill()
  else home()
  window.scrollTo(0, 0)
}
export async function catalogue() {
  Object.assign(state, await api('atlas'))
}
export function failed() {
  notify(
    t(
      '本地服务不可用或请求无效，请重试。',
      'Local service unavailable or request invalid. Try again.',
    ),
  )
}
window.addEventListener('unhandledrejection', failed)
async function start() {
  try {
    await catalogue()
    window.onhashchange = router
    await router()
  } catch (error) {
    console.error(error)
    $('#content').innerHTML = empty(
      t(
        '加载失败。请在仓库运行 python3 server.py，再打开本地服务。',
        'Load failed. Run python3 server.py in the repository and use the local URL.',
      ),
    )
  }
}
start()

// Evict withdrawn records from other open tabs without discarding an unsaved form.
window.addEventListener('storage', async (event) => {
  if (event.key !== 'enso.02.invalidate') return
  state.records = state.records.filter((r) => r.type !== 'experience')
  const modal = $('#sheet')
  if (modal.open && !modal.querySelector('form,#submit')) modal.close()
  if (
    location.hash.startsWith('#stories') ||
    location.hash.startsWith('#region')
  )
    await router()
})
