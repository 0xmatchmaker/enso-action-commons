import {
  $,
  t,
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
  notify,
  link,
  bind,
  catalogue,
} from './app.js'
const owned = 'enso.02.mine',
  draftKey = 'enso.02.draft'
const mine = () => JSON.parse(localStorage.getItem(owned) || '[]')
const fields = () => ({
  when: t('发生时间', 'When'),
  duration: t('持续多久', 'Duration'),
  signals: t('当时看到什么信号？', 'What did you notice?'),
  actions: t('采取了什么行动？', 'What did you do?'),
  worked: t('哪些做法有效？', 'What worked?'),
  failed: t('什么没有起作用？', 'What failed?'),
  lead: t('提前多久才有用？', 'How much lead time?'),
  applies: t('适用条件', 'When applicable'),
  limits: t('不适用的条件', 'When not applicable'),
})
const rights = () => ({
  accuracy: t('我确认内容准确', 'I confirm accuracy'),
  anonymous: t('匿名展示', 'Show anonymously'),
  web: t('允许网页展示', 'Web display'),
  translate: t('允许翻译', 'Translation'),
  agent: t('允许 Agent 读取或转述', 'Agent access or retelling'),
  redistribute: t('允许打包再分发', 'Redistribution'),
  permanent: t(
    '允许长期公开（未选则 30 天后下架）',
    'Long-term publication (otherwise limited to 30 days)',
  ),
})
const statuses = () => ({
  pending: t('待审核', 'Pending review'),
  approved: t('已通过', 'Approved'),
  rejected: t('已退回', 'Returned'),
  paused: t('已暂停', 'Paused'),
  withdrawn: t('已撤回', 'Withdrawn'),
})
export async function stories(id) {
  await catalogue()
  if (!location.hash.startsWith('#stories')) return
  const rows = state.records.filter((r) => r.type === 'experience')
  const entries = await Promise.all(
    mine().map(async (key) => {
      try {
        return { ...key, ...(await api('mine', key, true)) }
      } catch {
        return null
      }
    }),
  )
  if (!location.hash.startsWith('#stories')) return
  $('#content').innerHTML =
    `<div class="page-title"><div><small>FIELD NOTES</small><h1>${t('亲历经验', 'Experiences')}</h1><p>${t('留下一次真实判断。合成示例只演示结构，不能用作风险判断。', 'Record a decision you lived through. Synthetic examples only illustrate the format.')}</p></div>
 <button id="draft" class="primary">${icon('plus')} ${localStorage.getItem(draftKey) ? t('继续草稿', 'Resume draft') : t('写下经历', 'Write a story')}</button></div>
 <div id="owned"></div><div class="split"><div><div class="map-mini" aria-label="${t('经验地图', 'Experience map')}">${[...new Set(rows.map((r) => r.region))].map((id) => `<button class="pin" data-area="${id}" style="left:${(place(id).lon + 180) / 3.6}%;top:${(90 - place(id).lat) / 1.8}%"><span>${place(id)[lang]}</span></button>`).join('')}</div>
 <p class="muted">${t('只标城市或区域中心。点击圆点筛选列表。', 'Only regional centres are shown. Select a point to filter.')}</p></div>
 <div><select id="filter" aria-label="${t('地区', 'Region')}">${areas('world')}</select><div id="list"></div></div></div>`
  $('#draft').onclick = () => compose()
  $('#owned').innerHTML = entries
    .map((d, i) =>
      !d
        ? ''
        : `<div class="line"><span>${e(d.id)} · ${e(statuses()[d.state])}</span><div class="row">${d.body ? `<button data-edit="${i}">${t('修改', 'Edit')}</button>${d.state !== 'paused' ? `<button data-pause="${i}">${t('暂停', 'Pause')}</button>` : ''}<button class="orange" data-withdraw="${i}">${t('撤回', 'Withdraw')}</button>` : ''}</div></div>`,
    )
    .join('')
  bind('[data-edit]', (b) => compose(entries[b.dataset.edit]))
  for (const action of ['pause', 'withdraw'])
    bind('[data-' + action + ']', (b) => {
      const d = entries[b.dataset[action]]
      panel(
        action === 'pause'
          ? t('暂停展示', 'Pause publication')
          : t('撤回原文与译文', 'Withdraw original & translation'),
        `<p>${action === 'pause' ? t('暂停后需重新提交审核才能恢复。', 'Edit and resubmit for review to resume.') : t('将从本机服务移除正文、译文和对应草稿。站外副本无法保证收回。', 'This removes the text, translation and local draft. Copies held by others cannot be recalled.')}</p><button class="primary" id="yes">${t('确认', 'Confirm')}</button>`,
      )
      $('#yes').onclick = async () => {
        await api(action, { id: d.id, token: d.token }, true)
        localStorage.setItem('enso.02.invalidate', String(Date.now()))
        if (
          action === 'withdraw' &&
          JSON.parse(localStorage.getItem(draftKey) || '{}').id === d.id
        )
          localStorage.removeItem(draftKey)
        $('#sheet').close()
        await stories()
      }
    })
  const list = () => {
    const items = rows.filter(
      (r) => $('#filter').value === 'world' || r.region === $('#filter').value,
    )
    $('#list').innerHTML =
      items
        .map(
          (r) =>
            `<article class="record" style="margin-top:15px"><div class="row"><small>${place(r.region)[lang]} / ${layers[r.layer]}</small><b class="badge">${r.synthetic ? t('合成示例', 'Synthetic example') : t('已审核', 'Reviewed')}</b></div><h3>${e(r.title?.[lang] || r.when)}</h3><p>${e(r[lang] || r[r.language])}</p><button data-story="${r.id}" class="ice">${t('原文、译文与适用范围', 'Original, translation & limits')} →</button></article>`,
        )
        .join('') || empty(gap)
    bind('[data-story]', (b) => detail(b.dataset.story))
  }
  $('#filter').onchange = list
  list()
  bind('[data-area]', (b) => {
    $('#filter').value = b.dataset.area
    list()
  })
  if (id) detail(id)
}
async function detail(id) {
  const r = (await api('lookup', { id })).current
  if (!r || r.type !== 'experience') {
    panel(t('不可用', 'Unavailable'), empty(gap))
    return
  }
  const other = r.language === 'zh' ? 'en' : 'zh'
  panel(
    r.title?.[lang] || place(r.region)[lang],
    `<small>${r.synthetic ? t('合成示例 · 不是真实投稿', 'Synthetic example') : t('审核通过', 'Approved')} · ${e(r.language)}</small>
 <p>${e(r[r.language])}</p>${
   r.synthetic
     ? `<p>${t('适用', 'Applies')} · ${e(r.applies[lang])}</p>`
     : `<dl>${Object.entries(fields())
         .map(([k, v]) => `<dt>${v}</dt><dd>${e(r[k])}</dd>`)
         .join('')}</dl>`
 }
 ${r.rights.translate ? `<h3>${other === 'en' ? 'English' : '中文'} · ${r.synthetic ? t('机器翻译', 'Machine translation') : t('投稿人译文', 'Contributor translation')}</h3><p>${e(r[other] || gap)}</p>` : empty(t('未授权翻译', 'Translation not permitted'))}
 <p>${t('授权', 'Consent')} · ${Object.keys(rights())
   .filter((k) => r.rights[k] && k !== 'accuracy')
   .map((k) => rights()[k])
   .join(' / ')}</p>
 <code>${e(r.id)} / ${e(r.version)}</code>
 ${r.rights.redistribute ? `<button id="share" class="ghost">${icon('copy')} ${t('复制分享卡片', 'Copy share card')}</button>` : ''}`,
  )
  if ($('#share'))
    $('#share').onclick = async () => {
      const latest = (await api('lookup', { id })).current
      if (
        !latest ||
        latest.version !== r.version ||
        !latest.rights.redistribute
      ) {
        $('#sheet').close()
        return
      }
      await navigator.clipboard.writeText(
        [
          r.synthetic ? 'Synthetic · 合成示例' : 'ENSO Action Commons',
          place(r.region)[lang],
          r.zh,
          r.en,
          location.origin + '/app/#stories/' + id,
        ]
          .filter(Boolean)
          .join('\n'),
      )
      $('#share').textContent = t('已复制', 'Copied')
    }
}
export function startDraft(goal, match) {
  if (localStorage.getItem(draftKey)) {
    compose()
    notify(
      t(
        '已打开现有草稿，保留了之前的内容。',
        'Opened your saved draft without replacing it.',
      ),
    )
    return
  }
  // Extract only supplied fields. The whole request stays out of the submitted data.
  const body = {
    region: match.region,
    layer: layers[match.layer] ? match.layer : '',
    when:
      goal.match(/\b\d{4}-\d{2}-\d{2}\b|\d{4}年\d{1,2}月(?:\d{1,2}日)?/)?.[0] ||
      '',
  }
  for (const part of goal.split(/[。；;\n]/)) {
    const field = part
      .trim()
      .match(
        /^(信号|行动|有效做法|失败做法|持续时间|signals|actions|worked|failed|duration)\s*[:：]\s*(.+)$/i,
      )
    if (!field) continue
    const name = field[1].toLowerCase()
    const key =
      {
        信号: 'signals',
        行动: 'actions',
        有效做法: 'worked',
        失败做法: 'failed',
        持续时间: 'duration',
      }[name] || name
    body[key] = field[2]
  }
  compose({ body }, goal)
}
export function compose(entry, original = '') {
  const saved = JSON.parse(localStorage.getItem(draftKey) || '{}')
  if (!entry && saved.id) entry = mine().find((x) => x.id === saved.id)
  const d = entry?.body || saved.body || {}
  panel(
    t('记录亲历经验', 'Record an experience'),
    `${original ? `<small>${t('仅供本机核对，请补全并校正下方字段', 'Local reference only. Review and complete the form below.')}</small><blockquote>${e(original)}</blockquote>` : ''}
 <p>${t('只写必要事实。请移除真实姓名、具体住址、未成年人、医疗和身份信息。无需描述创伤细节。', 'Omit names, addresses, minors, health and identity details. No traumatic details needed.')}</p>
 <form id="entry"><div class="pair"><label>${t('地区', 'Region')}<select name="region" required><option value="">—</option>${areas(d.region, true)}</select></label>
 <label>${t('灾种 / 指标', 'Hazard / layer')}<select name="layer" required><option value="">—</option>${options(layers, d.layer)}</select></label>
 ${Object.entries(fields())
   .map(
     ([k, title]) =>
       `<label>${title}<input maxlength="600" required name="${k}" value="${e(d[k])}"></label>`,
   )
   .join('')}
 <label>${t('原文语言', 'Language')}<select name="language">${options({ zh: '中文', en: 'English' }, d.language || lang)}</select></label></div>
 <button type="button" class="ghost" id="save">${t('保存本机草稿', 'Save local draft')}</button>
 <h3>${t('逐项授权', 'Publication permissions')}</h3>
 ${Object.entries(rights())
   .map(
     ([k, label]) =>
       `<label class="check"><input name="${k}" type="checkbox" ${k === 'accuracy' ? 'required' : ''} ${d.rights?.[k] || (k === 'anonymous' && !d.rights) ? 'checked' : ''}>${label}</label>`,
   )
   .join('')}
 <label id="translation">${t('补充英文或中文译文（可选）', 'Add English or Chinese translation (optional)')}<textarea maxlength="3000" name="translation">${e(d.translation)}</textarea></label>
 <label class="check"><input type="checkbox" required name="redacted">${t('已移除敏感内容，了解公开副本可能无法收回。', 'I removed sensitive details. Public copies may persist.')}</label>
 <p>${t('仅提交到本机审核队列。审核前不会公开。', 'Submission goes to this local review queue. Nothing appears before approval.')}</p>
 <button class="primary">${t('预览稿件', 'Preview entry')}</button></form>`,
  )
  const f = $('#entry'),
    translate = f.elements.namedItem('translate')
  translate.onchange = () => ($('#translation').hidden = !translate.checked)
  translate.onchange()
  function payload() {
    const body = Object.fromEntries(new FormData(f))
    body.rights = {}
    for (const k of Object.keys(rights())) {
      body.rights[k] = !!body[k]
      delete body[k]
    }
    if (!body.rights.translate) delete body.translation
    return body
  }
  $('#save').onclick = () => {
    localStorage.setItem(
      draftKey,
      JSON.stringify({ id: entry?.id, body: payload() }),
    )
    $('#save').textContent = t('已保存', 'Saved')
  }
  f.onsubmit = (ev) => {
    ev.preventDefault()
    const body = payload()
    const back = () => compose({ id: entry?.id, token: entry?.token, body })
    panel(
      t('确认提交审核', 'Confirm submission'),
      `<h3>${place(body.region)[lang]} · ${layers[body.layer]}</h3>
  <dl>${Object.entries(fields())
    .map(([k, v]) => `<dt>${v}</dt><dd>${e(body[k])}</dd>`)
    .join('')}</dl>
  <p>${e(body.translation)}</p><p>${Object.keys(rights())
    .filter((k) => body.rights[k])
    .map((k) => rights()[k])
    .join(' / ')}</p>
  <p>${t('撤回凭证只保存在当前浏览器，请勿清除站点数据。', 'Withdrawal access is held by this browser. Do not clear site storage.')}</p>
  <div class="row"><button class="ghost" id="back">${t('返回修改', 'Edit')}</button><button class="primary" id="submit">${t('确认提交', 'Confirm & submit')}</button></div><p id="error"></p>`,
    )
    $('#back').onclick = back
    $('#submit').onclick = async (ev) => {
      ev.currentTarget.disabled = true
      try {
        const result = await api(
          entry?.id ? 'edit' : 'submit',
          {
            ...body,
            id: entry?.id,
            token: entry?.token,
            redacted: true,
            confirm: true,
          },
          true,
        )
        if (result.token)
          localStorage.setItem(
            owned,
            JSON.stringify([...mine(), { id: result.id, token: result.token }]),
          )
        if (saved.id === entry?.id) localStorage.removeItem(draftKey)
        localStorage.setItem('enso.02.invalidate', String(Date.now()))
        $('#sheet').close()
        if (location.hash.startsWith('#stories')) await stories()
        else location.hash = 'stories'
      } catch {
        $('#error').textContent = t(
          '未能确认提交，请检查字段和审核队列。',
          'Check the fields and local review queue.',
        )
      }
    }
  }
}
