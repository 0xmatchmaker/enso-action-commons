// Run against an isolated local instance only. See CONTRIBUTING.md.
const assert = require('node:assert/strict')
const { chromium } = require('playwright-core')
const { execFileSync } = require('node:child_process')
const base = process.env.ENSO_URL
assert(
  base?.startsWith('http://127.0.0.1:') &&
    process.env.ENSO_DB?.includes('.review/'),
)
;(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  const p = await browser.newPage({ viewport: { width: 1440, height: 868 } })
  const errors = [],
    urls = []
  p.setDefaultTimeout(4500)
  p.on('pageerror', (err) => errors.push(err.message))
  p.on('request', (req) =>
    urls.push(decodeURI(req.url()) + ' ' + (req.postData() || '')),
  )
  const check = async (text) =>
    p.waitForFunction(
      (expected) => document.body.innerText.includes(expected),
      text,
    )
  const shot = async (file) =>
    p.screenshot({ path: '.review/' + file + '.png' })
  const click = (selector) => p.locator(selector).first().click()
  try {
    await p.goto(base + '/app/', { waitUntil: 'networkidle' })
    const { ocean, records } = await fetch(base + '/api/atlas').then((r) =>
      r.json(),
    )
    const current = ocean.tiles.filter((tile) => tile.day.startsWith('20'))
    const weekly = records.find((r) => r.id === 'nino34')
    await check(weekly.sst.toFixed(1))
    await check('OISST · ' + current.at(-1).day)
    await check('周中心日 · ' + weekly.coverage)
    await click('#week-date button')
    await check('有效至 / 复查')
    await click('#close')
    for (const day of ['2026-12-16', '2026-12-21']) {
      const idx = current.findIndex((tile) => tile.day === day)
      assert(idx >= 0)
      await click('[data-i="' + idx + '"]')
      await check('OISST · ' + day + (current[idx].preliminary ? ' 初步' : ''))
    }
    await click('[data-time="0"]')
    await check('OISST · ' + current.at(-1).day)
    await shot('home')
    await click('[data-time="1"]')
    await check('+2.3')
    await click('[data-i="5"]')
    await check('-1.3')
    await click('[data-time="0"]')
    await p.selectOption('#layer', 'rain')
    await click('#inspect')
    await check('69.2')
    await click('#close')
    await p.selectOption('#layer', 'sea')
    await p.fill(
      '#goal',
      '我在武汉经历过一次洪水，帮我整理成经验。信号：合成样例-NOT_FOR_API',
    )
    await click('#ask button')
    assert.equal(await p.inputValue('[name=region]'), 'wuhan')
    assert.equal(await p.inputValue('[name=layer]'), 'water')
    assert.equal(await p.inputValue('[name=signals]'), '合成样例-NOT_FOR_API')
    assert.equal(await p.inputValue('[name=worked]'), '')
    assert.equal(
      await p.evaluate(() => localStorage.getItem('enso.02.draft')),
      null,
    )
    await click('#close')
    await p.fill('#goal', '关注武汉降雨和高温，个人标记-NOT_FOR_API')
    await click('#ask button')
    assert.equal(await p.inputValue('#where'), 'wuhan')
    assert.equal(await p.inputValue('#metric'), 'rain,land')
    await click('#brief-form button')
    await p.waitForSelector('#authorize')
    await check('无法判断个人影响')
    assert(!urls.some((u) => u.includes('NOT_FOR_API')))
    assert(!(await p.evaluate(() => localStorage.getItem('enso.02.watch'))))
    await p.check('#authorize input[type="checkbox"]')
    await click('#authorize button')
    await check('关注中')
    await click('#toggle')
    await check('已暂停')
    await click('#toggle')
    await check('关注中')
    await click('#cancel')
    await click('#close')
    await click('#try')
    await click('#ask button')
    await click('#brief-form button')
    await p.waitForSelector('#authorize')
    await shot('brief')
    await click('#close')
    await click('nav a[href="#history"]')
    await p.waitForSelector('.chart')
    await shot('compare')
    await click('nav a[href="#region"]')
    await p.waitForSelector('#assign')
    await check('69.2')
    await p.fill('#search input', 'unknown city')
    await click('#search button')
    await p.waitForSelector('#results .empty')
    await click('nav a[href="#stories"]')
    await click('#draft')
    await p.selectOption('[name=region]', 'hk')
    await p.selectOption('[name=layer]', 'rain')
    for (const name of [
      'when',
      'duration',
      'signals',
      'actions',
      'worked',
      'failed',
      'lead',
      'applies',
      'limits',
    ]) {
      await p.fill(
        '[name=' + name + ']',
        name === 'when' ? '2026-05-03' : 'Synthetic ' + name + ' <tag>',
      )
    }
    await click('#save')
    await click('#close')
    await click('#draft')
    assert.equal(await p.inputValue('[name=worked]'), 'Synthetic worked <tag>')
    for (const name of ['accuracy', 'redacted', 'web', 'translate'])
      await p.check('[name=' + name + ']')
    await p.fill('[name=translation]', 'Test translation only')
    await click('#entry .primary')
    await click('#submit')
    await p.waitForSelector('[data-withdraw]')
    const key = await p.evaluate(
      () => JSON.parse(localStorage.getItem('enso.02.mine'))[0],
    )
    const lookup = async (channel) =>
      fetch(base + '/api/lookup?channel=' + channel + '&id=' + key.id).then(
        (r) => r.json(),
      )
    assert.equal((await lookup('web')).current, null)
    execFileSync('python3', ['server.py', '--review', 'approve', key.id])
    await p.reload({ waitUntil: 'networkidle' })
    assert.equal((await lookup('agent')).current, null)
    assert.equal((await lookup('web')).current.en, 'Test translation only')
    await click('[data-story="' + key.id + '"]')
    await check('Test translation only')
    await click('#close')
    await click('#mine')
    await p.selectOption('#where', 'hk')
    await click('#brief-form button')
    await p.waitForSelector('#authorize')
    assert(
      !(await p.locator('#sheet').textContent()).includes('Synthetic signals'),
    )
    await click('#close')
    await click('[data-withdraw]')
    await click('#yes')
    await p.waitForSelector('#owned .line:not(:has(button))')
    assert.equal((await lookup('web')).current, null)
    await p.reload({ waitUntil: 'networkidle' })
    assert(
      !(await p.locator('body').innerText()).includes('Test translation only'),
    )
    await click('nav a[href="#skill"]')
    await p.waitForSelector('[download]')
    await check('SHA-256')
    const skill = await fetch(base + '/api/skill').then((r) => r.json())
    await check('v' + skill.version)
    await check(skill.sha256)
    assert.equal(await p.getAttribute('[download]', 'href'), skill.url)
    await click('.lang')
    await p.waitForSelector('[download]')
    await check('Compatibility')
    await click('nav a[href="#home"]')
    await p.waitForSelector('#goal')
    await p.setViewportSize({ width: 390, height: 844 })
    await p.reload({ waitUntil: 'networkidle' })
    await shot('mobile')
    assert.equal(await p.evaluate(() => document.body.scrollWidth), 390)
    await p.fill('#goal', 'Hong Kong rainfall')
    await click('#ask button')
    assert.equal(await p.inputValue('#where'), 'hk')
    await click('#brief-form button')
    await p.waitForSelector('#authorize')
    await check('Personal brief')
    assert.deepEqual(errors, [])
    console.log(
      'PASS globe, filters, privacy, pause/cancel, comparison, local review+withdraw, language & mobile',
    )
  } catch (err) {
    console.error(errors, err)
    await shot('failure')
    process.exitCode = 1
  } finally {
    await browser.close()
  }
})()
