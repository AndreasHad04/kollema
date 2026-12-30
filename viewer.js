/* The cubes in a browser, plain canvas. A slice is two files: the scan as webp, and the sheet of every voxel as png with an index (cube.json is the key to it). */

const N = 512, $ = id => document.getElementById(id)
const OTHERS = { z: ['y', 'x'], y: ['z', 'x'], x: ['z', 'y'] }                     // down and across in a slice
const WHY = {
  1: 'the count hangs on which tiles were read', 2: 'the number changes along an open gap', 4: 'sharp fold', 8: 'the number runs across a layer',
  16: 'a fault was seen here', 32: 'the layers lie across the lines', 64: 'does not weigh one sheet', 128: 'air or the sample holder'
}
const BECAUSE = { price: 'the other count costs little', fibres: 'the fibres speak against the count', 'changed after the count': 'the count was changed after the prices were asked', 'line missing': 'a line is missing between the two' }
const make = (tag, text, name) => Object.assign(document.createElement(tag), { textContent: text ?? '', className: name ?? '' })
const canvasOf = (w, h = w) => Object.assign(document.createElement('canvas'), { width: w, height: h })
const get = async url => {                                  // a line that breaks gets one more try
  const r = await fetch(url).catch(() => new Promise(ok => setTimeout(ok, 700)).then(() => fetch(url)))
  if (!r.ok) throw new Error(`${r.status} ${url}`)
  return r
}

const set = await (await get($('data').href)).json()
const PLACES = set.places, COL = set.colours, cubes = set.cubes, byName = new Map(cubes.map(c => [c.name, c]))
const colour = n => COL[((n % COL.length) + COL.length) % COL.length]
const css = c => `rgb(${c})`
const ink = c => .3 * c[0] + .59 * c[1] + .11 * c[2] > 125 ? '#000' : '#fff'       // what can be read on a colour

const look = { strength: .55, middles: true, edges: true, left: true, packs: true }
const view = { zoom: 1, y: N / 2, x: N / 2 }
let cube = null, axis = 'z', nr = 16, shown = null, lit = null, point = null, spot = null, used = false, playing = 0

/* files */

