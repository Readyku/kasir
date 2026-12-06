"""Uji ujung ke ujung: aplikasi Kasir, Owner, dan Pesan Online asli + Code.gs asli (lewat tiruan Apps Script)."""
import json, base64, time, urllib.request, urllib.parse, sys
from playwright.sync_api import sync_playwright

API = 'http://localhost:8789'
APP = 'http://localhost:8788/kasir/'
def ctl(**kw):
    q = urllib.parse.urlencode(kw)
    return json.loads(urllib.request.urlopen(f'{API}/__ctl?{q}').read())
st = ctl(reset=1, fail=0, lost=0, down=0)
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
kasir_link = lambda k: link('', 's', {'u': API + '/exec', 'k': k})
owner_link = lambda: link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})
pesan_link = lambda: link('pesan.html', 'p', {'u': API + '/exec', 'p': st['pkey']})
passed = []
def ok(name, cond):
    print(('  lulus: ' if cond else '  GAGAL: ') + name); passed.append(bool(cond))
def wait_for(fn, t=30):
    end = time.time() + t
    while time.time() < end:
        v = fn()
        if v: return v
        time.sleep(0.4)
    return fn()
rp = lambda n: 'Rp' + f'{n:,}'.replace(',', '.')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    def page(w=400, h=860):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Jakarta'); pg = c.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e))); return c, pg
    def dev(name):
        c, pg = page(); pg.goto(kasir_link(st['key'])); pg.fill('#nName', name); pg.click('#nGo')
        pg.wait_for_selector('#v-kasir.on'); return c, pg
    sync = lambda pg: pg.evaluate('window.__kasir.sync(true)')
    q_len = lambda pg: pg.evaluate('window.__kasir.state().q.length')
    def sell(pg, k, pay='TUNAI', cat=None):
        if cat: pg.click(f'button[data-cat={cat}]')
        pg.click(f'button.p[data-k={k}]')
        if pg.is_visible('#optAdd'): pg.click('#optAdd')
        pg.click(f'#pay button[data-m={pay}]')
        if pay == 'TUNAI': pg.click('#quick button >> nth=0')
        pg.click('#save'); pg.click('#newTrx')

    # 1. sambung lewat link, pesanan dengan varian + catatan
    ctxA, A = dev('Tablet depan')
    ok('tersambung, lisensi sah, menu 10 item dari Sheet', A.locator('#grid .p').count() == 4 and A.evaluate('window.__kasir.state().cfg.menu.length') == 10)
    ok('link dihapus dari alamat setelah tersambung', '#s=' not in A.url)
    A.click('button.p[data-k=AYG]'); A.click("#optDlg button[data-vi='0'][data-oj='3']"); A.fill('#optNote', 'sambal dipisah'); A.click('#optAdd')
    A.click('button[data-cat=Minuman]'); A.click('button.p[data-k=EJR]'); A.click('button.p[data-k=EJR]')
    A.click('#quick button >> nth=1'); A.click('#save')
    rc = A.inner_text('#rcpt'); A.click('#newTrx')
    ok('struk berisi varian, catatan, kembalian', 'Lv 3' in rc and 'sambal dipisah' in rc and 'Kembali' in rc)
    s = wait_for(lambda: ctl()['trx'])
    ok('pesanan masuk Sheet (Transaksi + Item)', len(s) == 1 and s[0][8] == 32000 and len(ctl()['item']) == 2)

    # 2. cari menu + stok
    A.fill('#q', 'teh'); ok('cari "teh" menampilkan Es teh dari kategori lain', A.locator('#grid .p').count() == 1 and 'Es teh' in A.inner_text('#grid'))
    A.fill('#q', ''); A.click('button[data-cat=Tambahan]')
    ok('stok tampil di menu (Telur ceplok sisa 30)', 'Sisa 30' in A.inner_text('button.p[data-k=TLR]'))
    ctl(stok='TLR:2'); sync(A); A.click('button[data-cat=Tambahan]')
    A.click('button.p[data-k=TLR]'); A.click('button.p[data-k=TLR]')
    ok('stok di keranjang ikut dihitung -> Habis', 'Habis' in A.inner_text('button.p[data-k=TLR]'))
    A.click('button.p[data-k=TLR]', force=True); ok('ketuk menu habis tidak menambah keranjang', A.locator('#cart .row').count() == 1 and A.inner_text('#cart .row b') == '2')
    A.click('#pay button[data-m=QRIS]'); A.click('#save'); A.click('#newTrx'); sync(A)
    ok('stok di Sheet jadi 0 dan notifikasi stok habis dibuat', wait_for(lambda: [m for m in ctl()['menu'] if m[0] == 'TLR'][0][9] == 0) and any('habis: Telur' in n[3] for n in ctl()['notif']))
    ctl(stok='TLR:')

    # 3. offline, muat ulang aplikasi tanpa internet
    ctxA.set_offline(True)
    for i in range(3):
        sell(A, 'EJR', cat='Minuman')
    A.reload(); A.wait_for_selector('#v-kasir.on', timeout=10000)
    ok('aplikasi tetap terbuka saat offline setelah dimuat ulang', A.locator('#grid .p').count() > 0)
    sell(A, 'EJR', cat='Minuman'); sync(A)
    ok('4 pesanan offline tersimpan di perangkat, tidak hilang', q_len(A) == 4)
    ctxA.set_offline(False); sync(A)
    wait_for(lambda: q_len(A) == 0)
    ok('online lagi: semua masuk, antrean kosong', len(ctl()['trx']) == 6 and q_len(A) == 0)

    # 4. dua perangkat + server bermasalah
    ctxB, B = dev('HP Rudi')
    ctl(fail=0.35, lost=0.25)
    for pg in (A, B):
        pg.evaluate("""() => { const S = window.__kasir.state();
          for (let i = 0; i < 40; i++) { S.dev.seq++; const id = S.dev.code + '-' + String(S.dev.seq).padStart(4, '0');
            const t = {id, tgl: RK.today(), jam: '12:00', dev: S.dev.name, kasir: 'Owner', ot: 'Bungkus', cust: '', m: 'QRIS', total: 1000 + i, bayar: 1000 + i,
              items: [{k: 'KRP', n: 'Kerupuk', h: 1000 + i, add: 0, lbl: [], note: '', q: 1}], st: 'OK'};
            S.trx.push(Object.assign({sync: false}, t)); S.q.push({kind: 'trx', eid: id, t}); } }""")
    end = time.time() + 150
    while time.time() < end and (q_len(A) or q_len(B)):
        sync(A); sync(B); time.sleep(0.3)
    ctl(fail=0, lost=0)
    ids = [r[0] for r in ctl()['trx']]
    ok('server bermasalah 35% gagal + 25% balasan hilang: 86 pesanan, tidak ada dobel', len(ids) == 86 and len(set(ids)) == 86 and q_len(A) == 0 and q_len(B) == 0)

    # 5. owner ubah harga di Sheet
    ctl(price='EJR:9000'); sync(A); A.click('button[data-cat=Minuman]')
    ok('harga baru dari Sheet tampil di Kasir', 'Rp9.000' in A.inner_text('button.p[data-k=EJR]'))

    # 6. batal dicek di server
    A.click('button[data-v=riwayat]'); first = A.evaluate("window.__kasir.state().trx.find(t => t.st === 'OK' && t.sync && !t.settled).id")
    A.click(f'button[data-x="{first}"]'); A.fill(f'[data-pinw="{first}"] input', '1111'); A.click(f'button[data-y="{first}"]')
    A.wait_for_function(f"document.querySelector('[data-pinm=\"{first}\"]').textContent.includes('PIN salah')", timeout=10000)
    ok('PIN kasir tidak bisa membatalkan (dicek di server, sisa percobaan tampil)', 'sisa 4' in A.inner_text(f'[data-pinm="{first}"]'))
    A.fill(f'[data-pinw="{first}"] input', '5555'); A.click(f'button[data-y="{first}"]')
    ok('PIN manager membatalkan, tercatat di Sheet dan Log', wait_for(lambda: any(r[0] == first and r[10] == 'BATAL' for r in ctl()['trx'])) and any(l[1] == 'Batal' and l[2] == 'Sari' for l in ctl()['log']))
    cfgtxt = json.dumps(A.evaluate('window.__kasir.state().cfg'))
    ok('perangkat kasir tidak menyimpan PIN owner/manager', '"1234"' not in cfgtxt and '5555' not in cfgtxt and '"po"' not in cfgtxt)

    # 7. mode karyawan: masuk lewat server, satu kasir satu perangkat
    ctl(mode='Karyawan'); sync(A); A.wait_for_selector('#v-login.on', timeout=5000)
    ok('ganti ke Mode Karyawan dari Sheet -> minta masuk', A.is_visible('#v-login'))
    A.fill('#lgPin', '0000'); A.click('#lgGo'); A.wait_for_function("document.getElementById('lgWarn').textContent.includes('salah')"); ok('PIN kasir salah ditolak', True)
    A.fill('#lgPin', '1111'); A.click('#lgGo'); A.wait_for_selector('#v-kasir.on')
    ok('Dina masuk, sesi tercatat di sheet Sesi', any(r[1] == 'Dina' and r[6] == 'Aktif' for r in ctl()['sesi']))
    sync(B); B.wait_for_selector('#v-login.on', timeout=5000)
    B.select_option('#lgName', index=0); B.fill('#lgPin', '1111'); B.click('#lgGo')
    B.wait_for_function("document.getElementById('lgWarn').textContent.includes('masih masuk')", timeout=10000)
    ok('Dina tidak bisa masuk di perangkat kedua selama masih aktif', 'Tablet depan' in B.inner_text('#lgWarn'))
    sell(A, 'SOT', cat='Makanan'); sell(A, 'EJR', 'QRIS', cat='Minuman')
    A.click('button[data-v=tutup]'); summ = A.inner_text('#sum')
    ok('ringkasan shift: tunai 16.000, QRIS 9.000, laci 216.000', 'Rp16.000' in summ and 'Rp9.000' in summ and 'Rp216.000' in summ)
    A.fill('#laci', '215.000'); A.click('#close')
    ok('selisih laci terdeteksi -Rp1.000', '−Rp1.000' in A.inner_text('#rkTxt'))
    sync(A)
    ok('shift tercatat, sesi selesai, notifikasi selisih', wait_for(lambda: any(r[2] == 'Dina' and r[10] == -1000 for r in ctl()['shift'])) and not any(r[1] == 'Dina' and r[6] == 'Aktif' for r in ctl()['sesi']) and any('Selisih laci' in n[3] for n in ctl()['notif']))
    A.click('#toLogin')
    B.fill('#lgPin', '1111'); B.click('#lgGo'); B.wait_for_selector('#v-kasir.on', timeout=10000)
    ok('setelah tutup shift, Dina bisa masuk di perangkat lain', B.is_visible('#v-kasir'))

    # 8. aplikasi Owner terpisah
    ctxO, O = page()
    O.goto(owner_link()); O.wait_for_selector('#v-login.on')
    O.fill('#lgPin', '1111'); O.click('#lgGo'); O.wait_for_function("document.getElementById('lgWarn').textContent.includes('PIN salah')")
    ok('aplikasi Owner: PIN kasir ditolak', not O.is_visible('#v-pantau'))
    O.fill('#lgPin', '1234'); O.click('#lgGo'); O.wait_for_selector('#v-pantau.on', timeout=10000)
    O.wait_for_function("document.querySelector('#pBody .kpi.main b')", timeout=15000)
    exp = sum(r[8] for r in ctl()['trx'] if r[10] == 'OK')
    got = O.inner_text('#pBody .kpi.main b')
    ok(f'Pantau: omzet hari ini {rp(exp)} sama dengan Sheet (tampil {got})', got == rp(exp))
    ok('Pantau menampilkan kasir yang sedang masuk (Dina di HP Rudi)', 'Dina · HP Rudi' in O.inner_text('#pBody'))
    ctxX, X = page(); X.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['key']})); X.fill('#lgPin', '1234'); X.click('#lgGo')
    X.wait_for_function("document.getElementById('lgWarn').textContent.length > 5", timeout=10000)
    ok('kunci kasir tidak bisa membuka aplikasi Owner', not X.is_visible('#v-pantau')); ctxX.close()
    O.click('#tabs button[data-v=kasir]'); O.wait_for_selector('[data-kick]', timeout=10000)
    O.click('[data-kick]'); O.click('[data-kick]')
    O.wait_for_function("document.getElementById('sesMsg').textContent.includes('dikeluarkan')", timeout=10000)
    sync(B); B.wait_for_selector('#v-login.on', timeout=10000)
    ok('owner mengeluarkan Dina: perangkat kembali ke layar masuk dengan pesan', 'dikeluarkan' in B.inner_text('#lgWarn'))
    sync(B)
    ok('shift ditutup paksa tercatat "Dikeluarkan", Log mencatat siapa', wait_for(lambda: any(r[9] == 'Dikeluarkan' for r in ctl()['shift'])) and any(l[1] == 'Kasir dikeluarkan' and l[2] == 'Owner' for l in ctl()['log']))
    O.click('#tabs button[data-v=notif]'); O.wait_for_selector('[data-ns=pesanan]')
    O.wait_for_function("document.getElementById('nList').textContent.includes('dikeluarkan')", timeout=10000)
    ok('owner bisa mengatur jenis notifikasi; daftar notifikasi terakhir tampil', O.locator('[data-ns]:not([disabled])').count() == 6)
    O.click('[data-ns=pesanan]')
    ok('mematikan notif pesanan masuk tersimpan', wait_for(lambda: O.get_attribute('[data-ns=pesanan]', 'aria-pressed') == 'false', 10))
    O.click('[data-ns=pesanan]'); wait_for(lambda: O.get_attribute('[data-ns=pesanan]', 'aria-pressed') == 'true', 10)
    ctxM, Mg = page(); Mg.goto(owner_link()); Mg.fill('#lgDev', 'HP Sari'); Mg.fill('#lgPin', '5555'); Mg.click('#lgGo'); Mg.wait_for_selector('#v-pantau.on', timeout=10000)
    Mg.click('#tabs button[data-v=notif]'); Mg.wait_for_selector('[data-ns=pesanan]')
    ok('manager masuk aplikasi Owner, tapi tidak bisa mengubah pengaturan notifikasi', 'Manager: Sari' in Mg.inner_text('#who') and Mg.locator('[data-ns][disabled]').count() == 6)

    # 9. notifikasi: service worker menerima push lalu mengambil isinya dari Sheet
    ctxO.grant_permissions(['notifications'], origin='http://localhost:8788')
    O.goto(APP + 'owner.html'); O.wait_for_selector('#v-pantau.on', timeout=10000)
    O.evaluate("""async () => { await navigator.serviceWorker.ready; const s = window.__owner.state();
        await RK.pushConn('owner', { u: s.conn.u, q: { o: s.conn.o, t: s.t }, since: Date.now() - 1000 }); }""")
    ctl(mode='Sendiri'); sync(A); A.wait_for_selector('#v-kasir.on', timeout=10000); sell(A, 'SOT', cat='Makanan'); sync(A)
    cdp = ctxO.new_cdp_session(O); regs = []
    cdp.on('ServiceWorker.workerRegistrationUpdated', lambda e: regs.extend(e['registrations']))
    cdp.send('ServiceWorker.enable')
    for i in range(30):
        if any(r['scopeURL'].endswith('/kasir/') for r in regs): break
        O.wait_for_timeout(300)
    reg = [r for r in regs if r['scopeURL'].endswith('/kasir/')][0]
    cdp.send('ServiceWorker.deliverPushMessage', {'origin': 'http://localhost:8788', 'registrationId': reg['registrationId'], 'data': ''})
    shown = wait_for(lambda: O.evaluate("navigator.serviceWorker.ready.then(r => r.getNotifications()).then(n => n.map(x => x.title + ' | ' + x.body))"), 15)
    ok('push diterima service worker: notifikasi "pesanan masuk" tampil dengan isi dari Sheet', bool(shown) and any('pesanan masuk' in x for x in shown))
    if shown: print('    notifikasi:', shown)

    # 10. pesan online (pembeli) -> kasir -> owner
    ctl(set='Pesan online:Ya'); ctl(foto='AYG|https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view?usp=sharing'); ctl(stok='TLR:3')
    sync(A); A.wait_for_selector('#tabOnl:not([hidden])', timeout=10000)
    ok('tab Online muncul di Kasir saat pesan online dinyalakan', A.is_visible('#tabOnl'))
    ctxC, C = page(390, 844); fotoReq = []; C.on('request', lambda r: fotoReq.append(r.url) if 'thumbnail' in r.url else None); C.goto(pesan_link()); C.wait_for_selector('#v-menu.on', timeout=10000)
    ok('halaman pembeli: nama toko, foto dari link Drive', 'Warung Makan Contoh' in C.inner_text('#toko') and any('drive.google.com/thumbnail?id=1AbCdEfGhIjKlMnOpQrStUvWxYz012345' in u for u in fotoReq))
    C.click('button[data-k=NSG]'); C.click("#optDlg button[data-vi='0'][data-oj='1']"); C.click('[data-oq="1"]'); C.click('#optAdd')
    C.click('button[data-cat=Tambahan]'); C.click('button[data-k=TLR]')
    for i in range(4): C.click('[data-oq="1"]')
    C.click('#optAdd')
    ok('jumlah dibatasi sisa stok (Telur maks 3)', '5 item' in C.inner_text('#cN'))
    C.click('#toCheckout'); C.fill('#fNama', 'Bu Ani'); C.fill('#fWa', '081234567890'); C.fill('#fCat', 'tolong dibungkus rapi')
    C.click('#bayar button[data-bayar=TRANSFER]'); C.click('#kirim'); C.wait_for_selector('#v-done.on', timeout=10000)
    done = C.inner_text('#doneBox'); no = ctl()['onl'][0][0]
    ok(f'pesanan terkirim: nomor {no}, total Rp56.000, rekening tampil', no in done and 'Rp56.000' in done and 'BCA 1234567890' in done)
    wa = C.get_attribute('#doneBox a.btn', 'href')
    ok('tombol WA ke nomor WA toko berisi rincian pesanan', wa.startswith('https://wa.me/6281200000000?text=') and no in urllib.parse.unquote(wa))
    ok('stok dipesan di Sheet (Telur 3 -> 0) dan notifikasi online dibuat', [m for m in ctl()['menu'] if m[0] == 'TLR'][0][9] == 0 and any('Pesanan online' in n[3] for n in ctl()['notif']))
    sync(A); ok('badge pesanan online baru di Kasir', wait_for(lambda: A.inner_text('#onlBadge') == '1', 10))
    A.click('#tabOnl'); A.wait_for_selector(f'[data-ob="{no}"]', timeout=10000)
    ok('kasir melihat pesanan online lengkap', 'Bu Ani' in A.inner_text('#onlList') and 'tolong dibungkus rapi' in A.inner_text('#onlList'))
    A.click(f'[data-ob="{no}"]'); A.wait_for_selector(f'[data-os=Siap][data-on="{no}"]', timeout=10000)
    ok('Sudah dibayar -> jadi penjualan "Pesan Online" di Sheet', any(r[0] == no and r[3] == 'Pesan Online' and r[7] == 'TRANSFER' and r[8] == 56000 for r in ctl()['trx']))
    A.click(f'[data-os=Siap][data-on="{no}"]'); A.wait_for_selector(f'[data-os=Selesai][data-on="{no}"]', timeout=10000)
    C.click('#toMy'); C.wait_for_function("document.getElementById('myList').textContent.includes('Siap')", timeout=10000)
    ok('pembeli cek status: Siap', 'Siap' in C.inner_text('#myList'))
    A.click('button[data-v=tutup]'); ok('pesanan online yang dibayar ikut di ringkasan tutup kasir (transfer Rp56.000)', 'Rp56.000' in A.inner_text('#sum'))
    O.goto(APP + 'owner.html'); O.wait_for_selector('#v-pantau.on', timeout=10000); O.click('#tabOnl'); O.click('#onlSeg button[data-of="1"]')
    O.wait_for_function(f"document.getElementById('onlList').textContent.includes('{no}')", timeout=10000)
    ok('owner melihat pesanan online di aplikasi Owner', 'Bu Ani' in O.inner_text('#onlList'))
    C.screenshot(path='/tmp/e2e_pesan_done.png', full_page=True)
    C.click('#myBack'); C.wait_for_selector('#v-menu.on'); C.click('button[data-cat=""]'); C.screenshot(path='/tmp/e2e_pesan_menu.png', full_page=True)
    ctxD, D = page(390, 844); D.goto(pesan_link()); D.wait_for_selector('#v-menu.on', timeout=10000)
    D.click('button[data-k=SOT]'); D.click('#optAdd'); D.click('#toCheckout')
    ok('pembeli lain di HP lain: tidak ada riwayat dan form nama kosong', D.is_hidden('#myBtn') and D.input_value('#fNama') == '' and D.is_hidden('#siapaBox'))
    C.click('button[data-k=SOT]'); C.click('#optAdd'); C.click('#toCheckout')
    ok('HP yang sama: tampil "Memesan sebagai Bu Ani" dengan tombol Bukan saya', C.is_visible('#siapaBox') and 'Bu Ani' in C.inner_text('#siapaBox'))
    C.click('#gantiOrang')
    ok('Bukan saya: nama, WA, dan riwayat dihapus, keranjang tetap', C.input_value('#fNama') == '' and C.input_value('#fWa') == '' and C.evaluate("window.__pesan.state()[Object.keys(window.__pesan.state()).find(k => k !== 'conn')].my.length") == 0 and C.evaluate("window.__pesan.state()[Object.keys(window.__pesan.state()).find(k => k !== 'conn')].cart.length") == 1)
    C.evaluate("""() => { const M = window.__pesan.state(), k = Object.keys(M).find(x => x !== 'conn'); const lama = Date.now() - 5 * 864e5;
      M[k].my = [{ no: 'ONL-LAMA', total: 1, pesanan: 'x', ambil: '01/01/2026', w: lama, st: 'Selesai', wa4: '0000' }, { no: 'ONL-PO', total: 1, pesanan: 'y', ambil: '31/12/2030', w: lama, st: 'Baru', wa4: '0000' }];
      localStorage.setItem('readykuPesan', JSON.stringify(M)); }""")
    C.reload(); C.wait_for_selector('#v-menu.on', timeout=10000)
    ok('riwayat lama di HP otomatis dibersihkan, pesanan PO yang belum diambil tetap', [o['no'] for o in C.evaluate("Object.values(window.__pesan.state()).find(v => v && v.my).my")] == ['ONL-PO'])
    ctxD.close()

    # 11. lisensi
    ctl(lic='bad'); ctxL, L = page(); L.goto(kasir_link(st['key'])); L.fill('#nName', 'Tablet bajakan'); L.click('#nGo')
    L.wait_for_selector('#v-lic.on', timeout=10000)
    ok('lisensi untuk email lain: Kasir menolak dengan pesan jelas', 'orang.lain@gmail.com' in L.inner_text('#licMsg'))
    ctxP, P2 = page(); P2.goto(pesan_link()); P2.wait_for_selector('#v-err.on', timeout=10000)
    ok('halaman pesan online juga menolak', 'belum aktif' in P2.inner_text('#errH'))
    ctl(lic='ok'); L.click('#licRetry'); L.wait_for_selector('#v-kasir.on', timeout=10000); ok('lisensi diperbaiki -> Kasir jalan lagi', True)

    # 12. mode contoh
    ctxD, D = page(); D.goto(APP); D.click('#wDemo')
    D.click('button.p[data-k=SOT]'); D.click('#quick button >> nth=0'); D.click('#save')
    ok('mode contoh jalan tanpa Sheet', 'Soto ayam' in D.inner_text('#rcpt')); D.click('#newTrx')
    D.click('button[data-v=tutup]'); s1 = D.inner_text('#sum'); D.fill('#laci', '16.000'); D.click('#close'); s2 = D.inner_text('#sum')
    ok('mode contoh: tutup kasir mengosongkan rekap (1 -> 0 pesanan)', '1 pesanan sejak' in s1 and '0 pesanan sejak' in s2)
    O.set_viewport_size({'width': 1180, 'height': 820}); O.click('#tabs button[data-v=pantau]'); time.sleep(1.5); O.screenshot(path='/tmp/e2e_owner.png', full_page=True)
    ok('tidak ada error JavaScript', not errs)
    if errs: print(errs)
    b.close()
print(f'{sum(passed)}/{len(passed)} uji ujung ke ujung lulus')
sys.exit(0 if all(passed) else 1)
