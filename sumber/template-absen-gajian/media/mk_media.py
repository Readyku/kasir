"""mk_media.py -> html/promo.html + html/s01..s10.html (video vertikal 1080x1920, SFX saja, tanpa harga).
Semua angka di video diambil dari file Contoh ID (P50 13-19 Des 2026) dan tangkapan layar asli template."""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
CROPS = '/home/claude/ag/assets/crops/ID/'
DIM = {f[:-4]: Image.open(CROPS + f).size for f in os.listdir(CROPS) if f.endswith('.png')}
APP = 'Absen & Gajian Karyawan'
SHEET = {'ab_week': 'Absen', 'lb_week': 'Lembur', 'kb_log': 'Kasbon & Bonus', 'kb_sum': 'Kasbon & Bonus', 'gj_left': 'Gajian', 'gj_right': 'Gajian',
         'gj_cash': 'Gajian', 'gj_tiles': 'Gajian', 'gj_namepay': 'Gajian', 'slip': 'Slip', 'slip_wa': 'Slip', 'slip_kas': 'Slip', 'slip_top': 'Slip',
         'thr': 'THR', 'tt': 'Tanda Terima', 'dash_tiles': 'Dashboard', 'dash_chart': 'Dashboard', 'set_codes': 'Pengaturan', 'emp': 'Karyawan'}


def win(src, vx, vy, vw, vh, dw=940, top=400, pan=None, hl=None, taps=None, delay=0.3, at=None, sign=None, left=None):
    sw, sh = DIM[src]
    w = dict(src=src, sw=sw, sh=sh, vx=vx, vy=vy, vw=vw, vh=vh, dw=dw, top=top, title=f'Readyku · {APP} · {SHEET.get(src, "")}',
             pan=pan or [], hl=hl or [], delay=delay)
    if taps: w['taps'] = taps
    if at is not None: w['at'] = at
    if sign: w['sign'] = sign
    if left is not None: w['left'] = left
    return w


def H(at, x0, y0, x1, y1, end=None, t=False):
    d = dict(at=at, x0=x0, y0=y0, x1=x1, y1=y1)
    if end: d['end'] = end
    if t: d['t'] = 1
    return d


def BADGE(label, value, at, top, frm=None):
    d = dict(label=label, value=value, at=at, css=f'left:0;right:0;margin:0 auto;width:max-content;top:{top}px')
    if frm is not None: d['from'] = frm
    return d


CTA = 'Cek link di bio'
SLOGAN = 'Gajian beres, karyawan tenang'
WA_DINA = ('<div style="font-weight:800;color:#0E7C6E;font-size:30px;margin-bottom:12px">WhatsApp · Dina Marlina</div>'
           'Halo Dina Marlina, gaji periode P50 13 Des - 19 Des 2026: <b>Rp700.000</b>. Sisa kasbon Rp200.000. Terima kasih - Warung Makan Bu Sri')

# Koordinat sumber (piksel tangkapan layar 300 dpi), diukur dari crop
GJ_ROWS = {'Sari': (258, 339), 'Dina': (339, 421), 'Rudi': (421, 502), 'Tini': (502, 583), 'Agus': (583, 664), 'Wawan': (664, 745), 'Darto': (745, 826), 'Yuni': (826, 907)}
GL = {'No': (7, 111), 'Nama': (111, 528), 'Jabatan': (528, 805), 'Skema': (805, 1013), 'Hadir': (1013, 1175), 'Dibayar': (1175, 1360), 'Upah': (1360, 1614),
      'Makan': (1614, 1845), 'Lembur': (1845, 2076), 'Tunj': (2076, 2308), 'Bonus': (2308, 2516), 'Kotor': (2516, 2770)}