async function png(buffer) {                               // the index of every pixel. Read here and not through a canvas, because some browsers change canvas values a little
  const v = new DataView(buffer), b = new Uint8Array(buffer), parts = []
  let w = 0, h = 0
  for (let p = 8; p < b.length;) {
    const n = v.getUint32(p), kind = String.fromCharCode(...b.subarray(p + 4, p + 8))
    if (kind === 'IHDR') [w, h] = [v.getUint32(p + 8), v.getUint32(p + 12)]
    if (kind === 'IDAT') parts.push(b.subarray(p + 8, p + 8 + n))
    p += 12 + n
  }
  const raw = new Uint8Array(await new Response(new Blob(parts).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())
  const out = new Uint8Array(w * h)
  for (let y = 0; y < h; y++) {
    const how = raw[y * (w + 1)], line = raw.subarray(y * (w + 1) + 1, (y + 1) * (w + 1)), o = y * w
    if (how && how !== 2) throw new Error('a png this page did not write')
    out.set(line, o)
    if (how === 0 || y === 0) continue
    for (let x = o; x < o + w; x++) out[x] += out[x - w]
  }
  return out
}

const pad = canvasOf(N).getContext('2d', { willReadFrequently: true })
const honest = (() => {                                    // whether this browser gives back the pixels it was given
  pad.fillStyle = '#123456'
  pad.fillRect(0, 0, N, N)
  const d = pad.getImageData(0, 0, 8, 8).data
  return d.every((v, i) => Math.abs(v - [18, 52, 86, 255][i % 4]) < 3)
})()
async function picture(blob) {
  const scan = await createImageBitmap(blob)
  if (!honest) return { scan }
  pad.drawImage(scan, 0, 0)
  const d = pad.getImageData(0, 0, N, N).data, g = new Uint8Array(N * N)
  for (let i = 0; i < g.length; i++) g[i] = d[4 * i]
  return { scan, g }
}

const kept = new Map(), keys = new Map()
function once(key, ask, store = kept, most = 64) {         // every file once. One cube fits, then the oldest goes, a phone has little room
  let p = store.get(key)
  if (!p) {
    p = ask()
    p.then(v => { p.value = v }, () => store.delete(key))
    store.set(key, p)
    if (store.size > most) store.delete(store.keys().next().value)
  }
  return p
}
const about = c => once(c.name, () => get(`cubes/${c.name}/cube.json?${c.v}`).then(r => r.json()), keys, 1e4)
const packsOf = (c, a) => once(`${c.name} packs ${a}`, () => get(`cubes/${c.name}/packs_${a}.png?${c.v}`).then(r => r.arrayBuffer()).then(png))
const facesOf = c => once(`${c.name} faces`, () => get(`cubes/${c.name}/faces.webp?${c.v}`).then(r => r.blob()).then(b => createImageBitmap(b)))
const slice = (c, a, i) => once(`${c.name} ${a} ${i}`, async () => {
  const f = `cubes/${c.name}/${a}${String(PLACES[a][i]).padStart(3, '0')}`
  const [key, pic, v, packs] = await Promise.all([about(c), get(`${f}.webp?${c.s}`).then(r => r.blob()).then(picture), get(`${f}.png?${c.v}`).then(r => r.arrayBuffer()).then(png), packsOf(c, a)])
  return { cube: c, key, a, i, at: PLACES[a][i], ...pic, v, p: packs.subarray(i * 16384, (i + 1) * 16384) }
})

/* what stands at a voxel of a slice: row and column */
function read(s, row, col) {
  const q = s.v[row * N + col], { base, first, out, origin } = s.key, [d, a] = OTHERS[s.a]
  const at = { [s.a]: s.at, [d]: row, [a]: col }
  return {
    n: q >= base ? first + ((q - base) >> 1) : null, up: q >= base ? (q - base) & 1 : null, mask: q > 0 && q < base ? out[q - 1] : 0,
    grey: s.g?.[row * N + col], pack: s.p[(row >> 2) * 128 + (col >> 2)], at: ['z', 'y', 'x'].map((k, j) => at[k] + origin[j]), inside: ['z', 'y', 'x'].map(k => at[k])
  }
}

/* painting */

/* scan times one layer plus another: the browser blends them, so the scan is never read back (strict browsers give a page false pixels) */
const sheet = canvasOf(N), sheetPen = sheet.getContext('2d'), layers = [canvasOf(N), canvasOf(N)].map(c => {
  const pen = c.getContext('2d'), image = pen.createImageData(N, N)
  return { c, pen, image, pixels: new Uint32Array(image.data.buffer) }
})
function paint() {
  const { scan, v, key: { base, first, show: [lo, hi] } } = shown, tabs = [new Uint32Array(257), new Uint32Array(257)]       // of every index: what the scan is multiplied with, what is added. 256 is the stripe of the hatching
  for (let q = 0; q <= 256; q++) {
    const n = q >= base && q < 256 ? first + ((q - base) >> 1) : null, c = n === null ? [0, 0, 0] : colour(n)
    const s = n === null ? 0 : lit === null ? look.strength : n === lit ? Math.max(look.strength, .8) : look.strength * .16
    const both = q === 256 ? [[130, 130, 130], [95, 95, 95]] : [c.map(x => (1 - s) * 255 + .85 * s * x), c.map(x => .3 * s * x)]
    both.forEach(([r, g, b], j) => { tabs[j][q] = 255 << 24 | b << 16 | g << 8 | r })
  }
  for (let j = 0; j < 2; j++) {
    const { pen, image, pixels } = layers[j], tab = tabs[j]
    for (let y = 0, p = 0; y < N; y++) {
      for (let x = 0; x < N; x++, p++) {
        const q = v[p]
        pixels[p] = tab[q && q < base && look.left && ((x + y) & 7) < 2 ? 256 : q]
      }
    }
    pen.putImageData(image, 0, 0)
  }
  const lay = (how, what, much = 1) => {
    sheetPen.globalCompositeOperation = how
    sheetPen.globalAlpha = much
    if (typeof what === 'string') {
      sheetPen.fillStyle = what
      sheetPen.fillRect(0, 0, N, N)
    } else sheetPen.drawImage(what, 0, 0)
  }
  lay('source-over', scan)
  lay('difference', `rgb(${lo},${lo},${lo})`)              // the grey between LO and HI over the whole range: LO off, then as much again as is missing
  for (let more = 255 / (hi - lo) - 1; more > 0; more = (more - 1) / 2) lay('lighter', sheet, Math.min(1, more))
  lay('multiply', layers[0].c)
  lay('lighter', layers[1].c)
}

function outline(f, w, k) {                                // lines between cells that differ, cells of K voxels, below 0 is nothing. Corners are cut, so that no stairs are left
  const path = new Path2D()
  for (let y = 0; y < w - 1; y++) {
    for (let x = 0; x < w - 1; x++) {
      const p = y * w + x, a = f[p], b = f[p + 1], d = f[p + w], e = f[p + w + 1], cx = (x + 1) * k, cy = (y + 1) * k, r = []
      if (a === b && a === d && a === e) continue
      if (a >= 0 && b >= 0 && a !== b) r.push(cx, cy - k / 2)
      if (b >= 0 && e >= 0 && b !== e) r.push(cx + k / 2, cy)
      if (d >= 0 && e >= 0 && d !== e) r.push(cx, cy + k / 2)
      if (a >= 0 && d >= 0 && a !== d) r.push(cx - k / 2, cy)
      if (r.length === 4) {
        path.moveTo(r[0], r[1])
        path.lineTo(r[2], r[3])
      } else {
        for (let j = 0; j < r.length; j += 2) {
          path.moveTo(r[j], r[j + 1])
          path.lineTo(cx, cy)
        }
      }
    }
  }
  return path
}

const drawn = []
function drawing(s) {                                      // edges of the sheets, dots on their middles, borders of the packs: once a slice, kept for the last twelve
  if (s.edges) return s
  drawn.push(s)
  if (drawn.length > 12) drawn.shift().edges = null
  const { v, key: { base } } = s, n = new Int16Array(N * N), dots = []
  for (let p = 0; p < n.length; p++) n[p] = v[p] < base ? -1 : (v[p] - base) >> 1
  s.edges = outline(n, N, 1)
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const p = y * N + x
      if (n[p] < 0) continue
      if (x < N - 1 && n[p + 1] === n[p] && v[p + 1] !== v[p]) dots.push(x + 1, y + .5, y, n[p])
      if (y < N - 1 && n[p + N] === n[p] && v[p + N] !== v[p]) dots.push(x + .5, y + 1, x, n[p])
    }
  }
  s.dots = dots
  let f = Int16Array.from(s.p, q => q || -1)                // air between two packs goes to the nearer one, so that a border runs through the middle of a gap
  for (let r = 0; r < 14; r++) {
    const o = f.slice()
    for (let p = 0; p < f.length; p++) {
      if (f[p] >= 0) continue
      const x = p & 127
      o[p] = Math.max(x ? f[p - 1] : -1, x < 127 ? f[p + 1] : -1, p > 127 ? f[p - 128] : -1, p < f.length - 128 ? f[p + 128] : -1)
    }
    f = o
  }
  s.filled = f
  s.borders = outline(f, 128, 4)
  return s
}

