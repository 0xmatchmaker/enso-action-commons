// Orthographic, inverse-mapped globe. The colour at each ocean pixel is the
// nearest OISST sample, never an extrapolation from a regional ENSO index.
const rad = Math.PI / 180,
  clamp = (n, a, b) => Math.max(a, Math.min(n, b))
const colors = [
  [21, 48, 148],
  [23, 102, 205],
  [36, 175, 224],
  [17, 95, 147],
  [18, 54, 94],
  [23, 87, 112],
  [218, 147, 76],
  [255, 126, 42],
  [249, 63, 26],
  [197, 27, 29],
  [117, 18, 37],
]
const palette = Array.from({ length: 256 }, (_, i) => {
  let x = clamp((i - 128) / 20 + 4, 0, 9.999),
    lo = Math.floor(x)
  return colors[lo].map((c, j) => c + (colors[lo + 1][j] - c) * (x - lo))
})
export class Earth {
  constructor(el, select) {
    this.el = el
    this.select = select
    this.canvas = el.querySelector('canvas')
    this.ctx = this.canvas.getContext('2d')
    this.center = 182
    this.tilt = 9
    this.scale = 1
    this.pins = []
    const image = new Image()
    image.onload = () => {
      const buffer = document.createElement('canvas')
      buffer.width = 4096
      buffer.height = 2048
      const ctx = buffer.getContext('2d')
      ctx.drawImage(image, 0, 0)
      this.texture = ctx.getImageData(0, 0, 4096, 2048).data
      this.draw()
    }
    image.src = 'assets/blue-marble.jpg'
    const cv = this.canvas
    cv.onpointerdown = (e) => {
      cv.setPointerCapture(e.pointerId)
      this.drag = [e.clientX, e.clientY, this.center, this.tilt]
      cv.style.cursor = 'grabbing'
    }
    cv.onpointermove = (e) => {
      if (!this.drag) return
      const [x, y, c, t] = this.drag
      this.center = c - ((e.clientX - x) * 135) / (cv.clientWidth * this.scale)
      this.tilt = clamp(
        t + ((e.clientY - y) * 135) / (cv.clientWidth * this.scale),
        -87,
        87,
      )
      if (!this.frame)
        this.frame = requestAnimationFrame(() => {
          this.frame = null
          this.draw()
        })
    }
    cv.onlostpointercapture = () => {
      this.drag = null
      cv.style.cursor = 'grab'
      this.draw()
    }
    cv.onkeydown = (e) => {
      const delta = {
        ArrowUp: [0, 8],
        ArrowDown: [0, -8],
        ArrowRight: [12, 0],
        ArrowLeft: [-12, 0],
      }[e.key]
      if (!delta) return
      e.preventDefault()
      this.look(this.center + delta[0], this.tilt + delta[1])
    }
  }
  look(lon = 182, lat = 9, scale = 1) {
    this.center = lon
    this.tilt = clamp(lat, -87, 87)
    this.scale = clamp(scale, 1, 2.5)
    this.draw()
  }
  async load(tile, showSea, pins) {
    const ticket = (this.ticket = (this.ticket || 0) + 1)
    this.pins = pins
    this.grid = null
    this.draw()
    if (!showSea) return
    const r = await fetch('tiles/' + tile.day + '.bin')
    const buf = await r.arrayBuffer()
    if (ticket !== this.ticket) return
    if (!r.ok || buf.byteLength !== 1440 * 720) throw Error('OISST')
    this.grid = new Uint8Array(buf)
    this.draw()
  }
  draw() {
    const n = this.drag
      ? 380
      : Math.min(1350, Math.max(750, Math.round(this.el.clientWidth * 1.65)))
    const cv = this.canvas
    if (cv.width !== n) cv.width = cv.height = n
    const ctx = this.ctx,
      tex = this.texture,
      grid = this.grid
    const img = ctx.createImageData(n, n),
      p = img.data
    const lat = this.tilt * rad,
      c = Math.cos(lat),
      s = Math.sin(lat),
      center = this.center * rad
    const scale = this.scale
    for (let j = 0; j < n; j++) {
      const y = (1 - ((j + 0.5) * 2) / n) / scale
      for (let i = 0; i < n; i++) {
        const x = (((i + 0.5) * 2) / n - 1) / scale,
          r = x * x + y * y
        if (r >= 1) continue
        const z = Math.sqrt(1 - r)
        const phi = Math.asin(y * c + z * s) / rad
        const lon =
          ((((Math.atan2(x, z * c - y * s) + center) / rad) % 360) + 360) % 360
        const a = (j * n + i) * 4
        const k =
          (Math.min(2047, Math.floor(((90 - phi) * 2048) / 180)) * 4096 +
            Math.floor((((lon + 180) % 360) * 4096) / 360)) *
          4
        const data =
          grid?.[
            Math.min(719, Math.floor((phi + 90) * 4)) * 1440 +
              Math.floor(lon * 4)
          ]
        const heat = palette[data]
        const light = clamp(0.62 + 0.4 * z + 0.24 * y - 0.16 * x, 0.26, 1.18)
        const limb = Math.pow(1 - z, 3)
        const glint =
          Math.min(
            Math.abs(((phi + 97.5) % 15) - 7.5),
            Math.abs(((lon + 7.5) % 15) - 7.5),
          ) < 0.052
            ? 13
            : 0
        const shade = tex
          ? tex[k] * 0.27 + tex[k + 1] * 0.56 + tex[k + 2] * 0.17
          : 58
        const ocean = tex && tex[k + 2] > tex[k] * 1.8
        const land = grid && !ocean
        const red = data
          ? heat[0]
          : land
            ? shade * 0.61 + 13
            : tex
              ? tex[k] * 0.84
              : 28
        const green = data
          ? heat[1]
          : land
            ? shade * 0.78 + 25
            : tex
              ? tex[k + 1] * 0.88 + 12
              : 57
        const blue = data
          ? heat[2]
          : land
            ? shade * 0.82 + 34
            : tex
              ? tex[k + 2] * 0.92 + 27
              : 79
        p[a] = red * light + limb * 64 + glint
        p[a + 1] = green * light + limb * 172 + glint
        p[a + 2] = blue * light + limb * 250 + glint
        p[a + 3] = 255
      }
    }
    ctx.putImageData(img, 0, 0)
    const holder = this.el.querySelector('.pins')
    holder.replaceChildren()
    for (const pin of this.pins) {
      const u = pin.lat * rad,
        v = pin.lon * rad - center
      const x = Math.cos(u) * Math.sin(v),
        h = Math.cos(u) * Math.cos(v),
        y = Math.sin(u) * c - h * s
      if (
        h * c + Math.sin(u) * s < 0.09 ||
        (x * x + y * y) * scale * scale > 0.99
      )
        continue
      const btn = document.createElement('button')
      btn.className =
        'pin ' + (pin.id === 'pacific' ? 'hot ' : '') + (x > 0.38 ? 'west' : '')
      btn.style.left = 50 * (1 + scale * x) + '%'
      btn.style.top = 50 * (1 - scale * y) + '%'
      const caption = document.createElement('span')
      caption.textContent = pin.name
      btn.append(caption)
      btn.onclick = () => this.select(pin.id)
      holder.append(btn)
    }
  }
}
