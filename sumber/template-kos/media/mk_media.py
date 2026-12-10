"""mk_media.py -> html/promo.html + html/s01..s10.html (video vertikal 1080x1920, SFX saja, tanpa harga).
Semua angka di video diambil dari file Contoh ID (Kos Putri Melati, hari ini 15 Des 2026) dan tangkapan layar asli template."""
import json, os, sys, re
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import geom
CROPS = '/home/claude/kos/assets/crops/ID/'
DIM = {f[:-4]: Image.open(CROPS + f).size for f in os.listdir(CROPS) if f.endswith('.png')}
APP = 'Kelola Kos & Kontrakan'
SHEET = {'bl_table': 'Tagihan', 'bl_full': 'Tagihan', 'bl_tiles': 'Tagihan', 'kw_doc': 'Kuitansi', 'kw_wa': 'Kuitansi', 'kw_top': 'Kuitansi', 'kw_pay': 'Kuitansi',
         'kp_full': 'Kartu Penghuni', 'kp_head': 'Kartu Penghuni', 'kp_table': 'Kartu Penghuni', 'km': 'Kamar', 'tn_full': 'Penghuni', 'tn_full': 'Penghuni', 'tn_full': 'Penghuni',
         'mt': 'Meteran', 'py': 'Pembayaran', 'tl': 'Tagihan Lain', 'ex': 'Pengeluaran', 'lp_month': 'Laporan', 'lp_room': 'Laporan', 'set_top': 'Pengaturan',
         'set_lists': 'Pengaturan', 'set_rules': 'Pengaturan', 'dash_tiles': 'Dashboard', 'dash_chart': 'Dashboard', 'dash_lists': 'Dashboard', 'dash_full': 'Dashboard', 'dash_empty': 'Dashboard', 'home': 'Home'}
_G = {}
def g(name):
    if name not in _G: _G[name] = geom.G(name)
    return _G[name]
def ry(name, r0, r1=None): r1 = r1 or r0; return (g(name)['r'][r0][0], g(name)['r'][r1][1])
def cx(name, c0, c1=None): c1 = c1 or c0; return (g(name)['c'][c0][0], g(name)['c'][c1][1])
def C(name, c0, c1=None): return (*cx(name, c0, c1), name)


def win(src, vx, vy, vw, vh, dw=940, top=400, pan=None, hl=None, taps=None, delay=0.3, at=None, sign=None, left=None):
    sw, sh = DIM[src]
    w = dict(src=src, sw=sw, sh=sh, vx=vx, vy=vy, vw=vw, vh=vh, dw=dw, top=top, title=f'Readyku · {APP} · {SHEET.get(src, "")}',
             pan=pan or [], hl=hl or [], delay=delay)
    if taps: w['taps'] = taps
    if at is not None: w['at'] = at
    if sign: w['sign'] = sign
    if left is not None: w['left'] = left
    return w

def WR(src, c0, c1, r0, r1, **kw):   # window over a cell rectangle
    x0, x1 = cx(src, c0, c1); y0, y1 = ry(src, r0, r1)
    return win(src, x0, y0, x1 - x0, y1 - y0, **kw)

def H(at, x0, y0, x1, y1, end=None, t=False, src=None):
    d = dict(at=at, x0=x0, y0=y0, x1=x1, y1=y1)
    if end: d['end'] = end
    if t: d['t'] = 1
    if src: d['src'] = src
    return d

def HC(at, src, c0, r0, c1=None, r1=None, t=False, end=None):   # highlight cell(s)
    x0, x1 = cx(src, c0, c1); y0, y1 = ry(src, r0, r1)
    return H(at, x0, y0, x1, y1, end, t, src)

def HR(at, src, r0, r1=None, t=False, end=None):   # highlight full row(s) in a grid
    y0, y1 = ry(src, r0, r1); return H(at, 0, y0, 99999, y1, end, t, src)

