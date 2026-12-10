// Templat video vertikal (promo & Shorts) untuk template Readyku. Dibangun dari window.CFG.
(function () {
  const C = window.CFG;
  const h1 = C.hookEnd || 3.4;
  hook(C.hook, h1);
  if (C.intro) {   // logo + nama + chip (promo)
    const [a, b] = C.intro.t; sfx(a + 0.05, 'whoosh');
    K(el('light'), [[a, { o: 0 }], [a + 0.6, { o: 1 }], [b - 0.3, {}], [b, { o: 0 }]]);
    const lg = el('', LOGO, 'left:430px;top:330px'); K(lg, [[a + 0.1, { o: 0, s: 0.3, r: -20 }], [a + 0.6, { o: 1, s: 1, r: 0 }, 'back'], [b - 0.3, {}], [b, { o: 0, s: 0.8 }]]); sfx(a + 0.15, 'pop');
    words(el('c h1', C.intro.nama, 'top:610px'), a + 0.5, b, 0.14, false);
    show(el('c h3', C.intro.sub, 'top:850px;color:#d4eaf2'), a + 1.0, b);
    C.intro.chips.forEach((t, i) => chipAt(t, a + 1.6 + i * 0.5, b, 990 + i * 120));
  }
  (C.scenes || []).forEach(sc => {
    const [a, b] = sc.t;
    if (sc.cap) words(el('c h2', sc.cap, 'top:' + (sc.capTop || 150) + 'px'), a + 0.1, b, 0.11);
    let card = null;
    if (sc.win) { card = (sc.win.cols ? makeGrid : makeWin)(sc.win, a + (sc.win.delay || 0.3), sc.win.end || b, sc.win.enter ? { enter: sc.win.enter } : {}); sfx(a + (sc.win.delay || 0.3), 'swish'); }
    if (sc.win2) { const c2 = makeWin(sc.win2, sc.win2.at, b); sfx(sc.win2.at, 'swish'); if (sc.win2.taps) tapCursor(c2, sc.win2.taps); }
    if (sc.badge) badge(sc.badge.label, sc.badge.value, sc.badge.at, b, sc.badge.css, sc.badge.from);
    if (sc.badge2) badge(sc.badge2.label, sc.badge2.value, sc.badge2.at, b, sc.badge2.css, sc.badge2.from);
    (sc.chips || []).forEach(([t, at, top, left]) => chipAt(t, at, b, top, left));
    if (sc.wa) {   // gelembung pesan WA (teks dari template)
      const d = el('wa', sc.wa.text, sc.wa.css); K(d, [[sc.wa.at, { o: 0, y: 80, s: 0.9 }], [sc.wa.at + 0.45, { o: 1, y: 0, s: 1 }, 'back'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(sc.wa.at, 'notif');
    }
    if (card && (sc.taps || sc.win.taps)) tapCursor(card, sc.taps || sc.win.taps);
    (sc.sfx || []).forEach(([t, k]) => sfx(t, k));
  });
  if (C.feat) {
    const [a, b] = C.feat.t; sfx(a + 0.05, 'whoosh'); words(el('c h2', C.feat.judul, 'top:170px'), a + 0.1, b, 0.14, false);
    C.feat.items.forEach((f, i) => {
      const d = el('fchip', '<i></i>' + f, `left:${i % 2 ? 550 : 80}px;width:450px;top:${420 + Math.floor(i / 2) * 160}px;font-size:37px;height:124px`);
      const t = a + 0.6 + i * 0.4; K(d, [[t, { o: 0, s: 0.5 }], [t + 0.35, { o: 1, s: 1 }, 'back'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(t, 'pop');
    });
  }
  if (C.benefit) benefit(C.benefit);
  ending(C.endAt, C.dur, C.nama, C.slogan, C.cta);
  const g = document.querySelector('#stage .grid'); E.fns.push(t => { g.style.transform = `translate(${(t * 9) % 60}px,${(t * 14) % 60}px)`; });   // latar bergerak pelan: tidak ada frame beku
  E.dur = C.dur; E.siap = true; seek(0);
})();
