import {
  $,
  t,
  en,
  lang,
  e,
  state,
  place,
  layers,
  areas,
  options,
  icon,
  api,
  panel,
  record,
  gap,
  empty,
  stamp,
  notify,
  link,
  types,
  bind,
  catalogue,
} from './app.js'

const key = 'enso.02.watch'
function read() {
  try {
    return JSON.parse(localStorage.getItem(key))
  } catch {
    return null
  }
}
function save(w) {
  if (w) localStorage.setItem(key, JSON.stringify(w))
  else localStorage.removeItem(key)
  light()
}
function light() {
  const dot = $('#mine i')
  if (dot) dot.hidden = !active(read())
}
const active = (w) => !!(w?.allowed && !w.paused && w.end > Date.now())
const kinds = () => ({
  new: t('新增', 'New'),
  revised: t('修订', 'Revised'),
  expired: t('失效', 'Expired'),
  withdrawn: t('撤回', 'Withdrawn'),
  replaced: t('替代', 'Replaced'),
})
const levels = () => [
  [
    t('继续观察', 'Observe'),
    t(
      '只有大范围信号或本地资料有缺口时，等待下一次地区更新。',
      'If only global evidence is available, revisit when local observations change.',
    ),
  ],
  [
    t('低成本准备', 'Prepare'),
    t(
      '如有近期安排，可先收藏当地官方气象入口。',
      'If plans are coming up, bookmark the local weather service.',
    ),
  ],
  [
    t('调整日常安排', 'Adjust plans'),
    t(
      '如果有影响行程的本地通告，可以比较改期和保留原计划的代价。',
      'If a local notice covers the trip, compare rescheduling with keeping the plan.',
    ),
  ],
  [
    t('保护关键物品', 'Protect essentials'),
    t(
      '限有明确当地风险信息时评估，比较防护费用与替代存放方式。',
      'Evaluate only with specific local guidance. Compare protection costs with alternate storage.',
    ),
  ],
  [
    t('评估避险方案', 'Review shelter options'),
    t(
      '需适用的本地避险指引。核查场所开放时间、无障碍条件与替代场所。',
      'Requires applicable local guidance. Verify opening times, accessibility and alternatives.',
    ),
  ],
  [
    t('评估提前离开', 'Consider early departure'),
    t(
      '需当地权威机构明确指引。比较时间、交通费用和当地指定的替代方案。',
      'Requires explicit local guidance. Compare time, cost and official alternatives.',
    ),
  ],
  [
    t('评估迁移或组织撤离', 'Consider organized evacuation'),
    t(
      '只转述有效的当地官方要求，核实安置成本与官方替代安排。',
      'Relay only applicable official instructions. Check accommodation costs and official alternatives.',
    ),
  ],
]
function actions(r, layer) {
  return `<h3>${t('可考虑的行动', 'Options to consider')}</h3><p>${t('先查当地信息。以下为条件框架，未触发高等级建议。', 'Check local sources first. These are conditional options. Higher levels are inactive.')}</p>${levels()
    .map(
      ([name, txt], i) =>
        `<details class="step"><summary>0${i + 1}　${name}</summary><p>${txt}</p>${i > 2 ? `<p>${e(r[lang])} · ${e(metrics()[layer] || t('灾种待核实', 'Hazard unverified'))} · ${t('缺少经审核的触发条件及所需提前量，不作建议。', 'Missing reviewed triggers and required lead time. No recommendation.')} ${r.official ? link(r.official, t('当地来源', 'Official source')) : gap}</p>` : ''}</details>`,
    )
    .join('')}`
}
const metrics = () => ({
  ...layers,
  'rain,land': t('降水与气温', 'Rainfall & temperature'),
})
export function infer(goal) {
  const lower = goal.toLowerCase()
  const region = [...state.regions.slice(1), state.regions[0]].find((r) =>
    [r.zh, r.en, ...r.aliases].some((a) => lower.includes(a.toLowerCase())),
  )
  const hazards = [
    [/雨|rain|precipitation/i, 'rain'],
    [/热|温度|高温|heat|cold|temp/i, 'land'],
    [/洪水|干旱|flood|drought/i, 'water'],
    [/海温|sst/i, 'sea'],
    [/农业|农作|agri/i, 'eco'],
  ].filter(([re]) => re.test(goal))
  return {
    region: region?.id || '',
    layer:
      hazards.length === 1
        ? hazards[0][1]
        : hazards.map((h) => h[1]).join() === 'rain,land'
          ? 'rain,land'
          : '',
  }
}
function inputTime(ms) {
  let d = new Date(ms)
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}
function deltas(changes) {
  return changes
    .map(
      (d) =>
        `<div class="step"><div class="row"><b class="orange">${e(kinds()[d.kind])}</b>${e(place(d.region)?.[lang])} · ${e(d.id)}</div>${d.previous ? `<p><del>${e(d.previous[lang])}</del></p>` : ''}${d.current ? `<p>${e(d.current[lang])}</p>` : ''}<button class="ref" data-channel="agent" data-ref="${e(d.id)}" data-v="${d.version}">${e(d.version)} ↗</button></div>`,
    )
    .join('')
}
function health(d) {
  return d.failures
    .map((f) =>
      empty(
        f.source +
          ' · ' +
          t('暂时不可用，上次成功', 'Unavailable. Last success') +
          ' ' +
          stamp(f.success),
      ),
    )
    .join('')
}
export function agentPanel(goal = '', edit = false, selected = null) {
  const w = read(),
    a = edit && w ? w : selected || infer(goal)
  let end = edit && w ? w.end : Date.now() + 7 * 86400000
  if (!edit && /周五|星期五|friday/i.test(goal)) {
    const day = new Date()
    day.setDate(day.getDate() + ((5 - day.getDay() + 7) % 7))
    day.setHours(17, 0, 0, 0)
    if (day.getTime() <= Date.now()) day.setDate(day.getDate() + 7)
    end = day.getTime()
  }
  panel(
    t('我的个人 Agent', 'My personal Agent'),
    `
 ${
   w
     ? `<div class="box"><div class="row"><small>enso-watch</small><b class="ice">${w.end <= Date.now() ? t('已到期', 'Expired') : w.paused ? t('已暂停', 'Paused') : t('关注中', 'Watching')}</b></div>
 <h3>${e(place(w.region)?.[lang])} · ${metrics()[w.layer] || t('全部指标', 'All metrics')}</h3><p>${t('上次检查', 'Last check')} ${stamp(w.checked)}<br>${active(w) ? t('下次检查', 'Next check') + ' ' + stamp(Math.min(w.next, w.end)) + ' · ' : ''}${t('截止', 'Until')} ${stamp(w.end)}</p>
 <div class="row"><button class="primary" id="review">${t('查看简报', 'Read brief')}</button><button class="ghost" id="toggle" ${w.end <= Date.now() ? 'disabled' : ''}>${w.paused ? t('恢复', 'Resume') : t('暂停', 'Pause')}</button><button id="edit">${t('修改', 'Edit')}</button><button id="cancel">${t('取消关注', 'Cancel watch')}</button></div>
 ${w.error ? empty(t('部分检查失败，稍后重试', 'Some checks failed. Will retry.')) : ''}
 ${w.deadline ? empty(t('距截止时间不足一天', 'Less than one day to deadline')) : ''}
 ${w.failures?.length ? health(w) : ''}${deltas(w.changes || [])}
 ${w.context?.length ? `<details><summary>${t('全球背景变化 · 不触发本地预警', 'Background only · no local alert')}</summary>${deltas(w.context)}</details>` : ''}</div>`
     : ''
 }
 <form id="brief-form"><h3>${t('告诉我你关心什么', 'What should I watch?')}</h3>
 <label>${t('个人事项 · 仅本机', 'Personal plans · local only')}<textarea rows="2" maxlength="350" id="concern" placeholder="${t('关注武汉的降雨和高温', 'Watch rain and heat in Wuhan')}">${e(goal || a.goal)}</textarea></label>
 <div class="pair"><label>${t('确认地区', 'Confirm region')}<select required id="where">${options({ '': t('请选择地区', 'Choose region') }, a.region)}${areas(a.region)}</select></label>
 <label>${t('关注指标', 'Metric')}<select id="metric">${options({ '': t('全部指标', 'All metrics'), ...metrics() }, a.layer)}</select></label></div>
 <p class="muted" id="zone"></p>
 <button class="primary">${icon('ai')} ${t('生成个人简报', 'Create my brief')}</button></form>`,
  )
  const form = $('#brief-form'),
    where = $('#where'),
    metric = $('#metric')
  function zone() {
    $('#zone').textContent =
      (place(where.value)?.zone || '') +
      ' · ' +
      t(
        '只向本机服务查询地区和指标，未开启定时检查。',
        'Only region and metric go to the local service. No new checks scheduled.',
      )
  }
  where.onchange = zone
  zone()
  $('#concern').onchange = (ev) => {
    const v = infer(ev.target.value)
    if (v.region) where.value = v.region
    metric.value = v.layer
    zone()
  }
  form.onsubmit = (ev) => {
    ev.preventDefault()
    openBrief({
      goal: $('#concern').value.trim(),
      region: where.value,
      layer: metric.value,
      end,
      freq: a.freq || 60,
    })
  }
  if (w) {
    $('#review').onclick = () => openBrief(w)
    $('#toggle').onclick = () => {
      save({
        ...w,
        paused: !w.paused,
        next: Date.now() + w.freq * 60000,
        revision: Date.now(),
      })
      agentPanel()
    }
    $('#cancel').onclick = () => {
      save(null)
      agentPanel()
    }
    $('#edit').onclick = () => agentPanel(w.goal, true)
  }
}
export async function openBrief(a) {
  const r = place(a.region),
    q = { region: a.region, layer: a.layer }
  const d = await api('situation', { ...q, channel: 'agent' })
  const records = d.records.filter(
    (x) => !x.grid && !x.synthetic && x.freshness !== 'expired',
  )
  const local = records
    .filter((x) => x.region === a.region)
    .sort((a, b) => b.coverage.localeCompare(a.coverage))
  const group = (name, list) =>
    `<details ${name === types.official_alert ? 'open' : ''}><summary>${name} · ${list.length}</summary>${list.map((x) => record(x, 'agent')).join('') || empty(gap)}</details>`
  const localNow = local.some(
    (x) =>
      x.freshness === 'valid' &&
      ['forecast', 'observed', 'official_alert'].includes(x.type),
  )
  const evidence = local.find(
    (x) => x.type === 'observed' && x.freshness === 'valid',
  )
  const topic = /接送|出行|通勤|出门|接孩子|pick.?up|travel|commut/i.test(
    a.goal,
  )
  const current = read()
  panel(
    t('个人简报', 'Personal brief'),
    `<small>${r[lang]} / ${e(metrics()[a.layer] || t('全部指标', 'All layers'))}</small>
 ${a.goal ? `<blockquote>${e(a.goal)}</blockquote>` : ''}
 <p>${t('本机规则整理 · 检查时间', 'Local rule-based brief · Checked')} ${stamp(d.checked)}</p>
 ${health(d)}
 ${
   local.some((x) => x.type === 'official_alert')
     ? group(
         types.official_alert,
         local.filter((x) => x.type === 'official_alert'),
       )
     : ''
 }
 <h3>${t('与你的安排有什么关系', 'What this means for your plans')}</h3>
 <p>${localNow ? e(evidence?.[lang] || t('下列本地资料可供核实，请检查有效期。', 'Review the local records and their validity below.')) : t('目前缺少匹配的有效本地资料，无法判断个人影响。', 'No matching current local information. Personal impact is unknown.')}
 ${topic ? t('涉及出行，请在出发前复查目的地官方信息与交通通告。', 'For travel, check local bulletins and transport notices before leaving.') : t('全球指标不能确定当地危险。', 'A global index cannot determine local danger.')}</p>
 <div class="row">${r.official ? link(r.official, t('官方入口', 'Local authority')) : ''}<a href="#region/${r.id}">${t('区域与来源', 'Area & sources')} ↗</a><a href="#history">1997–98 ↗</a></div>
 ${
   evidence
     ? `<button class="ref" data-channel="agent" data-ref="${evidence.id}" data-v="${evidence.version}">${e(
         evidence.coverage
           .split('/')
           .map((x) => x.replace('T', ' ').replace(/:00[+]08:00$/, ''))
           .join(' – '),
       )} · ${evidence.id} ↗</button>`
     : ''
 }
 <div class="row"><button class="primary" id="configure">${icon('clock')} ${t('设置持续关注', 'Configure checks')}</button><button id="choose">${t('查看行动选项', 'Action options')} ↓</button></div>
 <h3>${t('资料基线', 'Evidence baseline')}</h3>
 ${group(
   t('全球背景', 'Global background'),
   records.filter(
     (x) => x.type === 'observed' && ['world', 'pacific'].includes(x.region),
   ),
 )}
 ${group(
   t('区域观测', 'Local observations'),
   local.filter((x) => x.type === 'observed'),
 )}
 ${group(
   types.forecast,
   records.filter((x) => x.type === 'forecast'),
 )}
 ${!local.some((x) => x.type === 'official_alert') ? empty(t('没有匹配的官方警告记录，不代表没有风险。', 'No matching official bulletin. Risk is unknown.')) : ''}
 ${group(
   types.research,
   records.filter((x) => x.type === 'research'),
 )}
 ${group(
   types.experience,
   local.filter((x) => x.type === 'experience'),
 )}
 <p>${t('区域缺口', 'Local gaps')} · ${d.gaps.map((k) => types[k]).join(' / ') || '—'}</p>
 <form id="authorize" class="box"><small>ENSO-WATCH / ${r.zone}</small><h3>${t('持续关注', 'Keep watching')}</h3>
 <div class="pair"><label>${t('检查频率', 'Check every')}<select id="freq">${options({ 1: t('1 分钟', '1 min'), 30: t('30 分钟', '30 min'), 60: t('1 小时', '1 hour'), 1440: t('每天', 'Daily') }, String(a.freq))}</select></label>
 <label>${t('确认截止时间', 'Confirm end time')} · ${e(Intl.DateTimeFormat().resolvedOptions().timeZone)}<input id="end" type="datetime-local" required min="${inputTime(Date.now() + 60000)}" value="${inputTime(a.end)}"></label></div>
 <p id="next"></p><label class="check"><input type="checkbox" required>${t('允许此页面打开时按上述频率复查公开来源，并在页内提醒。到期停止。', 'Allow public source checks while this page stays open and in-page updates until expiry.')}</label>
 <p>${t('仅这台设备保存委托。关闭页面后停止，无日历或通讯录权限。', 'Saved on this device only. Closing the page stops checks. No calendar or contact access.')}</p>
 <div class="row"><button class="primary">${current ? t('确认替换当前关注', 'Replace my watch') : t('授权持续关注', 'Authorize checks')}</button><button type="button" id="back">${t('返回', 'Back')}</button></div></form>
 <section id="acts">${actions(r, a.layer)}</section>`,
  )
  $('#configure').onclick = () =>
    $('#authorize').scrollIntoView({ block: 'center' })
  $('#choose').onclick = () => $('#acts').scrollIntoView({ block: 'center' })
  const next = () => {
    $('#next').textContent =
      Date.now() + Number($('#freq').value) * 60000 <
      new Date($('#end').value).getTime()
        ? t('预计下次复查', 'Next review') +
          ' · ' +
          stamp(Date.now() + Number($('#freq').value) * 60000)
        : t(
            '截止前没有检查，请缩短间隔。',
            'No checks before expiry. Shorten interval.',
          )
  }
  $('#freq').onchange = next
  $('#end').onchange = next
  next()
  $('#back').onclick = () => agentPanel(a.goal)
  $('#authorize').onsubmit = (ev) => {
    ev.preventDefault()
    const freq = Number($('#freq').value),
      end = new Date($('#end').value).getTime()
    if (end <= Date.now() + freq * 60000) {
      next()
      return
    }
    save({
      ...q,
      goal: a.goal,
      allowed: true,
      revision: Date.now(),
      freq,
      end,
      checked: d.checked,
      cursor: d.cursor,
      next: Date.now() + freq * 60000,
    })
    agentPanel()
  }
}
let running = false
export async function check() {
  const w = read()
  light()
  if (!active(w) || running || w.next > Date.now()) return
  running = true
  const valid = () =>
    read()?.revision === w.revision && read()?.next === w.next && active(read())
  try {
    await api('refresh', {}, true)
    if (!valid()) return
    const d = await api('changes', {
      channel: 'agent',
      region: w.region,
      layer: w.layer,
      cursor: w.cursor,
    })
    if (!valid()) return
    const deadline = !w.deadline && w.end - Date.now() <= 86400000
    const recent = d.changes.filter(
      (x) => x.region === w.region || w.region === 'world',
    )
    const context = d.changes.filter(
      (x) => x.region !== w.region && w.region !== 'world',
    )
    // The local watch retains only metadata. Withdrawn contributions never enter it.
    save({
      ...w,
      changes: recent.length ? recent : w.changes,
      context: context.length ? context : w.context,
      failures: d.failures,
      checked: d.checked,
      next: Date.now() + w.freq * 60000,
      deadline: w.deadline || deadline,
      cursor: d.cursor,
      error: !!d.failures.length,
    })
    if (recent.length || deadline || (d.failures.length && !w.error))
      notify(
        t('关注有更新，请打开「我的 Agent」', 'Updates available in My Agent'),
      )
    if (d.changes.length) await catalogue()
  } catch {
    if (valid()) save({ ...w, error: true, next: Date.now() + 60000 })
  } finally {
    running = false
  }
}
let timer
export function monitor() {
  light()
  if (timer) return
  timer = setInterval(() => {
    if (navigator.locks)
      navigator.locks.request(
        key,
        { ifAvailable: true },
        (lock) => lock && check(),
      )
    else check()
  }, 5000)
  window.addEventListener('storage', light)
}