def grid(cols, rows, src=None, dw=940, top=420, hl=None, sign=None, gap=12, left=None):
    s0 = src or cols[0][2]
    w = dict(cols=[list(c) for c in cols], rows=[list(r) for r in rows], src=s0, dw=dw, top=top, gap=gap, title=f'Readyku · {APP} · {SHEET.get(s0, "")}', hl=hl or [])
    if sign: w['sign'] = sign
    if left is not None: w['left'] = left
    return w

def BADGE(label, value, at, top, frm=None):
    d = dict(label=label, value=value, at=at, css=f'left:0;right:0;margin:0 auto;width:max-content;top:{top}px')
    if frm is not None: d['from'] = frm
    return d

CTA = 'Cek link di bio'
SLOGAN = 'Kamar terisi, tagihan beres'
NAMA = 'Kelola Kos &amp;<br>Kontrakan'
BIZ = 'Kos Putri Melati'
def WA(nama, text): return f'<div style="font-weight:800;color:#0E7C6E;font-size:30px;margin-bottom:12px">WhatsApp · {nama}</div>{text}'
WA_DEWI = WA('Dewi Lestari', f'Halo Dewi Lestari, tagihan kamar A02 Des 2026: <b>Rp850.000</b>. Jatuh tempo 10 Des 2026. Terima kasih - {BIZ}')
WA_ANISA = WA('Anisa Rahmawati', f'Halo Anisa Rahmawati, pembayaran kamar A07 Des 2026 <b>sudah LUNAS</b>. Terima kasih - {BIZ}')

# baris contoh di Tagihan Des 2026 (bl_table)
BL = dict(Rina=14, Dewi=15, Siti=16, Putri=17, Maya=18, Anisa=19, Fitri=20, Laras=21, Intan=22, Bambang=23, Eko=24, Wartini=25, Rudi=26)
BLR = [ry('bl_table', 13, 26)]
def bl(*cs): return [C('bl_table', c) for c in cs]
MT = dict(A07=12, A08=13, A09=14, A10=15)
TN = dict(Rina=6, Dewi=7, Siti=8, Novi=9, Putri=10, Yuli=11, Maya=12, Anisa=13, Fitri=14, Laras=15, Wulan=16, Intan=17, Bambang=18, Eko=19, Yoga=20, Wartini=21, Rudi=22)

videos = {}