const pen = $('view').getContext('2d')
let size = 0, dpr = 1, due = 0
const place = () => {
  const k = size / N * view.zoom
  return { k, ox: size / 2 - view.x * k, oy: size / 2 - view.y * k }
}
const frame = () => {
  due = 0
  draw()
}
const soon = () => { due ||= requestAnimationFrame(frame) }

function chip(x, y, text, c, big) {
  pen.font = `600 ${big ? 13 : 11}px -apple-system, "Segoe UI", Roboto, sans-serif`
  const w = pen.measureText(text).width + 7, h = big ? 18 : 14
  pen.fillStyle = css(c)
  pen.beginPath()
  pen.roundRect(x - w / 2, y - h / 2, w, h, 3.5)
  pen.fill()
  pen.fillStyle = ink(c)
  pen.fillText(text, x, y + .5)
}

function numbers(k, ox, oy) {                              // the number of every sheet that reaches a side, written there. A sheet that reaches no side gets it on the middle lines
  const S = size, { v, key: { base, first } } = shown, put = [], seen = new Set()
  pen.textAlign = 'center'
  pen.textBaseline = 'middle'
  const at = (px, py) => {
    const q = v[Math.min(N - 1, Math.max(0, Math.floor((py - oy) / k))) * N + Math.min(N - 1, Math.max(0, Math.floor((px - ox) / k)))]
    return q >= base ? first + ((q - base) >> 1) : null
  }
  const runs = (flat, fixed) => {
    const r = []
    for (let t = 9; t < S - 9; t++) {
      const n = flat ? at(t, fixed) : at(fixed, t), l = r[r.length - 1]
      if (n === null) continue
      if (l && l.n === n && t - l.b < 9) l.b = t
      else r.push({ n, a: t, b: t })
    }
    return r.filter(q => q.b - q.a > 3)
  }
  const free = (x, y, w, h) => put.every(q => Math.abs(q.x - x) > (q.w + w) / 2 + 1 || Math.abs(q.y - y) > (q.h + h) / 2 + 1)
  const side = (flat, spots, fixed, only) => {
    const here = []                                        // a sheet that comes to one side many times gets its number every 130 px
    for (const { n, a, b } of runs(flat, fixed).sort((p, q) => (q.n === lit) - (p.n === lit))) {
      const m = (a + b) / 2
      if (only && seen.has(n) || here.some(q => q.n === n && Math.abs(q.m - m) < 130)) continue
      const text = String(n), big = n === lit, w = text.length * (big ? 8 : 6.6) + 7, h = big ? 18 : 14
      for (const s of spots) {
        const x = flat ? m : s(w), y = flat ? s(h) : m
        if (!free(x, y, w, h)) continue
        put.push({ x, y, w, h })
        seen.add(n)
        here.push({ n, m })
        chip(x, y, text, lit === null || big ? colour(n) : [150, 143, 130], big)
        break
      }
    }
  }
  side(true, [h => h / 2 + 3, h => h * 1.5 + 6], 9)
  side(true, [h => S - h / 2 - 3, h => S - h * 1.5 - 6], S - 9)
  side(false, [w => w / 2 + 3, w => w * 1.5 + 6], 9)
  side(false, [w => S - w / 2 - 3, w => S - w * 1.5 - 6], S - 9)
  side(true, [() => S / 2], S / 2, true)
  side(false, [() => S / 2], S / 2, true)
}

const near = () => [...(shown.key.spots || []), ...shown.key.faults].map(q => {      // spots that lie on this slice or at most 8 voxels from it
  const j = 'zyx'.indexOf(shown.a), [r, c] = [0, 1, 2].filter(b => b !== j)
  return { q, off: q.at[j] - shown.at, row: q.at[r], col: q.at[c] }
}).filter(q => Math.abs(q.off) <= 8)

function border(v, reach = 2.5) {                          // the uncertain step whose white line runs within REACH pixels of a place, the nearest one. 2.5 is the line as it is drawn
  const { spots: steps, base, first } = shown.key, f = shown.filled
  if (!look.packs || !steps?.length || !f) return
  const r = reach / place().k, far = new Map(), sheets = new Set(), b = Math.ceil(r / 4) + 1, y0 = Math.floor(v.row / 4), x0 = Math.floor(v.col / 4), R = v.row + .5, C = v.col + .5
  const both = (p, q) => Math.min(p, q) * 256 + Math.max(p, q)
  const out = (u, a) => Math.max(a - u, 0, u - a - 4)      // how far a place lies beside the side of a block that begins at A
  for (let y = y0 - b; y <= y0 + b; y++) {
    for (let x = x0 - b; x <= x0 + b; x++) {
      for (const [dy, dx] of [[0, 1], [1, 0]]) {
        if (y < 0 || x < 0 || y + dy > 127 || x + dx > 127) continue
        const p = f[y * 128 + x], q = f[(y + dy) * 128 + x + dx]
        if (p === q) continue
        const d = dx ? Math.max(Math.abs(C - 4 * x - 4), out(R, 4 * y)) : Math.max(Math.abs(R - 4 * y - 4), out(C, 4 * x)), k = both(p, q)
        if (d <= r && !(far.get(k) <= d)) far.set(k, d)
      }
    }
  }
  const own = steps.filter(q => q.packs[0] !== q.packs[1] && far.has(both(...q.packs)))
  if (!own.length) return
  for (let y = Math.max(0, v.row - 16); y < Math.min(N, v.row + 17); y += 2) {      // two packs may touch at several steps: the one whose sheets lie here
    for (let x = Math.max(0, v.col - 16); x < Math.min(N, v.col + 17); x += 2) {
      const q = shown.v[y * N + x]
      if (q >= base) sheets.add(first + ((q - base) >> 1))
    }
  }
  const lies = q => q.lines.filter(n => sheets.has(n)).length
  return own.filter(lies).sort((a, c) => far.get(both(...a.packs)) - far.get(both(...c.packs)) || lies(c) - lies(a))[0]
}