GR = {'PotAbsen': (7, 238), 'PotLain': (238, 447), 'Cicilan': (447, 678), 'Bersih': (678, 932), 'DIBAYAR': (932, 1209), 'Cara': (1209, 1441), 'Sisa': (1441, 1672)}
AB = {'Tgl': (0, 280), 'Hari': (280, 415), 'Sari': (425, 542), 'Dina': (544, 663), 'Rudi': (665, 783), 'Tini': (785, 903), 'Agus': (905, 1023), 'Wawan': (1025, 1144), 'Darto': (1146, 1264), 'Yuni': (1266, 1384)}
AB_ROW = {'13': (969, 1031), '16': (1160, 1221), '17': (1221, 1284), '18': (1284, 1346), '19': (1348, 1409)}
LB = {'Tgl': (0, 271), 'Sari': (415, 535), 'Dina': (535, 664), 'Tini': (795, 924), 'Darto': (1182, 1311), 'Yuni': (1311, 1440)}
TT = {'Nama': (122, 632), 'Cara': (977, 1255), 'DIBAYAR': (1255, 1580), 'TTD': (1880, 2433)}
TT_ROW = {'Dina': (447, 553)}
THR = {'Nama': (122, 579), 'Masa': (1152, 1380), 'Upah': (1380, 1700), 'Dasar': (2021, 2319), 'Porsi': (2319, 2525), 'THR': (2525, 2845)}
THR_ROW = {'Wawan': (904, 984)}
SC = {'Kode': (250, 530), 'Arti': (786, 1152), 'Faktor': (1525, 1801), 'Pot': (2498, 2864)}
SC_ROW = {'T': (482, 545), 'half': (545, 607), 'A': (794, 856)}
SL_ROW = {'telat': (1388, 1451), 'cicilan': (1513, 1572), 'bayar': (1822, 1950)}
WA_ROW = {'cicilan': (843, 902), 'bayar': (906, 964), 'sisa': (968, 1027)}
KB_ROW = {'Dina': (900, 962)}


def grid(cols, rows, src=None, dw=940, top=420, hl=None, sign=None, gap=12, left=None):
    cols = [list(c) for c in cols]
    s0 = src or cols[0][2]
    w = dict(cols=cols, rows=[list(r) for r in rows], src=s0, dw=dw, top=top, gap=gap, title=f'Readyku · {APP} · {SHEET.get(s0, "")}', hl=hl or [])
    if sign: w['sign'] = sign
    if left is not None: w['left'] = left
    return w


def Hs(at, x0, y0, x1, y1, src=None, t=False, end=None):
    d = H(at, x0, y0, x1, y1, end, t)
    if src: d['src'] = src
    return d


def rowhl(at, y, t=False, end=None): return Hs(at, 0, y[0], 99999, y[1], t=t, end=end)
def gcell(at, cols, col, row, src, t=False, end=None): return Hs(at, cols[col][0], GJ_ROWS[row][0], cols[col][1], GJ_ROWS[row][1], src, t, end)
def gcol(at, cols, col, src, t=False, end=None): return Hs(at, cols[col][0], 258, cols[col][1], 907, src, t, end)
def acell(at, who, day): return H(at, AB[who][0], AB_ROW[day][0], AB[who][1], AB_ROW[day][1])


L_, R_ = 'gj_left', 'gj_right'
def gl(*names): return [(GL[n][0], GL[n][1], L_) for n in names]
def gr(*names): return [(GR[n][0], GR[n][1], R_) for n in names]
GJ_RS = [(68, 907)]
AB_GRID = dict(cols=[(0, 280, 'ab_week'), (425, 1384, 'ab_week')], rows=[(165, 597), (969, 1409)], dw=1000)
LB_GRID = dict(cols=[(0, 271, 'lb_week'), (415, 1440, 'lb_week')], rows=[(131, 597), (969, 1409)], dw=1000)
THR_RS = [(250, 1225)]

videos = {}