# ---------------- PROMO 9:16, 55 dtk ----------------
videos['promo'] = dict(
    hook=dict(type='tanya', judul='Tanggal muda,<br>nagih kos<br><b>satu-satu?</b>', items=['Bayaran dicatat di buku', 'Lupa siapa yang belum bayar', 'Listrik dihitung manual']),
    hookEnd=5.2,
    intro=dict(t=[5.2, 9.6], nama=NAMA, sub='Template Excel &amp; Google Sheets untuk pemilik kos', chips=['Tagihan per penghuni otomatis', 'Denda &amp; listrik dihitung sendiri', 'Kuitansi + pesan WhatsApp']),
    scenes=[
        dict(t=[9.6, 16.0], cap='Siapa yang<br><b>belum bayar?</b>', win=grid(bl('C', 'D', 'P'), BLR, top=430,
             hl=[HR(11.6, 'bl_table', BL['Dewi']), HR(12.0, 'bl_table', BL['Siti']), HR(12.4, 'bl_table', BL['Rudi']), HC(13.4, 'bl_table', 'P', 14, None, 26, t=True)]),
             chips=[['Lunas · jatuh tempo · telat · nunggak', 13.8, 1460]]),
        dict(t=[16.0, 22.6], cap='Denda telat<br><b>otomatis</b>', win=grid(bl('D', 'F', 'G', 'K', 'M'), BLR, top=430,
             hl=[HR(17.6, 'bl_table', BL['Dewi'], end=19.8), HC(18.4, 'bl_table', 'K', BL['Dewi'], t=True)]),
             badge=BADGE('DEWI · TELAT 5 HARI', 850000, 19.6, 1180, 0)),
        dict(t=[22.6, 29.0], cap='Listrik per kWh<br><b>dari meteran</b>', win=grid([C('mt', 'B'), C('mt', 'C'), C('mt', 'O', 'P')], [ry('mt', 5), ry('mt', 12, 15)], top=470,
             hl=[HC(24.2, 'mt', 'O', MT['A07'], 'P'), ]),
             badge=BADGE('A07 · 108 KWH × RP1.500', 162000, 25.4, 1040, 0)),
        dict(t=[29.0, 35.6], cap='Riwayat bayar<br><b>per penghuni</b>', win=grid([C('kp_full', 'B'), C('kp_full', 'H'), C('kp_full', 'J', 'L')], [ry('kp_full', 13, 25)], top=430,
             hl=[HC(30.8, 'kp_full', 'H', 16), HC(31.1, 'kp_full', 'H', 19), HC(31.4, 'kp_full', 'H', 23), HR(32.2, 'kp_full', 25, t=True)]),
             chips=[['Bukti kalau ada selisih paham', 32.2, 1400]]),
        dict(t=[35.6, 42.0], cap='Kuitansi + WA<br><b>sekali klik</b>', win=dict(WR('kw_wa', 'I', 'I', 8, 25, dw=760, top=420, taps=[[37.0, 400, ry('kw_wa', 25)[0] + 30]]), end=38.0),
             wa=dict(text=WA_ANISA, at=37.8, css='left:140px;width:800px;top:520px;font-size:40px'), chips=[['Kuitansi LUNAS siap cetak', 38.8, 930]]),
        dict(t=[42.0, 47.0], cap='Laba bersih<br><b>kelihatan tiap bulan</b>', win=WR('dash_tiles', 'F', 'L', 8, 16, dw=980, top=430,
             hl=[HC(43.4, 'dash_tiles', 'F', 13, 'H', 16, t=True)]),
             badge=BADGE('LABA BERSIH DESEMBER', 7662500, 44.0, 1100, 0)),
    ],
    feat=dict(t=[47.0, 51.0], judul='Semua dalam <b>satu file</b>', items=['Tagihan otomatis', 'Bayar nyicil', 'Denda telat', 'Listrik meteran', 'Deposit', 'Kuitansi + WA',
                                                                       'Pengeluaran &amp; laba', 'Bahasa ID / EN']),
    endAt=51.0, dur=55.0)

# ---------------- 10 SHORTS ----------------
def short(hook, hookEnd, scenes, benefit, endAt):
    d = dict(hook=hook, hookEnd=hookEnd, scenes=scenes, endAt=endAt, dur=round(endAt + 3.0, 2))
    if benefit: d['benefit'] = benefit
    return d

# 01 status bayar
videos['s01'] = short(
    dict(type='tanya', judul='13 kamar terisi.<br><b>Siapa yang belum bayar?</b>', items=['Buka buku catatan', 'Scroll chat transfer', 'Tanya satu-satu']), 4.2,
    [dict(t=[4.2, 11.0], cap='Buka <b>Tagihan</b><br>bulan ini', win=grid(bl('C', 'D', 'P'), BLR, top=430,
          hl=[HC(6.2, 'bl_table', 'P', BL['Rina'], t=True), HC(6.6, 'bl_table', 'P', BL['Anisa'], t=True), HC(7.0, 'bl_table', 'P', BL['Fitri'], t=True),
              HR(8.2, 'bl_table', BL['Dewi']), HR(8.5, 'bl_table', BL['Siti']), HR(8.8, 'bl_table', BL['Rudi'])])),
     dict(t=[11.0, 17.0], cap='Ringkasannya<br><b>langsung ada</b>', win=grid([C('bl_tiles', 'L', 'N'), C('bl_tiles', 'O', 'Q')], [ry('bl_tiles', 8, 10)], dw=900, top=560,
          hl=[HC(12.4, 'bl_tiles', 'L', 8, 'N', 10, t=True)]),
          badge=BADGE('PENGHUNI LUNAS', '7 dari 13', 13.2, 820))],
    dict(t=[17.0, 21.0], judul='Tagih yang perlu,<br><b>tanpa salah orang</b>', chips=['Status per penghuni', 'Lunas · telat · nunggak', 'Tombol WA tagih']), 21.0)

