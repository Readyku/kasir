// Bantuan untuk video template Readyku: jendela tangkapan layar (geser/zoom + sorotan), kartu angka, hook, manfaat, penutup.
const CROPS = '/home/claude/titip/assets/crops/' + (window.LANG || 'ID') + '/';
const S_ = () => document.getElementById('stage');
function el(cls, html, css, parent) {
  const d = document.createElement('div'); d.className = 'a ' + (cls || ''); if (html != null) d.innerHTML = html; if (css) d.style.cssText = css;
  (parent || S_()).append(d); return d;
}
const fmtRp = v => 'Rp' + Math.round(v).toLocaleString(window.LANG === 'EN' ? 'en-US' : 'id-ID');
// w: {src, sw, sh, vx, vy, vw, vh, dw, top, left, title, pan:[[t,x,y,z]], hl:[{at,x0,y0,x1,y1,end,t}], taps:[[t,sx,sy]]}
function makeWin(w, a, b, opt = {}) {
  const k = w.dw / w.vw, dh = w.vh * k, W = w.dw + 8;
  const left = w.left != null ? w.left : (S_().offsetWidth - W) / 2;
  const card = el('win', `<div class="bar"><i></i><i></i><i></i><span>${w.title || ''}</span></div><div class="vp" style="width:${w.dw}px;height:${dh}px"><div class="ly" style="width:${w.sw * k}px;height:${w.sh * k}px"><img src="${CROPS + w.src}.png" style="width:${w.sw * k}px"></div></div>`,
    `left:${left}px;top:${w.top}px`);
  const ly = card.querySelector('.ly');
  const ent = opt.enter || { o: 0, y: 90, s: 0.92, rx: 10 };
  K(card, [[a, ent], [a + 0.5, { o: 1, x: 0, y: 0, s: 1, rx: 0 }, 'out'], [b - 0.3, {}], [b, { o: 0, y: -40, s: 0.97 }]]);
  const pan = (w.pan && w.pan.length) ? w.pan : [[a, w.vx, w.vy, 1]];
  const keys = [[a - 0.01, { o: 1, x: -pan[0][1] * k * pan[0][3], y: -pan[0][2] * k * pan[0][3], s: pan[0][3] }]];
  pan.forEach(([t, x, y, z]) => keys.push([t, { o: 1, x: -x * k * z, y: -y * k * z, s: z }, 'io']));
  keys.push([b + 0.01, {}]); keys.sort((p, q) => p[0] - q[0]);
  K(ly, keys); const lks = E.els[E.els.length - 1].ks;
  (w.hl || []).forEach(h => {
    const d = el('hl' + (h.t ? ' t' : ''), '', `left:${h.x0 * k - 6}px;top:${h.y0 * k - 6}px;width:${(h.x1 - h.x0) * k + 12}px;height:${(h.y1 - h.y0) * k + 12}px`, ly);
    const e = h.end || b;
    K(d, [[h.at, { o: 0, s: 1.25 }], [h.at + 0.35, { o: 1, s: 1 }, 'out'], [e - 0.25, {}], [e, { o: 0 }]]); sfx(h.at + 0.05, h.snd || 'pop');
  });
  (w.sign || []).forEach(g => {   // tanda tangan digambar di sel
    const d = el('', `<svg width="${(g.x1 - g.x0) * k}" height="${(g.y1 - g.y0) * k}" viewBox="0 0 300 80" preserveAspectRatio="none"><path d="M8 58 C 30 10, 48 12, 52 50 S 80 70, 95 30 S 120 8, 128 52 C 134 72, 150 40, 170 36 S 205 60, 230 30 S 270 22, 292 40" fill="none" stroke="#1f3fbf" stroke-width="5" stroke-linecap="round"/></svg>`, `left:${g.x0 * k}px;top:${g.y0 * k}px`, ly);
    d.dataset.clip = ''; K(d, [[g.at, { o: 1, cw: 0 }], [g.at + 0.9, { cw: 100 }, 'io'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(g.at + 0.05, 'swish');
  });
  // posisi layar untuk titik sumber pada waktu t (dipakai kursor)
  card._pt = (t, sx, sy) => {
    const v = val(lks, t);
    return [left + 4 + v.x + sx * k * v.s, w.top + 4 + 44 + v.y + sy * k * v.s];
  };
  E.fns.push(t => { if (card.style.visibility !== 'hidden' && t > a + 0.5 && t < b - 0.3) card.style.transform += ` translateY(${(Math.sin(t * 1.1 + a) * 6).toFixed(2)}px)`; });
  return card;
}
function badge(label, value, a, b, css, countFrom) {
  const d = el('badge', `<small>${label}</small><b>${typeof value === 'number' ? fmtRp(value) : value}</b>`, css);
  K(d, [[a, { o: 0, s: 0.6, y: 40 }], [a + 0.45, { o: 1, s: 1, y: 0 }, 'back'], [b - 0.3, {}], [b, { o: 0, s: 0.9 }]]); sfx(a + 0.05, 'pop');
  if (typeof value === 'number' && countFrom != null) { count(d.querySelector('b'), countFrom, value, a + 0.2, a + 1.3, fmtRp); for (let i = 0; i < 5; i++) sfx(a + 0.25 + i * 0.2, 'tick'); sfx(a + 1.35, 'ding'); }
  return d;
}
function chipAt(text, a, b, top, left) {
  const d = el('', `<span class="chip"><i></i>${text}</span>`, left != null ? `left:${left}px;top:${top}px` : `left:0;right:0;top:${top}px;text-align:center`);
  K(d, [[a, { o: 0, s: 0.6 }], [a + 0.35, { o: 1, s: 1 }, 'back'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(a, 'pop'); return d;
}
function tapCursor(card, taps) {
  if (!taps || !taps.length) return;
  const c = el('cursor', '<svg viewBox="0 0 24 24"><path d="M4 2l15 9.5-6.6 1.2 3.9 7.6-3 1.5-3.9-7.6L4 18.6z" fill="#fff" stroke="#12263A" stroke-width="1.4" stroke-linejoin="round"/></svg>', 'left:0;top:0');
  c.innerHTML = c.innerHTML.replace('<svg', '<svg width="70" height="70"');
  const path = taps.map(([t, sx, sy, klik]) => [t, ...card._pt(t, sx, sy), klik == null ? 1 : klik]);
  path.unshift([path[0][0] - 0.7, path[0][1] + 90, path[0][2] + 130, 0]);
  cursor(c, path);
}
function hook(H, h1) {
  sfx(0.02, 'whoosh');
  if (H.type === 'tanya') {
    words(el('c h1', H.judul, 'top:250px'), 0.1, h1, 0.13);
    (H.items || []).forEach((t, i) => {
      const b = el('bad', `<span class="x">✕</span>${t}<div class="strike a"></div>`, `top:${780 + i * 160}px`); const a = 0.9 + i * 0.55;
      K(b, [[a, { o: 0, x: -120 }], [a + 0.35, { o: 1, x: 0 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0, x: 80 }]]); sfx(a, 'swish');
      const st = b.querySelector('.strike'); st.dataset.clip = ''; K(st, [[a + 0.5, { o: 1, cw: 0 }], [a + 0.8, { cw: 100 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(a + 0.55, 'thud');
    });
  } else if (H.type === 'notif') {
    words(el('c h1', H.judul, 'top:240px'), 0.1, h1, 0.13);
    H.items.forEach(([judul, isi, warna], i) => {
      const n = el('notifc', `<div class="ic" style="background:${warna || '#12263A'}"></div><div><b>${judul}</b><span>${isi}</span></div>`, `top:${760 + i * 175}px`); const a = 0.8 + i * 0.5;
      K(n, [[a, { o: 0, y: -60, s: 0.9 }], [a + 0.35, { o: 1, y: 0, s: 1 }, 'back'], [h1 - 0.3, {}], [h1, { o: 0, y: -40 }]]); sfx(a, 'notif');
    });
  } else if (H.type === 'chat') {
    words(el('c h2', H.judul, 'top:200px'), 0.1, h1, 0.12);
    H.items.forEach(([teks, kanan], i) => {
      const n = el('bub' + (kanan ? ' me' : ''), teks, `top:${620 + i * 170}px`); const a = 0.6 + i * 0.55;
      K(n, [[a, { o: 0, y: 30, s: 0.85 }], [a + 0.3, { o: 1, y: 0, s: 1 }, 'back'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(a, 'pop');
    });
  } else if (H.type === 'angka') {
    const n = el('c big', '0', 'top:640px'); words(el('c h2', H.judul, 'top:230px'), 0.1, h1, 0.12);
    K(n, [[0.4, { o: 0, s: 0.6 }], [0.8, { o: 1, s: 1 }, 'back'], [h1 - 0.3, {}], [h1, { o: 0, s: 1.2 }]]); count(n, 0, H.angka, 0.6, 2.2, H.fmt === 'rp' ? fmtRp : (v => String(v)));
    for (let i = 0; i < 6; i++) sfx(0.7 + i * 0.25, 'tick');
    if (H.ket) show(el('c h3', H.ket, 'top:880px;color:#f3dcc6'), 1.2, h1);
  } else if (H.type === 'vs') {
    words(el('c h2', H.judul, 'top:200px'), 0.1, h1, 0.12);
    const Lc = el('vsc bad2', `<b>${H.kiri[0]}</b>${H.kiri.slice(1).map(x => `<span>${x}</span>`).join('')}`, 'left:70px;top:600px');
    const Rc = el('vsc good2', `<b>${H.kanan[0]}</b>${H.kanan.slice(1).map(x => `<span>${x}</span>`).join('')}`, 'left:560px;top:600px');
    K(Lc, [[0.7, { o: 0, x: -100 }], [1.05, { o: 1, x: 0 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(0.7, 'swish');
    K(Rc, [[1.4, { o: 0, x: 100 }], [1.75, { o: 1, x: 0 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(1.4, 'swish'); sfx(1.8, 'ding');
  } else if (H.type === 'kalender') {
    words(el('c h1', H.judul, 'top:250px'), 0.1, h1, 0.13);
    const cal = el('', `<div style="width:420px;border-radius:40px;overflow:hidden;background:#fff;color:#12263A;text-align:center;box-shadow:0 40px 90px rgba(0,0,0,.5)"><div style="background:#e5484d;color:#fff;font-size:54px;font-weight:800;padding:18px">${H.bulan}</div><div style="font-size:230px;font-weight:800;line-height:1.1">${H.tgl}</div><div style="font-size:40px;font-weight:700;padding-bottom:24px;color:#5F6478">${H.ket}</div></div>`, 'left:330px;top:720px');
    K(cal, [[0.6, { o: 0, s: 0.5, r: -10 }], [1.0, { o: 1, s: 1, r: 0 }, 'back'], [1.7, { r: -3 }], [2.1, { r: 3 }], [2.5, { r: 0 }], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(0.65, 'thud');
  }
}
function benefit(B) {
  const [b0, b1] = B.t;
  sfx(b0, 'whoosh'); words(el('c h2', B.judul, 'top:300px'), b0 + 0.1, b1, 0.12);
  B.chips.forEach((t, i) => { const d = el('fchip', '<i></i>' + t, `left:110px;width:860px;top:${640 + i * 140}px`); const a = b0 + 0.7 + i * 0.45; K(d, [[a, { o: 0, x: 120 }], [a + 0.35, { o: 1, x: 0 }, 'out'], [a + 1.2, { s: 1 }], [a + 1.45, { s: 1.03 }], [a + 1.7, { s: 1 }], [b1 - 0.3, {}], [b1, { o: 0 }]]); sfx(a, 'pop'); });
}
const LOGO = '<div class="logo"><svg width="120" height="120" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>';
function ending(e0, e1, nama, slogan, cta) {
  sfx(e0 + 0.02, 'whoosh');
  const lg = el('', LOGO, 'left:430px;top:380px');
  K(lg, [[e0 + 0.05, { o: 0, s: 0.3, r: -15 }], [e0 + 0.5, { o: 1, s: 1, r: 0 }, 'back'], [e1, {}]]); sfx(e0 + 0.1, 'pop');
  K(el('c h1', nama, 'top:660px'), [[e0 + 0.4, { o: 0, y: 40 }], [e0 + 0.8, { o: 1, y: 0 }, 'out'], [e1, {}]]);
  K(el('c h3', slogan, 'top:900px;color:#f3dcc6'), [[e0 + 0.7, { o: 0 }], [e0 + 1.0, { o: 1 }], [e1, {}]]);
  const c = el('c h2', `<b class="pill">${cta}</b>`, 'top:1030px'); K(c, [[e0 + 1.0, { o: 0, s: 0.6 }], [e0 + 1.4, { o: 1, s: 1 }, 'back'], [e0 + 2.2, { s: 1.06 }], [e0 + 2.6, { s: 1 }], [e1, {}]]); sfx(e0 + 1.05, 'ding');
  K(el('c h3', 'readyku.id · Ready to use templates', 'top:1190px;color:#ecd2bb;font-size:34px'), [[e0 + 1.4, { o: 0 }], [e0 + 1.8, { o: 1 }], [e1, {}]]);
  E.fns.push(t => { if (t > e0 + 0.6) lg.style.transform += ` translateY(${(Math.sin(t * 2) * 6).toFixed(2)}px)`; });
}
// Jendela "beku panel": gabungan potongan kolom/baris (bisa dari beberapa crop) supaya nama + angka penting tampil besar berdampingan.
// w: {cols:[[x0,x1,src?]], rows:[[y0,y1]], src, dw, top, gap, title, hl:[{at,x0,y0,x1,y1,src?,t,end}], sign:[{at,x0,y0,x1,y1}]}
function makeGrid(w, a, b, opt = {}) {
  const gap = w.gap != null ? w.gap : 12, cs = w.cols, rs = w.rows;
  const tw = cs.reduce((s, c) => s + c[1] - c[0], 0), th = rs.reduce((s, r) => s + r[1] - r[0], 0);
  const k = (w.dw - gap * (cs.length - 1)) / tw, dh = th * k + gap * (rs.length - 1), W = w.dw + 8;
  const left = w.left != null ? w.left : (S_().offsetWidth - W) / 2;
  const card = el('win', `<div class="bar"><i></i><i></i><i></i><span>${w.title || ''}</span></div><div class="vp" style="width:${w.dw}px;height:${dh}px;background:#c9cfe8"></div>`, `left:${left}px;top:${w.top}px`);
  const vp = card.querySelector('.vp'), cells = [];
  let oy = 0;
  rs.forEach(([y0, y1]) => {
    let ox = 0;
    cs.forEach(([x0, x1, src]) => {
      const s = src || w.src, sw = window.DIMS[s][0];
      const c = document.createElement('div');
      c.style.cssText = `position:absolute;left:${ox}px;top:${oy}px;width:${(x1 - x0) * k}px;height:${(y1 - y0) * k}px;overflow:hidden;background:#fff`;
      c.innerHTML = `<img src="${CROPS + s}.png" style="position:absolute;left:${-x0 * k}px;top:${-y0 * k}px;width:${sw * k}px;max-width:none">`;
      vp.append(c); cells.push({ c, x0, x1, y0, y1, s }); ox += (x1 - x0) * k + gap;
    });
    oy += (y1 - y0) * k + gap;
  });
  const ent = opt.enter || { o: 0, y: 90, s: 0.92, rx: 10 };
  K(card, [[a, ent], [a + 0.5, { o: 1, x: 0, y: 0, s: 1, rx: 0 }, 'out'], [b - 0.3, {}], [b, { o: 0, y: -40, s: 0.97 }]]);
  const parts = (h, f) => cells.forEach(C => {
    if (h.src && h.src !== C.s) return;
    const X0 = Math.max(h.x0, C.x0), X1 = Math.min(h.x1, C.x1), Y0 = Math.max(h.y0, C.y0), Y1 = Math.min(h.y1, C.y1);
    if (X1 > X0 && Y1 > Y0) f(C, X0, X1, Y0, Y1);
  });
  (w.hl || []).forEach(h => {
    const e = h.end || b;
    parts(h, (C, X0, X1, Y0, Y1) => {
      const d = el('hl g' + (h.t ? ' t' : ''), '', `left:${(X0 - C.x0) * k}px;top:${(Y0 - C.y0) * k}px;width:${(X1 - X0) * k}px;height:${(Y1 - Y0) * k}px`, C.c);
      K(d, [[h.at, { o: 0, s: 1.25 }], [h.at + 0.35, { o: 1, s: 1 }, 'out'], [e - 0.25, {}], [e, { o: 0 }]]);
    });
    sfx(h.at + 0.05, h.snd || 'pop');
  });
  (w.sign || []).forEach(g => parts(g, (C, X0, X1, Y0, Y1) => {
    const d = el('', `<svg width="${(X1 - X0) * k}" height="${(Y1 - Y0) * k}" viewBox="0 0 300 80" preserveAspectRatio="none"><path d="M8 58 C 30 10, 48 12, 52 50 S 80 70, 95 30 S 120 8, 128 52 C 134 72, 150 40, 170 36 S 205 60, 230 30 S 270 22, 292 40" fill="none" stroke="#1f3fbf" stroke-width="5" stroke-linecap="round"/></svg>`, `left:${(X0 - C.x0) * k}px;top:${(Y0 - C.y0) * k}px`, C.c);
    d.dataset.clip = ''; K(d, [[g.at, { o: 1, cw: 0 }], [g.at + 0.9, { cw: 100 }, 'io'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(g.at + 0.05, 'swish');
  }));
  E.fns.push(t => { if (card.style.visibility !== 'hidden' && t > a + 0.5 && t < b - 0.3) card.style.transform += ` translateY(${(Math.sin(t * 1.1 + a) * 6).toFixed(2)}px)`; });
  return card;
}