function ring(x, y, r) {
  for (const [w, c] of [[5, 'rgba(0,0,0,.75)'], [2.2, '#fff']]) {
    pen.lineWidth = w
    pen.strokeStyle = c
    pen.beginPath()
    pen.arc(x, y, r, 0, 7)
    pen.stroke()
  }
}

function draw() {
  if (!shown || !size) return
  const S = size, { k, ox, oy } = place(), s = drawing(shown)
  pen.setTransform(dpr, 0, 0, dpr, 0, 0)
  pen.fillStyle = '#000'
  pen.fillRect(0, 0, S, S)
  pen.imageSmoothingEnabled = k * dpr < 12
  pen.imageSmoothingQuality = 'high'
  pen.drawImage(sheet, Math.max(0, -ox / k), Math.max(0, -oy / k), S / k, S / k, 0, 0, S, S)
  pen.save()
  pen.translate(ox, oy)
  pen.scale(k, k)
  pen.lineCap = pen.lineJoin = 'round'
  if (look.edges) {
    pen.lineWidth = 1 / k
    pen.strokeStyle = 'rgba(0,0,0,.8)'
    pen.stroke(s.edges)
  }
  if (look.packs) {
    for (const [w, c] of [[5, 'rgba(0,0,0,.7)'], [2.4, '#fff']]) {
      pen.lineWidth = w / k
      pen.strokeStyle = c
      pen.stroke(s.borders)
    }
  }
  pen.restore()
  if (look.middles) {
    let step = 1
    while (step * k < 5) step *= 2
    const d = s.dots, r = Math.min(3, 1.3 + .12 * k), light = lit === null ? null : lit - s.key.first
    for (const now of light === null ? [null] : [false, true]) {
      pen.fillStyle = now === false ? 'rgba(255,255,255,.35)' : '#fff'
      const f = now ? r * 1.5 : r
      for (let j = 0; j < d.length; j += 4) {
        if (d[j + 2] % step || now !== null && (d[j + 3] === light) !== now) continue
        const x = ox + d[j] * k, y = oy + d[j + 1] * k
        if (x > -3 && y > -3 && x < S + 3 && y < S + 3) pen.fillRect(x - f / 2, y - f / 2, f, f)
      }
    }
  }
  for (const q of near()) ring(ox + (q.col + .5) * k, oy + (q.row + .5) * k, q.q === spot ? 15 : 8)
  if (point && !spot) ring(ox + (point.col + .5) * k, oy + (point.row + .5) * k, 5)
  numbers(k, ox, oy)
  const mm = k / shown.key.um * 1000, long = [2, 1, .5, .2, .1, .05].find(l => l * mm < S * .24) ?? .05
  pen.fillStyle = 'rgba(20,18,15,.86)'
  pen.fillRect(S / 2 - long * mm / 2 - 8, S - 64, long * mm + 16, 25)
  pen.fillStyle = '#ece6da'
  pen.fillRect(S / 2 - long * mm / 2, S - 45, long * mm, 2)
  pen.font = '11px -apple-system, "Segoe UI", Roboto, sans-serif'
  pen.fillText(`${long} mm`, S / 2, S - 54)
}

/* the small cube, cut open at the slice */
async function mini() {
  const c = $('mini'), w = c.clientWidth, h = c.clientHeight, s = shown, faces = await facesOf(s.cube).catch(() => null)
  if (s !== shown || !faces || !w) return
  c.width = w * dpr
  c.height = h * dpr
  const q = c.getContext('2d'), side = (w - 6) / 3 ** .5
  q.scale(dpr, dpr)
  q.imageSmoothingQuality = 'high'
  const P = (z, y, x) => [3 + (x - y + N) / N * side * 3 ** .5 / 2, 3 + ((x + y) / 2 + z) / N * side]
  const line = (style, wide, ...p) => {
    q.strokeStyle = style
    q.lineWidth = wide
    q.beginPath()
    p.forEach((v, j) => q[j ? 'lineTo' : 'moveTo'](...v))
    q.stroke()
  }
  const face = (nr, own, wide, from, high, O, U, V, dark) => {              // a picture laid onto the face with the corners O, U, V
    q.save()
    q.transform(U[0] - O[0], U[1] - O[1], V[0] - O[0], V[1] - O[1], ...O)
    if (own) q.drawImage(sheet, 0, from, wide, high, 0, 0, 1, 1)
    else q.drawImage(faces, nr * 256, from / 2, wide / 2, high / 2, 0, 0, 1, 1)
    q.fillStyle = `rgba(0,0,0,${dark})`
    q.fillRect(0, 0, 1, 1)
    q.restore()
  }
  const z = s.a === 'z' ? s.at : 0, y = s.a === 'y' ? s.at : N, x = s.a === 'x' ? s.at : N
  line('rgba(165,157,142,.6)', 1, P(0, N, 0), P(0, 0, 0), P(0, 0, N), P(0, N, N), P(0, N, 0), P(N, N, 0), P(N, N, N), P(N, 0, N), P(0, 0, N))
  line('rgba(165,157,142,.6)', 1, P(0, N, N), P(N, N, N))
  face(0, s.a === 'z', x, 0, y, P(z, 0, 0), P(z, 0, x), P(z, y, 0), 0)
  face(1, s.a === 'y', x, z, N - z, P(z, y, 0), P(z, y, x), P(N, y, 0), s.a === 'y' ? 0 : .16)
  face(2, s.a === 'x', y, z, N - z, P(z, 0, x), P(z, y, x), P(N, 0, x), s.a === 'x' ? 0 : .36)
  const rim = { z: [P(z, 0, 0), P(z, 0, N), P(z, N, N), P(z, N, 0), P(z, 0, 0)], y: [P(0, y, 0), P(0, y, N), P(N, y, N), P(N, y, 0), P(0, y, 0)], x: [P(0, 0, x), P(0, N, x), P(N, N, x), P(N, 0, x), P(0, 0, x)] }
  line('#fff', 1.6, ...rim[s.a])
}