# 02 denda telat
videos['s02'] = short(
    dict(type='kalender', judul='Lewat jatuh tempo,<br><b>dendanya berapa?</b>', bulan='DES 2026', tgl='10', ket='Jatuh tempo Dewi'), 3.8,
    [dict(t=[3.8, 9.8], cap='Atur sekali di<br><b>Pengaturan</b>', win=WR('set_rules', 'B', 'D', 12, 16, dw=940, top=500,
          hl=[HC(5.6, 'set_rules', 'B', 14, 'D'), HC(6.4, 'set_rules', 'B', 15, 'D', t=True)]),
          chips=[['Toleransi 3 hari, denda Rp50.000', 7.2, 1000]]),
     dict(t=[9.8, 16.6], cap='Denda masuk<br><b>tagihan sendiri</b>', win=grid(bl('D', 'F', 'G', 'K', 'M', 'P'), BLR, top=430,
          hl=[HR(11.2, 'bl_table', BL['Dewi']), HC(12.0, 'bl_table', 'K', BL['Dewi'], t=True), HC(12.4, 'bl_table', 'K', BL['Siti'], t=True), HC(12.8, 'bl_table', 'K', BL['Rudi'], t=True)]),
          badge=BADGE('TAGIHAN DEWI', 850000, 13.6, 1180, 800000))],
    dict(t=[16.6, 20.4], judul='Telat bayar,<br><b>aturannya jelas</b>', chips=['Sekali per tagihan sewa', 'Bisa tanpa denda (isi 0)', 'Tercatat di kuitansi']), 20.4)

# 03 listrik meteran
videos['s03'] = short(
    dict(type='angka', judul='Listrik kamar A07<br>bulan November', angka=162000, fmt='rp', ket='dihitung dari angka meteran'), 3.6,
    [dict(t=[3.6, 10.2], cap='Akhir bulan,<br><b>catat angka meteran</b>', win=grid([C('mt', 'B'), C('mt', 'C'), C('mt', 'N', 'P')], [ry('mt', 5), ry('mt', 12, 15)], top=470,
          hl=[HC(5.6, 'mt', 'O', MT['A07']), HC(6.4, 'mt', 'P', MT['A07'], t=True)]),
          badge=BADGE('4.308 − 4.200', '108 kWh', 7.4, 1040)),
     dict(t=[10.2, 16.8], cap='Otomatis masuk<br><b>tagihan Desember</b>', win=grid(bl('C', 'D', 'H', 'I', 'M'), BLR, top=430,
          hl=[HR(11.6, 'bl_table', BL['Anisa']), HC(12.4, 'bl_table', 'I', BL['Anisa'], t=True), HC(13.0, 'bl_table', 'I', BL['Fitri']), HC(13.3, 'bl_table', 'I', BL['Laras']), HC(13.6, 'bl_table', 'I', BL['Intan'])]))],
    dict(t=[16.8, 20.6], judul='Listrik adil,<br><b>tanpa debat</b>', chips=['Tarif per kWh bisa diatur', 'Meteran, termasuk, atau token', 'Penghuni baru: meter saat masuk']), 20.6)

