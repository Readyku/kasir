"""Uji semua notifikasi: setiap kejadian dipicu lewat aplikasi Kasir, Owner, dan Pesan Online asli,
lalu dicek: (1) tercatat di sheet Notifikasi untuk peran yang benar, (2) push dikirim hanya ke HP yang berhak,
(3) service worker benar-benar menampilkan notifikasinya di HP owner / kasir, (4) sakelar di aplikasi Owner mematikannya,
(5) bila izin Google belum lengkap, owner diberi peringatan dan menu tes memulihkannya."""
import json, base64, time, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright

API = 'http://localhost:8789'
ORIGIN = 'http://localhost:8788'
APP = ORIGIN + '/kasir/'
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
def api_post(body):
    r = urllib.request.Request(API + '/exec', data=json.dumps(body).encode(), headers={'Content-Type': 'text/plain'})
    return json.loads(urllib.request.urlopen(r).read())
st = ctl(reset=1, fail=0, lost=0, down=0)
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
passed, hasil = [], []
def ok(name, cond):
    print(('  lulus: ' if cond else '  GAGAL: ') + name); passed.append(bool(cond))
def wait_for(fn, t=20):
    end = time.time() + t
    while time.time() < end:
        v = fn()
        if v: return v
        time.sleep(0.3)
    return fn()
