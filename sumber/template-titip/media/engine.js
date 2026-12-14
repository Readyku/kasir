// Mesin timeline sederhana: keyframe per elemen, dirender per frame lewat seek(t). SFX dicatat di E.ev.
const E = { els: [], fns: [], ev: [], dur: 0 };
const EZ = {
  lin: p => p,
  io: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
  out: p => 1 - Math.pow(1 - p, 3),
  in: p => p * p * p,
  back: p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
};
const DEF = { o: 1, x: 0, y: 0, s: 1, r: 0, ry: 0, rx: 0, b: 0, cw: 100 };
// K(el, [[t, {props}, easing], ...]) : props yang tidak disebut mengikuti keyframe sebelumnya.
function K(el, keys) {
  if (typeof el === 'string') el = document.querySelector(el);
  if (!el) throw new Error('elemen tidak ada');
  let prev = Object.assign({}, DEF, { o: 0 });
  const ks = keys.map(([t, p, e]) => { prev = Object.assign({}, prev, p); return { t, p: prev, e: EZ[e || 'io'] }; });
  E.els.push({ el, ks }); E.dur = Math.max(E.dur, ks[ks.length - 1].t);
  return el;
}
function val(ks, t) {
  if (t <= ks[0].t) return ks[0].p;
  for (let i = 1; i < ks.length; i++) {
    if (t <= ks[i].t) {
      const a = ks[i - 1], b = ks[i], p = b.e((t - a.t) / Math.max(1e-6, b.t - a.t)), o = {};
      for (const k in b.p) o[k] = a.p[k] + (b.p[k] - a.p[k]) * p;
      return o;
    }
  }
  return ks[ks.length - 1].p;
}
function seek(t) {
  for (const { el, ks } of E.els) {
    const v = val(ks, t);
    if (v.o <= 0.001) { el.style.visibility = 'hidden'; continue; }
    el.style.visibility = 'inherit'; el.style.opacity = v.o;   // inherit: anak ikut tersembunyi bila induknya tersembunyi
    el.style.transform = `translate(${v.x}px,${v.y}px) perspective(1800px) rotateY(${v.ry}deg) rotateX(${v.rx}deg) rotate(${v.r}deg) scale(${v.s})`;
    el.style.filter = v.b > 0.05 ? `blur(${v.b}px)` : '';
    if (el.dataset.clip !== undefined) el.style.clipPath = `inset(0 ${100 - v.cw}% 0 0)`;
  }
  for (const f of E.fns) f(t);
}
function sfx(t, k) { E.ev.push({ t: +t.toFixed(3), k }); }
// tampil (fade/pop) lalu hilang
function show(el, t0, t1, from = { y: 40 }, how = 'out', fade = 0.35) {
  return K(el, [[t0, Object.assign({ o: 0 }, from)], [t0 + fade, { o: 1, x: 0, y: 0, s: 1, r: 0, ry: 0, b: 0 }, how], [t1 - 0.3, {}], [t1, { o: 0 }]]);
}
// teks muncul per kata. <b>…</b> = pill
function words(el, t0, t1, step = 0.12, sound = true) {
  if (typeof el === 'string') el = document.querySelector(el);
  const html = el.innerHTML, parts = [];
  const tmp = document.createElement('div'); tmp.innerHTML = html; el.innerHTML = '';
  tmp.childNodes.forEach(n => {
    if (n.nodeType === 3) n.textContent.split(/(\s+)/).forEach(w => { if (!w) return; if (/^\s+$/.test(w)) el.append(' '); else { const s = document.createElement('span'); s.className = 'w'; s.textContent = w; el.append(s); parts.push(s); } });
    else if (n.nodeName === 'BR') el.append(document.createElement('br'));
    else { const s = n.cloneNode(true); s.classList.add('w'); el.append(s); parts.push(s); }
  });
  K(el, [[t0 - 0.01, { o: 0 }], [t0, { o: 1 }], [t1 + 0.05, {}], [t1 + 0.06, { o: 0 }]]);   // induk tampil selama kata-katanya tampil
  parts.forEach((s, i) => {
    const a = t0 + i * step, pill = s.classList.contains('pill');
    K(s, [[a, { o: 0, y: 30, s: pill ? 0.6 : 1 }], [a + 0.32, { o: 1, y: 0, s: 1 }, pill ? 'back' : 'out'], [t1 - 0.25, {}], [t1, { o: 0, y: -20 }]]);
    if (sound && pill) sfx(a + 0.05, 'pop');
  });
  return el;
}
// kursor: daftar [t, x, y, klik?]
function cursor(el, path) {
  const ks = [[path[0][0] - 0.3, { o: 0, x: path[0][1], y: path[0][2] }], [path[0][0], { o: 1 }]];
  path.forEach(([t, x, y, klik], i) => {
    if (i) ks.push([t, { x, y, s: 1 }, 'io']);
    if (klik) { ks.push([t + 0.08, { s: 0.82 }, 'out']); ks.push([t + 0.2, { s: 1 }, 'out']); sfx(t + 0.06, 'click'); ripple(t + 0.06, x, y); }
  });
  const last = path[path.length - 1]; ks.push([last[0] + 0.6, {}]); ks.push([last[0] + 0.9, { o: 0 }]);
  ks.sort((a, b) => a[0] - b[0]);
  return K(el, ks);
}
function ripple(t, x, y) {
  const r = document.createElement('div'); r.className = 'ripple'; document.getElementById('stage').append(r);
  K(r, [[t - 0.01, { o: 0, x, y, s: 0.2 }], [t, { o: 0.9 }], [t + 0.45, { o: 0, s: 1.6 }, 'out']]);
}
// ketikan: teks bertambah satu-satu antara t0..t1
function typing(el, text, t0, t1, mask) {
  if (typeof el === 'string') el = document.querySelector(el);
  const n = text.length;
  for (let i = 0; i < n; i++) sfx(t0 + (t1 - t0) * (i / n), 'tick');
  E.fns.push(t => { const k = Math.max(0, Math.min(n, Math.floor((t - t0) / (t1 - t0) * n + (t >= t1 ? 1 : 0)))); const s = text.slice(0, k); el.textContent = mask ? '•'.repeat(s.length) : s; el.classList.toggle('caret', t >= t0 - 0.4 && t < t1 + 0.6); });
}
// angka berjalan
function count(el, from, to, t0, t1, fmt) {
  if (typeof el === 'string') el = document.querySelector(el);
  E.fns.push(t => { const p = Math.max(0, Math.min(1, (t - t0) / (t1 - t0))); el.textContent = fmt(Math.round(from + (to - from) * EZ.out(p))); });
}
window.seek = seek; window.E = E;