# ---------------- PROMO 9:16, ±55 dtk ----------------
videos['promo'] = dict(
    hook=dict(type='tanya', judul='Gajian Sabtu,<br>hitung manual<br><b>sampai malam?</b>', items=['Absen di buku tulis', 'Kasbon lupa dipotong', 'Uang amplop nggak pas']),
    hookEnd=5.2,
    intro=dict(t=[5.2, 9.6], nama='Absen &amp; Gajian<br>Karyawan', sub='Template Excel &amp; Google Sheets untuk UMKM', chips=['Harian · Tetap · Borongan', 'Kasbon dicicil otomatis', 'Slip gaji lewat WhatsApp']),
    scenes=[
        dict(t=[9.6, 15.4], cap='Absen cukup<br><b>satu huruf</b>', win=grid(**AB_GRID, top=420,
             hl=[acell(11.4, 'Dina', '16'), acell(11.8, 'Rudi', '17'), acell(12.2, 'Wawan', '17'), acell(12.6, 'Agus', '18')]),
             chips=[['T telat · A alpa · ½ setengah hari', 13.0, 1420]]),
        dict(t=[15.4, 24.0], cap='Gaji semua karyawan<br><b>langsung jadi</b>', win=grid(gl('Nama', 'Upah', 'Makan', 'Lembur') + gr('DIBAYAR'), GJ_RS, top=420,
             hl=[rowhl(17.4, GJ_ROWS['Dina'], end=20.4), gcol(20.6, GR, 'DIBAYAR', R_, t=True)]),
             badge=BADGE('TOTAL DIBAYAR MINGGU INI', 5389000, 21.0, 1120, 0)),
        dict(t=[24.0, 30.0], cap='Kasbon<br><b>dicicil otomatis</b>', win=win('kb_sum', 0, 140, 1056, 712, dw=940, top=430,
             hl=[H(25.5, 7, 344, 1048, 406), H(26.4, 7, 469, 1048, 531)]),
             chips=[['Dipotong tiap gajian sampai lunas', 27.2, 1260]]),
        dict(t=[30.0, 35.0], cap='Uang amplop<br><b>pecahannya pas</b>', win=win('gj_cash', 0, 0, 1176, 785, dw=960, top=430, hl=[H(31.3, 52, 158, 1168, 220)]),
             badge=BADGE('TOTAL TUNAI', 2779000, 32.0, 1150, 0)),
        dict(t=[35.0, 41.2], cap='Slip gaji<br><b>kirim lewat WA</b>', win=dict(win('slip_wa', 0, 220, 1309, 1119, dw=820, top=420, taps=[[36.6, 650, 1268]]), end=37.6),
             wa=dict(text=WA_DINA, at=37.4, css='left:140px;width:800px;top:520px;font-size:40px'), chips=[['Ringkasan gaji langsung terisi', 38.3, 930]]),
        dict(t=[41.2, 46.2], cap='THR Lebaran<br><b>sudah dihitung</b>', win=grid([(*THR['Nama'], 'thr'), (*THR['Masa'], 'thr'), (THR['Porsi'][0], THR['THR'][1], 'thr')], THR_RS, top=420,
             hl=[Hs(42.6, *THR['THR'][:1], 500, THR['THR'][1], 1225)]),
             badge=BADGE('TOTAL THR LEBARAN', 20649000, 43.2, 1110, 0)),
    ],
    feat=dict(t=[46.2, 50.6], judul='Semua dalam <b>satu file</b>', items=['Absen harian', 'Lembur jam &amp; pcs', 'Kasbon &amp; bonus', 'Slip + pesan WA', 'Tanda terima', 'THR prorata', 'Dashboard gaji', 'Bahasa ID / EN']),
    endAt=50.6, dur=55.0)

# ---------------- 10 SHORTS (satu fitur per video) ----------------
def short(hook, hookEnd, scenes, benefit, endAt):
    d = dict(hook=hook, hookEnd=hookEnd, scenes=scenes, endAt=endAt, dur=round(endAt + 3.0, 2))
    if benefit: d['benefit'] = benefit
    return d

