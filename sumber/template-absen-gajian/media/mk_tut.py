"""mk_tut.py -> html/tutorial.html : video tutorial pasang & pakai, 16:9 1920x1080, SFX saja (tanpa narasi), ±2,8 menit."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_media as M   # koordinat crop & helper (juga membuat ulang html vertikal, tidak masalah)

RX0, RW = 720, 1140   # area kanan


def fit(w, maxh=880):
    """atur left/top supaya jendela di tengah area kanan; kecilkan dw bila terlalu tinggi"""
    def dh_of(w):
        if 'cols' in w:
            k = (w['dw'] - w['gap'] * (len(w['cols']) - 1)) / sum(c[1] - c[0] for c in w['cols'])
            return sum(r[1] - r[0] for r in w['rows']) * k + w['gap'] * (len(w['rows']) - 1)
        return w['vh'] * w['dw'] / w['vw']
    while dh_of(w) + 52 > maxh and w['dw'] > 500: w['dw'] -= 10
    dh = dh_of(w) + 52
    w['left'] = round(RX0 + (RW - (w['dw'] + 8)) / 2); w['top'] = round(max(70, (1080 - dh) / 2 - 10))
    return w


def G(cols, rows, dw=1100, hl=None, sign=None, a=0):
    w = M.grid(cols, rows, dw=dw, hl=[dict(h, at=h['at'] + a) for h in (hl or [])], sign=[dict(s, at=s['at'] + a) for s in (sign or [])])
    return fit(w)


def W(src, vx, vy, vw, vh, dw=1100, hl=None, pan=None, taps=None, a=0):
    w = M.win(src, vx, vy, vw, vh, dw=dw, hl=[dict(h, at=h['at'] + a) for h in (hl or [])], pan=[[p[0] + a] + p[1:] for p in (pan or [])],
              taps=[[t[0] + a] + t[1:] for t in taps] if taps else None)
    return fit(w)


H, Hs, rowhl, gcell, gcol, acell = M.H, M.Hs, M.rowhl, M.gcell, M.gcol, M.acell
gl, gr, L_, R_ = M.gl, M.gr, M.L_, M.R_
GJ_RS, GJ_ROWS, GL, GR = M.GJ_RS, M.GJ_ROWS, M.GL, M.GR

steps = []
T = 5.5


def step(judul, poin, panels, dur=14.0, top=None):
    global T
    a = T; b = round(T + dur, 2)
    ps = []
    for p in panels:
        q = dict(p); q['t'] = [round(a + p['t'][0], 2), round(a + p['t'][1], 2)]
        if 'badge' in q: q['badge'] = dict(q['badge'], at=q['badge']['at'] + a)
        if 'chip' in q: q['chip'] = [q['chip'][0], q['chip'][1] + a] + q['chip'][2:]
        ps.append(q)
    s = dict(t=[round(a, 2), b], judul=judul, poin=poin, panels=ps)
    if top: s['top'] = top
    steps.append(s); T = b
    return a


def build():
    a = T
    step('Pilih file yang tepat', ['<b>Contoh</b>: data latihan, aman untuk dicoba', '<b>Kosong</b>: file kerja untuk usahamu', 'Excel 2016 ke atas: klik dua kali file',
                                   'Google Sheets: unggah ke Drive, lalu Buka dengan Google Spreadsheet'],
         [dict(t=[0.4, 7.6], cards=[dict(judul='Readyku_Absen-Gajian-Karyawan_Contoh_ID.xlsx', isi='Data contoh Warung Makan Bu Sri. Pakai untuk latihan.', w='#E8862A'),
                                    dict(judul='Readyku_Absen-Gajian-Karyawan_Kosong_ID.xlsx', isi='Sudah bersih. Tinggal isi data usahamu.', w='#0E7C6E'),
                                    dict(judul='Versi EN: Sample & Blank', isi='Untuk pemakai bahasa Inggris. Rumus dan isinya sama.', w='#283593'),
                                    dict(judul='Panduan PDF + Mulai di Sini', isi='Langkah lengkap bergambar, ID dan EN.', w='#5F6478')], top=150, step=205),
          dict(t=[7.6, 14.0], win=W('home', 0, 0, 2075, 1560, dw=1000, hl=[H(9.0, 700, 556, 950, 656), H(10.2, 40, 800, 2040, 1540, t=True)], a=a))])
    a = T
    step('Isi Pengaturan', ['Alamat & nomor WA tampil di slip gaji', 'Siklus gajian: Mingguan, 2 Mingguan, atau Bulanan', 'Tanggal mulai = hari pertama periode gajian ke-1',
                            'Kode absen & potongan telat bisa diubah'],
         [dict(t=[0.4, 8.2], win=G([(0, 1211, 'set_top')], [(0, 840)], hl=[H(3.0, 0, 281, 1211, 358), H(4.0, 0, 358, 1211, 436), H(5.0, 0, 672, 1211, 753, t=True)], a=a)),
          dict(t=[8.2, 14.0], win=G([(*M.SC['Kode'], 'set_codes'), (*M.SC['Arti'], 'set_codes'), (*M.SC['Faktor'], 'set_codes'), (*M.SC['Pot'], 'set_codes')], [(241, 916)],
                                    hl=[rowhl(9.6, M.SC_ROW['T']), rowhl(10.4, M.SC_ROW['A'])], a=a))])
    a = T
    step('Daftarkan karyawan', ['Isi nama, jabatan, dan nomor WA', 'Pilih skema upah: Harian, Tetap, atau Borongan', 'Upah: per hari, per gajian, atau per pcs',
                                'Karyawan berhenti: ubah status, isi tanggal keluar'],
         [dict(t=[0.4, 14.0], win=G([(169, 631, 'emp'), (1603, 3292, 'emp')], [(8, 978)], hl=[Hs(3.6, 2089, 8, 2342, 978), Hs(5.2, 2342, 8, 3292, 978, t=True), rowhl(8.0, (897, 978))], a=a))])
    a = T
    step('Isi absen setiap hari', ['Satu baris = satu tanggal, satu kolom = satu karyawan', 'Pilih kode dari daftar: H, T, ½, I, S, C, A, L', 'Baris hari ini disorot kuning',
                                   'Arti tiap kode diatur di Pengaturan'],
         [dict(t=[0.4, 14.0], win=G(M.AB_GRID['cols'], M.AB_GRID['rows'], hl=[acell(4.0, 'Dina', '16'), acell(4.5, 'Rudi', '17'), acell(5.0, 'Wawan', '17'), acell(5.5, 'Agus', '18'),
                                                                            H(7.5, 0, 1348, 1384, 1409, t=True)], a=a))])
    a = T
    step('Catat lembur & borongan', ['Ketik jam lembur, boleh desimal (1,5)', 'Kolom <b>pcs</b> untuk karyawan borongan', 'Tarif lembur & per pcs diambil dari sheet Karyawan'],
         [dict(t=[0.4, 14.0], win=G(M.LB_GRID['cols'], M.LB_GRID['rows'], hl=[H(3.2, M.LB['Dina'][0], 1284, M.LB['Dina'][1], 1409), H(4.6, M.LB['Darto'][0], 131, M.LB['Darto'][1], 1409, t=True)], a=a))])
    a = T
    step('Kasbon, bonus, potongan', ['Satu baris per kejadian: tanggal, nama, jenis, jumlah', 'Kasbon: isi cicilan per gajian. Kosong = dipotong penuh', 'Bayar kasbon tunai mengurangi sisa',
                                     'Sisa kasbon tiap karyawan tampil otomatis'],
         [dict(t=[0.4, 8.4], win=G([(0, 1651, 'kb_log')], [(0, 197), (838, 1275)], hl=[H(3.6, 0, M.KB_ROW['Dina'][0], 1651, M.KB_ROW['Dina'][1])], a=a)),
          dict(t=[8.4, 14.0], win=W('kb_sum', 0, 140, 1056, 712, dw=900, hl=[H(9.6, 7, 344, 1048, 406)], a=a))])
    a = T
    step('Hari gajian', ['Buka sheet Gajian, pilih periode', 'Upah, makan, lembur, potongan, cicilan: otomatis', 'Kolom <b>DIBAYAR</b> = uang yang diterima karyawan',
                         'Siapkan pecahan uang dari tabel di bawahnya'],
         [dict(t=[0.4, 5.6], win=G(gl('Nama', 'Hadir', 'Upah', 'Makan', 'Lembur'), GJ_RS, hl=[rowhl(2.6, GJ_ROWS['Dina'])], a=a)),
          dict(t=[5.6, 10.4], win=G(gl('Nama') + gr('PotAbsen', 'Cicilan', 'DIBAYAR', 'Cara'), GJ_RS, hl=[gcol(6.8, GR, 'DIBAYAR', R_)], a=a)),
          dict(t=[10.4, 15.0], win=W('gj_cash', 0, 0, 1176, 785, dw=900, hl=[H(11.4, 52, 158, 1168, 220)], a=a))], dur=15.0)
    a = T
    step('Slip gaji & WhatsApp', ['Sheet Slip: pilih periode dan nama', 'Cetak atau simpan sebagai PDF', 'Klik tombol hijau: WhatsApp terbuka dengan ringkasan gaji',
                                  'Nomor WA diambil dari sheet Karyawan'],
         [dict(t=[0.4, 7.4], win=G([(0, 1150, 'slip'), (1690, 2024, 'slip')], [(0, 560), (819, 1960)], dw=800, hl=[rowhl(3.4, M.SL_ROW['bayar'], t=True)], a=a)),
          dict(t=[7.4, 14.0], win=W('slip_wa', 0, 220, 1309, 1119, dw=820, taps=[[10.2, 650, 1268]], a=a))])
    a = T
    step('Tanda terima', ['Daftar tanda tangan semua karyawan per gajian', 'Cetak A4, minta tanda tangan saat membayar', 'Simpan sebagai bukti pembayaran'],
         [dict(t=[0.4, 14.0], win=G([(*M.TT['Nama'], 'tt'), (M.TT['Cara'][0], M.TT['DIBAYAR'][1], 'tt'), (*M.TT['TTD'], 'tt')], [(191, 1190)], sign=[dict(at=4.4, x0=1910, y0=462, x1=2300, y1=545)],
                                    hl=[rowhl(3.6, M.TT_ROW['Dina'], t=True)], a=a))])
    a = T
    step('THR Lebaran', ['Isi tanggal Lebaran di Pengaturan', 'Masa kerja 12 bulan atau lebih: 1 bulan upah', 'Kurang dari 12 bulan: prorata', 'Kolom oranye: isi manual bila data upah belum cukup'],
         [dict(t=[0.4, 14.0], win=G([(*M.THR['Nama'], 'thr'), (*M.THR['Masa'], 'thr'), (1380, 2021, 'thr'), (M.THR['Porsi'][0], M.THR['THR'][1], 'thr')], [(250, 1225)],
                                    hl=[rowhl(5.0, M.THR_ROW['Wawan']), Hs(8.0, 1700, 312, 2021, 1225, t=True)], a=a))])
    a = T
    step('Dashboard & Rekap', ['Pilih bulan dan tahun', 'Biaya gaji, kehadiran, lembur, kasbon', 'Isi omzet bulanan di Pengaturan untuk cek rasio', 'Rekap: gaji per orang per bulan'],
         [dict(t=[0.4, 7.6], win=W('dash_tiles', 0, 0, 1650, 1040, dw=1100, pan=[[0.4, 0, 0, 1], [2.4, 0, 0, 1], [4.2, 1591, 0, 1]], hl=[H(5.0, 1591, 930, 3232, 1030, t=True)], a=a)),
          dict(t=[7.6, 14.0], win=G([(0, 412, 'rk'), (2124, 2980, 'rk'), (3191, 3444, 'rk')], [(9, 675)], a=a))])


build()
cfg = dict(intro=dict(t=[0, 5.5], judul='Cara pakai:<br><b>Absen &amp; Gajian Karyawan</b>', sub='Template Excel &amp; Google Sheets dari Readyku',
                      chips=['Excel 2016+', 'Google Sheets', 'Tanpa makro']),
           steps=steps, outro=dict(t=[T, T + 5.5], judul='Selamat mencoba!', sub='Simpan salinan file setiap bulan sebagai cadangan', cta='readykuid.lynk.id'), dur=round(T + 5.5, 2))
cfg = M.pill(cfg)
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1920px;height:1080px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=%s;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script src="../tut.js"></script></body></html>"""
open(os.path.join(M.HERE, 'html', 'tutorial.html'), 'w').write(TPL % (json.dumps(M.DIM), json.dumps(cfg, ensure_ascii=False)))
print('tutorial', cfg['dur'], [s['t'] for s in steps][:3])
