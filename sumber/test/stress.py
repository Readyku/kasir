"""Uji beban: 100 menu, 5 perangkat, 10.000 pesanan, HP murah (CPU 6x lebih lambat)."""
import json, base64, time, urllib.request, urllib.parse, sys, statistics as stt
from playwright.sync_api import sync_playwright
API = 'http://localhost:8789'; APP = 'http://localhost:8788/kasir/'
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?' + urllib.parse.urlencode(kw)).read())
st = ctl(reset=1, fail=0, lost=0, down=0); ctl(menu=100)
link = APP + '#s=' + base64.urlsafe_b64encode(json.dumps({'u': API + '/exec', 'k': st['key']}).encode()).decode().rstrip('=')
R = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    devs = []
    for i in range(5):
        c = b.new_context(viewport={'width': 400, 'height': 860}); pg = c.new_page()
        pg.goto(link); pg.fill('#nName', f'Kasir {i+1}'); pg.click('#nGo'); pg.wait_for_selector('#v-kasir.on')
        devs.append(pg)
    A = devs[0]
    cdp = A.context.new_cdp_session(A); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6})
    R['menu_dimuat'] = A.evaluate('window.__kasir.state().cfg.menu.length')
    # waktu ketuk menu -> keranjang diperbarui (HP murah)
    def tap_ms(k):
        return A.evaluate("""k => { const t0 = performance.now(); document.querySelector('button.p[data-k="' + k + '"]').click();
            const d = document.getElementById('optAdd'); if (document.getElementById('optOv').classList.contains('on')) d.click(); return performance.now() - t0; }""", k)
    A.fill('#q', 'menu'); taps = []
    for i in range(30): taps.append(tap_ms('M' + str((i * 7) % 100 + 0).zfill(3)) if A.locator(f"button.p[data-k=M{str((i*7)%100).zfill(3)}]").count() else 0)
    R['ketuk_menu_ms_median'] = round(stt.median(taps), 1); R['ketuk_menu_ms_maks'] = round(max(taps), 1)
    keys = []
    for ch in 'nasi ayam':
        keys.append(A.evaluate("""ch => { const q = document.getElementById('q'); const t0 = performance.now(); q.value += ch; q.dispatchEvent(new Event('input')); return performance.now() - t0; }""", ch))
    R['cari_per_huruf_ms_median'] = round(stt.median(keys), 1)
    A.fill('#q', ''); A.click('#pay button[data-m=QRIS]')
    R['simpan_pesanan_ms'] = round(A.evaluate("() => { const t0 = performance.now(); document.getElementById('save').click(); return performance.now() - t0; }"), 1)
    A.click('#newTrx')
    # 2.000 pesanan menumpuk di perangkat (seharian offline), lalu ketuk menu
    A.context.set_offline(True)
    A.evaluate("""() => { const S = window.__kasir.state(); for (let i = 0; i < 2000; i++) { S.dev.seq++; const id = S.dev.code + '-' + String(S.dev.seq).padStart(5, '0');
        const t = {id, tgl: new Date().toISOString().slice(0,10), jam: '12:00', dev: S.dev.name, kasir: 'Owner', ot: 'Bungkus', cust: '', m: 'TUNAI', total: 5000, bayar: 5000, items: [{k: 'M00' + (i % 10), n: 'x', h: 5000, add: 0, lbl: [], note: '', q: 1}], st: 'OK'};
        S.trx.push(Object.assign({sync: false}, t)); S.q.push({kind: 'trx', eid: id, t}); } }""")
    A.evaluate('window.__kasir.sync(true)')   # menyimpan ke penyimpanan perangkat
    A.click('button[data-cat=Makanan]'); off = [tap_ms('M000') for _ in range(10)]
    R['ketuk_menu_ms_dengan_2000_antre'] = round(stt.median(off), 1)
    t0 = time.time(); A.reload(); A.wait_for_selector('#v-kasir.on', timeout=60000); R['buka_ulang_aplikasi_offline_2000_antre_dtk'] = round(time.time() - t0, 2); R['antre_setelah_buka_ulang'] = A.evaluate('window.__kasir.state().q.length')
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    A.context.set_offline(False)
    # 4 perangkat lain masing-masing 2.000 pesanan
    for i, pg in enumerate(devs[1:]):
        pg.evaluate("""n => { const S = window.__kasir.state(); for (let i = 0; i < n; i++) { S.dev.seq++; const id = S.dev.code + '-' + String(S.dev.seq).padStart(5, '0');
            const t = {id, tgl: new Date().toISOString().slice(0,10), jam: String(7 + i % 14).padStart(2, '0') + ':00', dev: S.dev.name, kasir: 'Owner', ot: 'Bungkus', cust: '', m: ['TUNAI','QRIS','TRANSFER'][i % 3], total: 7000, bayar: 7000,
              items: [{k: 'M0' + String(10 + i % 90).padStart(2, '0'), n: 'x', h: 7000, add: 0, lbl: [], note: '', q: 1}], st: 'OK'};
            S.trx.push(Object.assign({sync: false}, t)); S.q.push({kind: 'trx', eid: id, t}); } }""", 2000)
    t0 = time.time(); rounds = 0
    while any(pg.evaluate('window.__kasir.state().q.length') for pg in devs) and time.time() - t0 < 900:
        for pg in devs: pg.evaluate('window.__kasir.sync(true)')
        rounds += 1
    R['kirim_10000_pesanan_dtk'] = round(time.time() - t0, 1); R['putaran_sinkron'] = rounds
    s = ctl(); ids = [r[0] for r in s['trx']]
    R['pesanan_di_sheet'] = len(ids); R['dobel'] = len(ids) - len(set(ids)); R['baris_item'] = len(s['item'])
    b.close()
for k, v in R.items(): print(f'  {k}: {v}')
ok = R['pesanan_di_sheet'] == 10001 and R['dobel'] == 0
print('UJI BEBAN', 'LULUS' if ok else 'GAGAL'); sys.exit(0 if ok else 1)