videos['s01'] = short(
    dict(type='chat', judul='Karyawan kasbon,<br>lalu <b>lupa dipotong?</b>', items=[['Bu, boleh kasbon 500 ribu?', 0], ['Boleh. Dipotong 100 ribu tiap gajian ya', 1], ['Sisa kasbonku tinggal berapa, Bu?', 0]]), 4.0,
    [dict(t=[4.0, 10.4], cap='Catat sekali di<br><b>sheet Kasbon</b>', win=grid([(279, 1651, 'kb_log')], [(0, 197), (838, 1275)], top=440,
          hl=[H(6.2, 279, KB_ROW['Dina'][0], 1651, KB_ROW['Dina'][1])])),
     dict(t=[10.4, 16.6], cap='Sisa kasbon<br><b>terpantau</b>', win=win('kb_sum', 0, 140, 1056, 712, dw=940, top=430, hl=[H(11.8, 7, 344, 1048, 406)]),
          badge=BADGE('SISA KASBON DINA', 200000, 12.8, 1170, 300000)),
     dict(t=[16.6, 21.8], cap='Otomatis masuk<br><b>slip &amp; pesan WA</b>', win=win('slip_wa', 0, 220, 1309, 1119, dw=880, top=430,
          hl=[H(17.9, 8, *WA_ROW['cicilan'][:1], 1300, WA_ROW['cicilan'][1]), H(18.5, 8, WA_ROW['sisa'][0], 1300, WA_ROW['sisa'][1], t=True)]))],
    dict(t=[21.8, 25.4], judul='Kasbon beres,<br><b>tanpa catatan ganda</b>', chips=['Cicilan per gajian', 'Bisa bayar tunai juga', 'Lunas, potongan berhenti']), 25.4)

videos['s02'] = short(
    dict(type='angka', judul='Gaji 8 karyawan<br>minggu ini', angka=5389000, fmt='rp', ket='dihitung otomatis dari absen'), 3.6,
    [dict(t=[3.6, 10.6], cap='Pilih periode,<br><b>tabel langsung jadi</b>', win=grid(gl('Nama', 'Hadir', 'Upah', 'Makan', 'Lembur'), GJ_RS, top=430,
          hl=[rowhl(5.6, GJ_ROWS['Dina']), gcell(6.4, GL, 'Upah', 'Dina', L_, t=True), gcell(6.8, GL, 'Makan', 'Dina', L_, t=True), gcell(7.2, GL, 'Lembur', 'Dina', L_, t=True)])),
     dict(t=[10.6, 16.8], cap='Kolom <b>DIBAYAR</b><br>siap dibagikan', win=grid(gl('Nama') + gr('Cicilan', 'Bersih', 'DIBAYAR', 'Cara'), GJ_RS, top=430, hl=[gcol(11.9, GR, 'DIBAYAR', R_)]),
          badge=BADGE('TOTAL DIBAYAR', 5389000, 13.0, 1150, 0))],
    dict(t=[16.8, 20.6], judul='Semua skema upah<br><b>dalam satu tabel</b>', chips=['Harian, Tetap, Borongan', 'Uang makan &amp; lembur', 'Potongan &amp; cicilan kasbon']), 20.6)

videos['s03'] = short(
    dict(type='tanya', judul='Mau ke bank,<br><b>tukar berapa lembar?</b>', items=['Hitung pecahan manual', 'Kembalian kurang', 'Amplop salah isi']), 3.8,
    [dict(t=[3.8, 9.8], cap='Tahu siapa yang<br><b>dibayar tunai</b>', win=grid(gl('Nama') + gr('DIBAYAR', 'Cara'), GJ_RS, top=420, hl=[gcol(5.2, GR, 'Cara', R_)])),
     dict(t=[9.8, 16.6], cap='Pecahan uang<br><b>langsung dihitung</b>', win=win('gj_cash', 0, 0, 1176, 785, dw=960, top=430, hl=[H(11.2, 52, 158, 1168, 220), H(11.9, 52, 283, 1168, 345)]),
          badge=BADGE('TOTAL TUNAI', 2779000, 12.8, 1150, 0))],
    dict(t=[16.6, 20.4], judul='Ke bank bawa<br><b>daftar pecahan</b>', chips=['Lembar per pecahan', 'Total pas dengan gaji', 'Tanpa kalkulator']), 20.4)