/* what the page says */

const cost = q => q.price >= .62 ? '0.62 or more' : q.price
const doubt = q => {                                       // an uncertain step in words
  const other = q.way > 0 ? 'one sheet more' : q.way < 0 ? 'one sheet less' : 'one sheet more or less', [a, b] = q.packs
  if (a === b) return `No border, pack ${a} on both sides: the other count, ${other}, costs too much there, or the fibres and the weight of the papyrus speak against it.`
  return `O${other.slice(1)} may lie here${q.why.length ? `, because ${q.why.map(w => BECAUSE[w] ?? w).join(' and ')}` : ''}. Pack ${a} on one side, pack ${b} on the other.`
}
const words = r => {
  if (r.n !== null) return `Sheet ${r.n}`
  if (r.mask) return `Left out: ${Object.keys(shown.key.left).concat(Object.keys(WHY)).filter((b, j, l) => r.mask & b && l.indexOf(b) === j).map(b => WHY[b] ?? shown.key.left[b].why).join(', ')}`
  return 'Air'
}
function tell(p, finger) {                                 // P: voxel under the pointer or null
  const box = $('where'), tip = $('tip'), r = p && read(shown, p.row, p.col)
  tip.hidden = !p || p.x === undefined
  if (!tip.hidden) {
    tip.textContent = r.n === null ? (r.mask ? 'left out' : 'air') : r.n
    tip.className = r.n === null ? 'out' : ''
    tip.style.background = r.n === null ? '' : css(colour(r.n))
    tip.style.color = r.n === null ? '' : ink(colour(r.n))
    const up = finger ? 74 : 34, x = Math.min(size - tip.offsetWidth - 4, Math.max(4, p.x + (finger ? -tip.offsetWidth / 2 : 13))), y = p.y - up > 2 ? p.y - up : p.y + 26
    tip.style.transform = `translate(${x}px, ${y}px)`
  }
  box.textContent = ''
  if (!r) {
    const hint = lit === null ? (matchMedia('(hover: hover)').matches ? 'Point at a sheet for its number, click it to follow it.' : 'Touch a sheet for its number.') : `Sheet ${lit} stays lit in every slice, click it again to let it go.`
    box.append(make('span', hint, 'hint'))
    return
  }
  const fixed = point && p.x === undefined, level = shown.key.level ? ` at level ${shown.key.level}` : ''
  const at = fixed && spot ? spot.at.map((v, j) => v + shown.key.origin[j]) : r.at, put = (text, name) => box.append(make('span', text, name))
  box.append(make('b', !(fixed && spot) ? words(r) : spot.lines ? `Step ${spot.lines.join(' | ')}` : 'Known fault'))
  put(`z ${at[0]}  y ${at[1]}  x ${at[2]}${level}`)
  if (!fixed && r.grey !== undefined) put(`grey ${r.grey}`)
  if (fixed && spot?.lines) put(`price ${cost(spot)}`)
  else if (!(fixed && spot) && r.n !== null && r.pack) put(`pack ${r.pack}`)
  if (!fixed) return
  for (const [name, text] of [['Copy place', at.join(' ')], ['Copy link', new URL(hash(), location.href).href]]) {
    const b = make('button', name)
    b.type = 'button'
    b.onclick = () => navigator.clipboard.writeText(text).then(() => { b.textContent = 'Copied' })
    box.append(b)
  }
  const beside = !spot && border(p, 7)
  if (beside) {
    const b = make('button', `Step ${beside.lines.join(' | ')} beside it`)
    b.type = 'button'
    b.onclick = () => go(beside)
    box.append(b)
  }
  const twin = spot?.lines && shown.key.spots.find(q => q !== spot && String(q.at) === String(spot.at))
  if (twin) {
    const b = make('button', `Step ${twin.lines.join(' | ')} at the same place`)
    b.type = 'button'
    b.onclick = () => go(twin)
    box.append(b)
  }
  const { sides } = shown.key
  if (spot) put(spot.what ?? doubt(spot), 'hint long')
  else if (r.n !== null && sides) {
    const looks = sides.inner?.includes(r.n) ? 'look to the core' : sides.outer?.includes(r.n) ? 'look outward' : ''
    put(looks ? `The round strips, the side with the writing, ${looks}.` : 'Which side carries the writing is not clear on this sheet.', 'hint long')
  }
}

