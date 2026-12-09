// Templat Short fitur Kasir Readyku (1080x1920). Dibangun dari window.CFG lalu dianimasikan dengan engine.js.
(function () {
  const C = window.CFG, S = document.getElementById('stage'), $ = s => document.querySelector(s);
  const el = (cls, html, css) => { const d = document.createElement('div'); d.className = 'a ' + (cls || ''); if (html != null) d.innerHTML = html; if (css) d.style.cssText = css; S.append(d); return d; };
  const CAP = '../cap/';
  // ---------- HOOK ----------
  const H = C.hook, h1 = C.hookEnd || 3.4;
  sfx(0.02, 'whoosh');
  if (H.type === 'tanya') {
    words(el('c h1', H.judul, 'top:260px'), 0.1, h1, 0.13);
    (H.items || []).forEach((t, i) => {
      const b = el('bad', `<span class="x">✕</span>${t}<div class="strike a"></div>`, `top:${780 + i * 160}px`); const a = 0.9 + i * 0.6;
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
      const n = el('bub' + (kanan ? ' me' : ''), teks, `top:${560 + i * 150}px`); const a = 0.6 + i * 0.55;
      K(n, [[a, { o: 0, y: 30, s: 0.85 }], [a + 0.3, { o: 1, y: 0, s: 1 }, 'back'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(a, 'pop');
    });
  } else if (H.type === 'angka') {
    const n = el('c big', '0', 'top:560px'); words(el('c h2', H.judul, 'top:220px'), 0.1, h1, 0.12);
    K(n, [[0.4, { o: 0, s: 0.6 }], [0.8, { o: 1, s: 1 }, 'back'], [h1 - 0.3, {}], [h1, { o: 0, s: 1.2 }]]); count(n, 0, H.angka, 0.6, 2.2, H.fmt === 'rp' ? (v => 'Rp' + v.toLocaleString('id-ID')) : (v => String(v)));
    for (let i = 0; i < 6; i++) sfx(0.7 + i * 0.25, 'tick');
    if (H.ket) show(el('c h3', H.ket, 'top:860px;color:#cfe3e0'), 1.2, h1);
  } else if (H.type === 'vs') {
    words(el('c h2', H.judul, 'top:200px'), 0.1, h1, 0.12);
    const L = el('vsc bad2', `<b>${H.kiri[0]}</b>${H.kiri.slice(1).map(x => `<span>${x}</span>`).join('')}`, 'left:70px;top:560px');
    const R = el('vsc good2', `<b>${H.kanan[0]}</b>${H.kanan.slice(1).map(x => `<span>${x}</span>`).join('')}`, 'left:560px;top:560px');
    K(L, [[0.7, { o: 0, x: -100 }], [1.05, { o: 1, x: 0 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(0.7, 'swish');
    K(R, [[1.4, { o: 0, x: 100 }], [1.75, { o: 1, x: 0 }, 'out'], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(1.4, 'swish'); sfx(1.8, 'ding');
  } else if (H.type === 'offline') {
    words(el('c h1', H.judul, 'top:260px'), 0.1, h1, 0.13);
    const w = el('wifi', '<svg viewBox="0 0 24 24" width="300" height="300"><path d="M2 8.5a15 15 0 0 1 20 0M5.5 12a10 10 0 0 1 13 0M9 15.5a5 5 0 0 1 6 0" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round"/><circle cx="12" cy="19" r="1.6" fill="#fff"/><path d="M3 3l18 18" stroke="#e5484d" stroke-width="2.2" stroke-linecap="round"/></svg>', 'left:390px;top:760px');
    K(w, [[0.6, { o: 0, s: 0.5 }], [1.0, { o: 1, s: 1 }, 'back'], [1.6, { r: -4 }], [2.0, { r: 4 }], [2.4, { r: 0 }], [h1 - 0.3, {}], [h1, { o: 0 }]]); sfx(0.65, 'thud');
  }
  // ---------- HP + ADEGAN ----------
  const t0 = h1, last = C.scenes[C.scenes.length - 1].t[1];
  const ph = el('', '<div class="phone"><div class="scr" id="scr"></div></div>', 'left:220px;top:470px'); ph.id = 'ph';
  K(ph, [[t0 - 0.05, { o: 0, y: 500, ry: -24, s: 0.9 }], [t0 + 0.6, { o: 1, y: 0, ry: -8, s: 1 }, 'out'], [t0 + 1.6, { ry: 0 }], [last - 0.4, {}], [last, { o: 0, y: 300 }]]); sfx(t0, 'whoosh');
  const cur = $('#cur');
  const PX = (x, y) => [240 + x * 1.538, 490 + y * 1.538];
  const path = [];
  C.scenes.forEach((sc, i) => {
    const [a, b] = sc.t, img = document.createElement('img'); img.src = CAP + sc.img; img.className = 'a'; $('#scr').append(img);
    const first = i === 0;
    if (sc.scroll) {   // gulir gambar halaman penuh: nilai dalam piksel sumber (lebar 1170)
      const k = 600 / 1170; img.style.height = 'auto';
      K(img, [[a, { o: first ? 1 : 0, x: first ? 0 : 600, y: -sc.scroll[0] * k }], [a + 0.35, { o: 1, x: 0 }, 'out'], [a + (sc.scrollAt || 0.9), { y: -sc.scroll[0] * k }], [b - 0.4, { y: -sc.scroll[1] * k }, 'io'], [b - 0.01, {}], [b, { o: 0 }]]);
    } else K(img, [[a, { o: first ? 1 : 0, x: first ? 0 : 600 }], [a + 0.35, { o: 1, x: 0 }, 'out'], [b - 0.01, {}], [b, { o: 0 }]]);
    if (!first) sfx(a, 'swish');
    const cap = el('c h2', sc.cap, 'top:' + (sc.capTop || 150) + 'px'); words(cap, a + 0.1, b, 0.11);
    if (sc.crop) {
      const c = sc.crop, w = c.w || 960, box = el('crop', '', `left:${(1080 - w) / 2}px;top:${c.top || 1020}px;width:${w}px`);
      const im = document.createElement('img'); im.src = CAP + c.src; box.append(im);
      if (c.x != null) { const sc2 = w / c.cw; box.style.height = (c.ch * sc2) + 'px'; im.style.cssText = `position:absolute;width:${(c.sw || 1170) * sc2}px;left:${-c.x * sc2}px;top:${-c.y * sc2}px`; }
      else { im.style.cssText = 'position:static;display:block;width:100%'; }
      K(box, [[c.at, { o: 0, s: 0.7, y: 60 }], [c.at + 0.45, { o: 1, s: 1, y: 0 }, 'back'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(c.at, 'pop');
      if (c.ding) sfx(c.at + 0.3, 'ding');
    }
    if (sc.chip) { const ch = el('', `<span class="chip"><i></i>${sc.chip[0]}</span>`, `left:0;right:0;top:${sc.chip[2] || 1420}px;text-align:center`); K(ch, [[sc.chip[1], { o: 0, s: 0.6 }], [sc.chip[1] + 0.35, { o: 1, s: 1 }, 'back'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(sc.chip[1], 'pop'); }
    if (sc.notif) { const n = el('notifc', `<div class="ic" style="background:${sc.notif[2] || '#12263A'}"></div><div><b>${sc.notif[0]}</b><span>${sc.notif[1]}</span></div>`, 'top:345px'); K(n, [[sc.notif[3], { o: 0, y: -160 }], [sc.notif[3] + 0.35, { o: 1, y: 0 }, 'out'], [b - 0.3, {}], [b, { o: 0, y: -160 }]]); sfx(sc.notif[3] + 0.05, 'notif'); }
    (sc.taps || []).forEach(([t, x, y]) => path.push([t, ...PX(x, y), 1]));
    (sc.sfx || []).forEach(([t, k]) => sfx(t, k));
  });
  if (path.length) { path.sort((p, q) => p[0] - q[0]); const segs = [[]]; path.forEach((p, i) => { if (i && p[0] - path[i - 1][0] > 2.5) segs.push([]); segs[segs.length - 1].push(p); });
    segs.forEach((s, i) => { const e = i ? cur.cloneNode(true) : cur; if (i) S.append(e); s.unshift([s[0][0] - 0.7, s[0][1] + 80, s[0][2] + 120, 0]); cursor(e, s); }); }
  // ---------- MANFAAT ----------
  const B = C.benefit, [b0, b1] = B.t;
  sfx(b0, 'whoosh'); words(el('c h2', B.judul, 'top:300px'), b0 + 0.1, b1, 0.12);
  B.chips.forEach((t, i) => { const d = el('fchip', '<i></i>' + t, `left:110px;width:860px;top:${620 + i * 140}px`); const a = b0 + 0.7 + i * 0.45; K(d, [[a, { o: 0, x: 120 }], [a + 0.35, { o: 1, x: 0 }, 'out'], [a + 1.2, { s: 1 }], [a + 1.45, { s: 1.03 }], [a + 1.7, { s: 1 }], [b1 - 0.3, {}], [b1, { o: 0 }]]); sfx(a, 'pop'); });
  // ---------- PENUTUP ----------
  const e0 = b1, e1 = C.dur;
  sfx(e0 + 0.02, 'whoosh');
  const lg = el('', '<div class="logo"><svg width="120" height="120" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>', 'left:430px;top:400px');
  K(lg, [[e0 + 0.05, { o: 0, s: 0.3, r: -15 }], [e0 + 0.5, { o: 1, s: 1, r: 0 }, 'back'], [e1, {}]]); sfx(e0 + 0.1, 'pop');
  K(el('c h1', 'Kasir <span style="color:#3fd0b8">Readyku</span>', 'top:680px'), [[e0 + 0.4, { o: 0, y: 40 }], [e0 + 0.8, { o: 1, y: 0 }, 'out'], [e1, {}]]);
  K(el('c h3', C.slogan || 'Aplikasi kasir + pantau toko dari HP', 'top:820px;color:#cfe3e0'), [[e0 + 0.7, { o: 0 }], [e0 + 1.0, { o: 1 }], [e1, {}]]);
  const cta = el('c h2', '<b class="pill">Cek link di bio</b>', 'top:950px'); K(cta, [[e0 + 1.0, { o: 0, s: 0.6 }], [e0 + 1.4, { o: 1, s: 1 }, 'back'], [e0 + 2.2, { s: 1.06 }], [e0 + 2.6, { s: 1 }], [e1, {}]]); sfx(e0 + 1.05, 'ding');
  if (C.demo) K(el('c h3', 'Coba gratis: <b style="color:#F5A524">readyku.github.io/kasir/#demo</b>', 'top:1100px'), [[e0 + 1.5, { o: 0 }], [e0 + 1.9, { o: 1 }], [e1, {}]]);
  // melayang halus
  E.fns.push(t => { const p = document.getElementById('ph'); if (p.style.visibility !== 'hidden') p.style.transform += ` translateY(${(Math.sin(t * 0.9) * 8).toFixed(2)}px)`; });
  E.dur = C.dur; E.siap = true; seek(0);
})();