videos['s04'] = short(
    dict(type='tanya', judul='Karyawan tanya<br><b>rincian gaji?</b>', items=['Hitung ulang di kalkulator', 'Buka buku catatan lama', 'Ribut soal potongan']), 3.8,
    [dict(t=[3.8, 11.0], cap='Slip gaji<br><b>rinci per orang</b>', win=grid([(0, 1150, 'slip'), (1690, 2024, 'slip')], [(330, 560), (819, 1960)], top=400,
          hl=[rowhl(6.6, SL_ROW['telat']), rowhl(7.3, SL_ROW['cicilan']), rowhl(8.0, SL_ROW['bayar'], t=True)])),
     dict(t=[11.0, 18.4], cap='Klik, <b>kirim WA</b>', win=dict(win('slip_wa', 0, 220, 1309, 1119, dw=820, top=420, taps=[[12.9, 650, 1268]]), end=13.9),
          wa=dict(text=WA_DINA, at=13.7, css='left:140px;width:800px;top:520px;font-size:40px'), chips=[['Ringkasan gaji langsung terisi', 14.6, 930]])],
    dict(t=[18.4, 22.0], judul='Rincian jelas,<br><b>tidak ada salah paham</b>', chips=['Pendapatan &amp; potongan', 'Sisa kasbon ikut tampil', 'Slip siap cetak']), 22.0)

videos['s05'] = short(
    dict(type='kalender', judul='Lebaran 2027 dekat.<br><b>THR sudah siap?</b>', bulan='MAR 2027', tgl='10', ket='Idul Fitri'), 3.6,
    [dict(t=[3.6, 10.2], cap='THR dihitung<br><b>per karyawan</b>', win=grid([(*THR['Nama'], 'thr'), (*THR['Masa'], 'thr'), (THR['Porsi'][0], THR['THR'][1], 'thr')], THR_RS, top=430,
          hl=[Hs(5.6, THR['THR'][0], 500, THR['THR'][1], 1225)]),
          badge=BADGE('TOTAL THR', 20649000, 6.4, 1120, 0)),
     dict(t=[10.2, 16.6], cap='Baru 4 bulan kerja?<br><b>Prorata otomatis</b>', win=grid([(*THR['Nama'], 'thr'), (*THR['Masa'], 'thr'), (THR['Porsi'][0], THR['THR'][1], 'thr')], [(250, 500), (823, 1064)], top=460,
          hl=[rowhl(11.8, THR_ROW['Wawan'])]),
          badge=BADGE('THR WAWAN · 4 BULAN KERJA', 660000, 12.6, 960, 0))],
    dict(t=[16.6, 20.4], judul='THR tepat waktu,<br><b>tanpa hitung manual</b>', chips=['Masa kerja otomatis', 'Rata-rata upah bulanan', 'Batas bayar H-7']), 20.4)