function facts(c, key) {
  $('name').textContent = c.scroll
  $('file').textContent = c.name
  $('rank').textContent = `cube ${cubes.indexOf(c) + 1} of ${cubes.length}`
  $('mm').textContent = `${(N * c.um / 1000).toFixed(1)} mm`
  const row = (b, t) => {
    const l = make('li')
    if (b !== null) l.append(make('b', b), ' ')
    l.append(t)
    return l
  }
  const from = key && key.origin, list = [row(c.sheets, 'sheets'), row(Math.round(100 * c.share), 'of 100 of the papyrus has a number'), row(c.packs, c.packs === 1 ? 'pack' : 'packs'), row(c.um, `um a voxel${c.level ? `, level ${c.level} of the scan` : ''}`)]
  if (key) list.push(row(null, ['z', 'y', 'x'].map((a, j) => `${a} ${from[j]}-${from[j] + N - 1}`).join(', ')))
  if (key?.rises.startsWith('outward')) list.push(row(null, 'the numbers rise outward'))
  list.push(row(null, `drawn at random from ${c.hard ? 'hard' : 'all'} places`))
  $('facts').replaceChildren(...list)
  const box = $('spots'), spots = key?.spots || [], faults = key?.faults || []
  box.hidden = !spots.length && !faults.length
  if (box.hidden) return
  const ol = make('ol')
  for (const q of [...faults, ...spots]) {
    const l = make('li'), b = make('button')
    b.type = 'button'
    const [z, y, x] = q.at.map((v, j) => v + from[j])
    b.append(make('b', q.what ? 'Seen' : q.lines.join(' | ')), ` z ${z} y ${y} x ${x} `, make('span', q.what ?? `price ${cost(q)}${q.packs[0] === q.packs[1] ? ', no border' : ''}`))
    if (q.lines) b.append(make('small', doubt(q)))
    b.onclick = () => go(q)
    q.button = b
    l.append(b)
    ol.append(l)
  }
  const cuts = spots.filter(q => q.packs[0] !== q.packs[1]).length, rest = spots.length - cuts
  const both = [cuts && `${cuts} uncertain ${cuts === 1 ? 'step' : 'steps'}`, rest && `${rest} near the limit`, faults.length && `${faults.length} known ${faults.length === 1 ? 'fault' : 'faults'}`].filter(Boolean).join(', ')
  box.replaceChildren(make('h3', both), make('p', spots.length ? 'From one pack to the next the count may be one off, a small price means less sure. For anybody who corrects a count: a click goes to the slice nearest to the weakest spot.' : 'A click goes to the slice nearest to it.'), ol)
}

/* moving */

const clamp = () => {
  const h = N / view.zoom / 2
  view.y = Math.min(N - h, Math.max(h, view.y))
  view.x = Math.min(N - h, Math.max(h, view.x))
  $('view').classList.toggle('near', view.zoom > 1)
}
function closer(f, px = size / 2, py = size / 2) {         // keeps the voxel under the pointer where it is
  const { k, ox, oy } = place(), x = (px - ox) / k, y = (py - oy) / k
  view.zoom = Math.min(16, Math.max(1, view.zoom * f))
  const now = size / N * view.zoom
  view.x = x - (px - size / 2) / now
  view.y = y - (py - size / 2) / now
  clamp()
  soon()
}

let want = 0
async function show() {
  if (!window.DecompressionStream) {
    $('wait').textContent = 'this browser is too old to read the numbers'
    $('wait').hidden = false
    return
  }
  const mine = ++want, c = cube, a = axis, i = nr, p = slice(c, a, i), wait = $('wait')
  $('at').max = PLACES[a].length - 1
  $('at').value = i
  $('at').setAttribute('aria-valuetext', `${a} ${PLACES[a][i]} of 512`)
  $('which').textContent = `${a} ${PLACES[a][i]}`
  let s = p.value
  if (!s) {
    const say = text => {
      wait.textContent = text
      wait.hidden = false
    }
    const slow = setTimeout(say, 160, 'loading')
    try {
      s = await p
    } catch {
      if (mine === want) say('this slice did not load, try once more')
      return
    } finally {
      clearTimeout(slow)
    }
    if (mine !== want) return
  }
  wait.hidden = true
  shown = s
  paint()
  draw()
  mini()
  tell(point && shown.at === point.at && shown.a === point.a ? point : null)
  address()
  ahead(c, a, i)
}

let lane = 0
async function ahead(c, a, i) {                            // the neighbours first, the whole row only when somebody moves
  const mine = ++lane, list = PLACES[a].map((_, j) => j).sort((p, q) => Math.abs(p - i) - Math.abs(q - i)).slice(1, used && !navigator.connection?.saveData ? 99 : 3)
  const next = async () => { while (list.length && mine === lane) await slice(c, a, list.shift()).catch(() => 0) }
  await Promise.all([next(), next(), next(), next()])
}

let later = 0
function hash() {                                          // the address of what is on the screen
  const [d, a] = OTHERS[axis], p = point && point.a === axis && point.at === PLACES[axis][nr] ? `/${d}${point.row}/${a}${point.col}` : ''
  return `#${cube.name}/${axis}${PLACES[axis][nr]}${p}`
}
function address() {
  clearTimeout(later)
  later = setTimeout(() => history.replaceState(null, '', hash()), 250)
}

