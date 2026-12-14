"""mk_media.py -> html/promo.html + html/s01..s10.html (video vertikal 1080x1920, SFX saja, tanpa harga).
Semua angka di video diambil dari file Contoh ID (Dapur Mbak Lia, hari ini Kam 17 Des 2026) dan tangkapan layar asli template."""
import json, os, sys, re
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import geom
CROPS = '/home/claude/titip/assets/crops/ID/'
DIM = {f[:-4]: Image.open(CROPS + f).size for f in os.listdir(CROPS) if f.endswith('.png')}
APP = 'Titip Jual ke Warung & Toko'
SHEET = {'v_vis': 'Kunjungan', 'vi': 'Kunjungan', 'vi_one': 'Kunjungan', 'v_set': 'Setoran', 'st': 'Setoran', 'jd_table': 'Jadwal Keliling', 'jd_tiles': 'Jadwal Keliling',
         'jd_full': 'Jadwal Keliling', 'nt_doc': 'Nota', 'nt_wa': 'Nota', 'nt_table': 'Nota', 'nt_sum': 'Nota', 'kp_head': 'Kartu Mitra', 'kp_table': 'Kartu Mitra',
         'kp_full': 'Kartu Mitra', 'kp_prd': 'Kartu Mitra', 'mi': 'Mitra', 'mi_left': 'Mitra', 'mi_auto': 'Mitra', 'pr': 'Produk', 'hk': 'Harga Khusus', 'ex': 'Biaya Lain',
         'lp_month': 'Laporan', 'lp_mitra': 'Laporan', 'lp_prd': 'Laporan', 'set_top': 'Pengaturan', 'set_lists': 'Pengaturan', 'dash_tiles': 'Dashboard',
         'dash_chart': 'Dashboard', 'dash_lists': 'Dashboard', 'dash_full': 'Dashboard', 'home': 'Home'}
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
SLOGAN = 'Titip di banyak toko, setoran tetap beres'
NAMA = 'Titip Jual ke<br>Warung &amp; Toko'
BIZ = 'Dapur Mbak Lia'
def WA(nama, text): return f'<div style="font-weight:800;color:#0E7C6E;font-size:30px;margin-bottom:12px">WhatsApp · {nama}</div>{text}'
WA_ANI = WA('Bu Ani', f'Halo Bu Ani, nota titip {BIZ} 17 Des 2026: laku 26 pcs = <b>Rp95.000</b>. Dibayar Rp95.000, belum disetor Rp0. Stok di toko 27 pcs. Terima kasih')
WA_KAFE = WA('Mas Dimas · Kafe Kopi Senja', f'Halo Mas Dimas, saya dari {BIZ}. Saya mampir <b>hari ini</b> untuk cek titipan. Belum disetor <b>Rp97.500</b>. Terima kasih')

# baris Kunjungan terakhir di crop v_vis
V = dict(ani_molen15=2457, darmo_donat=2458, darmo_molen=2459, darmo_keripik=2460, sdn_donat=2461, kampus_donat=2465, ujang_molen=2469,
         ani_roti=2470, ani_donat=2471, ani_molen=2472, kop_keripik=2473, kop_kacang=2474, mm_keripik=2475, mm_kacang=2476)
VR = [ry('v_vis', 5), ry('v_vis', 2457, 2476)]
def vv(*cs): return [C('v_vis', c) for c in cs]
JR = [ry('jd_table', 12), ry('jd_table', 13, 21)]
def jd(*cs): return [C('jd_table', c) for c in cs]
LM = dict(ani=26, sdn=27, sari=28, kafe=29, darmo=30, kop=31, mm=32, kampus=33, sum=34, ujang=35)

videos = {}