videos['s06'] = short(
    dict(type='notif', judul='Pagi-pagi,<br><b>chat karyawan masuk</b>', items=[['Dina', 'Bu, saya telat 15 menit ya', '#25a244'], ['Rudi', 'Hari ini saya nggak masuk', '#25a244'], ['Wawan', 'Izin pulang setengah hari', '#25a244']]), 3.6,
    [dict(t=[3.6, 10.0], cap='Cukup isi<br><b>kode absen</b>', win=grid(**AB_GRID, top=420, hl=[acell(5.0, 'Dina', '16'), acell(5.6, 'Rudi', '17'), acell(6.2, 'Wawan', '17')]),
          chips=[['T telat · A alpa · ½ setengah hari', 7.0, 1420]]),
     dict(t=[10.0, 16.2], cap='Aturan potongan<br><b>bisa kamu atur</b>', win=grid([(*SC['Kode'], 'set_codes'), (*SC['Arti'], 'set_codes'), (*SC['Faktor'], 'set_codes'), (*SC['Pot'], 'set_codes')], [(241, 916)], top=440,
          hl=[rowhl(11.6, SC_ROW['T']), rowhl(12.2, SC_ROW['half']), rowhl(12.8, SC_ROW['A'])])),
     dict(t=[16.2, 21.6], cap='Gaji <b>terpotong</b><br>otomatis', win=grid(gl('Nama') + gr('PotAbsen', 'DIBAYAR'), GJ_RS, top=420, hl=[gcell(17.6, GR, 'PotAbsen', 'Dina', R_), gcell(18.2, GR, 'DIBAYAR', 'Dina', R_, t=True)]))],
    None, 21.6)

videos['s07'] = short(
    dict(type='vs', judul='Gaji kurir<br><b>per antaran?</b>', kiri=['Manual', 'Catat di kertas', 'Kali tarif satu-satu', 'Sering selisih'], kanan=['Template', 'Isi jumlah harian', 'Upah otomatis', 'Langsung ke slip']), 3.8,
    [dict(t=[3.8, 10.2], cap='Isi <b>pcs</b><br>setiap hari', win=grid(**LB_GRID, top=430, hl=[H(5.4, LB['Darto'][0], 131, LB['Darto'][1], 1409)])),
     dict(t=[10.2, 16.8], cap='85 pcs × Rp8.000<br><b>langsung jadi</b>', win=grid(gl('Nama', 'Skema', 'Dibayar', 'Upah'), GJ_RS, top=430, hl=[rowhl(11.6, GJ_ROWS['Darto']), gcell(12.3, GL, 'Upah', 'Darto', L_, t=True)]),
          badge=BADGE('UPAH BORONGAN DARTO', 680000, 13.0, 1180, 0))],
    dict(t=[16.8, 20.6], judul='Harian, Tetap, Borongan<br><b>dalam satu file</b>', chips=['Tarif per pcs per orang', 'Uang makan tetap jalan', 'Masuk slip &amp; WA']), 20.6)

videos['s08'] = short(
    dict(type='notif', judul='Sabtu ramai,<br><b>banyak yang lembur</b>', items=[['Dina', 'Bu, hari ini saya lembur 3 jam', '#25a244'], ['Tini', 'Saya juga 3 jam ya Bu', '#25a244'], ['Yuni', 'Saya lembur 2 jam', '#25a244']]), 3.6,
    [dict(t=[3.6, 10.0], cap='Ketik <b>jam lembur</b><br>per hari', win=grid(**LB_GRID, top=430, hl=[H(5.2, 271, 1348, 1440, 1409), H(6.0, LB['Dina'][0], 1284, LB['Dina'][1], 1409, t=True)])),
     dict(t=[10.0, 16.8], cap='Jam × tarif<br><b>otomatis</b>', win=grid(gl('Nama', 'Upah', 'Makan', 'Lembur'), GJ_RS, top=430, hl=[gcell(11.4, GL, 'Lembur', 'Dina', L_)]),
          badge=BADGE('LEMBUR DINA · 5 JAM', 60000, 12.2, 1150, 0))],
    dict(t=[16.8, 20.6], judul='Lembur tercatat,<br><b>bayarnya pas</b>', chips=['Tarif lembur per orang', 'Bisa 1,5 jam', 'Masuk slip gaji']), 20.6)

