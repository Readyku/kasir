"""mk_tut.py -> html/tutorial.html : video tutorial pasang & pakai, 16:9 1920x1080, SFX saja (tanpa narasi), ±2,5 menit."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_media as M

RX0, RW = 720, 1140   # area kanan

def dh_of(w):
    if 'cols' in w:
        k = (w['dw'] - w['gap'] * (len(w['cols']) - 1)) / sum(c[1] - c[0] for c in w['cols'])
        return sum(r[1] - r[0] for r in w['rows']) * k + w['gap'] * (len(w['rows']) - 1)
    return w['vh'] * w['dw'] / w['vw']

def fit(w, maxh=880):
    while dh_of(w) + 52 > maxh and w['dw'] > 500: w['dw'] -= 10
    dh = dh_of(w) + 52
    w['left'] = round(RX0 + (RW - (w['dw'] + 8)) / 2); w['top'] = round(max(70, (1080 - dh) / 2 - 10))
    return w

def shift(w, a):
    w['hl'] = [dict(h, at=h['at'] + a) for h in w.get('hl', [])]
    if w.get('pan'): w['pan'] = [[p[0] + a] + p[1:] for p in w['pan']]
    if w.get('taps'): w['taps'] = [[t[0] + a] + t[1:] for t in w['taps']]
    if w.get('sign'): w['sign'] = [dict(s, at=s['at'] + a) for s in w['sign']]
    return w

def G(cols, rows, dw=1100, hl=None, a=0): return fit(shift(M.grid(cols, rows, dw=dw, hl=hl), a))
def WRt(src, c0, c1, r0, r1, dw=1100, hl=None, taps=None, pan=None, a=0):
    return fit(shift(M.WR(src, c0, c1, r0, r1, dw=dw, hl=hl or [], taps=taps, pan=pan), a))

C, ry, HC, HR, H, cx = M.C, M.ry, M.HC, M.HR, M.H, M.cx
V = M.V
steps = []
T = 5.5

def step(judul, poin, panels, dur=13.0):
    global T
    a = T; b = round(T + dur, 2)
    ps = []
    for p in panels:
        q = dict(p); q['t'] = [round(a + p['t'][0], 2), round(a + p['t'][1], 2)]
        if 'badge' in q: q['badge'] = dict(q['badge'], at=q['badge']['at'] + a)
        if 'chip' in q: q['chip'] = [q['chip'][0], q['chip'][1] + a] + q['chip'][2:]
        ps.append(q)
    steps.append(dict(t=[round(a, 2), b], judul=judul, poin=poin, panels=ps)); T = b

def build():
    a = T
    step('Pilih file yang tepat', ['<b>Contoh</b>: data latihan Dapur Mbak Lia', '<b>Kosong</b>: file kerja untuk usahamu', 'Excel 2016 ke atas: klik dua kali file',
                                   'Google Sheets: unggah ke Drive, Buka dengan Google Spreadsheet'],
         [dict(t=[0.4, 7.0], cards=[dict(judul='Readyku_Titip-Jual_Contoh_ID.xlsx', isi='Data contoh 10 mitra, 6 produk. Pakai untuk latihan.', w='#D9822B'),
                                    dict(judul='Readyku_Titip-Jual_Kosong_ID.xlsx', isi='Sudah bersih. Tinggal isi produk dan mitra.', w='#0E7C6E'),
                                    dict(judul='Versi EN: Sample & Blank', isi='Untuk pemakai bahasa Inggris. Rumus dan isinya sama.', w='#7B3F1E'),
                                    dict(judul='Panduan PDF + Mulai di Sini', isi='Langkah lengkap bergambar, ID dan EN.', w='#6B5E55')], top=150, step=205),
          dict(t=[7.0, 13.0], win=WRt('home', 'B', 'L', 10, 29, dw=1000, a=a))])
    a = T
    step('Pengaturan & produk', ['Isi WA usaha dan rekening (tampil di nota)', 'Produk: <b>HPP</b>, harga titip, harga jual', '<b>Umur simpan</b> (hari) menentukan jadwal', 'Tanggal hari ini: kosongkan saja (otomatis)'],
         [dict(t=[0.4, 6.4], win=WRt('set_top', 'B', 'D', 6, 12, dw=900, hl=[HC(2.6, 'set_top', 'B', 7, 'D', 8), HC(4.0, 'set_top', 'B', 10, 'D', t=True)], a=a)),
          dict(t=[6.4, 13.0], win=G([C('pr', 'B'), C('pr', 'D', 'G')], [ry('pr', 5), ry('pr', 6, 11)], hl=[HC(8.0, 'pr', 'D', 6, 'F', 11), HC(9.6, 'pr', 'G', 6, None, 11, t=True)], a=a))])
    a = T
    step('Daftarkan mitra', ['Warung, kantin, toko oleh-oleh, kafe, minimarket', 'Skema: <b>Harga titip</b> atau <b>Komisi %</b>', 'Kunjungi tiap berapa hari', 'Harga beda untuk satu toko: Harga Khusus'],
         [dict(t=[0.4, 8.6], win=G([C('mi_left', 'B'), C('mi_left', 'C'), C('mi_left', 'G', 'I')], [ry('mi_left', 5), ry('mi_left', 6, 15)],
                                   hl=[HC(3.2, 'mi_left', 'G', 6, 'H', 15), HR(4.6, 'mi_left', 12, t=True), HC(6.2, 'mi_left', 'I', 6, None, 15)], a=a)),
          dict(t=[8.6, 13.5], win=WRt('hk', 'B', 'D', 5, 7, dw=1000, hl=[HR(9.8, 'hk', 6, t=True)], a=a))], dur=13.5)
    a = T
    step('Catat tiap kunjungan', ['Satu baris per produk, urut tanggal', '<b>Sisa</b> = yang masih ada di rak (0 kalau habis)', 'Tarik basi / rusak, tarik bagus, <b>kirim baru</b>', 'Pertama kali titip: sisa dikosongkan'],
         [dict(t=[0.4, 7.4], win=G([C('v_vis', 'B'), C('v_vis', 'C'), C('v_vis', 'D'), C('v_vis', 'E', 'H')], [ry('v_vis', 5), ry('v_vis', 2457, 2472)],
                                   hl=[HC(3.0, 'v_vis', 'E', V['ani_roti'], None, V['ani_molen']), HC(4.2, 'v_vis', 'F', V['darmo_donat'], None, V['darmo_molen']), HC(5.4, 'v_vis', 'H', V['ani_roti'], None, V['ani_molen'], t=True)], a=a)),
          dict(t=[7.4, 14.0], win=G([C('v_vis', 'D'), C('v_vis', 'J', 'N')], [ry('v_vis', 5), ry('v_vis', 2470, 2476)],
                                    hl=[HC(8.6, 'v_vis', 'K', V['ani_roti'], None, V['mm_kacang'], t=True), HC(10.0, 'v_vis', 'L', V['mm_keripik'], None, V['mm_kacang'])], a=a),
               badge=dict(M.BADGE('LAKU = STOK SEBELUM − SISA', '13 − 1 = 12', 11.0, 900, None), css='left:1080px;top:860px'))], dur=14.0)
    a = T
    step('Catat setoran', ['Tanggal, mitra, jumlah, cara bayar', 'Boleh <b>sebagian</b>', 'Belum disetor setelah ini: otomatis', 'Toko bayar bulanan? Tetap terpantau'],
         [dict(t=[0.4, 13.0], win=G([C('v_set', 'B'), C('v_set', 'C'), C('v_set', 'D', 'E'), C('v_set', 'G')], [ry('v_set', 5), ry('v_set', 837, 849)],
                                    hl=[HR(3.0, 'v_set', 837), HC(4.0, 'v_set', 'G', 837, t=True), HR(6.0, 'v_set', 849), HC(7.0, 'v_set', 'G', 849, t=True)], a=a))])
    a = T
    step('Jadwal keliling', ['Urut dari yang paling mendesak', 'Lewat jadwal, hari ini, besok', 'Jadwal maju kalau kue cepat basi', 'Klik <b>Kirim WA</b> untuk mengabari'],
         [dict(t=[0.4, 5.8], win=WRt('jd_tiles', 'B', 'G', 7, 9, dw=1100, hl=[HC(2.4, 'jd_tiles', 'B', 7, 'C', 9, t=True), HC(3.4, 'jd_tiles', 'D', 7, 'E', 9)], a=a)),
          dict(t=[5.8, 13.0], win=G([C('jd_table', 'C'), C('jd_table', 'F', 'H'), C('jd_table', 'M')], [ry('jd_table', 12), ry('jd_table', 13, 21)],
                                    hl=[HR(7.0, 'jd_table', 13), HR(7.6, 'jd_table', 14), HC(9.0, 'jd_table', 'H', 13, None, 21), HC(10.4, 'jd_table', 'M', 13, t=True)], a=a))])
    a = T
    step('Nota & WhatsApp', ['Pilih mitra; tanggal kosong = kunjungan terakhir', 'Laku per produk + subtotal', 'Belum disetor sebelumnya & dibayar hari ini', 'Teks WA siap salin + tombol kirim'],
         [dict(t=[0.4, 7.6], win=WRt('nt_doc', 'B', 'J', 8, 34, dw=1120, hl=[HC(3.0, 'nt_doc', 'E', 13, None, 15), HC(4.4, 'nt_doc', 'G', 28, t=True)], a=a)),
          dict(t=[7.6, 13.0], win=WRt('nt_wa', 'B', 'J', 39, 51, dw=900, a=a))])
    a = T
    step('Kartu mitra', ['Rapor satu toko per tahun', 'Laku, basi, <b>tingkat laku</b>, laba', 'Per bulan dan per produk', 'Ramai belum tentu untung'],
         [dict(t=[0.4, 6.6], win=WRt('kp_head', 'B', 'K', 7, 17, dw=1140, hl=[HC(2.8, 'kp_head', 'F', 10, 'G', 12), HC(4.0, 'kp_head', 'J', 10, 'K', 12, t=True)], a=a)),
          dict(t=[6.6, 13.0], win=G([C('kp_table', 'B'), C('kp_table', 'D', 'E'), C('kp_table', 'G', 'H'), C('kp_table', 'L')], [ry('kp_table', 18), ry('kp_table', 26, 31)],
                                    hl=[HC(8.0, 'kp_table', 'E', 26, None, 30), HR(9.6, 'kp_table', 31, t=True)], a=a))])
    a = T
    step('Dashboard & laporan', ['Laku, setoran, uang masuk bulan ini', 'Belum disetor & stok di toko hari ini', 'Basi, rugi, laba bersih, tingkat laku', 'Laporan tahunan per bulan, mitra, produk'],
         [dict(t=[0.4, 7.0], win=WRt('dash_tiles', 'J', 'P', 8, 16, dw=1100, hl=[HC(3.0, 'dash_tiles', 'N', 8, 'P', 11), HC(4.4, 'dash_tiles', 'J', 13, 'L', 16, t=True)], a=a)),
          dict(t=[7.0, 13.0], win=G([C('lp_mitra', 'B'), C('lp_mitra', 'D', 'F'), C('lp_mitra', 'L', 'M')], [ry('lp_mitra', 25), ry('lp_mitra', 26, 35)],
                                    hl=[HR(8.6, 'lp_mitra', 30), HR(9.4, 'lp_mitra', 32, t=True)], a=a))])

build()
cfg = dict(intro=dict(t=[0, 5.5], judul='Cara pakai:<br><b>Titip Jual ke Warung &amp; Toko</b>', sub='Template Excel &amp; Google Sheets dari Readyku',
                      chips=['Excel 2016+', 'Google Sheets', 'Tanpa makro']),
           steps=steps, outro=dict(t=[T, T + 5.5], judul='Selamat mencoba!', sub='Catat tiap kunjungan, setoran jadi jelas', cta='readykuid.lynk.id'), dur=round(T + 5.5, 2))
cfg = M.pill(cfg)
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1920px;height:1080px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=%s;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script src="../tut.js"></script></body></html>"""
open(os.path.join(M.HERE, 'html', 'tutorial.html'), 'w').write(TPL % (json.dumps(M.DIM), json.dumps(cfg, ensure_ascii=False)))
print('tutorial', cfg['dur'], [s['t'][0] for s in steps])