# 04 bayar nyicil
videos['s04'] = short(
    dict(type='chat', judul='Penghuni<br><b>bayar nyicil?</b>', items=[['Bu, saya bayar 500 ribu dulu ya', 0], ['Sisanya kapan, Mbak?', 1], ['Minggu depan ya Bu', 0]]), 4.0,
    [dict(t=[4.0, 10.8], cap='Catat yang<br><b>masuk saja</b>', win=grid(bl('D', 'M', 'N', 'O', 'P'), BLR, top=430,
          hl=[HR(5.8, 'bl_table', BL['Siti']), HC(6.6, 'bl_table', 'N', BL['Siti'], t=True), HC(7.4, 'bl_table', 'O', BL['Siti'])]),
          badge=BADGE('SISA SITI', 350000, 8.0, 1180, 850000)),
     dict(t=[10.8, 17.0], cap='Sisa terbawa<br><b>ke bulan depan</b>', win=grid(bl('D', 'L', 'M', 'O', 'P'), BLR, top=430,
          hl=[HR(12.2, 'bl_table', BL['Rudi']), HC(13.0, 'bl_table', 'L', BL['Rudi'], t=True), HC(13.6, 'bl_table', 'P', BL['Rudi'])]),
          chips=[['Pembayaran menutup tagihan terlama dulu', 14.2, 1420]])],
    dict(t=[17.0, 20.8], judul='Nyicil berkali-kali,<br><b>sisanya tetap jelas</b>', chips=['Sisa setelah bayar', 'Nomor kuitansi otomatis', 'Bayar di muka juga bisa']), 20.8)

# 05 kuitansi + WA
videos['s05'] = short(
    dict(type='notif', judul='Penghuni minta<br><b>bukti bayar</b>', items=[['Anisa', 'Bu, kuitansi Desember bisa dikirim?', '#25a244'], ['Fitri', 'Sudah transfer ya Bu', '#25a244'], ['Eko', 'Galon 2x sudah masuk tagihan?', '#25a244']]), 3.8,
    [dict(t=[3.8, 11.0], cap='Pilih nama,<br><b>kuitansi jadi</b>', win=win('kw_doc', 0, 0, DIM['kw_doc'][0], 1750, dw=760, top=400,
          pan=[[4.1, 0, 0, 1], [6.6, 0, 0, 1], [8.6, 0, 950, 1]], hl=[H(6.0, *cx('kw_doc', 'B', 'D'), *ry('kw_doc', 10)), H(9.4, *cx('kw_doc', 'B', 'G'), *ry('kw_doc', 31), t=True)])),
     dict(t=[11.0, 17.6], cap='Kirim lewat <b>WhatsApp</b>', win=dict(WR('kw_wa', 'I', 'I', 8, 25, dw=760, top=420, taps=[[12.6, 400, ry('kw_wa', 25)[0] + 30]]), end=13.6),
          wa=dict(text=WA_ANISA, at=13.4, css='left:140px;width:800px;top:520px;font-size:40px'), chips=[['Teks rapi siap salin juga ada', 14.4, 930]])],
    dict(t=[17.6, 21.4], judul='Kuitansi rapi,<br><b>penghuni percaya</b>', chips=['TAGIHAN / LUNAS otomatis', 'Nomor kuitansi', 'Rekening tampil di bawah']), 21.4)

# 06 deposit
videos['s06'] = short(
    dict(type='vs', judul='Penghuni pindah,<br><b>deposit balik berapa?</b>', kiri=['Hitung manual', 'Lupa ada galon', 'Ribut di akhir'], kanan=['Otomatis', 'Potong kerusakan', 'Sisa jelas']), 3.8,
    [dict(t=[3.8, 10.4], cap='Kerusakan dicatat<br><b>di Tagihan Lain</b>', win=grid([C('tl', 'B'), C('tl', 'C'), C('tl', 'D'), C('tl', 'E')], [ry('tl', 5), ry('tl', 6, 13)], dw=980, top=470,
          hl=[HR(5.8, 'tl', 8), HR(6.3, 'tl', 9)])),
     dict(t=[10.4, 17.0], cap='Deposit kembali<br><b>dihitung sendiri</b>', win=grid([C('tn_full', 'B'), C('tn_full', 'J'), C('tn_full', 'U')], [ry('tn_full', 5), ry('tn_full', 6, 13)], top=430,
          hl=[HR(11.8, 'tn_full', TN['Novi'])]),
          badge=BADGE('DEPOSIT KEMBALI NOVI', 580000, 12.8, 1150, 750000))],
    dict(t=[17.0, 20.8], judul='Pindahan tanpa ribut,<br><b>angkanya jelas</b>', chips=['Deposit dipegang terpantau', 'Potong deposit untuk tunggakan', 'Tanggal dikembalikan']), 20.8)