videos['s09'] = short(
    dict(type='angka', judul='Biaya gaji<br>Desember', angka=17760000, fmt='rp', ket='Sehat atau kebanyakan?'), 3.6,
    [dict(t=[3.6, 10.4], cap='Dashboard<br><b>bulanan</b>', win=win('dash_tiles', 0, 230, 1650, 680, top=430, pan=[[3.9, 0, 230, 1], [5.4, 0, 230, 1], [6.8, 1591, 230, 1]],
          hl=[H(4.9, 0, 275, 770, 542, end=6.4), H(7.4, 2462, 275, 3232, 542)])),
     dict(t=[10.4, 16.2], cap='<b>21,1%</b> dari omzet:<br>masih sehat', win=win('dash_tiles', 0, 900, 1450, 150, dw=1000, top=520, hl=[H(11.8, 0, 930, 1440, 1030, t=True)]),
          chips=[['Batas sehat bisa kamu atur', 12.6, 820]]),
     dict(t=[16.2, 21.6], cap='Tren <b>12 bulan</b>', win=win('dash_chart', 0, 0, 1800, 932, top=430))],
    None, 21.6)

videos['s10'] = short(
    dict(type='chat', judul='Karyawan bilang<br><b>belum digaji?</b>', items=[['Bu, gaji minggu lalu belum saya terima', 0], ['Lho, sudah saya kasih Sabtu', 1], ['Kapan ya Bu? Saya lupa', 0]]), 4.0,
    [dict(t=[4.0, 10.4], cap='Cetak daftar<br><b>tanda terima</b>', win=grid([(*TT['Nama'], 'tt'), (TT['Cara'][0], TT['DIBAYAR'][1], 'tt')], [(191, 1190)], top=420,
          hl=[rowhl(6.4, TT_ROW['Dina'])])),
     dict(t=[10.4, 16.6], cap='Tanda tangan,<br><b>beres tanpa debat</b>', win=grid([(*TT['Nama'], 'tt'), (*TT['DIBAYAR'], 'tt'), (*TT['TTD'], 'tt')], [(191, 1190)], top=430,
          sign=[dict(at=12.0, x0=1910, y0=462, x1=2300, y1=545)], hl=[rowhl(11.6, TT_ROW['Dina'], t=True)]))],
    dict(t=[16.6, 20.4], judul='Bukti bayar<br><b>tersimpan rapi</b>', chips=['Satu lembar per gajian', 'Nama, jumlah, cara bayar', 'Siap cetak A4']), 20.4)

TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1080px;height:1920px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=__DIMS__;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script src="../short.js"></script></body></html>"""
os.makedirs(os.path.join(HERE, 'html'), exist_ok=True)
def wbottom(w):
    if 'cols' in w:
        k = (w['dw'] - w['gap'] * (len(w['cols']) - 1)) / sum(c[1] - c[0] for c in w['cols'])
        dh = sum(r[1] - r[0] for r in w['rows']) * k + w['gap'] * (len(w['rows']) - 1)
    else:
        dh = w['vh'] * w['dw'] / w['vw']
    return w['top'] + 52 + dh


def place(v):   # badge/chip selalu di bawah jendela, tidak menimpa tabel
    for sc in v.get('scenes', []):
        if 'win' not in sc or sc['win'].get('end'): continue
        lo = int(wbottom(sc['win']) + 45)
        for key in ('badge', 'badge2'):
            if key in sc:
                import re as _re
                top = int(_re.search(r'top:(\d+)px', sc[key]['css']).group(1))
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
    v.setdefault('nama', 'Absen &amp; Gajian<br>Karyawan'); v.setdefault('slogan', SLOGAN); v.setdefault('cta', CTA)
    open(os.path.join(HERE, 'html', k + '.html'), 'w').write((TPL % json.dumps(v, ensure_ascii=False)).replace('__DIMS__', json.dumps(DIM)))
    print(k, v['dur'])
