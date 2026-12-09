"""Tangkapan tambahan untuk 10 video fitur: diskon PIN, kasbon, uang keluar laci, tutup shift, offline, kasir aktif."""
import json, base64, urllib.request, urllib.parse, time, os
from playwright.sync_api import sync_playwright
API = 'http://localhost:8789'; APP = 'http://localhost:8788/kasir/'; OUT = '/home/claude/media/cap/'; FOOD = '/home/claude/media/food/'
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
st = ctl(reset=1, fail=0, lost=0, down=0)
for kv in ['Nama toko:Warung Bu Sri', 'WA toko:6281234567890', 'WA owner:6281234567890', 'Pesan online:Ya', 'Kasbon:Ya',
           'Link Pesan Online:' + link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']}), 'Link Kasir:' + link('', 's', {'u': API + '/exec', 'k': st['key']})]:
    ctl(set=kv)
ctl(mode='Karyawan')
for k in ['AYG', 'NSG', 'MIG', 'SOT', 'ETH', 'EJR', 'KSU', 'TLR', 'NSP', 'KRP']: ctl(imgfile=f'{k}|{FOOD}{k}.jpg')
ctl(imgfile='QRIS|/home/claude/media/qris.jpg'); ctl(stok='AYG:24'); ctl(stokmin='AYG:5'); ctl(stok='TLR:4')
BOXJS = """(t) => { const all = [...document.querySelectorAll('body *')].filter(e => e.offsetParent && e.children.length < 40 && (e.textContent || '').includes(t));
  let el = all[all.length - 1]; if (!el) return null;
  while (el && el.parentElement) { const cs = getComputedStyle(el); if ((el.classList.contains('card') || el.tagName === 'DETAILS' || el.tagName === 'SECTION' || (parseFloat(cs.borderRadius) >= 10 && cs.backgroundColor !== 'rgba(0, 0, 0, 0)')) && el.getBoundingClientRect().width > 250) break; el = el.parentElement; }
  el.scrollIntoView({ block: 'center' }); const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }"""
def kartu(pg, teks, name, pad=6):
    try:
        bx = pg.evaluate(BOXJS, teks); pg.wait_for_timeout(300); bx = pg.evaluate(BOXJS, teks)
        if not bx: print('   (tidak ada)', name); return
        pg.screenshot(path=OUT + name + '.png', clip={'x': max(0, bx['x'] - pad), 'y': max(0, bx['y'] - pad), 'width': min(390, bx['w'] + 2 * pad), 'height': bx['h'] + 2 * pad}); print('   kartu', name)
    except Exception as e: print('   gagal', name, e)
def shot(pg, name, full=False): pg.wait_for_timeout(600); pg.screenshot(path=OUT + name + '.png', full_page=full); print('  ', name)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def ctx():
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, timezone_id='Asia/Jakarta', locale='id-ID'); return c, c.new_page()
    sync = lambda pg: pg.evaluate('window.__kasir.sync(true)')
    def add(pg, k, cat=None):
        if cat: pg.click(f'button[data-cat={cat}]')
        pg.click(f'button.p[data-k={k}]')
        if pg.is_visible('#optAdd'): pg.click('#optAdd')
    def ker(pg):
        if pg.is_visible('#toCart'): pg.click('#toCart')
    def bayar(pg, m='TUNAI', nama=None):
        ker(pg); pg.click(f'#pay button[data-m={m}]')
        if m == 'TUNAI': pg.click('#quick button >> nth=0')
        if nama: pg.fill('#cust', nama)
        pg.click('#save'); pg.wait_for_selector('#rcpt'); pg.click('#newTrx'); sync(pg)
    cK, K = ctx()
    K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet depan'); K.click('#nGo')
    K.wait_for_selector('#v-login.on', timeout=10000)
    K.select_option('#lgName', 'Dina'); K.fill('#lgPin', '1111'); K.fill('#lgModal', '200.000'); shot(K, 'k_login_isi'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    for items, m in [([('AYG', 'Makanan'), ('ETH', 'Minuman')], 'TUNAI'), ([('NSG', 'Makanan'), ('EJR', 'Minuman')], 'QRIS'), ([('SOT', 'Makanan'), ('KRP', 'Tambahan')], 'TUNAI'),
                     ([('MIG', 'Makanan'), ('KSU', 'Minuman')], 'TUNAI'), ([('KSU', 'Minuman'), ('KSU', None)], 'QRIS'), ([('AYG', 'Makanan'), ('NSP', 'Tambahan'), ('ETH', 'Minuman')], 'TUNAI')]:
        for k, c in items: add(K, k, c)
        bayar(K, m)
    # diskon lewat batas -> PIN manager
    add(K, 'NSG', 'Makanan'); add(K, 'NSG'); add(K, 'ETH', 'Minuman'); add(K, 'ETH'); ker(K)
    K.click('#discBtn'); K.fill('#dsV', '25'); K.wait_for_timeout(400); shot(K, 'k_diskon_pin'); kartu(K, 'Diskon pesanan', 'e_diskon')
    K.fill('#dsPin', '5555'); K.click('#dsOk'); K.wait_for_function("!document.getElementById('optOv').classList.contains('on')", timeout=10000); shot(K, 'k_diskon_ok')
    bayar(K, 'TUNAI')
    # kasbon
    add(K, 'AYG', 'Makanan'); add(K, 'ETH', 'Minuman'); ker(K); K.click('#pay button[data-m=KASBON]'); K.fill('#cust', 'Pak Budi'); K.fill('#kbWa', '0813-1111-2222'); shot(K, 'k_kasbon_bayar')
    K.click('#save'); K.wait_for_selector('#rcpt'); shot(K, 'k_kasbon_struk'); K.click('#newTrx'); sync(K)
    add(K, 'SOT', 'Makanan'); add(K, 'EJR', 'Minuman'); ker(K); K.click('#pay button[data-m=KASBON]'); K.fill('#cust', 'Mbak Wulan'); K.fill('#kbWa', '0812-3333-4444'); K.click('#save'); K.wait_for_selector('#rcpt'); K.click('#newTrx'); sync(K)
    K.click('button[data-v=riwayat]'); K.wait_for_selector('#kbList [data-kb]', timeout=10000); K.evaluate("document.getElementById('kbList').scrollIntoView()"); shot(K, 'k_kasbon_list'); kartu(K, 'Kasbon belum lunas', 'e_kasbon')
    # offline: 2 pesanan tersimpan di perangkat
    K.click('button[data-v=kasir]') if K.is_visible('button[data-v=kasir]') else None
    cK.set_offline(True); K.wait_for_timeout(800)
    add(K, 'MIG', 'Makanan'); add(K, 'ETH', 'Minuman'); bayar_off = True
    ker(K); K.click('#pay button[data-m=TUNAI]'); K.click('#quick button >> nth=0'); K.click('#save'); K.wait_for_selector('#rcpt'); K.click('#newTrx')
    add(K, 'NSG', 'Makanan'); ker(K); K.click('#pay button[data-m=QRIS]'); K.click('#save'); K.wait_for_selector('#rcpt'); K.click('#newTrx')
    add(K, 'AYG', 'Makanan'); add(K, 'KSU', 'Minuman'); K.click('button[data-cat=Makanan]'); K.wait_for_timeout(1200); shot(K, 'k_offline'); K.screenshot(path=OUT + 'e_offline.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 120})
    print('   status offline:', K.inner_text('#sync') if K.is_visible('#sync') else '?')
    cK.set_offline(False); K.evaluate("window.__kasir.state && 0"); sync(K); K.wait_for_timeout(1500); shot(K, 'k_online_lagi')
    # bersihkan keranjang
    K.evaluate("document.querySelectorAll('#cart .row button').forEach(b => { if (/−|-/.test(b.textContent)) for (let i = 0; i < 5; i++) b.click(); })")
    # uang keluar + tutup shift
    K.click('button[data-v=tutup]'); K.click('#klBox summary'); K.fill('#klKet', 'beli galon'); K.fill('#klRp', '20.000'); K.click('#klGo')
    K.fill('#klKet', 'isi gas 12 kg'); K.fill('#klRp', '230.000'); K.click('#klGo'); K.wait_for_selector('#klPin', state='visible'); shot(K, 'k_keluar_pin'); kartu(K, 'Untuk belanja kecil', 'e_keluar_pin')
    K.fill('#klPin', '5555'); K.click('#klGo'); K.wait_for_function("document.getElementById('klList').textContent.includes('isi gas')", timeout=10000); shot(K, 'k_keluar_ok')
    sync(K); K.wait_for_timeout(1000); K.evaluate('window.scrollTo(0,0)'); shot(K, 'k_tutup'); shot(K, 'k_tutup_full', True); kartu(K, 'Seharusnya di laci', 'e_tutup')
    summ = K.inner_text('#sum'); print('   ringkasan:', summ.replace('\n', ' | ')[:300])
    import re
    m = re.search(r'[Ss]eharusnya di laci\D*Rp([\d.]+)', summ); harus = m.group(1) if m else '0'
    kurang = int(harus.replace('.', '')) - 5000
    K.fill('#laci', f'{kurang:,}'.replace(',', '.')); K.wait_for_timeout(500); shot(K, 'k_tutup_hitung')
    K.click('#close'); K.wait_for_selector('#rkTxt', timeout=10000); sync(K); shot(K, 'k_rekap'); shot(K, 'k_rekap_full', True); kartu(K, 'Ringkasan untuk owner', 'e_rekap')
    # owner: kasir aktif + Pantau
    cK2, K2 = ctx(); K2.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K2.fill('#nName', 'HP Rudi'); K2.click('#nGo'); K2.wait_for_selector('#v-login.on', timeout=10000)
    K2.select_option('#lgName', 'Rudi'); K2.fill('#lgPin', '2222'); K2.fill('#lgModal', '150.000'); K2.click('#lgGo'); K2.wait_for_selector('#v-kasir.on', timeout=10000)
    add(K2, 'AYG', 'Makanan'); add(K2, 'EJR', 'Minuman'); bayar(K2, 'QRIS')
    cO, O = ctx(); O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo')
    O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_timeout(2500); O.add_style_tag(content='#notifBanner{display:none!important}'); shot(O, 'o_pantau2'); shot(O, 'o_pantau2_full', True)
    kartu(O, 'Kasbon belum lunas', 'e_okasbon'); kartu(O, 'Diskon & uang keluar', 'e_odisk'); O.evaluate('window.scrollTo(0,0)')
    O.screenshot(path=OUT + 'e_omzet.png', clip={'x': 0, 'y': 230, 'width': 390, 'height': 300})
    O.click('#tabs button[data-v=kasir]'); O.wait_for_timeout(2000); shot(O, 'o_kasir2'); shot(O, 'o_kasir2_full', True); kartu(O, 'Kasir yang sedang masuk', 'e_kasiraktif')
    O.click('#tabs button[data-v=notif]'); O.wait_for_timeout(1500); shot(O, 'o_notif2'); shot(O, 'o_notif2_full', True); kartu(O, 'Pesanan masuk', 'e_notif')
    cP, P = ctx(); P.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})); P.wait_for_selector('#v-menu.on', timeout=10000); P.wait_for_timeout(1200)
    for k in ['AYG', 'EJR']:
        P.click(f'button[data-k={k}]'); P.click('#optAdd') if P.is_visible('#optAdd') else None
    P.click('#toCheckout'); P.fill('#fNama', 'Rina'); P.fill('#fWa', '081298765432'); P.wait_for_timeout(500); shot(P, 'p_checkout2'); shot(P, 'p_checkout2_full', True); kartu(P, 'Tanggal ambil', 'e_tglambil')
    P.click('#kirim'); P.wait_for_selector('#v-done.on', timeout=10000); P.wait_for_timeout(1200)
    O.click('#tabs button[data-v=online]'); O.wait_for_timeout(2000); shot(O, 'o_online2'); kartu(O, 'Rina', 'e_onlrina')
    b.close()