# 07 kamar kosong & okupansi
videos['s07'] = short(
    dict(type='angka', judul='Kamar kosong<br>sejak September', angka=800000, fmt='rp', ket='sewa hilang tiap bulan'), 3.6,
    [dict(t=[3.6, 10.2], cap='Status kamar<br><b>terlihat jelas</b>', win=grid([C('km', 'B'), C('km', 'D'), C('km', 'J', 'L')], [ry('km', 5), ry('km', 6, 19)], top=430,
          hl=[HR(5.4, 'km', 9), HC(6.4, 'km', 'L', 9, t=True)])),
     dict(t=[10.2, 16.6], cap='Okupansi &amp; potensi<br><b>di Dashboard</b>', win=grid([C('dash_tiles', 'B', 'D'), C('dash_tiles', 'N', 'P')], [ry('dash_tiles', 8, 11), ry('dash_tiles', 13, 16)], top=440, dw=900,
          hl=[HC(11.6, 'dash_tiles', 'B', 8, 'D', 11), HC(12.6, 'dash_tiles', 'N', 13, 'P', 16, t=True)]),
          badge=BADGE('OKUPANSI DESEMBER', '92,9%', 13.4, 1100))],
    dict(t=[16.6, 20.4], judul='Kamar kosong,<br><b>cepat ketahuan</b>', chips=['Kosong sejak tanggal berapa', 'Okupansi per bulan', 'Daftar kamar kosong']), 20.4)

# 08 jatuh tempo beda-beda
videos['s08'] = short(
    dict(type='tanya', judul='Tanggal bayar<br><b>beda-beda tiap anak?</b>', items=['Masuk tgl 3, 10, 18, 25', 'Ada yang 3 bulanan', 'Ada yang bayar setahun']), 4.2,
    [dict(t=[4.2, 10.8], cap='Jatuh tempo<br><b>ikut tanggal masuk</b>', win=grid([C('tn_full', 'B'), C('tn_full', 'E', 'F'), C('tn_full', 'Q')], [ry('tn_full', 5), ry('tn_full', 6, 13)], top=430,
          hl=[HR(6.2, 'tn_full', TN['Maya']), HR(6.8, 'tn_full', TN['Laras'])])),
     dict(t=[10.8, 17.0], cap='Pengingat<br><b>7 hari ke depan</b>', win=WR('dash_lists', 'K', 'P', 29, 31, dw=1000, top=560,
          hl=[HC(12.2, 'dash_lists', 'K', 30, 'P', 31, t=True)]),
          badge=BADGE('LARAS · 6 BULAN', 7332000, 13.0, 1050, 0))],
    dict(t=[17.0, 20.8], judul='Tidak ada yang<br><b>kelewat ditagih</b>', chips=['Bulanan, 3, 6, 12 bulan', 'Atau tanggal tetap + prorata', 'Kontrak habis juga diingatkan']), 20.8)

# 09 laba bersih
videos['s09'] = short(
    dict(type='angka', judul='Laba bersih kos<br>tahun 2026', angka=125075000, fmt='rp', ket='uang masuk dikurangi semua biaya'), 3.8,
    [dict(t=[3.8, 10.6], cap='Laporan<br><b>per bulan</b>', win=grid([C('lp_month', 'B'), C('lp_month', 'N', 'O')], [ry('lp_month', 8, 10), ry('lp_month', 25, 26)], dw=1000, top=480,
          hl=[HR(5.6, 'lp_month', 10), HR(6.4, 'lp_month', 25), HC(7.6, 'lp_month', 'O', 26, t=True)])),
     dict(t=[10.6, 17.0], cap='Bersih<br><b>per kamar</b>', win=grid([C('lp_room', 'B'), C('lp_room', 'G'), C('lp_room', 'N', 'O')], [ry('lp_room', 34), ry('lp_room', 35, 48)], top=430,
          hl=[HC(12.2, 'lp_room', 'N', 35, 'O', 48, t=True), HR(13.4, 'lp_room', 38)]))],
    dict(t=[17.0, 20.8], judul='Tahu kos ini<br><b>benar-benar untung</b>', chips=['Pengeluaran per kategori', 'Margin &amp; okupansi', 'Biaya per kamar']), 20.8)

