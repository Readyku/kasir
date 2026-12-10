"""thumb_tut.py -> out/thumb/Thumbnail_Tutorial_16x9.jpg (1280x720) dan poster halaman panduan (1920x1080 -> 1280x720)."""
import json, os
from playwright.sync_api import sync_playwright
import mk_media as M
w = M.grid(M.gl('Nama', 'Upah', 'Lembur') + M.gr('DIBAYAR'), M.GJ_RS, dw=980, hl=[M.gcol(0, M.GR, 'DIBAYAR', M.R_, t=True)])
w['left'] = 860; w['top'] = 190
cfg = dict(win=w)
JS = """(function(){const C=window.CFG;
K(el('tag','TUTORIAL · EXCEL & GOOGLE SHEETS','left:90px;top:200px'),[[0,{o:1}],[10,{}]]);
K(el('','<div class="h1" style="font-size:104px;line-height:1.05">Cara pakai</div><div class="h1" style="font-size:104px;line-height:1.1"><b class="pill">Absen &amp;<br>Gajian</b></div><div class="h1" style="font-size:96px">Karyawan</div>','left:90px;top:270px;width:760px'),[[0,{o:1}],[10,{}]]);
K(el('h3','Absen · Lembur · Kasbon · Slip WA · THR','left:90px;top:860px;color:#dfe3fb;font-size:34px'),[[0,{o:1}],[10,{}]]);
(makeGrid)(C.win,0,10);
K(el('','<div style="display:flex;align-items:center;gap:20px"><div style="width:86px;height:86px;border-radius:24px;background:#0E7C6E;display:flex;align-items:center;justify-content:center"><svg width="54" height="54" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div style="font-size:44px;font-weight:800">readyku</div></div>','left:90px;top:950px'),[[0,{o:1}],[10,{}]]);
E.fns.length=0;E.dur=10;E.siap=true;seek(5);})();"""
html = f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head><body><div id="stage" style="width:1920px;height:1080px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS={json.dumps(M.DIM)};window.CFG={json.dumps(cfg)};</script><script src="../engine.js"></script><script src="../rkhelp.js"></script><script>{JS}</script></body></html>"""
f = os.path.join(M.HERE, 'html', 'thumb_tutorial.html'); open(f, 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file://' + f); pg.wait_for_function('window.E && E.siap'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
    pg.screenshot(path='/tmp/tt.png'); b.close()
from PIL import Image
im = Image.open('/tmp/tt.png').convert('RGB').resize((1280, 720), Image.LANCZOS)
os.makedirs(os.path.join(M.HERE, 'out', 'thumb'), exist_ok=True)
im.save(os.path.join(M.HERE, 'out', 'thumb', 'Thumbnail_Tutorial_16x9.jpg'), quality=90)
im.save('/home/claude/kasir-main/gajian/poster.jpg', quality=82)
print('ok')
