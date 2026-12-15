"""thumbs.py -> out/thumb/Thumbnail_<nama>.jpg (1080x1920, teks hook) untuk promo + 10 Shorts,
dan out/thumb/Thumbnail_Tutorial_16x9.jpg (1280x720) + poster halaman panduan."""
import copy, json, os, sys
from playwright.sync_api import sync_playwright
import mk_media as M

# (judul hook, video, indeks scene, badge pengganti atau None = badge scene)
WIN = {}   # jendela khusus thumbnail (kosong = jendela scene)
T = {
    'promo': ('Titip kue di warung,<br><b>yang laku berapa?</b>', 'promo', 0, None),
    's01': ('Titip 13 donat,<br><b>laku berapa?</b>', 's01', 1, None),
    's02': ('Warung belum setor?<br><b>Langsung kelihatan</b>', 's02', 1, None),
    's03': ('Kue basi<br><b>rugi berapa?</b>', 's03', 1, None),
    's04': ('Ramai belum tentu<br><b>untung</b>', 's04', 1, None),
    's05': ('Keliling<br><b>ke mana dulu?</b>', 's05', 0, None),
    's06': ('Nota titip<br><b>kirim lewat WA</b>', 's06', 0, None),
    's07': ('Toko minta<br><b>komisi 15%?</b>', 's07', 1, None),
    's08': ('Donat tahan 2 hari,<br><b>kapan mampir?</b>', 's08', 1, None),
    's09': ('Barangmu masih<br><b>di rak toko</b>', 's09', 1, None),
    's10': ('Laba titip jual<br><b>setahun berapa?</b>', 's10', 0, ('LABA BERSIH 2026', 16526850)),
}

def still(w):
    """jendela tanpa animasi: semua sorotan tampil di t=0, tanpa pan/tap/akhir."""
    w = copy.deepcopy(w)
    for k in ('end', 'taps', 'at', 'pan'): w.pop(k, None)
    w['pan'] = []
    for h in w.get('hl', []):
        h['at'] = 0; h.pop('end', None)
    w['delay'] = 0
    return w

JS = """(function(){const C=window.CFG;
const t=el('c h1',C.judul,'top:230px;font-size:104px');K(t,[[0,{o:1}],[10,{}]]);
const card=(C.win.cols?makeGrid:makeWin)(C.win,0,10);
if(C.badge){badge(C.badge[0],C.badge[1],0,10,'left:0;right:0;margin:0 auto;width:max-content;top:'+C.btop+'px');}
const f=el('', '<div style="display:flex;align-items:center;gap:22px"><div style="width:96px;height:96px;border-radius:26px;background:#0E7C6E;display:flex;align-items:center;justify-content:center"><svg width="60" height="60" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div><div style="font-size:46px;font-weight:800">Titip Jual ke Warung &amp; Toko</div><div style="font-size:32px;font-weight:600;color:#f3dcc6">Template Excel &amp; Google Sheets · Readyku</div></div></div>','left:90px;top:1640px');K(f,[[0,{o:1}],[10,{}]]);
E.fns.length=0; E.dur=10; E.siap=true; seek(5);})();"""
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:%dpx;height:%dpx"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=%s;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script>%s</script></body></html>"""

# tutorial 16:9: judul kiri, tabel Tagihan kanan
JST = """(function(){const C=window.CFG;
K(el('h3','TUTORIAL · EXCEL &amp; GOOGLE SHEETS','left:90px;top:170px;color:#f3dcc6;font-size:36px'),[[0,{o:1}],[10,{}]]);
K(el('','<div class="h1" style="font-size:112px;line-height:1.05">Cara pakai</div><div class="h1" style="font-size:104px;line-height:1.12"><b class="pill">Titip Jual ke<br>Warung &amp; Toko</b></div>','left:90px;top:240px;width:820px'),[[0,{o:1}],[10,{}]]);
K(el('h3','Laku · Setoran · Jadwal · Nota WA','left:90px;top:640px;color:#fff;font-size:40px'),[[0,{o:1}],[10,{}]]);
makeGrid(C.win,0,10);
K(el('','<div style="display:flex;align-items:center;gap:20px"><div style="width:86px;height:86px;border-radius:24px;background:#0E7C6E;display:flex;align-items:center;justify-content:center"><svg width="54" height="54" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div style="font-size:44px;font-weight:800">readyku</div></div>','left:90px;top:930px'),[[0,{o:1}],[10,{}]]);
E.fns.length=0;E.dur=10;E.siap=true;seek(5);})();"""

def main(only=None):
    out = os.path.join(M.HERE, 'out', 'thumb'); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--force-color-profile=srgb', '--hide-scrollbars'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for n, (judul, vid, si, bd) in T.items():
            if only and n not in only: continue
            sc = M.videos[vid]['scenes'][si]
            w = still(WIN.get(n, sc['win'])); w['top'] = 560
            if bd is None and sc.get('badge'): bd = (sc['badge']['label'], sc['badge']['value'])
            btop = int(M.wbottom(w) + 50)
            cfg = M.pill(dict(judul=judul, win=w, badge=list(bd) if bd else None, btop=btop))
            f = os.path.join(M.HERE, 'html', f'thumb_{n}.html')
            open(f, 'w').write(TPL % (1080, 1920, json.dumps(M.DIM), json.dumps(cfg, ensure_ascii=False), JS))
            pg.goto('file://' + f); pg.wait_for_function('window.E && E.siap'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(out, f'Thumbnail_{n}.jpg'), type='jpeg', quality=92)
            print(n, 'btop', btop)
        if not only or 'tut' in only:
            w = M.grid(M.jd('C', 'F', 'G'), M.JR, dw=820, top=190, left=1010)
            w = still(w); w['hl'] = [M.HR(0, 'jd_table', 13), M.HR(0, 'jd_table', 14), M.HC(0, 'jd_table', 'G', 15, None, 17, t=True)]
            f = os.path.join(M.HERE, 'html', 'thumb_tutorial.html')
            open(f, 'w').write(TPL % (1920, 1080, json.dumps(M.DIM), json.dumps(dict(win=w), ensure_ascii=False), JST))
            pg.set_viewport_size({'width': 1920, 'height': 1080})
            pg.goto('file://' + f); pg.wait_for_function('window.E && E.siap'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
            pg.screenshot(path='/tmp/tt.png')
            from PIL import Image
            im = Image.open('/tmp/tt.png').convert('RGB').resize((1280, 720), Image.LANCZOS)
            im.save(os.path.join(out, 'Thumbnail_Tutorial_16x9.jpg'), quality=90)
            print('tutorial ok')
        b.close()

if __name__ == '__main__':
    main(sys.argv[1:] or None)