# ---------------- PROMO 9:16, 55 dtk ----------------
videos['promo'] = dict(
    hook=dict(type='tanya', judul='Titip kue di<br>10 warung,<br><b>yang laku berapa?</b>', items=['Catatan di buku tulis', 'Setoran sering kurang', 'Kue basi tidak tercatat']),
    hookEnd=5.2,
    intro=dict(t=[5.2, 9.6], nama=NAMA, sub='Template Excel &amp; Google Sheets untuk yang titip jualan', chips=['Laku &amp; setoran otomatis', 'Basi jadi rugi yang kelihatan', 'Nota + pesan WhatsApp']),
    scenes=[
        dict(t=[9.6, 16.4], cap='Hitung sisa,<br><b>laku keluar sendiri</b>', win=grid(vv('D', 'E', 'K', 'M'), [ry('v_vis', 5), ry('v_vis', 2470, 2476)], top=430,
             hl=[HR(11.4, 'v_vis', V['ani_roti'], V['ani_molen']), HC(12.6, 'v_vis', 'K', V['ani_roti'], None, V['ani_molen'], t=True)]),
             badge=BADGE('WARUNG BU ANI · 17 DES', 95000, 13.4, 1150, 0)),
        dict(t=[16.4, 22.8], cap='Hari ini<br><b>mampir ke mana?</b>', win=grid(jd('C', 'F', 'G'), JR, top=430,
             hl=[HR(18.2, 'jd_table', 13), HR(18.8, 'jd_table', 14), HC(19.6, 'jd_table', 'G', 13, None, 14, t=True)]),
             chips=[['Jadwal ikut umur simpan kue', 20.2, 1400]]),
        dict(t=[22.8, 29.4], cap='Nota + WA<br><b>sekali klik</b>', win=dict(WR('nt_wa', 'B', 'J', 41, 51, dw=1000, top=420), end=25.4),
             wa=dict(text=WA_ANI, at=25.2, css='left:120px;width:840px;top:520px;font-size:40px'), chips=[['Teks nota rapi siap salin', 26.4, 1010]]),
        dict(t=[29.4, 35.8], cap='Setoran yang<br><b>belum masuk</b>', win=WR('dash_lists', 'K', 'N', 27, 31, dw=980, top=470,
             hl=[HR(31.0, 'dash_lists', 28), HR(31.4, 'dash_lists', 29), HC(32.0, 'dash_lists', 'N', 28, None, 31, t=True)]),
             badge=BADGE('BELUM DISETOR · 4 MITRA', 1547200, 32.6, 1050, 0)),
        dict(t=[35.8, 42.6], cap='Paling laris,<br><b>untungnya paling tipis</b>', win=grid([C('lp_mitra', 'B'), C('lp_mitra', 'D', 'E'), C('lp_mitra', 'L')], [ry('lp_mitra', 25), ry('lp_mitra', 26, 35)], dw=1000, top=430,
             hl=[HR(37.6, 'lp_mitra', LM['darmo']), HC(38.4, 'lp_mitra', 'E', LM['darmo'], t=True), HR(39.4, 'lp_mitra', LM['mm'])]),
             chips=[['Pak Darmo: 1.425 pcs basi setahun', 40.0, 1380]]),
        dict(t=[42.6, 47.2], cap='Laba bersih<br><b>tiap bulan</b>', win=WR('dash_tiles', 'F', 'L', 8, 16, dw=980, top=430,
             hl=[HC(43.8, 'dash_tiles', 'J', 13, 'L', 16, t=True)]),
             badge=BADGE('LABA BERSIH DESEMBER', 976100, 44.4, 1100, 0)),
    ],
    feat=dict(t=[47.2, 51.2], judul='Semua dalam <b>satu file</b>', items=['Stok di tiap toko', 'Laku otomatis', 'Harga titip / komisi %', 'Basi &amp; rugi', 'Jadwal keliling',
                                                                       'Nota + WA', 'Laba per toko', 'Bahasa ID / EN']),
    endAt=51.2, dur=55.0)

def short(hook, hookEnd, scenes, benefit, endAt):
    d = dict(hook=hook, hookEnd=hookEnd, scenes=scenes, endAt=endAt, dur=round(endAt + 3.0, 2))
    if benefit: d['benefit'] = benefit
    return d

# 01 laku otomatis
videos['s01'] = short(
    dict(type='tanya', judul='Titip 13 donat.<br><b>Yang laku berapa?</b>', items=['Hitung sisa di rak', 'Kurangi di kepala', 'Lupa dicatat']), 4.2,
    [dict(t=[4.2, 10.8], cap='Isi sisa<br><b>di rak saja</b>', win=grid(vv('D', 'E', 'F', 'H'), [ry('v_vis', 5), ry('v_vis', 2470, 2472)], top=520,
          hl=[HC(6.0, 'v_vis', 'E', V['ani_donat']), HC(6.8, 'v_vis', 'F', V['ani_donat']), HC(7.6, 'v_vis', 'H', V['ani_donat'], t=True)]),
          chips=[['Sisa 1, basi 1 ditarik, kirim 13', 8.4, 1000]]),
     dict(t=[10.8, 17.6], cap='Laku &amp; setoran<br><b>keluar sendiri</b>', win=grid(vv('D', 'J', 'K', 'L', 'M'), [ry('v_vis', 5), ry('v_vis', 2470, 2472)], top=520,
          hl=[HR(12.2, 'v_vis', V['ani_donat']), HC(13.0, 'v_vis', 'K', V['ani_donat'], t=True), HC(13.6, 'v_vis', 'M', V['ani_donat'], t=True)]),
          badge=BADGE('13 − 1 = 12 LAKU × 2.500', 30000, 14.4, 1050, 0))],
    dict(t=[17.6, 21.4], judul='Tidak ada lagi<br><b>hitung di kepala</b>', chips=['Stok sebelum otomatis', 'Harga titip / komisi', 'Cek ⚠ kalau salah hitung']), 21.4)