function step(d) {
  used = true
  nr = Math.min(PLACES[axis].length - 1, Math.max(0, nr + d))
  show()
}
function turn(a, at = PLACES[axis][nr]) {
  axis = a
  nr = PLACES[a].reduce((b, v, j) => Math.abs(v - at) < Math.abs(PLACES[a][b] - at) ? j : b, 0)
  for (const b of document.querySelectorAll('[data-axis]')) b.setAttribute('aria-pressed', b.dataset.axis === a)
}
function go(q) {
  used = true
  if (spot) spot.button.className = ''
  spot = q
  q.button.className = 'on'
  q.button.closest('ol').scrollTop = q.button.parentNode.offsetTop - 30
  turn('z', q.at[0])
  Object.assign(view, { zoom: Math.max(4, view.zoom), y: q.at[1], x: q.at[2] })
  point = { a: 'z', at: PLACES.z[nr], row: q.at[1], col: q.at[2] }
  clamp()
  show()
}
function open(c, a = 'z', at = 264, p = null) {
  if (c !== cube) {
    cube = c
    lit = spot = null
    Object.assign(view, { zoom: 1, y: N / 2, x: N / 2 })
    facts(c)
    about(c).then(key => cube === c && facts(c, key)).catch(() => 0)
    for (const l of document.querySelectorAll('#grid a')) l.classList.toggle('on', l.dataset.name === c.name)
  }
  turn(a, at)
  point = p && { a, at: PLACES[a][nr], ...p }
  if (p) Object.assign(view, { zoom: Math.max(3, view.zoom), y: p.row, x: p.col })
  clamp()
  show()
}
function fromAddress() {
  const [name, a, ...rest] = decodeURIComponent(location.hash.slice(1)).split('/'), c = byName.get(name)
  if (!c) return false
  const [, ax = 'z', at = 264] = /^([zyx])(\d{1,3})$/.exec(a ?? '') ?? [], side = Object.fromEntries(rest.map(t => [t[0], +t.slice(1)])), [d, w] = OTHERS[ax]
  const p = side[d] >= 0 && side[d] < N && side[w] >= 0 && side[w] < N ? { row: side[d], col: side[w] } : null
  open(c, ax, +at, p)
  return true
}

/* hands on it */

const stage = $('view'), down = new Map()
let far = 0, spread = 0
const voxel = (x, y) => {
  const { k, ox, oy } = place(), row = Math.floor((y - oy) / k), col = Math.floor((x - ox) / k)
  return row >= 0 && col >= 0 && row < N && col < N ? { row, col, x, y } : null
}
stage.addEventListener('pointerdown', e => {
  stop()
  down.set(e.pointerId, [e.offsetX, e.offsetY])
  far = down.size > 1 ? 99 : 0
  spread = 0
  if (shown && down.size === 1) tell(voxel(e.offsetX, e.offsetY), e.pointerType !== 'mouse')
})
stage.addEventListener('pointermove', e => {
  if (!shown) return
  const was = down.get(e.pointerId), now = [e.offsetX, e.offsetY]
  if (!was) {
    const v = voxel(...now)
    stage.style.cursor = v && border(v) ? 'pointer' : ''
    return tell(v, false)
  }
  if (down.size === 2) {
    down.set(e.pointerId, now)
    const [a, b] = [...down.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1])
    if (spread) closer(d / spread, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    spread = d
    return
  }
  far += Math.hypot(now[0] - was[0], now[1] - was[1])
  down.set(e.pointerId, now)
  if (far > 5) stage.setPointerCapture(e.pointerId)
  if (view.zoom > 1 && far > 5) {
    const { k } = place()
    view.x -= (now[0] - was[0]) / k
    view.y -= (now[1] - was[1]) / k
    clamp()
    soon()
    tell(null)
  } else tell(voxel(...now), e.pointerType !== 'mouse')
})
const lift = e => {
  const was = down.get(e.pointerId)
  down.delete(e.pointerId)
  spread = 0
  if (!was || !shown || e.type === 'pointercancel' || far > 5) return e.pointerType === 'mouse' ? 0 : tell(null)
  const v = voxel(...was), { k, ox, oy } = place()
  if (!v) return
  const hits = near().map(q => [q.q, Math.hypot(ox + (q.col + .5) * k - v.x, oy + (q.row + .5) * k - v.y)]).filter(q => q[1] < 14).sort((a, c) => a[1] - c[1]).map(q => q[0])
  if (hits.length) return go(hits[(hits.indexOf(spot) + 1) % hits.length])      // rings may lie on one another: the next click takes the next one
  const step = e.pointerType === 'mouse' && border(v)      // a finger is too broad for that, it gets a button beside the sheet
  if (step) return go(step)
  const r = read(shown, v.row, v.col)
  if (spot) spot.button.className = ''
  spot = null
  lit = r.n === null || r.n === lit ? null : r.n
  point = { a: axis, at: shown.at, row: v.row, col: v.col }
  paint()
  draw()
  mini()
  tell(point)
  address()
}
stage.addEventListener('pointerup', lift)
stage.addEventListener('pointercancel', lift)
stage.addEventListener('pointerleave', e => { if (!down.size && e.pointerType === 'mouse' && shown) tell(point && point.a === axis && point.at === shown.at ? point : null) })
stage.addEventListener('dblclick', e => closer(e.shiftKey ? .5 : 2, e.offsetX, e.offsetY))
stage.addEventListener('wheel', e => {
  if (!e.ctrlKey && !e.metaKey) return
  e.preventDefault()
  closer(Math.exp(-e.deltaY * .01), e.offsetX, e.offsetY)
}, { passive: false })
let pinch = 1
stage.addEventListener('gesturestart', e => {
  e.preventDefault()
  pinch = 1
})
stage.addEventListener('gesturechange', e => {
  e.preventDefault()
  if (down.size < 2) closer(e.scale / pinch, e.offsetX || size / 2, e.offsetY || size / 2)
  pinch = e.scale
})

