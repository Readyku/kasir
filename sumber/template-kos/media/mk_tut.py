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
BL, BLR, TN, MT = M.BL, M.BLR, M.TN, M.MT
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
    step('Pilih file yang tepat', ['<b>Contoh</b>: data latihan Kos Putri Melati', '<b>Kosong</b>: file kerja untuk kosmu', 'Excel 2016 ke atas: klik dua kali file',
                                   'Google Sheets: unggah ke Drive, Buka dengan Google Spreadsheet'],
         [dict(t=[0.4, 7.0], cards=[dict(judul='Readyku_Kelola-Kos-Kontrakan_Contoh_ID.xlsx', isi='Data contoh 14 unit, 17 penghuni. Pakai untuk latihan.', w='#D9683A'),
                                    dict(judul='Readyku_Kelola-Kos-Kontrakan_Kosong_ID.xlsx', isi='Sudah bersih. Tinggal isi kamar dan penghuni.', w='#0E7C6E'),
                                    dict(judul='Versi EN: Sample & Blank', isi='Untuk pemakai bahasa Inggris. Rumus dan isinya sama.', w='#1F5E78'),
                                    dict(judul='Panduan PDF + Mulai di Sini', isi='Langkah lengkap bergambar, ID dan EN.', w='#56656E')], top=150, step=205),
          dict(t=[7.0, 13.0], win=WRt('home', 'B', 'L', 10, 29, dw=1000, a=a))])
    a = T
    step('Isi Pengaturan', ['Bulan mulai pembukuan (file menampung 36 bulan)', 'Jatuh tempo: <b>tanggal masuk</b> atau tanggal tetap + prorata',
                            'Toleransi telat & denda per tagihan sewa', 'Tarif listrik per kWh, rekening untuk bayar'],
         [dict(t=[0.4, 13.0], win=WRt('set_rules', 'B', 'D', 6, 17, dw=900, hl=[HC(3.0, 'set_rules', 'B', 10, 'D'), HC(4.2, 'set_rules', 'B', 12, 'D'),
                                                                               HC(5.4, 'set_rules', 'B', 14, 'D', 15, t=True), HC(6.8, 'set_rules', 'B', 16, 'D')], a=a))], dur=13.0)
    a = T
    step('Daftarkan kamar', ['Satu baris per kamar / unit, maks 60', 'Harga sewa per bulan; naik harga? isi harga baru + tanggal mulai',
                             'Listrik: <b>Meteran</b>, Termasuk, atau Token', 'Status & penghuni sekarang terisi sendiri'],
         [dict(t=[0.4, 13.0], win=G([C('km', 'B'), C('km', 'D', 'H'), C('km', 'J', 'K')], [ry('km', 5), ry('km', 6, 19)],
                                    hl=[HC(3.2, 'km', 'E', 6, 'G', 11), HC(4.6, 'km', 'H', 12, None, 15, t=True), HR(6.4, 'km', 9)], a=a))])
    a = T
    step('Daftarkan penghuni', ['Nama, WA, kamar, tanggal masuk', 'Siklus: Bulanan, 3, 6, atau Tahunan', 'Harga khusus, tambahan per bulan, deposit',
                                'Penghuni keluar: isi tanggal keluar, jangan dihapus'],
         [dict(t=[0.4, 13.0], win=G([C('tn_full', 'B'), C('tn_full', 'D', 'H'), C('tn_full', 'J')], [ry('tn_full', 5), ry('tn_full', 6, 22)],
                                    hl=[HC(3.4, 'tn_full', 'E', 6, None, 22), HC(4.6, 'tn_full', 'F', 15, 'G', 18, t=True), HR(6.6, 'tn_full', TN['Novi'])], a=a))], dur=13.5)
    a = T
    step('Catat setiap pembayaran', ['Tanggal, nama, jumlah, cara bayar', 'Boleh <b>nyicil</b>: menutup tagihan terlama dulu', 'Nomor kuitansi & sisa setelah bayar otomatis',
                                     'Galon, laundry, kerusakan: sheet Tagihan Lain'],
         [dict(t=[0.4, 7.6], win=G([C('py', 'B'), C('py', 'C'), C('py', 'D', 'E'), C('py', 'G'), C('py', 'J')], [ry('py', 5), ry('py', 6, 16)],
                                   hl=[HC(3.0, 'py', 'D', 8, None, 16), HC(4.4, 'py', 'J', 6, None, 16, t=True)], a=a)),
          dict(t=[7.6, 13.0], win=G([C('tl', 'B'), C('tl', 'C'), C('tl', 'D'), C('tl', 'E')], [ry('tl', 5), ry('tl', 6, 13)], hl=[HR(8.8, 'tl', 10, t=True)], a=a))])
    a = T
    step('Isi meteran listrik', ['Akhir bulan: catat angka meteran tiap kamar', 'Pemakaian = angka bulan ini − bulan lalu', 'Ditagih bersama sewa bulan berikutnya',
                                 'Kotak merah = angka turun / salah ketik'],
         [dict(t=[0.4, 13.0], win=G([C('mt', 'B'), C('mt', 'C'), C('mt', 'M', 'P')], [ry('mt', 5), ry('mt', 12, 15)],
                                    hl=[HC(3.6, 'mt', 'O', MT['A07'], 'P'), HC(5.0, 'mt', 'P', MT['A08'], None, MT['A10'], t=True)], a=a),
               badge=dict(M.BADGE('A07 · 108 KWH × RP1.500', 162000, 6.0, 840, 0), css='left:1050px;top:820px'))])
    a = T
    step('Tagihan bulan ini', ['Pilih bulan di kotak kuning', 'Status: LUNAS, jatuh tempo, telat, nunggak', 'Denda otomatis setelah toleransi', 'Klik <b>WA tagih</b>: pesan siap kirim'],
         [dict(t=[0.4, 8.0], win=G(M.bl('C', 'D', 'G', 'I', 'K', 'O', 'P'), BLR, hl=[HC(3.0, 'bl_table', 'P', 14, None, 26), HR(4.6, 'bl_table', BL['Dewi'], t=True)], a=a)),
          dict(t=[8.0, 14.0], win=G(M.bl('D', 'O', 'P', 'Q'), [ry('bl_table', 13), ry('bl_table', 14, 17)], hl=[HC(9.4, 'bl_table', 'Q', BL['Dewi'], t=True)], a=a),
               chip=['Halo Dewi Lestari, tagihan kamar A02 Des 2026: Rp850.000', 10.4, 840, 760])], dur=14.0)
    a = T
    step('Kuitansi & WhatsApp', ['Pilih penghuni dan bulan', 'TAGIHAN atau KUITANSI LUNAS otomatis', 'Cetak A4 atau simpan PDF', 'Teks WA rapi + tombol kirim ringkasan'],
         [dict(t=[0.4, 7.6], win=fit(shift(M.win('kw_doc', 0, 0, M.DIM['kw_doc'][0], 1750, dw=700, pan=[[0.4, 0, 0, 1], [3.0, 0, 0, 1], [4.8, 0, 950, 1]]), a))),
          dict(t=[7.6, 13.0], win=WRt('kw_wa', 'I', 'I', 8, 25, dw=720, taps=[[9.4, 400, ry('kw_wa', 25)[0] + 30]], a=a))])
    a = T
    step('Kartu penghuni & deposit', ['Riwayat tagihan & bayar per bulan', 'Saldo berjalan: bukti saat selisih paham', 'Deposit kembali = deposit − dipotong − tunggakan'],
         [dict(t=[0.4, 7.4], win=G([C('kp_full', 'B'), C('kp_full', 'D'), C('kp_full', 'H', 'L')], [ry('kp_full', 13, 25)], hl=[HC(3.0, 'kp_full', 'H', 14, None, 25), HR(4.6, 'kp_full', 25, t=True)], a=a)),
          dict(t=[7.4, 13.0], win=G([C('tn_full', 'B'), C('tn_full', 'J'), C('tn_full', 'M', 'N'), C('tn_full', 'U')], [ry('tn_full', 5), ry('tn_full', 6, 16)],
                                    hl=[HR(8.6, 'tn_full', TN['Novi'], t=True)], a=a))])
    a = T
    step('Dashboard & laporan', ['Okupansi, uang masuk, tunggakan hari ini', 'Pengeluaran & laba bersih per bulan', 'Jatuh tempo 7 hari & kontrak habis', 'Laporan tahunan per bulan dan per kamar'],
         [dict(t=[0.4, 7.4], win=WRt('dash_tiles', 'B', 'P', 8, 16, dw=1100, hl=[HC(3.0, 'dash_tiles', 'F', 13, 'H', 16, t=True)], a=a)),
          dict(t=[7.4, 13.0], win=G([C('lp_month', 'B'), C('lp_month', 'K', 'O')], [ry('lp_month', 8, 11), ry('lp_month', 25, 29)], hl=[HR(8.8, 'lp_month', 26, t=True)], a=a))])

build()
cfg = dict(intro=dict(t=[0, 5.5], judul='Cara pakai:<br><b>Kelola Kos &amp; Kontrakan</b>', sub='Template Excel &amp; Google Sheets dari Readyku',
                      chips=['Excel 2016+', 'Google Sheets', 'Tanpa makro']),
           steps=steps, outro=dict(t=[T, T + 5.5], judul='Selamat mencoba!', sub='Simpan salinan file tiap bulan sebagai cadangan', cta='readykuid.lynk.id'), dur=round(T + 5.5, 2))
cfg = M.pill(cfg)
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../base.css"></head>
<body><div id="stage" style="width:1920px;height:1080px"><div class="grid"></div></div>
<script>window.LANG='ID';window.DIMS=%s;window.CFG=%s;</script>
<script src="../engine.js"></script><script src="../rkhelp.js"></script><script src="../tut.js"></script></body></html>"""
open(os.path.join(M.HERE, 'html', 'tutorial.html'), 'w').write(TPL % (json.dumps(M.DIM), json.dumps(cfg, ensure_ascii=False)))
print('tutorial', cfg['dur'], [s['t'][0] for s in steps])
