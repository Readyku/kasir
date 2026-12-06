"""Uji ujung ke ujung fitur v1.4 lewat aplikasi asli: diskon + persetujuan PIN, kasbon + pelunasan, uang keluar laci,
QR meja (QR dibaca ulang dari gambar), barcode (ketik/scanner dan kamera), printer Bluetooth (printer tiruan), ringkasan harian."""
import json, base64, time, urllib.request, urllib.parse, subprocess, os
from playwright.sync_api import sync_playwright

API = 'http://localhost:8789'; ORIGIN = 'http://localhost:8788'; APP = ORIGIN + '/kasir/'
HERE = os.path.dirname(os.path.abspath(__file__))
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
st = ctl(reset=1, fail=0, lost=0, down=0)
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
passed = []
def ok(name, cond):
    print(('  lulus: ' if cond else '  GAGAL: ') + name); passed.append(bool(cond))
def wait_for(fn, t=20):
    end = time.time() + t
    while time.time() < end:
        v = fn()
        if v: return v
        time.sleep(0.3)
    return fn()
rp = lambda n: 'Rp' + f'{n:,}'.replace(',', '.')
BARCODE = '8991234567890'

# Printer Bluetooth tiruan: mencatat semua byte ESC/POS yang dikirim aplikasi.
FAKE_BT = """
window.__printed = [];
const ch = { properties: { write: true, writeWithoutResponse: true },
  async writeValueWithoutResponse(b) { window.__printed.push(...new Uint8Array(b.buffer || b)); }, async writeValue(b) { window.__printed.push(...new Uint8Array(b.buffer || b)); } };
const svc = { async getCharacteristics() { return [ch]; } };
const dev = { name: 'RPP02N', addEventListener() {}, gatt: { connected: false, async connect() { this.connected = true; return { async getPrimaryService(u) { if (u === '000018f0-0000-1000-8000-00805f9b34fb') return svc; throw new Error('tidak ada'); } }; }, disconnect() { this.connected = false; } } };
Object.defineProperty(navigator, 'bluetooth', { value: { async requestDevice(o) { window.__btReq = o; return dev; }, async getDevices() { return []; } } });
// Kamera + pendeteksi barcode tiruan: kamera memakai video palsu Chrome, pendeteksi "melihat" barcode yang diatur uji.
window.__scanCode = null;
window.BarcodeDetector = class { constructor(o) { window.__bdFormats = o.formats; } static async getSupportedFormats() { return ['ean_13']; }
  async detect() { const c = window.__scanCode; window.__scanCode = null; return c ? [{ rawValue: c }] : []; } };
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'])
    errs = []
    def page(w=420, h=900, init=None):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Jakarta', permissions=['camera'])
        if init: c.add_init_script(init)
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); return c, pg
    sync = lambda pg: pg.evaluate('window.__kasir.sync(true)')
    def add(pg, k, cat=None):
        if cat: pg.click(f'button[data-cat={cat}]')
        pg.click(f'button.p[data-k={k}]')
        if pg.is_visible('#optAdd'): pg.click('#optAdd')
    def bayar(pg, m='TUNAI'):
        pg.click(f'#pay button[data-m={m}]')
        if m == 'TUNAI': pg.click('#quick button >> nth=0')
        pg.click('#save'); rc = pg.inner_text('#rcpt'); pg.click('#newTrx'); sync(pg); return rc

    # ---------- persiapan: mode Karyawan, kasbon aktif, Dina masuk dengan modal 200.000 ----------
    ctl(mode='Karyawan', set='Pesan online:Ya'); ctl(set='Link Pesan Online:' + link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})); ctl(barcode='EJR:' + BARCODE)
    cK, K = page(init=FAKE_BT)
    K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet depan'); K.click('#nGo')
    K.wait_for_selector('#v-login.on', timeout=10000); K.select_option('#lgName', 'Dina'); K.fill('#lgPin', '1111'); K.fill('#lgModal', '200.000'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)

    # ---------- 1. diskon ----------
    add(K, 'SOT', 'Makanan'); add(K, 'SOT')
    K.click('#discBtn'); K.fill('#dsV', '10'); K.click('#dsOk')
    ok('diskon 10% tampil di keranjang, total Rp28.800', '−Rp3.200 (10%)' in K.inner_text('#discTxt') and K.inner_text('#tot') == 'Rp28.800')
    rc = bayar(K)
    ok('struk berisi Subtotal dan Diskon', 'Subtotal' in rc and 'Diskon' in rc and '-3.200' in rc)
    add(K, 'SOT', 'Makanan'); add(K, 'EJR', 'Minuman')
    K.click('#discBtn'); K.fill('#dsV', '30')
    ok('diskon 30% (lewat batas 10%) meminta PIN owner/manager', K.is_visible('#dsPin'))
    K.fill('#dsPin', '1111'); K.click('#dsOk'); K.wait_for_function("document.getElementById('dsMsg').textContent.includes('PIN salah')", timeout=10000)
    ok('PIN kasir ditolak untuk persetujuan diskon', True)
    K.fill('#dsPin', '5555'); K.click('#dsOk'); K.wait_for_function("!document.getElementById('optOv').classList.contains('on')", timeout=10000)
    ok('PIN manager menyetujui: "disetujui Sari", total Rp16.100', 'disetujui Sari' in K.inner_text('#discTxt') and K.inner_text('#tot') == 'Rp16.100')
    K.click('#toCart') if K.is_visible('#toCart') else None; K.screenshot(path='/tmp/ss_diskon.png', full_page=True)
    bayar(K)
    t = wait_for(lambda: [r for r in ctl()['trx'] if r[12]], 15)
    ok('Sheet Transaksi: diskon 3.200 oleh kasir sendiri, 6.900 disetujui Sari', sorted((r[12], r[13]) for r in t) == [(3200, 'Dina'), (6900, 'Sari')])
    items = [r for r in ctl()['item'] if r[0] == t[-1][0]]
    ok('diskon dibagi ke tiap item (jumlahnya sama dengan diskon transaksi)', sum(int(r[10] or 0) for r in items) == t[-1][12])

    # ---------- 2. kasbon ----------
    add(K, 'SOT', 'Makanan'); K.click('#pay button[data-m=KASBON]')
    ok('metode Kasbon: nama pelanggan wajib, tombol simpan terkunci', K.is_disabled('#save') and 'nama pelanggan' in K.inner_text('#payWarn'))
    K.fill('#cust', 'Pak Budi'); K.fill('#kbWa', '0813-1111-2222'); K.click('#save')
    rc = K.inner_text('#rcpt'); K.click('#newTrx'); sync(K)
    ok('struk kasbon bertuliskan "belum dibayar"', 'KASBON' in rc and 'belum dibayar' in rc)
    kb = wait_for(lambda: ctl()['kasbon'], 10)
    ok('sheet Kasbon: Pak Budi Rp16.000 belum lunas, WA tersimpan', bool(kb) and kb[0][2] == 'Pak Budi' and kb[0][6] == 16000 and kb[0][3] == '6281311112222')
    K.click('button[data-v=riwayat]'); K.wait_for_selector('#kbList [data-kb]', timeout=10000)
    kid = K.get_attribute('#kbList [data-kb]', 'data-kb')
    ok('daftar kasbon di Riwayat + tombol ingatkan via WA', 'Pak Budi' in K.inner_text('#kbList') and K.locator('#kbList a[href^="https://wa.me/6281311112222"]').count() == 1)
    K.click(f'[data-kb="{kid}"]'); K.fill(f'[data-kbf="{kid}"] input', '10.000'); K.click(f'[data-kbf="{kid}"] [data-kbm=TUNAI]'); K.click(f'[data-kby="{kid}"]')
    K.wait_for_function("document.getElementById('kbList').textContent.includes('Rp6.000')", timeout=10000)
    K.screenshot(path='/tmp/ss_kasbon.png', full_page=True)
    ok('bayar sebagian Rp10.000 tunai: sisa Rp6.000', 'sudah dibayar Rp10.000' in K.inner_text('#kbList'))

    # ---------- 3. uang keluar dari laci ----------
    K.click('button[data-v=tutup]'); K.click('#klBox summary')
    K.fill('#klKet', 'beli galon'); K.fill('#klRp', '20.000'); K.click('#klGo')
    ok('uang keluar Rp20.000 tercatat tanpa PIN', 'beli galon' in K.inner_text('#klList'))
    K.fill('#klKet', 'isi gas'); K.fill('#klRp', '80.000'); K.click('#klGo')
    ok('uang keluar Rp80.000 (lewat batas Rp50.000) meminta PIN', K.is_visible('#klPin'))
    K.fill('#klPin', '1234'); K.click('#klGo'); K.wait_for_function("document.getElementById('klList').textContent.includes('isi gas')", timeout=10000)
    summ = K.inner_text('#sum'); K.screenshot(path='/tmp/ss_tutup.png', full_page=True)
    harus = 200000 + 28800 + 16100 + 10000 - 100000
    ok(f'ringkasan tutup shift: kasbon, pelunasan, uang keluar, seharusnya di laci {rp(harus)}',
       'Kasbon' in summ and 'Pelunasan kasbon tunai' in summ and '−Rp100.000' in summ and rp(harus) in summ)
    sync(K); kel = wait_for(lambda: len(ctl()['keluar']) == 2 and ctl()['keluar'], 10)
    ok('sheet Uang Keluar: 2 baris, yang besar disetujui Owner', bool(kel) and [r[7] for r in kel] == ['Dina', 'Owner'])
    K.fill('#laci', f'{harus:,}'.replace(',', '.')); K.click('#close'); sync(K)
    sh = wait_for(lambda: [r for r in ctl()['shift'] if r[2] == 'Dina'], 10)
    ok('Shift: selisih 0, uang keluar 100.000, kasbon 16.000, pelunasan 10.000', bool(sh) and sh[-1][10] == 0 and sh[-1][12:15] == [100000, 16000, 10000])
    ok('teks ringkasan untuk WA owner menyebut kasbon & uang keluar', 'Kasbon (belum dibayar)' in K.inner_text('#rkTxt') and 'Uang keluar laci' in K.inner_text('#rkTxt'))
    K.click('#toLogin'); K.fill('#lgPin', '1111'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)

    # ---------- 4. barcode ----------
    sync(K); K.fill('#q', BARCODE); K.press('#q', 'Enter')
    ok('scanner USB/ketik barcode + Enter: Es jeruk langsung masuk keranjang', 'Es jeruk' in K.inner_text('#cart') and K.input_value('#q') == '')
    K.click('#scanBtn'); K.wait_for_selector('#scanV', timeout=10000)
    K.wait_for_function("document.getElementById('scanV').readyState >= 2", timeout=10000)
    K.evaluate(f"window.__scanCode = '{BARCODE}'"); K.wait_for_function("document.querySelectorAll('#cart .row b')[0] && document.querySelector('#cart').textContent.includes('Es jeruk') && [...document.querySelectorAll('#cart .q b')].some(x => x.textContent === '2')", timeout=10000)
    ok('scan pakai kamera: Es jeruk bertambah jadi 2, kamera tetap terbuka untuk barang berikut', K.is_visible('#scanV'))
    K.evaluate("window.__scanCode = '0000000000000'"); K.wait_for_function("document.getElementById('toast') && document.getElementById('toast').textContent.includes('belum ada di Menu')", timeout=10000)
    ok('barcode tidak dikenal diberi tahu, tidak menambah apa pun', True)
    K.click('#scanStop')
    ok('kamera ditutup setelah Selesai', K.evaluate("!document.getElementById('optOv').classList.contains('on')"))

    # ---------- 5. printer Bluetooth ----------
    K.click('button[data-v=perangkat]'); K.click('#prGo'); K.wait_for_function("document.getElementById('prTxt').textContent.includes('RPP02N')", timeout=10000)
    ok('printer tersambung (layanan printer thermal diminta ke browser)', '000018f0-0000-1000-8000-00805f9b34fb' in json.dumps(K.evaluate('window.__btReq')))
    K.click('#prTest'); K.wait_for_function("window.__printed.length > 30", timeout=10000)
    raw = K.evaluate('window.__printed'); txt = bytes(x for x in raw if 32 <= x < 127 or x == 10).decode()
    ok('tes cetak: perintah ESC/POS (mulai ESC @) berisi nama toko', raw[:2] == [27, 64] and 'Warung Makan Contoh' in txt)
    K.screenshot(path='/tmp/ss_printer.png', full_page=True); K.click('#prAuto'); K.click('button[data-v=kasir]'); K.evaluate('window.__printed.length = 0')
    bayar(K)
    K.wait_for_function("window.__printed.length > 50", timeout=10000)
    txt = bytes(x for x in K.evaluate('window.__printed') if 32 <= x < 127 or x == 10).decode()
    ok('cetak otomatis setelah simpan: struk berisi Es jeruk dan TOTAL, tanpa huruf non-ASCII', 'Es jeruk' in txt and 'TOTAL' in txt and all(x < 128 for x in K.evaluate('window.__printed')))
    K.click('button[data-v=perangkat]'); K.click('#prW button[data-pw="48"]'); K.click('button[data-v=kasir]'); add(K, 'SOT', 'Makanan'); K.evaluate('window.__printed.length = 0'); bayar(K)
    K.wait_for_function("window.__printed.length > 50", timeout=10000)
    lines = bytes(x for x in K.evaluate('window.__printed') if 32 <= x < 127 or x == 10).decode().split('\n')
    ok('kertas 80 mm: baris struk selebar 48 karakter', max(len(l) for l in lines) == 48)

    # ---------- 6. QR meja ----------
    cO, O = page()
    O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo'); O.wait_for_selector('#v-pantau.on', timeout=10000)
    O.wait_for_function("document.getElementById('pBody').textContent.includes('Kasbon belum lunas')", timeout=10000)
    pb = O.inner_text('#pBody')
    ok('Pantau: kasbon belum lunas Rp6.000, diskon Rp10.100, uang keluar Rp100.000', 'Rp6.000' in pb and 'Rp10.100' in pb and 'Rp100.000' in pb)
    O.screenshot(path='/tmp/ss_pantau.png', full_page=True); O.click('#kbLoad'); O.wait_for_selector('#kbOwn [data-okb]', timeout=10000)
    O.click('#kbOwn [data-okb]'); O.click('#kbOwn [data-okby]'); O.wait_for_function("document.getElementById('pBody').textContent.includes('Lunas') || document.querySelector('#kbOwn') === null || !document.getElementById('pBody').textContent.includes('Pak Budi')", timeout=10000)
    ok('owner mencatat pelunasan transfer: kasbon Pak Budi lunas', wait_for(lambda: any(r[7] == 'Lunas' for r in ctl()['kasbon']), 10))
    O.click('#tabs button[data-v=online]'); O.fill('#qrN', '3')
    with cO.expect_page() as pi: O.click('#qrGo')
    Q = pi.value; Q.wait_for_load_state(); Q.wait_for_selector('.kartu svg', timeout=10000)
    ok('halaman QR: 3 kartu "Meja 1-3" siap cetak', Q.locator('.kartu').count() == 3 and 'Meja 3' in Q.inner_text('#isi'))
    Q.set_viewport_size({'width': 900, 'height': 1400}); Q.locator('.kartu >> nth=1').locator('svg').screenshot(path='/tmp/qr_meja2.png')
    isi = subprocess.run(['node', os.path.join(HERE, 'qrdecode.js'), '/tmp/qr_meja2.png'], capture_output=True, text=True).stdout
    harap = Q.evaluate("window.__qr.linkMeja(2)")
    ok('QR Meja 2 bisa dibaca dan berisi link pesan + meja 2', isi == harap and '/pesan.html#p=' in isi)
    Q.screenshot(path='/tmp/qr_halaman.png', full_page=True)
    cC, C = page(390, 844); C.goto(isi); C.wait_for_selector('#v-menu.on', timeout=10000)
    ok('pembeli scan QR: halaman pesan menampilkan "Meja 2"', C.inner_text('#mejaChip') == 'Meja 2')
    C.click('button[data-k=SOT]'); C.click('#optAdd'); C.click('#toCheckout')
    ok('checkout meja: tanpa pilihan tanggal/antar, WA opsional, bayar di kasir', C.is_hidden('#waktuBox') and C.is_hidden('#caraBox') and 'opsional' in C.inner_text('#waLbl') and 'Bayar di kasir' in C.inner_text('#bayar'))
    C.screenshot(path='/tmp/ss_pesan_meja.png', full_page=True); C.click('#bayar button[data-bayar=TUNAI]'); C.click('#kirim'); C.wait_for_selector('#v-done.on', timeout=10000)
    ok('pesanan meja terkirim tanpa nama & WA: "Meja 2", bayar di kasir', 'Meja 2' in C.inner_text('#doneBox') and 'di kasir' in C.inner_text('#doneBox'))
    C.click('#toMy'); C.wait_for_function("document.getElementById('myList').textContent.includes('Baru')", timeout=10000)
    ok('pembeli meja bisa cek status tanpa nomor WA', True)
    sync(K); K.click('#tabOnl'); K.wait_for_function("document.getElementById('onlList').textContent.includes('Meja 2')", timeout=10000)
    no = [r for r in ctl()['onl'] if r[14] == '2'][0][0]
    ok('kasir melihat pesanan bertanda Meja 2, tombol "Bayar di kasir"', 'Bayar di kasir' in K.inner_text('#onlList'))
    K.click(f'[data-ob="{no}"]'); K.wait_for_selector(f'[data-os=Siap][data-on="{no}"]', timeout=10000)
    ok('Sudah dibayar -> transaksi "Online Meja 2", tombol berikut "Siap diantar ke meja"', any(r[0] == no and r[5] == 'Online Meja 2' for r in ctl()['trx']) and 'diantar ke meja' in K.inner_text('#onlList'))

    # ---------- 7. ringkasan harian ----------
    O.click('#tabs button[data-v=notif]'); O.wait_for_selector('[data-ns=ringkasan]')
    ok('sakelar Ringkasan harian (jam 21.00) dan Kasbon ada di aplikasi Owner', 'jam 21.00' in O.inner_text('#nSet') and O.locator('[data-ns=kasbon]').count() == 1)
    ctl(run='ringkas'); O.click('#tabs button[data-v=pantau]'); O.click('#tabs button[data-v=notif]')
    O.wait_for_function("document.getElementById('nList').textContent.includes('Ringkasan')", timeout=10000)
    nl = O.inner_text('#nList')
    ok('ringkasan harian tercatat & tampil di daftar notifikasi owner (omzet, terlaris, uang keluar)', 'Ringkasan' in nl and 'Terlaris' in nl and 'Uang keluar laci Rp100.000' in nl)

    # izin "berjalan saat Anda tidak ada" belum dicentang -> owner diberi tahu; setelah izin, peringatan hilang
    ctl(jadwalerr='1'); O.reload(); O.wait_for_selector('#pushErr1:not([hidden])', timeout=10000)
    ok('jadwal ringkasan belum terpasang: Pantau memberi tahu cara memperbaikinya', 'Ringkasan harian otomatis belum terpasang' in O.inner_text('#pushErr1') and 'Izinkan' in O.inner_text('#pushErr1'))
    ctl(jadwalerr='0'); O.reload(); O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_timeout(1500)
    ok('setelah izin diberikan, peringatan hilang', O.is_hidden('#pushErr1'))
    K.screenshot(path='/tmp/fitur_kasir.png', full_page=True); O.screenshot(path='/tmp/fitur_owner.png', full_page=True)
    ok('tidak ada error JavaScript', not errs)
    if errs: print('   ', errs[:3])
    b.close()
print(f'\n{sum(passed)}/{len(passed)} uji fitur v1.4 lulus')
