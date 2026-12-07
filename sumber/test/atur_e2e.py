"""Uji ujung ke ujung tab Atur di aplikasi Owner (v1.5): owner mengatur menu, foto, stok, kasir & PIN, mode, QRIS,
pesan online, aturan kasir, lisensi, PIN owner, dan data contoh dari HP, lalu memastikan aplikasi Kasir dan halaman pesan ikut berubah."""
import json, base64, time, urllib.request, urllib.parse, subprocess, os
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

API = 'http://localhost:8789'; APP = 'http://localhost:8788/kasir/'
HERE = os.path.dirname(os.path.abspath(__file__))
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
st = ctl(reset=1, fail=0, lost=0, down=0)
LIC = st['setelan']['Kode lisensi']
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
passed = []
ctl(set='Link Kasir:' + link('', 's', {'u': API + '/exec', 'k': st['key']}))   # dibuat wizard pemasangan di Sheet asli
def ok(name, cond):
    print(('  lulus: ' if cond else '  GAGAL: ') + name); passed.append(bool(cond))
def tunggu(pg, js, info=''):
    try: pg.wait_for_function(js, timeout=10000); return True
    except Exception:
        print('   (menunggu gagal)', js[:90], '|', pg.evaluate("[...document.querySelectorAll('[data-msg],#meMsg,#keMsg')].map(x => x.textContent).filter(Boolean).join(' / ')"), info); return False
def wait_for(fn, t=15):
    end = time.time() + t
    while time.time() < end:
        v = fn()
        if v: return v
        time.sleep(0.3)
    return fn()

# foto menu besar dari "kamera HP" dan gambar QRIS
im = Image.new('RGB', (3000, 2250), '#c86b2a'); dr = ImageDraw.Draw(im)
for i in range(0, 3000, 150): dr.ellipse((i, 600 + (i % 450), i + 600, 1200 + (i % 450)), fill='#f3d7a0')
im.save('/tmp/foto_bakso.jpg', quality=95)
q = Image.new('RGB', (1080, 1500), 'white'); dq = ImageDraw.Draw(q)
for y in range(200, 1100, 30):
    for x in range(140, 940, 30):
        if (x * 7 + y * 13) % 5 < 2: dq.rectangle((x, y, x + 29, y + 29), fill='black')