OWN_EP, KAS_EP = 'https://fcm.googleapis.com/fcm/send/HP-OWNER', 'https://fcm.googleapis.com/fcm/send/TABLET-KASIR'

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    def page(w=400, h=860):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Jakarta'); c.grant_permissions(['notifications'], origin=ORIGIN)
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); return c, pg
    class Push:
        """Mengirim push kosong ke service worker halaman (seperti FCM) lalu membaca notifikasi yang tampil."""
        def __init__(self, ctx, pg):
            self.pg, self.cdp, regs = pg, ctx.new_cdp_session(pg), []
            self.cdp.on('ServiceWorker.workerRegistrationUpdated', lambda e: regs.extend(e['registrations']))
            self.cdp.send('ServiceWorker.enable')
            for _ in range(40):   # event CDP hanya diproses saat Playwright menunggu di halaman
                if any(r['scopeURL'].endswith('/kasir/') for r in regs): break
                pg.wait_for_timeout(250)
            self.reg = [r for r in regs if r['scopeURL'].endswith('/kasir/')][0]['registrationId']
        def tampil(self):
            self.pg.evaluate("navigator.serviceWorker.ready.then(r => r.getNotifications()).then(ns => ns.forEach(n => n.close()))")
            self.cdp.send('ServiceWorker.deliverPushMessage', {'origin': ORIGIN, 'registrationId': self.reg, 'data': ''})
            self.pg.wait_for_timeout(1200)
            return wait_for(lambda: self.pg.evaluate("navigator.serviceWorker.ready.then(r => r.getNotifications()).then(n => n.map(x => x.title + ' | ' + x.body))"), 8) or []
    nrow = lambda: len(ctl()['notif'])

    # ---------- persiapan: owner dan kasir sudah menyalakan notifikasi ----------
    ctl(mode='Karyawan', set='Pesan online:Ya'); ctl(stok='AYG:3', stokmin='AYG:2')
    cO, O = page(); O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.wait_for_selector('#v-login.on')
    O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo'); O.wait_for_selector('#v-pantau.on', timeout=10000)
    O.evaluate("""async () => { await navigator.serviceWorker.ready; const s = window.__owner.state();
        await RK.pushConn('owner', { u: s.conn.u, q: { o: s.conn.o, t: s.t }, since: Date.now() }); }""")
    tok = O.evaluate('window.__owner.state().t')
    api_post({'o': st['okey'], 't': tok, 'act': 'sub', 'sub': {'endpoint': OWN_EP}, 'dev': {'name': 'HP Owner'}})
    pO = Push(cO, O)

    cK, K = page(); K.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K.fill('#nName', 'Tablet depan'); K.click('#nGo')
    K.wait_for_selector('#v-login.on', timeout=10000); K.fill('#lgPin', '1111'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    K.evaluate("""async () => { await navigator.serviceWorker.ready; const s = window.__kasir.state();
        await RK.pushConn('kasir', { u: s.conn.u, q: { k: s.conn.k }, since: Date.now() }); }""")
    api_post({'k': st['key'], 'act': 'sub', 'sub': {'endpoint': KAS_EP}, 'dev': {'code': 'TDP', 'name': 'Tablet depan'}})
    pK = Push(cK, K)
    sync = lambda pg: pg.evaluate('window.__kasir.sync(true)')
    def sell(pg, k, cat):
        pg.click(f'button[data-cat={cat}]'); pg.click(f'button.p[data-k={k}]')
        if pg.is_visible('#optAdd'): pg.click('#optAdd')
        pg.click('#pay button[data-m=TUNAI]'); pg.click('#quick button >> nth=0'); pg.click('#save'); pg.click('#newTrx'); sync(pg)

    def cek(nama, judul, untuk, picu):
        """Picu kejadian, lalu cek Sheet, penerima push, dan notifikasi yang tampil di HP."""
        ctl(clearfetched=1); n0 = nrow(); picu()
        baru = wait_for(lambda: [n for n in ctl()['notif'][n0:] if judul in n[3]], 15)
        row = baru[0] if baru else None
        ok(f'{nama}: tercatat di sheet Notifikasi untuk "{untuk}"', bool(row) and row[1] == untuk)
        ep = set(ctl()['fetched'])
        harap = {OWN_EP} | ({KAS_EP} if 'kasir' in untuk else set())
        ok(f'{nama}: push hanya ke {"HP owner + tablet kasir" if "kasir" in untuk else "HP owner"}', harap <= ep and (KAS_EP in ep) == ('kasir' in untuk))
        so = pO.tampil(); ok(f'{nama}: tampil di HP owner', any(judul in x for x in so))
        sk = pK.tampil()
        if 'kasir' in untuk: ok(f'{nama}: tampil di tablet kasir', any(judul in x for x in sk))
        else: ok(f'{nama}: TIDAK tampil di tablet kasir', not any(judul in x for x in sk))
        hasil.append((nama, untuk, row[3] if row else '-', row[4] if row else '-'))

    # ---------- 1-3. penjualan dan stok ----------
    cek('Pesanan masuk', 'pesanan masuk', 'owner', lambda: sell(K, 'SOT', 'Makanan'))
    cek('Stok menipis', 'Stok menipis: Ayam geprek', 'owner,kasir', lambda: sell(K, 'AYG', 'Makanan'))
    cek('Stok habis', 'Stok habis: Ayam geprek', 'owner,kasir', lambda: (sell(K, 'AYG', 'Makanan'), sell(K, 'AYG', 'Makanan')))
    K.click('button[data-cat=Makanan]')
    ok('menu yang stoknya habis tampil "Habis" di Kasir', 'Habis' in K.inner_text('button.p[data-k=AYG]'))

    # ---------- 4. pesanan online dari pembeli ----------
    def pesan():
        cC, C = page(390, 844)
        C.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})); C.wait_for_selector('#v-menu.on', timeout=10000)
        C.click('button[data-k=NSG]'); C.click('#optAdd'); C.click('#toCheckout')
        C.fill('#fNama', 'Bu Ani'); C.fill('#fWa', '081234567890'); C.click('#bayar button[data-bayar=TRANSFER]'); C.click('#kirim')
        C.wait_for_selector('#v-done.on', timeout=10000); cC.close()
    cek('Pesanan online', 'Pesanan online', 'owner,kasir', pesan)
    sync(K); K.click('#tabOnl'); no = ctl()['onl'][-1][0]; K.wait_for_selector(f'[data-ob="{no}"]', timeout=10000)
    K.click(f'[data-ob="{no}"]'); K.wait_for_selector(f'[data-os=Siap][data-on="{no}"]', timeout=10000)
    ok('kasir yang masuk (sesi aktif) bisa menandai pesanan online Sudah dibayar', any(r[0] == no and r[4] == 'Dina' for r in ctl()['trx']))
    K.click('button[data-v=kasir]') if K.is_visible('button[data-v=kasir]') else None

    # ---------- 5-7. pembatalan dan PIN ----------
    def batal_dengan(pin):
        K.click('button[data-v=riwayat]')
        t = K.evaluate("window.__kasir.state().trx.find(t => t.st === 'OK' && t.sync && !t.settled && !String(t.id).startsWith('ONL')).id")
        K.click(f'button[data-x="{t}"]'); K.fill(f'[data-pinw="{t}"] input', pin); K.click(f'button[data-y="{t}"]')
        K.wait_for_function(f"document.querySelector('[data-pinm=\"{t}\"]') && document.querySelector('[data-pinm=\"{t}\"]').textContent.length > 0 || !document.querySelector('[data-pinw=\"{t}\"]')", timeout=10000)
        return t
    cek('Pembatalan', 'Pesanan dibatalkan', 'owner', lambda: batal_dengan('1234'))
    cek('PIN salah 3 kali', 'PIN salah 3 kali', 'owner', lambda: [batal_dengan('9999') for _ in range(3)])
    cek('PIN dikunci', 'PIN dikunci 15 menit', 'owner', lambda: [batal_dengan('9999') for _ in range(2)])
    ok('setelah 5 kali salah, perangkat terkunci 15 menit', 'dikunci' in K.inner_text('#v-riwayat'))

    # ---------- 8. selisih laci ----------
    def tutup():
        K.click('button[data-v=tutup]'); K.fill('#laci', '1'); K.click('#close'); sync(K); K.click('#toLogin')
    cek('Selisih laci', 'Selisih laci', 'owner', tutup)

    # ---------- 9-10. masuk ganda dan dikeluarkan ----------
    K.wait_for_selector('#v-login.on', timeout=10000); K.fill('#lgPin', '1111'); K.click('#lgGo'); K.wait_for_selector('#v-kasir.on', timeout=10000)
    cK2, K2 = page(); K2.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K2.fill('#nName', 'HP Rudi'); K2.click('#nGo'); K2.wait_for_selector('#v-login.on', timeout=10000)
    def ganda():
        K2.select_option('#lgName', 'Dina'); K2.fill('#lgPin', '1111'); K2.click('#lgGo')
        K2.wait_for_function("document.getElementById('lgWarn').textContent.includes('masih masuk')", timeout=10000)
    cek('Masuk ganda ditolak', 'Masuk ganda ditolak', 'owner', ganda)
    def keluarkan():
        O.click('#tabs button[data-v=kasir]'); O.wait_for_selector('[data-kick]', timeout=10000); O.click('[data-kick]'); O.click('[data-kick]')
        O.wait_for_function("document.getElementById('sesMsg').textContent.includes('dikeluarkan')", timeout=10000)
    cek('Kasir dikeluarkan owner', 'Dina dikeluarkan', 'owner', keluarkan)
    sync(K); K.wait_for_selector('#v-login.on', timeout=10000)
    ok('tablet Dina kembali ke layar masuk setelah dikeluarkan', 'dikeluarkan' in K.inner_text('#lgWarn'))

    # ---------- 11. masuk saat offline ----------
    def offline():
        cK2.set_offline(True); K2.select_option('#lgName', 'Rudi'); K2.fill('#lgPin', '2222'); K2.click('#lgGo'); K2.wait_for_selector('#v-kasir.on', timeout=10000)
        cK2.set_offline(False); sync(K2)
    cek('Masuk saat offline', 'Rudi masuk saat offline', 'owner', offline)

    # ---------- 12. sesi lama (kasir sudah masuk sebelum v1.3) ----------
    cK3, K3 = page(); K3.goto(link('', 's', {'u': API + '/exec', 'k': st['key']})); K3.fill('#nName', 'Tablet lama'); K3.click('#nGo'); K3.wait_for_selector('#v-login.on', timeout=10000)
    def lama():
        K3.evaluate("""() => { const S = JSON.parse(localStorage.getItem('kasirReadyku')); S.shift = { id: 'lama1', kasir: 'Sari', modal: 0, buka: '01/12/2026 08:00' };
            localStorage.setItem('kasirReadyku', JSON.stringify(S)); }""")
        K3.reload(); K3.wait_for_selector('#v-kasir.on', timeout=10000); sync(K3)
    cek('Sesi lama terdaftar', 'Sari masih memakai sesi lama', 'owner', lama)
    ok('sesi lama muncul di sheet Sesi sehingga bisa dikeluarkan owner', any(r[1] == 'Sari' and r[6] == 'Aktif' and 'Sesi lama' in r[7] for r in ctl()['sesi']))

    # ---------- 13. tes notifikasi dari menu Sheet ----------
    cek('Tes notifikasi (menu Sheet)', 'Tes notifikasi', 'owner,kasir', lambda: ctl(run='tes'))

    # ---------- 13b. fitur v1.4: kasbon, uang keluar, persetujuan, pesanan meja, ringkasan harian ----------
    def kasbon():
        K2.click('button[data-v=kasir]'); K2.click('button[data-cat=Makanan]'); K2.click('button.p[data-k=SOT]')
        K2.click('#pay button[data-m=KASBON]'); K2.fill('#cust', 'Pak Budi'); K2.click('#save'); K2.click('#newTrx'); sync(K2)
    cek('Kasbon baru', 'Kasbon Rp16.000 · Pak Budi', 'owner', kasbon)
    def lunas():
        K2.click('button[data-v=riwayat]'); K2.wait_for_selector('#kbList [data-kb]', timeout=10000); kid = K2.get_attribute('#kbList [data-kb]', 'data-kb')
        K2.click(f'[data-kb="{kid}"]'); K2.click(f'[data-kby="{kid}"]'); K2.wait_for_function("document.getElementById('kbList').textContent.includes('Tidak ada kasbon')", timeout=10000)
    cek('Kasbon dibayar', 'Kasbon dibayar Rp16.000', 'owner', lunas)
    def keluar(ket, jumlah, bebas=False):
        def f():
            K2.click('button[data-v=tutup]')
            if not K2.evaluate("document.getElementById('klBox').open"): K2.click('#klBox summary')
            if bebas: K2.evaluate("window.__kasir.state().cfg.kmax = 10000000")   # meniru aplikasi yang diakali
            K2.fill('#klKet', ket); K2.fill('#klRp', jumlah); K2.click('#klGo'); sync(K2)
        return f
    cek('Uang keluar laci', 'Uang keluar dari laci Rp20.000', 'owner', keluar('beli es batu', '20.000'))
    cek('Uang keluar tanpa izin', 'Uang keluar dari laci Rp90.000 tanpa persetujuan', 'owner', keluar('lain-lain', '90.000', True))
    def diskon_bebas():
        K2.click('button[data-v=kasir]'); K2.evaluate("window.__kasir.state().cfg.dmax = 100")
        K2.click('button[data-cat=Makanan]'); K2.click('button.p[data-k=SOT]'); K2.click('#discBtn'); K2.fill('#dsV', '50'); K2.click('#dsOk')
        K2.click('#pay button[data-m=TUNAI]'); K2.click('#quick button >> nth=0'); K2.click('#save'); K2.click('#newTrx'); sync(K2)
    cek('Diskon tanpa izin', 'Diskon tanpa persetujuan Rp8.000', 'owner', diskon_bebas)
    def meja():
        cC, C = page(390, 844)
        C.goto(link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey'], 'm': '4'})); C.wait_for_selector('#v-menu.on', timeout=10000)
        C.click('button[data-k=SOT]'); C.click('#optAdd'); C.click('#toCheckout'); C.click('#kirim'); C.wait_for_selector('#v-done.on', timeout=10000); cC.close()
    cek('Pesanan dari meja', 'Pesanan Meja 4 Rp16.000', 'owner,kasir', meja)
    cek('Ringkasan harian', 'Ringkasan ', 'owner', lambda: ctl(run='ringkas'))

    # ---------- 14. sakelar di aplikasi Owner ----------
    JENIS = ['pesanan', 'online', 'stok', 'batal', 'selisih', 'keamanan', 'kasbon', 'ringkasan']
    O.click('#tabs button[data-v=notif]'); O.wait_for_selector('[data-ns=pesanan]')
    for k in JENIS:
        O.click(f'[data-ns={k}]'); wait_for(lambda: O.get_attribute(f'[data-ns={k}]', 'aria-pressed') == 'false', 10)
    ok('owner mematikan kedelapan jenis notifikasi', all(O.get_attribute(f'[data-ns={k}]', 'aria-pressed') == 'false' for k in JENIS))
    ctl(stok='EJR:1', stokmin='EJR:1'); n0 = nrow(); ctl(clearfetched=1)
    sell(K2, 'EJR', 'Minuman')                       # pesanan + stok habis
    pesan()                                          # online
    api_post({'k': st['key'], 'act': 'login', 'nama': 'Rudi', 'pin': '0000', 'dev': {'code': 'X1', 'name': 'HP asing'}})
    api_post({'k': st['key'], 'act': 'login', 'nama': 'Rudi', 'pin': '0000', 'dev': {'code': 'X1', 'name': 'HP asing'}})
    api_post({'k': st['key'], 'act': 'login', 'nama': 'Rudi', 'pin': '0000', 'dev': {'code': 'X1', 'name': 'HP asing'}})   # keamanan
    K2.click('button[data-v=kasir]'); K2.click('button[data-cat=Makanan]'); K2.click('button.p[data-k=SOT]'); K2.click('#pay button[data-m=KASBON]'); K2.fill('#cust', 'Bu Tini'); K2.click('#save'); K2.click('#newTrx'); sync(K2)   # kasbon
    ctl(run='ringkas')                               # ringkasan
    K2.click('button[data-v=tutup]'); K2.fill('#laci', '1'); K2.click('#close'); sync(K2)      # selisih
    time.sleep(1)
    ok('semua jenis mati: tidak ada notifikasi baru dan tidak ada push terkirim', nrow() == n0 and not ctl()['fetched'])
    for k in JENIS:
        O.click(f'[data-ns={k}]'); wait_for(lambda: O.get_attribute(f'[data-ns={k}]', 'aria-pressed') == 'true', 10)

    # ---------- 15. izin Google belum lengkap -> owner diberi tahu -> menu tes memulihkan ----------
    ctl(fetchthrow='1'); K2.click('#toLogin'); K2.select_option('#lgName', 'Rudi'); K2.fill('#lgPin', '2222'); K2.click('#lgGo'); K2.wait_for_selector('#v-kasir.on', timeout=10000)
    sell(K2, 'SOT', 'Makanan')
    O.reload(); O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_selector('#pushErr1:not([hidden])', timeout=10000)
    ok('izin kurang: Pantau menampilkan peringatan + cara memperbaiki', 'Izinkan & tes notifikasi' in O.inner_text('#pushErr1'))
    ok('izin kurang: Log mencatat sekali dengan petunjuk', sum(1 for l in ctl()['log'] if l[1] == 'Push gagal') == 1)
    ctl(fetchthrow=''); ctl(run='tes')
    O.reload(); O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_timeout(1500)
    ok('setelah izin diberikan dan tes dijalankan, peringatan hilang', O.is_hidden('#pushErr1'))

    O.screenshot(path='/tmp/notif_owner.png', full_page=True)
    ok('tidak ada error JavaScript di semua halaman', not errs)
    if errs: print('   ', errs[:3])
    b.close()

print('\nRINGKASAN NOTIFIKASI')
for r in hasil: print(f'  {r[0]:<28} untuk {r[1]:<12} "{r[2]}" — {r[3]}')
print(f'\n{sum(passed)}/{len(passed)} uji notifikasi lulus')
json.dump(hasil, open('/tmp/notif_hasil.json', 'w'), ensure_ascii=False)
