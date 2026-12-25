"use strict";
/* Interactive demos. Each <figure data-demo="name"> gets a canvas and controls. */
const C = { k: "#000", w: "#fff", red: "#ff6b6b", yel: "#ffd43b", grn: "#4ade80", cya: "#22b8cf", dim: "#aaa", pan: "#15171c", wall: "#7d3029" };
const SANS = "system-ui,sans-serif", MONO = "ui-monospace,Menlo,Consolas,monospace";
const hex = (v, n = 2) => v.toString(16).toUpperCase().padStart(n, "0");
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

function stage(fig, w, h, label) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; c.style.width = "100%";
  c.setAttribute("role", "img"); c.setAttribute("aria-label", label);
  fig.prepend(c);
  const ctl = document.createElement("div"); ctl.className = "row"; c.after(ctl);
  const x = c.getContext("2d"); x.imageSmoothingEnabled = false;
  const text = (s, px, py, col = C.w, size = 14, align = "left", face = SANS) => { x.fillStyle = col; x.font = `${size}px ${face}`; x.textAlign = align; x.fillText(s, px, py); };
  const mono = (t, px, py, col, size, align) => text(t, px, py, col, size, align, MONO); // code, addresses and changing numbers
  const btn = (t, f, pressed) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; if (pressed !== undefined) b.setAttribute("aria-pressed", pressed); b.onclick = () => f(b); ctl.append(b); return b; };
  const toggle = (t, on, f) => btn(t, b => { on = !on; b.setAttribute("aria-pressed", on); f(on); }, on);
  const choose = (label, opts, f) => { const s = document.createElement("select"); s.setAttribute("aria-label", label); for (const [v, t] of opts) s.add(new Option(t, v)); s.onchange = () => f(s.value); ctl.append(s); return s; };
  const out = () => { const o = document.createElement("output"); ctl.append(o); return o; };
  return { c, x, ctl, text, mono, btn, toggle, choose, out };
}
/* run step() at a fixed rate, only while visible; adds a pause button */
function animate(s, hz, step, draw) {
  let on = !calm, vis = false, acc = 0, last = 0;
  const b = s.btn(on ? "Pause" : "Play", () => { on = !on; b.textContent = on ? "Pause" : "Play"; });
  s.btn("Step", () => { on = false; b.textContent = "Play"; step(); draw(); });
  new IntersectionObserver(e => { vis = e[0].isIntersecting; }).observe(s.c);
  (function f(t) {
    requestAnimationFrame(f);
    const dt = Math.min(t - last, 100) || 0; last = t;
    if (!on || !vis) return;
    acc += dt * hz / 1000; let n = 0;
    while (acc >= 1 && n++ < 20) { acc--; step(); }
    if (n) draw();
  })(0);
  draw();
}
function sprite(x, rows, px, py, z, white = C.w) {
  rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] !== ".") { x.fillStyle = r[i] === "1" ? white : "#000"; x.fillRect(px + i * z, py + j * z, z, z); } });
}
const bytes = h => h.match(/../g).map(v => parseInt(v, 16));
const level = n => bytes(BB.levels[n].map);
function brick(x, px, py, s) {
  x.fillStyle = "#000"; x.fillRect(px, py, s, s); x.fillStyle = C.wall; x.fillRect(px, py, s, s);
  x.fillStyle = "#e8d9d2"; const u = s / 8;
  for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) if ((i + j) % 8 < 3) x.fillRect(px + i * u, py + j * u, u, u);
}
const bubbleRows = r => r.map(l => l.replace(/0/g, "."));