function stop() {
  playing = 0
  $('play').textContent = '\u25B6\uFE0E'
}
async function play() {
  if (playing) return stop()
  const mine = playing = Date.now()
  used = true
  $('play').textContent = '\u275A\u275A'
  while (playing === mine) {
    const i = (nr + 1) % PLACES[axis].length
    try { await slice(cube, axis, i) } catch { return stop() }
    if (playing !== mine) return
    nr = i
    show()
    await new Promise(r => setTimeout(r, 170))
  }
}
$('play').onclick = play
$('at').oninput = e => {
  stop()
  used = true
  nr = +e.target.value
  show()
}
for (const b of document.querySelectorAll('[data-axis]')) {
  b.onclick = () => {
    stop()
    used = true
    Object.assign(view, { zoom: 1, y: N / 2, x: N / 2 })
    clamp()
    turn(b.dataset.axis, 256)
    show()
  }
}
$('strength').oninput = e => {
  look.strength = e.target.value / 100
  if (!shown) return
  paint()
  soon()
  mini()
}
$('strength').onpointerup = e => e.target.blur()             // so that the arrow keys go through the cube again
for (const k of ['middles', 'edges', 'left', 'packs']) {
  $(k).onchange = e => {
    look[k] = e.target.checked
    if (!shown) return
    paint()
    soon()
  }
}
$('closer').onclick = () => closer(1.6)
$('wider').onclick = () => closer(1 / 1.6)
const beside = d => {
  stop()
  const l = [...document.querySelectorAll('#grid li:not([hidden]) a')].map(q => q.dataset.name), j = l.indexOf(cube.name)
  if (l.length) location.hash = l[(j + d + l.length) % l.length]
}
$('before').onclick = () => beside(-1)
$('after').onclick = () => beside(1)
addEventListener('keydown', e => {
  const t = e.target
  if (e.metaKey || e.ctrlKey || e.altKey || t.tagName === 'SELECT' || t.tagName === 'INPUT' && t.type === 'range') return
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    stop()
    step(e.key === 'ArrowLeft' ? -1 : 1)
  } else if (e.key === ' ' && t.tagName !== 'BUTTON' && t.tagName !== 'INPUT') play()
  else if (e.key === '+' || e.key === '=') closer(1.6)
  else if (e.key === '-') closer(1 / 1.6)
  else return
  e.preventDefault()
})

/* all cubes */

const sight = new IntersectionObserver(list => {            // a small picture is fetched when it comes near the window
  for (const { isIntersecting, target } of list) {
    if (!isIntersecting) continue
    target.src = target.dataset.src
    sight.unobserve(target)
  }
}, { rootMargin: '240px' })
const grid = $('grid'), cards = cubes.map(c => {
  const l = make('li'), a = make('a'), im = make('img')
  a.href = `#${c.name}`
  a.dataset.name = c.name
  a.title = c.name
  Object.assign(im, { width: 231, height: 266, alt: '' })
  im.dataset.src = `cubes/${c.name}/cube.webp?${c.v}`
  sight.observe(im)
  a.append(im, make('b', c.scroll), `${c.sheets} sheets, ${Math.round(100 * c.share)} of 100`, make('br'), `${c.packs} ${c.packs === 1 ? 'pack' : 'packs'}, ${c.um} um`)
  a.onclick = () => scrollTo({ top: 0 })
  l.append(a)
  return { c, l }
})
for (const s of [...new Set(cubes.map(c => c.scroll))].sort()) $('scroll').append(Object.assign(make('option', `${s} (${cubes.filter(c => c.scroll === s).length})`), { value: s }))
function sort() {
  const by = $('sort').value, k = by.replace('-', ''), sign = by.endsWith('-') ? -1 : 1, scroll = $('scroll').value
  cards.sort((p, q) => sign * (p.c[k] > q.c[k] ? 1 : p.c[k] < q.c[k] ? -1 : 0) || (p.c.name > q.c.name ? 1 : -1))
  for (const { c, l } of cards) l.hidden = scroll && c.scroll !== scroll || $('hard').checked && !c.hard
  grid.replaceChildren(...cards.map(q => q.l))
  const n = cards.filter(q => !q.l.hidden).length
  $('many').textContent = n === cards.length ? '' : `${n} of ${cards.length}`
}
for (const k of ['scroll', 'sort', 'hard']) $(k).onchange = sort
sort()

new ResizeObserver(() => {
  size = $('stage').clientWidth
  dpr = Math.min(3, devicePixelRatio || 1)
  stage.width = stage.height = Math.round(size * dpr)
  draw()
  if (shown) mini()
}).observe($('stage'))
addEventListener('hashchange', fromAddress)
if (!fromAddress()) {
  const [name, a] = document.documentElement.dataset.start.split('/')
  open(byName.get(name) ?? cubes[0], a?.[0], +(a ?? 'z264').slice(1))
}

window.page = {                                            // the way in for the checks: the same files and the same reading as under the pointer
  ask: async (name, a, at, points) => {
    const s = await slice(byName.get(name), a, PLACES[a].indexOf(at))
    return points.map(([row, col]) => read(s, row, col))
  },
  free: (row, col) => near().every(q => Math.hypot(q.row - row, q.col - col) * place().k > 17),
  now: () => shown && `${shown.cube.name} ${shown.a}${shown.at}`,
  on: (row, col) => {                                      // where a voxel stands on the screen
    const { k, ox, oy } = place(), b = stage.getBoundingClientRect()
    return [b.left + ox + (col + .5) * k, b.top + oy + (row + .5) * k]
  },
  border: (row, col, reach) => {
    const q = border({ row, col }, reach)
    return q ? shown.key.faults.length + shown.key.spots.indexOf(q) : -1
  }
}