# 02 belum disetor
videos['s02'] = short(
    dict(type='chat', judul='Setoran<br><b>"nanti ya mbak"</b>', items=[['Mbak, uangnya minggu depan ya', 0], ['Yang kemarin juga belum, Pak', 1], ['Oh iya, nanti sekalian', 0]]), 4.0,
    [dict(t=[4.0, 10.8], cap='Catat uang<br><b>yang masuk saja</b>', win=grid([C('v_set', 'C'), C('v_set', 'D'), C('v_set', 'G')], [ry('v_set', 5), ry('v_set', 841, 849)], dw=1000, top=430,
          hl=[HR(5.8, 'v_set', 843), HC(6.6, 'v_set', 'G', 843, t=True), HR(7.4, 'v_set', 849), HC(8.0, 'v_set', 'G', 849, t=True)])),
     dict(t=[10.8, 17.4], cap='Siapa yang<br><b>belum setor</b>', win=WR('dash_lists', 'K', 'N', 27, 31, dw=980, top=480,
          hl=[HR(12.2, 'dash_lists', 28), HR(12.6, 'dash_lists', 29), HC(13.2, 'dash_lists', 'N', 28, None, 31, t=True)]),
          badge=BADGE('MASIH DI TANGAN 4 MITRA', 1547200, 14.0, 1050, 0))],
    dict(t=[17.4, 21.2], judul='Setoran ditunda,<br><b>tidak hilang</b>', chips=['Saldo berjalan per mitra', 'Setoran terakhir tanggal berapa', 'Merah kalau kelamaan']), 21.2)

# 03 basi = rugi
videos['s03'] = short(
    dict(type='angka', judul='Kue basi<br>bulan Desember', angka=227500, fmt='rp', ket='rugi modal yang tidak terasa'), 3.6,
    [dict(t=[3.6, 10.4], cap='Yang basi<br><b>ditarik, dicatat</b>', win=grid(vv('C', 'D', 'F', 'K'), [ry('v_vis', 5), ry('v_vis', 2457, 2462)], top=430,
          hl=[HR(5.4, 'v_vis', V['darmo_donat']), HC(6.0, 'v_vis', 'F', V['darmo_donat'], t=True), HR(6.8, 'v_vis', V['darmo_molen']), HC(7.4, 'v_vis', 'F', V['darmo_molen'], t=True)]),
          chips=[['7 donat + 4 molen basi dalam sekali kunjungan', 8.2, 1300]]),
     dict(t=[10.4, 17.0], cap='Rugi basi<br><b>kelihatan tiap bulan</b>', win=WR('dash_tiles', 'F', 'H', 13, 16, dw=760, top=560,
          hl=[HC(11.8, 'dash_tiles', 'F', 13, 'H', 16, t=True)]),
          badge=BADGE('121 PCS BASI · RUGI HPP', 227500, 12.8, 980, 0))],
    dict(t=[17.0, 20.8], judul='Tahu kue mana<br><b>yang harus dikurangi</b>', chips=['Basi per toko', 'Basi per produk', 'Tingkat laku %']), 20.8)

# 04 laris tapi tipis
videos['s04'] = short(
    dict(type='vs', judul='Toko paling laris<br><b>pasti paling untung?</b>', kiri=['Pak Darmo', 'Laku 2.732', 'Basi 1.425'], kanan=['Minimarket', 'Laku 1.136', 'Basi 4']), 3.8,
    [dict(t=[3.8, 10.8], cap='Laporan<br><b>per mitra</b>', win=grid([C('lp_mitra', 'B'), C('lp_mitra', 'D', 'F')], [ry('lp_mitra', 25), ry('lp_mitra', 26, 35)], dw=1000, top=430,
          hl=[HR(5.8, 'lp_mitra', LM['darmo']), HC(6.6, 'lp_mitra', 'E', LM['darmo'], 'F', t=True), HR(7.8, 'lp_mitra', LM['mm'])])),
     dict(t=[10.8, 17.4], cap='Lihat<br><b>labanya</b>', win=grid([C('lp_mitra', 'B'), C('lp_mitra', 'L')], [ry('lp_mitra', 25), ry('lp_mitra', 26, 35)], dw=820, top=430,
          hl=[HC(12.2, 'lp_mitra', 'L', LM['darmo'], t=True), HC(13.0, 'lp_mitra', 'L', LM['mm'], t=True)]),
          badge=BADGE('LABA PAK DARMO 2026', 637600, 14.0, 1500, 0))],
    dict(t=[17.4, 21.2], judul='Ramai belum tentu<br><b>untung</b>', chips=['Laba per toko', 'Basi per toko', 'Kurangi kiriman, bukan tambah']), 21.2)