# 10 kontrakan tahunan
videos['s10'] = short(
    dict(type='kalender', judul='Kontrakan bayar setahun,<br><b>kapan tagih lagi?</b>', bulan='JUL 2027', tgl='1', ket='Tagihan berikutnya'), 3.8,
    [dict(t=[3.8, 10.6], cap='Siklus <b>Tahunan</b><br>dengan harga khusus', win=grid([C('tn_full', 'B'), C('tn_full', 'F', 'G')], [ry('tn_full', 5), ry('tn_full', 15, 22)], top=470,
          hl=[HR(5.8, 'tn_full', TN['Bambang']), HC(6.8, 'tn_full', 'G', TN['Bambang'], t=True)])),
     dict(t=[10.6, 17.0], cap='Tagihan berikutnya<br><b>sudah terjadwal</b>', win=grid([C('tn_full', 'P'), C('tn_full', 'Q', 'R')], [ry('tn_full', 5), ry('tn_full', 15, 22)], top=470,
          hl=[HR(12.0, 'tn_full', TN['Bambang']), HC(12.8, 'tn_full', 'R', TN['Bambang'], t=True)]),
          badge=BADGE('1 JUL 2027 · 12 × 1.400.000', 16800000, 13.6, 1120, 0))],
    dict(t=[17.0, 20.8], judul='Kos &amp; kontrakan,<br><b>satu file</b>', chips=['Tahunan, 6, 3 bulanan', 'Harga khusus per penghuni', 'Kontrak habis diingatkan']), 20.8)

TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1080px;height:1920px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=__DIMS__;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script src="../short.js"></script></body></html>"""
os.makedirs(os.path.join(HERE, 'html'), exist_ok=True)

def wbottom(w):
    if 'cols' in w:
        k = (w['dw'] - w['gap'] * (len(w['cols']) - 1)) / sum(c[1] - c[0] for c in w['cols'])
        dh = sum(r[1] - r[0] for r in w['rows']) * k + w['gap'] * (len(w['rows']) - 1)
    else: dh = w['vh'] * w['dw'] / w['vw']
    return w['top'] + 52 + dh

def place(v):   # badge/chip selalu di bawah jendela, tidak menimpa tabel
    for sc in v.get('scenes', []):
        if 'win' not in sc or sc['win'].get('end'): continue
        lo = int(wbottom(sc['win']) + 45)
        for key in ('badge', 'badge2'):
            if key in sc:
                top = int(re.search(r'top:(\d+)px', sc[key]['css']).group(1))
                if top < lo: sc[key]['css'] = sc[key]['css'].replace(f'top:{top}px', f'top:{lo}px')
        for ch in sc.get('chips', []):
            if ch[2] < lo: ch[2] = lo

def pill(o):
    if isinstance(o, dict): return {k: (o[k] if k in ('text', 'poin') else pill(o[k])) for k in o}
    if isinstance(o, list): return [pill(x) for x in o]
    if isinstance(o, str): return o.replace('<b>', '<b class="pill">')
    return o

if __name__ == '__main__':
    for k, v in videos.items():
        place(v); v = pill(v); videos[k] = v
        v.setdefault('nama', NAMA); v.setdefault('slogan', SLOGAN); v.setdefault('cta', CTA)
        open(os.path.join(HERE, 'html', k + '.html'), 'w').write((TPL % json.dumps(v, ensure_ascii=False)).replace('__DIMS__', json.dumps(DIM)))
        print(k, v['dur'])
