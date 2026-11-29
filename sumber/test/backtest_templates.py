"""Backtest tahap 2: tempel hasil ekspor Kasir Readyku ke 4 template Readyku asli,
hitung ulang dengan LibreOffice, lalu cocokkan angkanya dengan hitungan independen."""
import json, os, shutil, subprocess, sys, datetime as dt, glob
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
UP = '/mnt/user-data/uploads/'
OUT = os.path.join(HERE, 'bt'); os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, 'backtest-out.json')))
E = D['E']
fails = []
def ok(name, cond, info=''):
    print(('  lulus: ' if cond else '  GAGAL: ') + name + ('' if cond else '  ' + str(info)))
    if not cond: fails.append(name)
def tgl(s): y, m, d = map(int, s.split('-')); return dt.datetime(y, m, d)
def src(part): return glob.glob(UP + '*' + part + '*.xlsx')[0]

def recalc(path):
    prof = '/tmp/lo_bt_profile'
    if not os.path.exists(prof):
        os.makedirs(prof + '/user', exist_ok=True)
        open(prof + '/user/registrymodifications.xcu', 'w').write('''<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="ODFRecalcMode" oor:op="fuse"><value>0</value></prop></item>
</oor:items>''')
    od = os.path.join(OUT, 'calc'); os.makedirs(od, exist_ok=True)
    subprocess.run(['soffice', '-env:UserInstallation=file://' + prof, '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', od, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return openpyxl.load_workbook(os.path.join(od, os.path.basename(path)), data_only=True)

def paste(ws, row0, col0, rows):
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            if v == '' or v is None: continue
            if j == 0: v = tgl(v)
            ws.cell(row0 + i, col0 + j, v)

# ---------- 1. Manajer Stok Barang ----------
print('\n[1] Manajer Stok Barang')
f = os.path.join(OUT, 'Stok.xlsx'); shutil.copy(src('Manajer-Stok'), f)
wb = openpyxl.load_workbook(f)
bar = wb['Barang | Items']
skus = sorted(E['stok'])
names = {r[1]: (r[2], r[4]) for r in D['resep']}
for m in D['menu']: names.setdefault(m['k'], (m['n'], 'Pcs'))
AWAL = {s: 2000 for s in skus}
for i, s in enumerate(skus):
    r = 6 + i
    bar.cell(r, 2, s); bar.cell(r, 3, names[s][0]); bar.cell(r, 4, 'Makanan'); bar.cell(r, 5, names[s][1])
    bar.cell(r, 10, 1000); bar.cell(r, 11, 1500); bar.cell(r, 12, AWAL[s]); bar.cell(r, 13, 10)
trx = wb['Transaksi | Transactions']
paste(trx, 6, 3, D['stokRows'])
wb.save(f)
c = recalc(f); b = c['Barang | Items']; t = c['Transaksi | Transactions']
n = len(D['stokRows'])
cek = [t.cell(6 + i, 17).value for i in range(n)]
ok(f'{n} baris tertempel, semua status ✓', all(x == '✓' for x in cek), [x for x in cek if x != '✓'][:3])
for i, s in enumerate(skus):
    r = 6 + i; keluar, sisa = b.cell(r, 17).value, b.cell(r, 19).value
    ok(f'{s}: keluar {round(E["stok"][s], 2)} · sisa {round(AWAL[s] - E["stok"][s], 2)}',
       abs(keluar - E['stok'][s]) < 1e-6 and abs(sisa - (AWAL[s] - E['stok'][s])) < 1e-6, (keluar, sisa))

# ---------- 2. Buku Kas & Laba Rugi ----------
print('\n[2] Buku Kas & Laba Rugi')
f = os.path.join(OUT, 'BukuKas.xlsx'); shutil.copy(src('Buku-Kas'), f)
wb = openpyxl.load_workbook(f)
paste(wb['Buku Kas'], 6, 2, D['kasRows'])
wb.save(f)
c = recalc(f); k = c['Buku Kas']; lr = c['Laba Rugi']
n = len(D['kasRows'])
cek = [k.cell(6 + i, 15).value for i in range(n)]
ok(f'{n} baris tertempel, semua status ✓', all(x == '✓' for x in cek), [x for x in cek if x != '✓'][:3])
ok(f'Laba Rugi November (M7 Penjualan Produk) = Rp{E["omzet"]:,}', lr['M7'].value == E['omzet'], lr['M7'].value)
ok('Laba Rugi Total pendapatan (O16) = omzet kasir', lr['O16'].value == E['omzet'], lr['O16'].value)
ok('Bulan lain tetap 0', all(lr.cell(7, col).value == 0 for col in range(3, 13)))
saldo = {}
for i, r in enumerate(D['kasRows']): saldo[r[1]] = saldo.get(r[1], 0) + r[4]
ok('Saldo per akun cocok (Tunai/QRIS/Bank 1)', saldo == {'Kas Tunai': E['metode']['TUNAI'], 'QRIS / E-wallet': E['metode']['QRIS'], 'Bank 1': E['metode']['TRANSFER']}, saldo)
ok('Saldo berjalan baris terakhir = omzet', k.cell(5 + n, 14).value == E['omzet'], k.cell(5 + n, 14).value)

# ---------- 3. Kalkulator Profit Seller ----------
print('\n[3] Kalkulator Profit Seller')
f = os.path.join(OUT, 'Profit.xlsx'); shutil.copy(src('Profit-Seller'), f)
wb = openpyxl.load_workbook(f)
st = wb['Pengaturan | Settings']; st['B18'] = 'Toko Offline'; st['C18'] = 'Lainnya'
pr = wb['Produk | Products']
HPP = {}
for i, m in enumerate(D['menu']):
    HPP[m['k']] = round(m['h'] * 0.4)
    pr.cell(6 + i, 2, m['k']); pr.cell(6 + i, 3, m['n']); pr.cell(6 + i, 5, HPP[m['k']]); pr.cell(6 + i, 6, 0)
paste(wb['Pesanan | Orders'], 6, 2, D['profRows'])
wb.save(f)
c = recalc(f); p = c['Pesanan | Orders']
n = len(D['profRows'])
cek = [p.cell(6 + i, 23).value for i in range(n)]
ok(f'{n} baris tertempel, semua status ✓', all(x == '✓' for x in cek), [x for x in cek if x != '✓'][:3])
omz = sum(p.cell(6 + i, 16).value or 0 for i in range(n)); pot = sum(p.cell(6 + i, 17).value or 0 for i in range(n))
modal = sum(p.cell(6 + i, 19).value or 0 for i in range(n)); laba = sum(p.cell(6 + i, 20).value or 0 for i in range(n))
exp_modal = sum(r[4] * HPP[r[3]] for r in D['profRows'])
ok(f'Omzet Pesanan = Rp{E["omzet"]:,}', omz == E['omzet'], omz)
ok('Potongan platform 0 (toko offline)', pot == 0, pot)
ok(f'Modal (HPP) = Rp{exp_modal:,}', abs(modal - exp_modal) < 1, modal)
ok(f'Laba = omzet - modal = Rp{E["omzet"] - exp_modal:,}', abs(laba - (E['omzet'] - exp_modal)) < 1, laba)

# ---------- 4. Kalkulator HPP ----------
print('\n[4] Kalkulator HPP')
f = os.path.join(OUT, 'HPP.xlsx'); shutil.copy(src('Kalkulator-HPP'), f)
wb = openpyxl.load_workbook(f)
pd = wb['Produk | Products']
rows = [r for r in D['hppRows'] if r[4] == 'Cocok']
for i, r in enumerate(rows):
    pd.cell(6 + i, 2, r[0]); pd.cell(6 + i, 4, 1); pd.cell(6 + i, 5, 'porsi'); pd.cell(6 + i, 6, 5)
    pd.cell(6 + i, 7, r[1]); pd.cell(6 + i, 11, r[2])   # G = Terjual/Bulan, K = Harga Jual Sekarang
wb.save(f)
c = recalc(f); h = c['Produk | Products']
good = True
for i, r in enumerate(rows):
    R, S, AD = h.cell(6 + i, 18).value, h.cell(6 + i, 19).value, h.cell(6 + i, 30).value
    if not (R == r[2] and isinstance(S, (int, float)) and abs(AD - S * r[1]) < 1e-6): good = False; print('   ', r, R, S, AD)
ok(f'{len(rows)} produk: Harga dipakai = harga kasir, Profit/bulan = profit x terjual', good)

print(f'\nTemplate: {"SEMUA LULUS" if not fails else str(len(fails)) + " GAGAL"}')
sys.exit(1 if fails else 0)
