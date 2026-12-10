// Templat video tutorial 16:9 (1920x1080) untuk template Readyku. Dibangun dari window.CFG. Tanpa narasi: teks langkah di kiri, tangkapan layar di kanan.
(function () {
  const C = window.CFG, N = C.steps.length;
  // pembuka
  const [i0, i1] = C.intro.t; sfx(0.02, 'whoosh');
  const lg = el('', LOGO, 'left:850px;top:170px');
  K(lg, [[0.1, { o: 0, s: 0.3, r: -20 }], [0.6, { o: 1, s: 1, r: 0 }, 'back'], [i1 - 0.3, {}], [i1, { o: 0, s: 0.8 }]]); sfx(0.15, 'pop');
  words(el('c h1', C.intro.judul, 'top:440px'), 0.5, i1, 0.12, false);
  show(el('c h3', C.intro.sub, 'top:660px;color:#dfe3fb'), 1.1, i1);
  chipAt(C.intro.chips.join('  ·  '), 1.6, i1, 790);
  // bilah kemajuan
  const bars = [];
  for (let i = 0; i < N; i++) bars.push(el('pbar', '', `left:${80 + i * (560 / N)}px;top:1000px;width:${560 / N - 8}px`));
  bars.forEach(bb => K(bb, [[C.steps[0].t[0], { o: 0 }], [C.steps[0].t[0] + 0.4, { o: 1 }], [C.steps[N - 1].t[1] - 0.3, {}], [C.steps[N - 1].t[1], { o: 0 }]]));
  E.fns.push(t => bars.forEach((bb, i) => { const [a, b] = C.steps[i].t; bb.className = 'a pbar' + (t >= b ? ' done' : t >= a ? ' now' : ''); }));
  C.steps.forEach((s, idx) => {
    const [a, b] = s.t; sfx(a + 0.02, 'whoosh');
    show(el('tag', `LANGKAH ${idx + 1} / ${N}`, 'left:80px;top:130px'), a + 0.1, b, { x: -40 });
    words(el('tt2', s.judul, 'left:80px;top:200px;width:580px'), a + 0.25, b, 0.1);
    const box = el('', '', 'left:80px;top:' + (s.top || 400) + 'px;width:580px');
    K(box, [[a + 0.5, { o: 0 }], [a + 0.51, { o: 1 }], [b, {}], [b + 0.01, { o: 0 }]]);
    s.poin.forEach((p, i) => {
      const d = document.createElement('div'); d.className = 'poin'; d.innerHTML = `<i></i><span>${p}</span>`; d.style.visibility = 'hidden'; box.append(d);
      const t0 = a + 0.9 + i * (s.gapPoin || 0.7);
      K(d, [[t0, { o: 0, x: -40 }], [t0 + 0.35, { o: 1, x: 0 }, 'out'], [b - 0.3, {}], [b, { o: 0 }]]); sfx(t0, 'pop');
    });
    (s.panels || []).forEach(p => {
      const [pa, pb] = p.t;
      if (p.win) {
        const card = (p.win.cols ? makeGrid : makeWin)(p.win, pa, pb); sfx(pa, 'swish');
        if (p.win.taps) tapCursor(card, p.win.taps);
      }
      if (p.cards) {
        p.cards.forEach((c, i) => {
          const d = el('tcard', `<b style="color:${c.w || '#283593'}">${c.judul}</b><span>${c.isi}</span>`, `left:${p.left || 760}px;top:${(p.top || 170) + i * (p.step || 200)}px;width:${p.width || 1040}px`);
          const t0 = pa + 0.2 + i * 0.5;
          K(d, [[t0, { o: 0, x: 80 }], [t0 + 0.4, { o: 1, x: 0 }, 'out'], [pb - 0.3, {}], [pb, { o: 0, y: -30 }]]); sfx(t0, 'swish');
        });
      }
      if (p.badge) badge(p.badge.label, p.badge.value, p.badge.at, pb, p.badge.css, p.badge.from);
      if (p.chip) chipAt(p.chip[0], p.chip[1], pb, p.chip[2], p.chip[3]);
    });
  });
  // penutup
  const [o0, o1] = C.outro.t; sfx(o0 + 0.02, 'whoosh');
  const lg2 = el('', LOGO, 'left:850px;top:170px');
  K(lg2, [[o0 + 0.05, { o: 0, s: 0.3, r: -15 }], [o0 + 0.5, { o: 1, s: 1, r: 0 }, 'back'], [o1, {}]]); sfx(o0 + 0.1, 'pop');
  K(el('c h1', C.outro.judul, 'top:440px'), [[o0 + 0.4, { o: 0, y: 40 }], [o0 + 0.8, { o: 1, y: 0 }, 'out'], [o1, {}]]);
  K(el('c h3', C.outro.sub, 'top:580px;color:#dfe3fb'), [[o0 + 0.7, { o: 0 }], [o0 + 1.0, { o: 1 }], [o1, {}]]);
  const c = el('c h2', `<b class="pill">${C.outro.cta}</b>`, 'top:690px'); K(c, [[o0 + 1.0, { o: 0, s: 0.6 }], [o0 + 1.4, { o: 1, s: 1 }, 'back'], [o1, {}]]); sfx(o0 + 1.05, 'ding');
  E.fns.push(t => { if (t > o0 + 0.6) lg2.style.transform += ` translateY(${(Math.sin(t * 2) * 6).toFixed(2)}px)`; });
  const g = document.querySelector('#stage .grid'); E.fns.push(t => { g.style.transform = `translate(${(t * 9) % 60}px,${(t * 14) % 60}px)`; });
  E.dur = C.dur; E.siap = true; seek(0);
})();