# 05 jadwal keliling
videos['s05'] = short(
    dict(type='kalender', judul='Kamis pagi,<br><b>keliling ke mana dulu?</b>', bulan='DES 2026', tgl='17', ket='10 toko titipan'), 3.8,
    [dict(t=[3.8, 10.4], cap='Jadwal urut<br><b>yang paling mendesak</b>', win=grid(jd('C', 'F', 'G'), JR, top=430,
          hl=[HR(5.6, 'jd_table', 13), HC(6.4, 'jd_table', 'G', 13, t=True), HR(7.2, 'jd_table', 14), HC(7.8, 'jd_table', 'G', 14, t=True)])),
     dict(t=[10.4, 17.4], cap='Kabari mitra<br><b>lewat WhatsApp</b>', win=dict(grid(jd('C', 'G', 'M'), [ry('jd_table', 12), ry('jd_table', 13, 16)], top=430,
          hl=[HC(11.6, 'jd_table', 'M', 13, t=True)]), end=12.8),
          wa=dict(text=WA_KAFE, at=12.6, css='left:120px;width:840px;top:560px;font-size:40px'))],
    dict(t=[17.4, 21.2], judul='Tidak ada toko<br><b>yang kelewat</b>', chips=['Lewat · hari ini · besok', 'Stok &amp; setoran per toko', 'Pesan WA siap kirim']), 21.2)

# 06 nota WA
videos['s06'] = short(
    dict(type='notif', judul='Pemilik warung<br><b>minta nota</b>', items=[['Bu Ani', 'Mbak, notanya kirim ya', '#25a244'], ['Pak Joko', 'Yang laku berapa kemarin?', '#25a244'], ['Bu Sari', 'Setoran bulan ini berapa?', '#25a244']]), 3.8,
    [dict(t=[3.8, 10.8], cap='Pilih mitra,<br><b>nota jadi</b>', win=grid([C('nt_table', 'B'), C('nt_table', 'E', 'G')], [ry('nt_table', 12), ry('nt_table', 13, 15)], dw=980, top=520,
          hl=[HC(6.0, 'nt_table', 'E', 13, None, 15), HC(7.0, 'nt_table', 'G', 13, None, 15, t=True)]),
          badge=BADGE('NOTA WARUNG BU ANI', 95000, 8.0, 1000, 0)),
     dict(t=[10.8, 17.6], cap='Kirim lewat<br><b>WhatsApp</b>', win=dict(WR('nt_wa', 'B', 'J', 41, 51, dw=1000, top=420), end=13.0),
          wa=dict(text=WA_ANI, at=12.8, css='left:120px;width:840px;top:520px;font-size:40px'), chips=[['Teks rapi juga bisa disalin', 14.2, 1010]])],
    dict(t=[17.6, 21.4], judul='Nota rapi,<br><b>warung makin percaya</b>', chips=['Laku per produk', 'Belum disetor sebelumnya', 'Rekening tampil di nota']), 21.4)

# 07 komisi %
videos['s07'] = short(
    dict(type='tanya', judul='Toko minta<br><b>komisi 15%</b>', items=['Harga jual 12.000', 'Setornya berapa?', 'Hitung tiap kunjungan']), 4.0,
    [dict(t=[4.0, 10.6], cap='Atur skema<br><b>sekali per mitra</b>', win=grid([C('mi_left', 'B'), C('mi_left', 'G', 'H')], [ry('mi_left', 5), ry('mi_left', 6, 15)], dw=900, top=430,
          hl=[HR(5.8, 'mi_left', 12), HC(6.6, 'mi_left', 'G', 12, 'H', t=True), HR(7.4, 'mi_left', 8)])),
     dict(t=[10.6, 17.2], cap='Harga setor<br><b>dihitung sendiri</b>', win=grid(vv('D', 'K', 'L', 'M'), [ry('v_vis', 5), ry('v_vis', 2473, 2476)], top=480,
          hl=[HR(12.0, 'v_vis', V['mm_keripik']), HC(12.8, 'v_vis', 'L', V['mm_keripik'], t=True)]),
          badge=BADGE('12.000 − 15% KOMISI', 10200, 13.6, 1100, 0))],
    dict(t=[17.2, 21.0], judul='Warung &amp; minimarket,<br><b>satu file</b>', chips=['Harga titip tetap', 'Atau komisi %', 'Harga khusus per toko']), 21.0)

