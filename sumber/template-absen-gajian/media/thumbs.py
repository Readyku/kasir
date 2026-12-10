"""thumbs.py -> out/thumb/<nama>.jpg : thumbnail 9:16 (1080x1920) dengan teks hook, untuk promo + 10 Shorts."""
import json, os, io
from playwright.sync_api import sync_playwright
import mk_media as M

S = M
L_, R_ = M.L_, M.R_
T = {
    'promo': ('Gajian beres<br><b>tanpa hitung manual</b>', M.grid(M.gl('Nama', 'Upah', 'Lembur') + M.gr('DIBAYAR'), M.GJ_RS, hl=[M.gcol(0, M.GR, 'DIBAYAR', R_, t=True)]), ('TOTAL DIBAYAR MINGGU INI', 5389000)),
    's01': ('Kasbon karyawan<br><b>dicicil otomatis</b>', M.win('kb_sum', 0, 140, 1056, 712, dw=940, hl=[M.H(0, 7, 344, 1048, 406)]), ('SISA KASBON DINA', 200000)),
    's02': ('Gaji 8 karyawan<br><b>langsung jadi</b>', M.grid(M.gl('Nama', 'Hadir', 'Upah', 'Lembur'), M.GJ_RS, hl=[M.rowhl(0, M.GJ_ROWS['Dina'])]), ('TOTAL DIBAYAR', 5389000)),
    's03': ('Uang amplop<br><b>pecahannya pas</b>', M.win('gj_cash', 0, 0, 1176, 785, dw=960, hl=[M.H(0, 52, 158, 1168, 220)]), ('TOTAL TUNAI', 2779000)),
    's04': ('Slip gaji<br><b>kirim lewat WA</b>', M.win('slip_wa', 0, 220, 1309, 1119, dw=880), None),
    's05': ('THR Lebaran 2027<br><b>sudah dihitung</b>', M.grid([(*M.THR['Nama'], 'thr'), (*M.THR['Masa'], 'thr'), (M.THR['Porsi'][0], M.THR['THR'][1], 'thr')], M.THR_RS, hl=[M.Hs(0, M.THR['THR'][0], 500, M.THR['THR'][1], 1225)]), ('TOTAL THR', 20649000)),
    's06': ('Telat &amp; alpa<br><b>dipotong otomatis</b>', M.grid(**M.AB_GRID, hl=[M.acell(0, 'Dina', '16'), M.acell(0, 'Rudi', '17'), M.acell(0, 'Wawan', '17')]), None),
    's07': ('Gaji borongan<br><b>per pcs otomatis</b>', M.grid(M.gl('Nama', 'Skema', 'Dibayar', 'Upah'), M.GJ_RS, hl=[M.rowhl(0, M.GJ_ROWS['Darto'])]), ('UPAH BORONGAN DARTO', 680000)),
    's08': ('Lembur karyawan<br><b>jam × tarif otomatis</b>', M.grid(**M.LB_GRID, hl=[M.H(0, 271, 1348, 1440, 1409)]), ('LEMBUR DINA · 5 JAM', 60000)),
    's09': ('Biaya gaji<br><b>sehat atau boros?</b>', M.win('dash_tiles', 0, 230, 1650, 680, dw=940, hl=[M.H(0, 0, 275, 770, 542)]), ('BIAYA GAJI DARI OMZET', '21,1%')),
    's10': ('Karyawan bilang<br><b>belum digaji?</b>', M.grid([(*M.TT['Nama'], 'tt'), (*M.TT['DIBAYAR'], 'tt'), (*M.TT['TTD'], 'tt')], [(191, 1190)], sign=[dict(at=0, x0=1910, y0=462, x1=2300, y1=545)], hl=[M.rowhl(0, M.TT_ROW['Dina'], t=True)]), None),
}
JS = """(function(){const C=window.CFG;
const t=el('c h1',C.judul,'top:230px;font-size:104px');K(t,[[0,{o:1}],[10,{}]]);
C.win.top=Math.max(560, 560); const card=(C.win.cols?makeGrid:makeWin)(C.win,0,10);
if(C.badge){const d=badge(C.badge[0],C.badge[1],0,10,'left:0;right:0;margin:0 auto;width:max-content;top:'+C.btop+'px');}
const f=el('', '<div style="display:flex;align-items:center;gap:22px"><div style="width:96px;height:96px;border-radius:26px;background:#0E7C6E;display:flex;align-items:center;justify-content:center"><svg width="60" height="60" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div><div style="font-size:46px;font-weight:800">Absen &amp; Gajian Karyawan</div><div style="font-size:32px;font-weight:600;color:#dfe3fb">Template Excel &amp; Google Sheets · Readyku</div></div></div>','left:90px;top:1620px');K(f,[[0,{o:1}],[10,{}]]);
E.fns.length=0; E.dur=10; E.siap=true; seek(5);})();"""
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1080px;height:1920px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=%s;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script>%s</script></body></html>"""
os.makedirs(os.path.join(M.HERE, 'out', 'thumb'), exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--force-color-profile=srgb', '--hide-scrollbars'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    for n, (judul, w, bd) in T.items():
        w = dict(w); w['top'] = 560
        btop = int(M.wbottom(w) + 50)
        cfg = M.pill(dict(judul=judul, win=w, badge=list(bd) if bd else None, btop=btop))
        f = os.path.join(M.HERE, 'html', f'thumb_{n}.html')
        open(f, 'w').write(TPL % (json.dumps(M.DIM), json.dumps(cfg, ensure_ascii=False), JS))
        pg.goto('file://' + f); pg.wait_for_function('window.E && E.siap'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(M.HERE, 'out', 'thumb', f'Thumbnail_{n}.jpg'), type='jpeg', quality=92)
        print(n, 'btop', btop)
    b.close()