const DEMO = {
  /* ---- 1. the logic map ---- */
  world(fig) {
    const hero = fig.dataset.hero !== undefined, Z = 2.5, S = 8 * Z, s = stage(fig, 32 * S, 24 * S, "Bubbles drifting along the air currents stored in the level map");
    const x = s.x, free = bubbleRows(BB.bubble), full = bubbleRows(BB.trapped);
    let lv = +(fig.dataset.level || 9), map, bs, arrows = !hero, ids = !hero, popped = 0, tick = 0, flashes = [];
    const D = [[0, -1], [1, 0], [0, 1], [-1, 0]], cell = (px, py) => (py >> 3) * 32 + (px >> 3);
    const spawn = id => { const l = Math.random() < .5; return { id, x: l ? 18 + (Math.random() * 60 | 0) : 170 + (Math.random() * 50 | 0), y: 40 + (Math.random() * 130 | 0), at: -1, pop: 0, full: Math.random() < .3 }; };
    const load = n => { lv = n; map = level(n); bs = Array.from({ length: 12 }, (_, i) => spawn(12 - i)); popped = 0; };
    /* a port of $B836: look up current, move, wrap, jostle if the cell is taken, sign the cell */
    function move(b) {
      if (b.at >= 0) map[b.at] &= 0xE0;
      const dir = map[cell(b.x, b.y)] >> 6; b.x += D[dir][0]; b.y += D[dir][1];
      if (b.y <= 0) b.y = 0xB7; else if (b.y >= 0xC0) b.y = 1;
      const c = cell(b.x, b.y);
      if ((map[c] | map[c + 33]) & 31) { let r = Math.random() * 4 | 0; if (r === dir) r ^= 3; b.x += D[r][0]; b.y += D[r][1]; if (b.y >= 0xC0 || b.y < 0) b.y = 0; }
      b.x = Math.max(0x10, Math.min(0xE0, b.x)); b.at = cell(b.x, b.y); map[b.at] = map[b.at] & 0xE0 | b.id;
    }
    /* a port of $B774: pop, then read ids out of the 4x4 cells around it */
    function pop(b) {
      map[b.at] &= 0xE0; flashes.push([b.x, b.y, 12]); popped++;
      for (let j = -1; j < 3; j++) for (let i = -1; i < 3; i++) { const id = map[b.at + j * 32 + i] & 31; if (id) { const o = bs.find(q => q.id === id); if (o && !o.pop) o.pop = 6; } }
      const k = bs.indexOf(b); bs[k] = spawn(b.id);
    }
    const step = () => { tick++; for (const b of bs.slice()) { if (b.pop && --b.pop === 0) pop(b); else move(b); } flashes = flashes.filter(f => --f[2] > 0); };
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, s.c.width, s.c.height);
      for (let j = 0; j < 24; j++) for (let i = 0; i < 32; i++) {
        const v = map[j * 32 + i], px = i * S, py = j * S;
        if (v & 32) brick(x, px, py, S);
        else if (arrows) s.text("↑→↓←"[v >> 6], px + S / 2, py + 15, ["#4b6d8f", "#5f8f4b", "#8f5f8a", "#8f824b"][v >> 6], 14, "center");
      }
      if (ids) for (const b of bs) if (b.at >= 0) { x.fillStyle = C.yel; x.fillRect((b.at & 31) * S, (b.at >> 5) * S, S, S); s.mono(hex(b.id, 1), (b.at & 31) * S + S / 2, (b.at >> 5) * S + 15, "#000", 14, "center"); }
      for (const b of bs) sprite(x, b.full ? full : free, b.x * Z, b.y * Z, Z, b.pop ? C.red : C.w);
      for (const f of flashes) s.text("POP", (f[0] + 8) * Z, (f[1] + 10) * Z, C.yel, 18, "center");
      if (o) o.textContent = `popped ${popped}`;
    };
    let o; load(lv);
    if (!hero) {
      s.choose("Level", [[9, "Level 9"], [1, "Level 1"], [5, "Level 5"], [22, "Level 22"], [57, "Level 57"]], v => { load(+v); draw(); });
      s.toggle("Currents", arrows, v => { arrows = v; draw(); }); s.toggle("Bubble ids", ids, v => { ids = v; draw(); });
    }
    s.c.style.cursor = "pointer";
    s.c.onclick = e => { const r = s.c.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * 256, py = (e.clientY - r.top) / r.height * 192;
      const b = bs.find(b => px >= b.x && px < b.x + 16 && py >= b.y && py < b.y + 16); if (b && !b.pop) { b.pop = 1; } };
    if (!hero) s.btn("Pop one", () => { const b = bs[Math.random() * 12 | 0]; if (!b.pop) b.pop = 1; });
    animate(s, 25, step, draw); if (!hero) o = s.out();
  },

  /* ---- 2. beam ---- */
  beam(fig) {
    const Z = 2, OX = 70, H = 312, s = stage(fig, 700, H * Z, "Replay of one TV frame: the beam sweeps down while sprites are drawn away from it");
    const x = s.x, F = BB.beam; let k = 0, t = 0;
    const Y = l => (l + 64) * Z;                       // screen line -> canvas
    const est = a => a >= 184 ? a - 256 : a;           // counter wraps at 256
    const step = () => { t += 224; if (t > 69888) { t = 0; k = (k + 1) % F.length; } };
    const draw = () => {
      const f = F[k], line = t / 224 - 64;
      x.fillStyle = "#1b1d24"; x.fillRect(0, 0, 700, H * Z);
      x.fillStyle = "#000"; x.fillRect(OX, Y(0), 512 * .75, 192 * Z);
      const v = f.v.filter(e => e[0] <= t).pop();
      const w = v && t < f.e ? v : null, a = w ? est(w[1]) : null;
      if (w) { x.fillStyle = "rgba(255,216,74,.22)"; x.fillRect(0, Y(a), 520, 30 * Z); }
      const done = new Set(f.v.filter(e => e[3] && e[4] <= t).map(e => e[2])), n = new Set(f.v.map(e => e[2])).size;
      for (let i = 0; i < Math.max(n, 6); i++) {
        const [px, py] = f.p[i], busy = w && w[2] === i && w[3] && t < w[4];
        x.save(); x.translate(OX + px * 1.5, Y(py)); sprite(x, (i < 2 ? BB.player : BB.enemy)[0], 0, 0, 2, busy ? C.red : done.has(i) ? C.grn : C.dim); x.restore();
      }
      x.fillStyle = C.cya; x.fillRect(0, Y(line), 520, 2);
      s.text("TV beam", 4, Math.max(12, Y(line) - 4), C.cya, 13);
      const L = 532; s.mono(`frame ${f.f}`, L, 24, C.w); s.mono(`real line ${Math.floor(line)}`, L, 52, C.cya);
      s.mono(`estimate  ${a === null ? "idle" : a}`, L, 74, C.yel); if (a !== null) s.mono(`error ${a - Math.round(line)}`, L, 96, C.dim);
      s.text("waiting", L, 140, C.dim); s.text("being drawn", L, 162, C.red); s.text("finished", L, 184, C.grn); s.text("no-draw zone", L, 206, C.yel);
      f.v.filter(e => e[0] <= t).slice(-9).forEach((e, i) => s.mono(`#${e[2]} ${e[3] ? "draw" : "skip"} @${est(e[1])}`, L, 250 + i * 20, e[3] ? C.grn : C.yel, 13));
    };
    const i = F.findIndex(f => f.v.some(e => !e[3])); if (i >= 0) k = i;
    s.btn("Next frame", () => { k = (k + 1) % F.length; t = 0; draw(); });
    animate(s, 60, step, draw);
  },

  /* ---- 3. walk cycle ---- */
  walk(fig) {
    const s = stage(fig, 700, 300, "A walking character whose animation frame is chosen by the low bits of its X position");
    const x = s.x, sets = { player: [BB.player, BB.playerL], enemy: [BB.enemy, BB.enemyL] }; let who = "player", px = 0, d = 1;
    const step = () => { px += 2 * d; if (px >= 150 || px <= 0) d = -d; };
    const draw = () => {
      const im = sets[who][d > 0 ? 0 : 1], q = px >> 1 & 3;
      x.fillStyle = "#000"; x.fillRect(0, 0, 700, 300);
      for (let i = 0; i <= 22; i++) { x.fillStyle = "#2b2b36"; x.fillRect(i * 32, 0, 1, 104); }
      sprite(x, im[q], (px & ~7) * 4, 32, 4); 
      s.mono(`x = ${px}   byte column ${px >> 3}   x AND 6 = ${q * 2}  →  image ${q}`, 12, 20, C.yel);
      for (let i = 0; i < 4; i++) {
        const ox = 12 + i * 172; x.fillStyle = i === q ? "#4a4420" : C.pan; x.fillRect(ox, 124, 160, 166);
        for (let c = 1; c < (i ? 3 : 2); c++) { x.fillStyle = "#44444f"; x.fillRect(ox + 8 + c * 48, 130, 1, 100); }
        sprite(x, im[i], ox + 8, 132, 6); s.text(`${i}: shifted ${i * 2} px`, ox + 8, 254, i === q ? C.yel : C.w, 13); s.text(i ? "3 bytes wide, 96 B" : "2 bytes wide, 64 B", ox + 8, 274, C.dim, 12);
      }
    };
    s.choose("Character", [["player", "Player"], ["enemy", "Enemy"]], v => { who = v; draw(); });
    animate(s, 10, step, draw);
  },

  /* ---- 4. frame split ---- */
  split(fig) {
    const s = stage(fig, 700, 330, "Bars showing the measured cost of sprite and bubble interrupts against the length of a TV frame"), x = s.x, T = 69888; let both = false;
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, 700, 330);
      const base = 280, h = 215, y = v => v / T * h, isr = BB.isr.slice(0, 24), bw = 660 / (both ? 12 : 24);
      for (let i = 0; i < (both ? 12 : 24); i++) {
        const X = 20 + i * bw;
        if (!both) { const [, k, t] = isr[i]; x.fillStyle = k === 1 ? C.red : C.cya; x.fillRect(X, base - y(t), bw - 3, y(t)); x.fillStyle = "#3c3c48"; x.fillRect(X, base - h, bw - 3, h - y(t)); }
        else { const a = isr[i * 2][2], b = isr[i * 2 + 1][2]; x.fillStyle = C.cya; x.fillRect(X, base - y(a), bw - 3, y(a)); x.fillStyle = C.red; x.fillRect(X, base - y(a) - y(b), bw - 3, y(b)); }
      }
      x.fillStyle = C.yel; x.fillRect(12, base - h, 676, 2); s.text("one TV frame = 69,888 T-states", 14, both ? 18 : base - h - 8, C.yel, 13);
      s.text("■ sprites and AI", 20, 312, C.red, 13); s.text("■ bubbles", 180, 312, C.cya, 13); s.text(both ? "Both in one frame: over budget, every time" : "■ left for game rules", 290, 312, both ? C.yel : C.dim, 13);
    };
    const a = s.btn("As shipped: alternate", () => { both = false; a.setAttribute("aria-pressed", true); b.setAttribute("aria-pressed", false); draw(); }, true);
    const b = s.btn("What if: both every frame", () => { both = true; b.setAttribute("aria-pressed", true); a.setAttribute("aria-pressed", false); draw(); }, false);
    draw();
  },

  /* ---- 5. self-modifying blitter ---- */
  patch(fig) {
    const s = stage(fig, 700, 250, "The same drawing loop with one byte changed, drawing transparently or opaquely"), x = s.x; let or = true;
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, 700, 250);
      const code = [["1A", "LD A,(DE)", "fetch item byte"], [or ? "B6" : "00", or ? "OR (HL)" : "NOP", or ? "merge with screen" : "do nothing"], ["77", "LD (HL),A", "write to screen"], ["2C", "INC L", "next column"]];
      code.forEach((r, i) => { const Y = 60 + i * 34; if (i === 1) { x.fillStyle = "#4a2320"; x.fillRect(12, Y - 22, 420, 32); } s.mono("A306 A307 A308 A309".split(" ")[i], 20, Y, C.dim); s.mono(r[0], 74, Y, i === 1 ? C.red : C.w); s.mono(r[1], 112, Y, C.w); s.text("; " + r[2], 236, Y, "#aaa"); });
      s.text(or ? "Used for shots and other moving effects" : "Used to refresh an item every pass", 20, 220, C.dim, 13);
      const Z = 8, ox = 500, oy = 40, bub = BB.bubble;
      for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { const bg = (i + j) % 8 < 3, g = bub[j][i] === "1"; x.fillStyle = (or ? bg || g : g) ? "#f3ece8" : C.wall; x.fillRect(ox + i * Z, oy + j * Z, Z, Z); }
      s.text(or ? "transparent" : "opaque", 564, 200, C.yel, 14, "center");
    };
    s.btn("Patch $A307", () => { or = !or; draw(); }); draw();
  },

  /* ---- 6. level unpacker ---- */
  unpack(fig) {
    const S = 14, s = stage(fig, 32 * S + 200, 24 * S, "A level being unpacked one bit at a time and mirrored"), x = s.x;
    let n, raw, i, W, mir; const load = v => { n = v; raw = bytes(BB.levels[v].raw); mir = BB.levels[v].mirrored; W = mir ? 14 : 28; i = 0; };
    const bit = k => raw[k >> 3] >> (7 - (k & 7)) & 1, total = () => 22 * W;
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, s.c.width, s.c.height);
      for (let j = 0; j < 24; j++) for (const c of [0, 1, 30, 31]) brick(x, c * S, j * S, S);
      for (let k = 0; k < i; k++) if (bit(k)) { const X = 2 + k % W, Y = 1 + (k / W | 0); brick(x, X * S, Y * S, S); if (mir) brick(x, (31 - X) * S, Y * S, S); }
      if (i < total()) { const X = 2 + i % W, Y = 1 + (i / W | 0); x.fillStyle = C.yel; x.fillRect(X * S, Y * S, S, S); if (mir) { x.fillStyle = C.cya; x.fillRect((31 - X) * S, Y * S, S, S); } }
      const L = 32 * S + 14, p = i >> 3; s.text(`level ${n}`, L, 22, C.w); s.text(mir ? "mirrored" : "full width", L, 42, C.cya); s.text(`${raw.length} bytes`, L, 62, C.yel);
      const b0 = Math.floor(p / 5) - 5;
      for (let r = 0; r < 12; r++) for (let c = 0; c < 5; c++) { const q = (Math.max(0, b0) + r) * 5 + c; if (q < raw.length) s.mono(hex(raw[q]), L + c * 34, 96 + r * 18, q === p ? C.yel : q < p ? C.grn : C.dim, 13); }
      if (p < raw.length) for (let b = 0; b < 8; b++) s.mono(String(raw[p] >> (7 - b) & 1), L + b * 18, 324, b === (i & 7) ? C.yel : C.dim, 15);
    };
    const step = () => { if (i < total()) i += 1; };
    load(9); s.choose("Level", [[9, "Level 9"], [1, "Level 1"], [5, "Level 5"], [22, "Level 22"], [57, "Level 57"]], v => { load(+v); draw(); });
    s.btn("Restart", () => { i = 0; draw(); }); s.btn("Finish", () => { i = total(); draw(); });
    animate(s, 60, step, draw);
  },

  /* ---- 7. water ---- */
  water(fig) {
    const S = 20, s = stage(fig, 640, 480, "A stream of water, made only of coloured cells, flowing down a level and carrying the player"), x = s.x;
    let map = level(9), h, dir, end, wait = 0;
    const start = c => { while (c < 736 && map[c] & 32) c += 32; h = Array(7).fill(c); dir = Math.random() < .5 ? 1 : -1; end = false; wait = 0; };
    const solid = c => map[c] & 32;
    /* a port of $A190: down if possible, else sideways, else turn round */
    const step = () => {
      if (wait) { if (--wait === 0) start(3 * 32 + 3 + (Math.random() * 26 | 0)); return; }
      let c = h[0]; if (end) { h.pop(); h.unshift(-1); if (h.every(v => v < 0)) wait = 15; return; }
      if (!solid(c + 32)) c += 32; else if (!solid(c + dir)) c += dir; else { dir = -dir; return; }
      if (c >= 768) { end = true; c = -1; } h.pop(); h.unshift(c);
    };
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, 640, 480);
      for (let c = 0; c < 768; c++) if (solid(c)) brick(x, (c & 31) * S, (c >> 5) * S, S);
      x.fillStyle = C.cya; for (const c of h) if (c >= 0) x.fillRect((c & 31) * S, (c >> 5) * S, S, S);
      const p = h[1]; if (p >= 32) sprite(x, (dir > 0 ? BB.player : BB.playerL)[0], (p & 31) * S - 10, (p >> 5) * S - 20, 2.5);
    };
    start(3 * 32 + 8); s.c.style.cursor = "pointer";
    s.c.onclick = e => { const r = s.c.getBoundingClientRect(); const cx = Math.max(2, Math.min(29, (e.clientX - r.left) / r.width * 32 | 0)); start(((e.clientY - r.top) / r.height * 24 | 0) * 32 + cx); draw(); };
    s.choose("Level", [[9, "Level 9"], [1, "Level 1"], [5, "Level 5"], [57, "Level 57"]], v => { map = level(+v); start(3 * 32 + 8); draw(); });
    animate(s, 14, step, draw);
  },

  /* ---- 8. zig-zag ---- */
  zigzag(fig) {
    const s = stage(fig, 700, 330, "Order in which a three byte wide image is copied: left to right against zig-zag"), x = s.x, CW = 80, RH = 30; let i = 0;
    const N = 24, order = z => Array.from({ length: N }, (_, k) => { const r = k / 3 | 0, c = k % 3; return [z && r & 1 ? 2 - c : c, r]; });
    const A = order(false), Bz = order(true);
    const cost = (z, k) => { let t = 0; for (let j = 0; j < k; j++) { t += 14; if (j % 3 < 2) t += 8; else t += 8 + (z ? 0 : 16); } return t; };
    const pane = (ox, O, z) => {
      s.text(z ? "Zig-zag (used by the game)" : "Always left to right", ox, 24, z ? C.grn : C.w);
      for (let r = 0; r < 8; r++) for (let c = 0; c < 3; c++) { x.strokeStyle = "#3c3c48"; x.strokeRect(ox + c * CW, 40 + r * RH, CW, RH); }
      for (let k = 0; k <= Math.min(i, N - 1); k++) { const [c, r] = O[k]; x.fillStyle = k === i ? C.yel : z ? "#1f5c3a" : "#4a4a58"; x.fillRect(ox + c * CW + 2, 42 + r * RH, CW - 4, RH - 4); }
      x.strokeStyle = z ? C.grn : C.red; x.lineWidth = 2; x.beginPath(); O.slice(0, Math.min(i + 1, N)).forEach(([c, r], k) => x[k ? "lineTo" : "moveTo"](ox + (c + .5) * CW, 55 + r * RH)); x.stroke(); x.lineWidth = 1;
      s.mono(`${cost(z, Math.min(i + 1, N))} T-states`, ox, 312, z ? C.grn : C.w);
    };
    const draw = () => { x.fillStyle = "#000"; x.fillRect(0, 0, 700, 330); pane(30, A, false); pane(400, Bz, true); };
    animate(s, 5, () => { i = (i + 1) % (N + 8); }, draw);
  },

  /* ---- 9. ROM clipping ---- */
  clip(fig) {
    const s = stage(fig, 700, 444, "A sprite moving through the row address table; rows off the screen are aimed at ROM"), x = s.x; let y = 0;
    const row = r => r < 2 ? 0x01FF : r < 24 ? 0x4000 + (r >> 3) * 0x800 + (r & 7) * 32 : (r - 24) * 32;
    const step = () => { y = (y + 1) % 216; };
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, 700, 444); const RH = 15, top = 8;
      for (let r = 0; r < 27; r++) { const rom = r < 2 || r >= 24, hit = r >= (y >> 3) && r <= (y + 15 >> 3); x.fillStyle = rom ? "#3a1f22" : "#15151b"; x.fillRect(10, top + r * RH, 300, RH - 1); if (hit) { x.fillStyle = C.yel; x.fillRect(312, top + r * RH, 5, RH - 1); }
        s.mono(`row ${String(r).padStart(2)}  →  $${hex(row(r), 4)}  ${rom ? "ROM: write ignored" : "screen"}`, 326, top + r * RH + 12, hit ? C.yel : rom ? C.red : C.dim, 13); }
      const im = BB.enemy[0], Z = 15 / 8;
      im.forEach((l, j) => { const r = y + j >> 3, rom = r < 2 || r >= 24; for (let i = 0; i < 16; i++) if (l[i] !== ".") { x.fillStyle = rom ? (l[i] === "1" ? "#8c3b3b" : "#301012") : l[i] === "1" ? C.w : "#000"; x.fillRect(140 + i * Z, top + (y + j) * Z, Z, Z); } });
      s.text("The drawing code never tests Y. Red pixels are drawn, but go nowhere.", 10, 434, C.dim, 13);
    };
    animate(s, 25, step, draw);
  },

  /* ---- 10. jump table ---- */
  jump(fig) {
    const s = stage(fig, 700, 330, "A jump driven by a 32 entry table of vertical steps"), x = s.x, J = BB.jump; let i = 0;
    const ys = [0]; J.forEach(v => ys.push(ys[ys.length - 1] + v));
    const draw = () => {
      x.fillStyle = "#000"; x.fillRect(0, 0, 700, 330); const g = 200, Z = 3;
      x.fillStyle = C.wall; x.fillRect(0, g, 700, 6);
      for (let k = 0; k <= 32; k++) { x.fillStyle = "#4b6d8f"; x.fillRect(30 + k * 18 + 24, g - 24 + ys[k] * Z, 4, 4); }
      sprite(x, BB.player[i & 3], 30 + i * 18 - (i & 3) * 2 * Z + 0, g - 48 + ys[i] * Z, Z);
      J.forEach((v, k) => { const X = 34 + k * 20; x.fillStyle = k === i ? C.yel : v < 0 ? C.grn : C.red; const h = Math.abs(v) * 8; x.fillRect(X, v < 0 ? 260 - h : 260, 16, h || 1); s.mono(String(v), X + 8, 322, k === i ? C.yel : C.dim, 11, "center"); });
    };
    animate(s, 18, () => { i = (i + 1) % 33; }, draw);
  }
};
document.querySelectorAll("figure[data-demo]").forEach(f => DEMO[f.dataset.demo](f));
