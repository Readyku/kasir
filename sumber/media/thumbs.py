"""thumbs.py -> thumbnail 9:16 (1080x1920) untuk 10 Short Kasir: kata hook gaya judul + layar HP asli."""
import json, os
from playwright.sync_api import sync_playwright
css = open('promo.html').read().split('<style>')[1].split('</style>')[0]
NT = lambda j, i, c, top: f'<div class="notifc" style="position:absolute;top:{top}px"><div class="ic" style="background:{c};display:flex;align-items:center;justify-content:center"><svg width="56" height="56" viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div><b>{j}</b><span>{i}</span></div></div>'
P = lambda t: f'<b class="pill">{t}</b>'
T = {1: ('Tutup toko,<br>' + P('rekap otomatis'), 'k_rekap.png', ('e_rekap.png', 0, 760)),
     2: ('Omzet toko<br>' + P('cek dari rumah'), 'o_pantau2.png', ('e_omzet.png', 0, 900)),
     3: ('Toko laku,<br>' + P('HP owner bunyi'), 'o_notif.png', NT('Pesanan baru · Rp57.000', 'Kasir: Dina · QRIS', '#12263A', 1180) + NT('Pesanan online baru', 'Rina · Rp25.000', '#0E7C6E', 1370)),
     4: ('Kasbon<br>' + P('nggak lupa lagi'), 'k_kasbon_list.png', ('e_kasbon.png', 0, 760)),
     5: ('Chat pesanan<br>' + P('nggak numpuk'), 'p_menu.png', ('e_onlrina.png', 0, 867)),
     6: ('Pembeli<br>' + P('pesan sendiri'), 'p_meja.png', ('qr_meja.png', 0, 3900)),
     7: ('Diskon besar<br>' + P('wajib PIN'), 'k_diskon_pin.png', ('e_diskon.png', 0, 820)),
     8: ('Banyak kasir,<br>' + P('satu toko'), 'o_kasir2.png', ('e_kasirpin.png', 0, 800)),
     9: ('Internet mati?<br>' + P('tetap jualan'), 'k_offline.png', ('e_offline.png', 0, 360)),
     10: ('Kasir tanpa<br>' + P('langganan'), 'k_menu.png', '<div class="card2" style="width:820px;padding:44px 54px;font-size:52px;font-weight:800;color:#12263A;line-height:1.5"><div style="color:#0E7C6E">✓ <span style="color:#12263A">Sekali bayar</span></div><div style="color:#0E7C6E">✓ <span style="color:#12263A">Data di Google Sheet-mu</span></div><div style="color:#0E7C6E">✓ <span style="color:#12263A">HP &amp; tablet</span></div></div>')}
extra = """
.notifc{width:900px;left:90px;background:rgba(255,255,255,.97);color:#12263A;border-radius:36px;padding:28px 34px;display:flex;gap:26px;align-items:center;box-shadow:0 30px 80px rgba(0,0,0,.45)}
.notifc .ic{width:96px;height:96px;border-radius:26px;flex:none}
.notifc b{display:block;font-size:40px}.notifc span{font-size:34px;color:#3c4a53;font-weight:600}
.t{position:absolute;left:0;right:0;top:250px;text-align:center;font-weight:800;font-size:124px;line-height:1.1;letter-spacing:-2.5px;text-shadow:0 10px 40px rgba(0,0,0,.35)}
.t .pill{padding:0 30px;border-radius:30px;margin-top:14px}
.brand{position:absolute;left:0;right:0;top:120px;text-align:center;font-size:44px;font-weight:800}
.brand i{display:inline-block;width:56px;height:56px;border-radius:16px;background:#0E7C6E;vertical-align:-14px;margin-right:16px;position:relative}
.brand i:after{content:"";position:absolute;right:-6px;top:-6px;width:18px;height:18px;border-radius:50%;background:#F5A524;border:4px solid #12263A}
.brand span{color:#3fd0b8}
.phone{position:absolute;left:220px;top:800px;transform:rotate(-5deg)}
.phone .scr img{height:auto}
.card2{position:absolute;left:50%;top:1180px;background:#fff;border-radius:34px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,.5);transform:translateX(-50%) rotate(3deg)}
.card2 img{display:block;width:100%}
"""
os.makedirs('/home/claude/media/out/shorts/thumb', exist_ok=True)
J = json.load(open('shorts_judul.json'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    for n, (judul, ph, card) in T.items():
        c = ''
        if isinstance(card, str): c = card
        elif card:
            src, y, ch = card; w = 600 if src == 'qr_meja.png' else 880
            c = f'<div class="card2" style="width:{w}px;height:{ch * w / 1110 if src != "qr_meja.png" else 3900 * w / 2700:.0f}px"><img src="../cap/{src}" style="margin-top:{-y}px"></div>'
            if src in ('e_omzet.png',): c = c.replace('style="width:880px', 'style="width:880px;max-height:700px')
        html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{extra}</style></head><body><div id="stage"><div class="grid"></div>
<div class="brand"><i></i>Kasir <span>Readyku</span></div><div class="t">{judul}</div>
<div class="phone"><div class="scr"><div class="notch" style="display:none"></div><img src="../cap/{ph}" style="width:600px"></div></div>{c}</div></body></html>'''
        open('/tmp/thumb.html', 'w').write(html.replace('../cap/', 'file:///home/claude/media/cap/').replace('url(../fonts/', 'url(file:///home/claude/media/fonts/'))
        pg.goto('file:///tmp/thumb.html'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        out = f"/home/claude/media/out/shorts/thumb/Thumb_Kasir_{n:02d}_{J[str(n)].replace(',', '').replace(' ', '-')}.jpg"
        pg.screenshot(path=out, type='jpeg', quality=90); print(out)
    b.close()