# 08 umur simpan -> jadwal
videos['s08'] = short(
    dict(type='kalender', judul='Donat cuma tahan<br><b>2 hari</b>', bulan='DES 2026', tgl='15', ket='Kirim donat ke Pak Darmo'), 3.8,
    [dict(t=[3.8, 10.4], cap='Isi umur simpan<br><b>tiap produk</b>', win=grid([C('pr', 'B'), C('pr', 'G')], [ry('pr', 5), ry('pr', 6, 11)], dw=860, top=470,
          hl=[HC(5.6, 'pr', 'G', 7, None, 9), HC(6.6, 'pr', 'G', 7, t=True)])),
     dict(t=[10.4, 17.0], cap='Jadwal<br><b>maju sendiri</b>', win=grid(jd('C', 'F', 'H'), [ry('jd_table', 12), ry('jd_table', 13, 19)], top=430,
          hl=[HR(11.8, 'jd_table', 14), HC(12.6, 'jd_table', 'H', 14), HC(13.2, 'jd_table', 'F', 14, t=True)]),
          chips=[['Rutin tiap 3 hari, donat 2 hari: datang 17 Des', 14.0, 1300]])],
    dict(t=[17.0, 20.8], judul='Datang sebelum<br><b>kue basi</b>', chips=['Umur simpan per produk', 'Jadwal per toko', 'Basi berkurang']), 20.8)

# 09 stok di toko
videos['s09'] = short(
    dict(type='angka', judul='Barang kamu<br>masih di rak toko', angka=1463600, fmt='rp', ket='244 pcs di 9 toko'), 3.6,
    [dict(t=[3.6, 10.4], cap='Stok tiap toko<br><b>tercatat</b>', win=grid([C('mi', 'B'), C('mi', 'O', 'P')], [ry('mi', 5), ry('mi', 6, 15)], dw=960, top=430,
          hl=[HC(5.6, 'mi', 'O', 6, None, 15), HC(6.6, 'mi', 'P', 8, t=True)])),
     dict(t=[10.4, 17.0], cap='Stok sekarang<br><b>tanpa ke toko</b>', win=grid(vv('C', 'D', 'N'), [ry('v_vis', 5), ry('v_vis', 2470, 2476)], top=470,
          hl=[HC(11.8, 'v_vis', 'N', V['ani_roti'], None, V['mm_kacang'], t=True)]),
          badge=BADGE('STOK DI TOKO', '244 pcs', 12.8, 1200))],
    dict(t=[17.0, 20.8], judul='Modalmu di rak orang,<br><b>tetap terpantau</b>', chips=['Stok per toko', 'Nilai stok', 'Tarik bagus saat berhenti']), 20.8)

# 10 laba setahun
videos['s10'] = short(
    dict(type='angka', judul='Laba bersih<br>titip jual 2026', angka=16526850, fmt='rp', ket='setelah HPP, basi, dan bensin'), 3.8,
    [dict(t=[3.8, 10.6], cap='Laporan<br><b>per bulan</b>', win=grid([C('lp_month', 'B'), C('lp_month', 'L', 'M')], [ry('lp_month', 8), ry('lp_month', 17, 21)], dw=980, top=480,
          hl=[HR(5.6, 'lp_month', 18), HC(7.0, 'lp_month', 'L', 21, t=True)])),
     dict(t=[10.6, 17.0], cap='Laku vs basi<br><b>setahun</b>', win=grid([C('lp_month', 'B'), C('lp_month', 'D', 'F')], [ry('lp_month', 8), ry('lp_month', 17, 21)], dw=980, top=480,
          hl=[HC(12.2, 'lp_month', 'F', 21, t=True)]),
          badge=BADGE('TINGKAT LAKU 2026', '87,9%', 13.0, 1100))],
    dict(t=[17.0, 20.8], judul='Tahu usaha titip<br><b>benar-benar untung</b>', chips=['Per bulan', 'Per toko', 'Per produk']), 20.8)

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
