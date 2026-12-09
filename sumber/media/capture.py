"""Isi data contoh 'Warung Bu Sri' di server tiruan lalu tangkap layar asli aplikasi Kasir, Owner, Pesan Online, QR meja."""
import json, base64, urllib.request, urllib.parse, time, os, sys
from playwright.sync_api import sync_playwright
API = 'http://localhost:8789'; APP = 'http://localhost:8788/kasir/'; OUT = '/home/claude/media/cap/'; FOOD = '/home/claude/media/food/'
os.makedirs(OUT, exist_ok=True)
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
st = ctl(reset=1, fail=0, lost=0, down=0)
for kv in ['Nama toko:Warung Bu Sri', 'WA toko:6281234567890', 'WA owner:6281234567890', 'Pesan online:Ya', 'Rekening (pesan online):BCA 1234567890 a.n. Sri Wahyuni',
           'Link Pesan Online:' + link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})]:
    ctl(set=kv)
ctl(mode='Karyawan'); ctl(set='Link Kasir:' + link('', 's', {'u': API + '/exec', 'k': st['key']}))
for k in ['AYG', 'NSG', 'MIG', 'SOT', 'ETH', 'EJR', 'KSU', 'TLR', 'NSP', 'KRP']: ctl(imgfile=f'{k}|{FOOD}{k}.jpg')
ctl(imgfile=f'QRIS|/home/claude/media/qris.jpg'); ctl(stok='AYG:24'); ctl(stokmin='AYG:5'); ctl(stok='TLR:4')
errs = []
def shot(pg, name, full=False):
    pg.wait_for_timeout(500); pg.screenshot(path=OUT + name + '.png', full_page=full); print('  ', name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def ctx(w=390, h=844, s=3):
        c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=s, timezone_id='Asia/Jakarta', locale='id-ID')
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); return c, pg
    sync = lambda pg: pg.evaluate('window.__kasir.sync(true)')
    def add(pg, k, cat=None, pilih=None):
        if cat: pg.click(f'button[data-cat={cat}]')
        pg.click(f'button.p[data-k={k}]')
        if pg.is_visible('#optAdd'):
            if pilih: pg.click(f'#optOv button:has-text("{pilih}")')
            pg.click('#optAdd')
    def keranjang(pg):
        if pg.is_visible('#toCart'): pg.click('#toCart')
    def bayar(pg, m='TUNAI', nama=None):
        keranjang(pg)
        pg.click(f'#pay button[data-m={m}]')
        if m == 'TUNAI': pg.click('#quick button >> nth=0')
        if nama: pg.fill('#cust', nama)
        pg.click('#save'); pg.wait_for_selector('#rcpt'); rc = pg.inner_text('#rcpt'); pg.click('#newTrx'); sync(pg); return rc

    # ---------------- Kasir ----------------
    cK, K = ctx()
    K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet depan'); K.click('#nGo')
    K.wait_for_selector('#v-login.on', timeout=10000); shot(K, 'k_login')
    K.select_option('#lgName', 'Dina'); K.fill('#lgPin', '1111'); K.fill('#lgModal', '200.000'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    shot(K, 'k_menu_kosong')
    penjualan = [([('AYG', 'Makanan', '2'), ('ETH', 'Minuman', None)], 'TUNAI'), ([('NSG', 'Makanan', None), ('EJR', 'Minuman', None)], 'QRIS'),
                 ([('SOT', 'Makanan', None), ('SOT', None, None), ('KRP', 'Tambahan', None)], 'TUNAI'), ([('MIG', 'Makanan', None), ('KSU', 'Minuman', None)], 'QRIS'),
                 ([('KSU', 'Minuman', None), ('KSU', None, None), ('KSU', None, None)], 'QRIS'), ([('SOT', 'Makanan', None), ('EJR', 'Minuman', None)], 'TUNAI'),
                 ([('AYG', 'Makanan', '3'), ('NSP', 'Tambahan', None), ('ETH', 'Minuman', None)], 'TUNAI'), ([('NSG', 'Makanan', None), ('NSG', None, None), ('ETH', 'Minuman', None), ('ETH', None, None)], 'QRIS')]
    for items, m in penjualan:
        for k, cat, pl in items: add(K, k, cat, pl)
        bayar(K, m)
    add(K, 'AYG', 'Makanan', '1'); add(K, 'ETH', 'Minuman'); bayar(K, 'KASBON', 'Pak Budi')
    # layar menu + opsi + keranjang + bayar + struk
    K.click('button[data-cat=Makanan]') if K.is_visible('button[data-cat=Makanan]') else None
    K.click('button.p[data-k=AYG]'); K.wait_for_selector('#optAdd'); shot(K, 'k_opsi')
    K.click('#optOv button:has-text("2")') if K.is_visible('#optOv button:has-text("2")') else None; K.click('#optAdd')
    add(K, 'NSG'); add(K, 'ETH', 'Minuman'); add(K, 'ETH'); add(K, 'KSU')
    K.click('button[data-cat=Makanan]'); shot(K, 'k_menu')
    keranjang(K); shot(K, 'k_keranjang')
    K.click('#pay button[data-m=QRIS]'); shot(K, 'k_bayar_qris')
    K.click('#pay button[data-m=TUNAI]'); K.click('#quick button >> nth=1') if K.is_visible('#quick button >> nth=1') else None; shot(K, 'k_bayar_tunai')
    K.click('#save'); K.wait_for_selector('#rcpt'); shot(K, 'k_struk'); K.click('#newTrx'); sync(K)

    # ---------------- Pesan online ----------------
    cP, P = ctx()
    P.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})); P.wait_for_selector('#v-menu.on', timeout=10000); P.wait_for_timeout(1500)
    shot(P, 'p_menu')
    P.click('button[data-k=AYG]'); P.wait_for_selector('#optAdd'); shot(P, 'p_opsi'); P.click('#optAdd')
    P.click('button[data-k=EJR]'); P.click('#optAdd') if P.is_visible('#optAdd') else None
    P.click('button[data-k=KRP]'); P.click('#optAdd') if P.is_visible('#optAdd') else None
    shot(P, 'p_menu_isi')
    P.click('#toCheckout'); P.fill('#fNama', 'Rina'); P.fill('#fWa', '081298765432'); P.click('#bayar button[data-bayar=QRIS]') if P.is_visible('#bayar button[data-bayar=QRIS]') else None
    shot(P, 'p_checkout')
    P.click('#kirim'); P.wait_for_selector('#v-done.on', timeout=10000); P.wait_for_timeout(1200); shot(P, 'p_selesai')
    cM, Mj = ctx()
    Mj.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey'], 'm': '5'})); Mj.wait_for_selector('#v-menu.on', timeout=10000); Mj.wait_for_timeout(1200)
    shot(Mj, 'p_meja')
    Mj.click('button[data-k=SOT]'); Mj.click('#optAdd') if Mj.is_visible('#optAdd') else None
    Mj.click('button[data-k=ETH]'); Mj.click('#optAdd') if Mj.is_visible('#optAdd') else None
    Mj.click('#toCheckout'); Mj.click('#kirim'); Mj.wait_for_selector('#v-done.on', timeout=10000)

    # kasir menerima pesanan online
    sync(K); K.wait_for_timeout(1500)
    if K.is_visible('#tabOnl'): K.click('#tabOnl'); K.wait_for_timeout(1500); shot(K, 'k_online')
    K.click('button[data-v=kasir]') if K.is_visible('button[data-v=kasir]') else None

    # ---------------- Owner ----------------
    cO, O = ctx()
    O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.wait_for_selector('#lgPin'); shot(O, 'o_login')
    O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo'); O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_timeout(2500)
    O.add_style_tag(content='#notifBanner{display:none!important}')
    shot(O, 'o_pantau'); shot(O, 'o_pantau_full', True)
    for v in ['online', 'kasir', 'notif']:
        try: O.click(f'#tabs button[data-v={v}]'); O.wait_for_timeout(1800); shot(O, 'o_' + v); shot(O, 'o_' + v + '_full', True)
        except Exception as e: print('lewati', v, e)
    O.click('#tabs button[data-v=atur]'); O.wait_for_selector('#aturBody details.ac', timeout=10000); O.wait_for_timeout(1500); shot(O, 'o_atur'); shot(O, 'o_atur_full', True)
    try:
        O.click('#mList .mrow >> nth=0'); O.wait_for_selector('#edOv.on', timeout=5000); O.wait_for_timeout(800); shot(O, 'o_edmenu'); O.keyboard.press('Escape')
        O.click('#edOv .edacts button >> nth=0') if O.is_visible('#edOv.on') else None
    except Exception as e: print('lewati edmenu', e)
    try:
        if O.is_visible('#edOv.on'): O.evaluate("document.getElementById('edOv').classList.remove('on')")
        O.evaluate("document.querySelector('[data-sec=kasir]').open = true"); O.wait_for_timeout(500); shot(O, 'o_kasirpin')
        btn = O.locator('[data-sec=kasir] button:has-text("Pasang aplikasi kasir")')
        if btn.count(): btn.first.click(); O.wait_for_timeout(1500); shot(O, 'o_qrkasir')
    except Exception as e: print('lewati qrkasir', e)

    # ---------------- QR meja (cetak) ----------------
    O.evaluate("document.querySelectorAll('.ov.on').forEach(x => x.classList.remove('on'))")
    try:
        O.click('#tabs button[data-v=online]'); O.wait_for_timeout(800); O.fill('#qrN', '6')
        with cO.expect_page() as pi: O.click('#qrGo')
        Q = pi.value; Q.set_viewport_size({'width': 900, 'height': 1300}); Q.wait_for_timeout(2500); shot(Q, 'qr_meja'); shot(Q, 'qr_meja_full', True)
    except Exception as e: print('lewati qr meja', e)
    b.close()
print('error JS:', errs[:5])