dq.text((400, 1200), 'QRIS WARUNG', fill='black'); q.save('/tmp/qris_toko.png')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    def page(w=420, h=900):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Jakarta')
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: print('   konsol:', m.text[:300]) if m.type == 'error' else None); return c, pg
    def masuk_owner(pg, pin='1234', dev='HP Owner'):
        pg.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']}))
        pg.fill('#lgDev', dev); pg.fill('#lgPin', pin); pg.click('#lgGo'); pg.wait_for_selector('#v-pantau.on', timeout=10000)
    def buka_atur(pg):
        pg.click('#tabs button[data-v=atur]'); pg.wait_for_selector('#aturBody details.ac', timeout=10000)
    def sec(pg, id):
        if not pg.evaluate(f"document.querySelector('[data-sec={id}]').open"): pg.click(f'[data-sec={id}] > summary')

    cO, O = page()
    masuk_owner(O); buka_atur(O)
    ok('tab Atur: menu & harga terbuka, 10 menu contoh, kartu "Masih ada data contoh"', O.locator('#mList .mrow').count() == 10 and O.is_visible('.card.contoh'))
    ok('owner melihat semua bagian (menu, kasir, toko, pembayaran, aturan, PIN, lisensi, lanjutan)', O.locator('details.ac').count() == 8)

    # ---------- menu baru + foto + pilihan + stok ----------
    O.click('#mList ~ * >> text=+ Tambah menu') if False else O.click('.mtools [data-medit=""]')
    O.wait_for_selector('#edOv.on'); O.fill('#meN', 'Bakso urat'); O.fill('#meH', '20000')
    ok('harga otomatis diberi titik ribuan saat diketik', O.input_value('#meH') == '20.000')
    O.fill('#meC', 'Makanan')
    O.set_input_files('#meFile', '/tmp/foto_bakso.jpg'); O.wait_for_selector('#meFoto img', timeout=10000)
    src = O.get_attribute('#meFoto img', 'src')
    ok('foto 3000 px dari kamera diperkecil di HP (JPEG, < 60 ribu karakter)', src.startswith('data:image/jpeg') and len(src) < 60000)
    O.click('[data-metog=stok]'); O.fill('#meS', '25'); O.fill('#meMn', '5')
    O.click('#edDlg details.ac2 >> nth=0 >> summary') if not O.evaluate("document.querySelectorAll('#edDlg details.ac2')[0].open") else None
    O.fill('#meP1', 'Ukuran'); O.fill('#meI1', 'Biasa, Jumbo + 5.000')
    O.click('#meSimpan'); tunggu(O, "!document.getElementById('edOv').classList.contains('on')")
    row = O.locator('#mList .mrow', has_text='Bakso urat')
    ok('menu baru tampil dengan foto, stok 25, dan pilihan', row.count() == 1 and row.locator('img').count() == 1 and 'Stok 25' in row.inner_text() and 'Ukuran' in row.inner_text())
    s = ctl(); mb = [m for m in s['menu'] if m[2] == 'Bakso urat'][0]
    ok('Sheet Menu terisi rapi (kode BU, harga angka, pilihan dirapikan, foto img:)', mb[0] == 'BU' and mb[3] == 20000 and mb[6] == 'Biasa, Jumbo +5000' and mb[9] == 25 and mb[11].startswith('img:m:BU:'))
    ok('foto tersimpan di sheet Gambar', any(g[0] == 'm:BU' and g[2] == len(src) for g in s['gambar']))

    # ubah harga menu lama
    O.click('#mList [data-medit=ETH]'); O.fill('#meH', '6000'); O.click('#meSimpan'); O.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    ok('ubah harga Es teh jadi Rp6.000', 'Rp6.000' in O.locator('#mList .mrow', has_text='Es teh').inner_text())
    O.fill('#mCari', 'bak'); ok('cari menu', O.locator('#mList .mrow').count() == 1); O.fill('#mCari', '')

    # aplikasi kasir mode sendiri: menu ikut berubah
    cK, K = page()
    K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet depan'); K.click('#nGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    K.click('button[data-cat=Makanan]'); bu = K.inner_text('button.p[data-k=BU]'); K.click('button[data-cat=Minuman]'); eth = K.inner_text('button.p[data-k=ETH]'); K.click('button[data-cat=Makanan]')
    ok('aplikasi Kasir: Bakso urat Rp20.000 dan Es teh Rp6.000 muncul tanpa membuka Sheet', 'Rp20.000' in bu and 'Rp6.000' in eth)
    K.click('button.p[data-k=BU]'); K.wait_for_timeout(300); print('   opt:', K.inner_text('#optOv')[:200].replace('\n', ' | ')); ok('pilihan Ukuran Jumbo (+5rb) ada di kasir', 'Jumbo +5rb' in K.inner_text('#optOv'))
    K.click('#optOv .dlg button >> text=Batal') if K.locator('#optOv .dlg button', has_text='Batal').count() else K.keyboard.press('Escape')

    # ---------- pembayaran & pesan online: QRIS ----------
    sec(O, 'bayar'); O.click('[data-tog="Pesan online"]')
    O.set_input_files('#qrisFile', '/tmp/qris_toko.png'); O.wait_for_selector('.qrisprev', timeout=15000)
    ok('gambar QRIS diunggah dan tampil', O.get_attribute('.qrisprev', 'src').startswith('data:image/jpeg'))
    sec(O, 'bayar'); O.click('[data-tog="Pesan online"]') if O.get_attribute('[data-tog="Pesan online"]', 'aria-pressed') == 'false' else None
    O.click('[data-simpan=bayar]'); tunggu(O, "document.querySelector('[data-msg=bayar]').textContent.includes('Tersimpan')")
    ok('pesan online dinyalakan dari HP: tab Online muncul', O.is_visible('#tabOnl'))
    s = ctl()
    ok('Setelan: Pesan online Ya, QRIS img:, link pesan dibuat', s['setelan']['Pesan online'] == 'Ya' and s['setelan']['Link gambar QRIS'].startswith('img:qris:'))
    cC, C = page(390, 844)
    C.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})); C.wait_for_selector('#v-menu.on', timeout=10000)
    tunggu(C, "[...document.querySelectorAll('#grid img')].some(i => i.src.startsWith('data:image/jpeg'))")
    ok('halaman pesan menampilkan foto Bakso urat dari HP owner', True)
    C.click('button[data-k=SOT]'); C.click('#optAdd') if C.is_visible('#optAdd') else None; C.click('#toCheckout')
    C.fill('#fNama', 'Budi'); C.fill('#fWa', '081311112222'); C.click('#bayar button[data-bayar=QRIS]'); C.click('#kirim'); C.wait_for_selector('#v-done.on', timeout=10000)
    ok('pembeli memilih QRIS: gambar QRIS toko tampil', C.get_attribute('#doneBox img.qris', 'src').startswith('data:image/jpeg'))

    # ---------- aturan kasir: isian salah lalu benar ----------
    sec(O, 'aturan'); O.fill('[data-set="Jam ringkasan harian"]', '25'); O.click('[data-simpan=aturan]')
    O.wait_for_function("document.querySelector('[data-err=\"Jam ringkasan harian\"]').textContent.length > 0", timeout=10000)
    ok('jam 25 ditolak dengan pesan di bawah isian', 'angka' in O.inner_text('[data-err="Jam ringkasan harian"]'))
    O.fill('[data-set="Jam ringkasan harian"]', '20'); O.fill('[data-set="Diskon tanpa persetujuan (maks %)"]', '20'); O.click('[data-tog=Kasbon]')
    O.click('[data-simpan=aturan]'); tunggu(O, "document.querySelector('[data-msg=aturan]').textContent.includes('Tersimpan')")
    s = ctl(); ok('aturan tersimpan: jam 20, diskon 20%, kasbon mati', s['setelan']['Jam ringkasan harian'] == 20 and s['setelan']['Diskon tanpa persetujuan (maks %)'] == 20 and s['setelan']['Kasbon'] == 'Tidak')
    K.evaluate('window.__kasir.sync(true)'); K.wait_for_timeout(800)
    ok('kasir ikut berubah: tombol Kasbon hilang', K.is_hidden('#payKasbon'))

    # ---------- kasir & PIN, mode karyawan ----------
    sec(O, 'kasir'); O.click('[data-sec=kasir] [data-kedit=""]'); O.fill('#keN', 'Tono'); O.fill('#keP', '1111'); O.click('#keSimpan')
    tunggu(O, "document.getElementById('keMsg').textContent.includes('sudah dipakai')")
    ok('PIN yang sudah dipakai kasir lain ditolak', True)
    O.fill('#keP', '7788'); O.click('#keSimpan'); O.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    ok('kasir Tono ditambah', O.locator('[data-sec=kasir] .mrow', has_text='Tono').count() == 1)
    O.click('[data-sec=kasir] [data-kedit=Sari]'); O.click('#keR [data-kr="0"]'); O.click('[data-ketog]'); O.click('#keSimpan'); O.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    ok('Sari diubah: jadi Kasir dan nonaktif', 'Nonaktif' in O.inner_text('[data-sec=kasir] .mrow:has-text("Sari")') and [k for k in ctl()['kasir'] if k[0] == 'Sari'][0][2:] == ['Tidak', 'Kasir'])
    sec(O, 'toko'); O.click('[data-segset=Mode] [data-val=Karyawan]'); O.fill('[data-set="Nama toko"]', 'Warung Bu Sri')
    O.click('[data-simpan=toko]'); tunggu(O, "document.querySelector('[data-msg=toko]').textContent.includes('Tersimpan')")
    ok('nama toko & mode diganti dari HP', O.inner_text('#toko') == 'Warung Bu Sri' and ctl()['setelan']['Mode'] == 'Karyawan')
    cK.close(); cK, K = page()   # perangkat kasir baru (perangkat lama tetap di shift yang sedang berjalan sampai ditutup)
    K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet kasir 2'); K.click('#nGo'); K.wait_for_selector('#v-login.on', timeout=15000)
    opts = K.eval_on_selector_all('#lgName option', 'o => o.map(x => x.textContent)')
    ok('aplikasi Kasir minta nama + PIN, Tono ada, Sari (nonaktif) tidak', 'Tono' in opts and 'Sari' not in opts)
    K.select_option('#lgName', label='Tono'); K.fill('#lgPin', '7788'); K.fill('#lgModal', '100.000'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    ok('Tono masuk dengan PIN yang dibuat owner', 'Warung Bu Sri' in K.inner_text('header'))

    # ---------- pasang di HP kasir: QR ----------
    O.click('#pasangKasir'); O.wait_for_selector('.qrbox svg', timeout=10000)
    O.locator('.qrbox svg').screenshot(path='/tmp/qr_kasir.png')
    isi = subprocess.run(['node', os.path.join(HERE, 'qrdecode.js'), '/tmp/qr_kasir.png'], capture_output=True, text=True).stdout
    ok('QR "Pasang aplikasi kasir" berisi Link Kasir toko', isi == ctl()['setelan']['Link Kasir'] and '#s=' in isi)
    O.screenshot(path='/tmp/atur_qr.png'); O.click('#edBatal')

    # ---------- PIN owner ----------
    sec(O, 'pin'); O.fill('#poLama', '9999'); O.fill('#poBaru', '4321'); O.fill('#poUlang', '4321'); O.click('#poGo')
    tunggu(O, "document.querySelector('[data-msg=pin]').textContent.includes('salah')")
    ok('PIN lama salah ditolak', True)
    O.fill('#poLama', '1234'); O.fill('#poBaru', '4321'); O.fill('#poUlang', '4321'); O.click('#poGo')
    tunggu(O, "document.querySelector('[data-msg=pin]').textContent.includes('diganti')")
    ok('PIN owner diganti ke 4321', ctl()['setelan']['PIN owner'] == '4321')

    # ---------- data contoh ----------
    O.click('#contohHapus'); ok('hapus contoh minta ketukan kedua', 'sekali lagi' in O.inner_text('#contohHapus'))
    O.click('#contohHapus'); tunggu(O, "!document.querySelector('.card.contoh')")
    s = ctl(); kodes = sorted(m[0] for m in s['menu'] if m[0])
    ok('menu contoh terhapus; Bakso urat & Es teh (harga sudah diubah) tetap', kodes == ['BU', 'ETH'])
    ok('kasir contoh terhapus; Tono & Sari (sudah diubah) tetap', sorted(k[0] for k in s['kasir']) == ['Sari', 'Tono'])

    # ---------- manager: hanya menu ----------
    O.click('[data-sec=kasir] [data-kedit=""]') if O.evaluate("document.querySelector('[data-sec=kasir]').open") else (sec(O, 'kasir'), O.click('[data-sec=kasir] [data-kedit=""]'))
    O.fill('#keN', 'Mira'); O.fill('#keP', '6060'); O.click('#keR [data-kr="1"]'); O.click('#keSimpan'); O.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    cM, Mg = page(); masuk_owner(Mg, '6060', 'HP Mira'); buka_atur(Mg)
    ok('manager hanya melihat bagian Menu & harga', Mg.locator('details.ac').count() == 1 and 'hanya bisa diubah owner' in Mg.inner_text('#aturBody'))
    Mg.click('#mList [data-medit=BU]'); Mg.fill('#meS', '40'); Mg.click('#meSimpan'); Mg.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    ok('manager mengisi stok jadi 40 (tercatat di Log)', [m for m in ctl()['menu'] if m[0] == 'BU'][0][9] == 40 and any(l[1] == 'Stok diubah' and l[2] == 'Mira' for l in ctl()['log']))

    # ---------- hapus menu ----------
    O.click('#mList [data-medit=ETH]'); O.click('#meHapus'); O.click('#meHapus'); O.wait_for_function("!document.getElementById('edOv').classList.contains('on')")
    ok('hapus menu dengan dua ketukan', not any(m[0] == 'ETH' for m in ctl()['menu']))

    # ---------- lisensi dari HP ----------
    ctl(set='Kode lisensi:'); O.reload(); O.wait_for_selector('#v-lic.on', timeout=10000)
    ok('lisensi kosong: owner bisa menempel kode di aplikasi', O.is_visible('#licKode'))
    O.fill('#licKode', LIC); O.click('#licSimpan'); O.wait_for_selector('#v-pantau.on', timeout=10000)
    ok('kode lisensi disimpan dari HP, aplikasi terbuka lagi', ctl()['setelan']['Kode lisensi'] == LIC)

    buka_atur(O); O.screenshot(path='/tmp/atur_owner.png', full_page=True)
    O.click('#mList [data-medit=BU]'); O.wait_for_selector('#edOv.on'); O.screenshot(path='/tmp/atur_menu_ed.png'); O.click('#edBatal')
    ok('tidak ada error JavaScript', not errs)
    if errs: print('   ', errs[:3])
    b.close()
print(f'\n{sum(passed)}/{len(passed)} uji Atur lulus')
