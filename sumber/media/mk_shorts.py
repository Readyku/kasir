import json, re
css = open('promo.html').read().split('<style>')[1].split('</style>')[0]
css += """
.big{font-weight:800;font-size:150px;letter-spacing:-3px;color:#3fd0b8}
.bub{left:120px;max-width:760px;background:#fff;color:#12263A;border-radius:34px 34px 34px 8px;padding:26px 34px;font-size:40px;font-weight:600;box-shadow:0 20px 50px rgba(0,0,0,.35)}
.bub.me{left:auto;right:180px;background:#d9fdd3;border-radius:34px 34px 8px 34px}
.vsc{width:450px;border-radius:34px;padding:34px 34px 40px;display:flex;flex-direction:column;gap:16px;font-size:36px;font-weight:700;box-shadow:0 30px 70px rgba(0,0,0,.35)}
.vsc b{font-size:46px;font-weight:800;margin-bottom:6px}
.bad2{background:rgba(255,255,255,.1);border:3px solid #e5484d;color:#fff}.bad2 span:before{content:"✕  ";color:#e5484d}
.good2{background:#fff;color:#12263A;border:3px solid #0E7C6E}.good2 span:before{content:"✓  ";color:#0E7C6E}
.crop{background:#fff}
"""
V = {}
V[1] = dict(judul='Tutup toko tanpa rekap', dur=23, hook=dict(type='tanya', judul='Tutup toko masih<br><b class="pill">hitung nota</b><br>satu-satu?', items=['Hitung nota tiap malam', 'Laci selisih, entah kenapa']),
  scenes=[dict(img='k_tutup.png', t=[3.4, 8.4], cap='Ringkasan shift<br><b class="pill">otomatis</b>', crop=dict(src='k_tutup.png', x=30, y=470, cw=1110, ch=960, at=5.0, top=980)),
          dict(img='k_tutup_hitung.png', t=[8.4, 12.6], cap='Hitung laci,<br><b class="pill">selisih</b> langsung ketemu', taps=[[10.0, 195, 830]]),
          dict(img='k_rekap.png', t=[12.6, 16.8], cap='Ringkasan masuk<br><b class="pill t">WA owner</b>', crop=dict(src='e_rekap.png', at=14.0, top=960, w=900))],
  benefit=dict(t=[16.8, 20.0], judul='Tutup toko <b class="pill">tanpa rekap</b>', chips=['Tunai, QRIS, transfer terpisah', 'Kasbon & uang keluar ikut dihitung', 'Tercatat rapi di Google Sheet']))
V[2] = dict(judul='Pantau omzet dari rumah', dur=23, hook=dict(type='angka', judul='Lagi di rumah.<br>Omzet toko <b class="pill">hari ini?</b>', angka=285000, fmt='rp', ket='langsung kelihatan di HP owner'),
  scenes=[dict(img='o_pantau2.png', t=[3.4, 8.4], cap='Pantau dari<br><b class="pill">mana saja</b>', crop=dict(src='e_omzet.png', at=5.0, top=1000, w=900)),
          dict(img='o_pantau2_full.png', t=[8.4, 12.8], cap='Menu terlaris &<br><b class="pill">cara bayar</b>', scroll=[0, 3700], scrollAt=0.6),
          dict(img='o_kasir2.png', t=[12.8, 16.8], cap='Siapa yang<br><b class="pill t">jaga kasir</b>', crop=dict(src='e_kasiraktif.png', at=14.2, top=1040, w=900))],
  benefit=dict(t=[16.8, 20.0], judul='Toko jalan, <b class="pill">kamu tenang</b>', chips=['Omzet, pesanan, rata-rata', 'Menu terlaris & stok tipis', 'Hari ini, 7 hari, bulan ini']))
V[3] = dict(judul='Notifikasi toko ke HP owner', dur=23, hook=dict(type='notif', judul='HP bunyi,<br>toko <b class="pill">laku</b>', items=[['Pesanan baru · Rp57.000', 'Kasir: Dina · QRIS', '#12263A'], ['Stok tipis', 'Telur ceplok sisa 4', '#F5A524'], ['Pesanan online baru', 'Rina · Rp25.000', '#0E7C6E']]),
  scenes=[dict(img='o_notif.png', t=[3.4, 8.6], cap='Pilih notifikasi<br>yang <b class="pill">kamu mau</b>', taps=[[5.4, 330, 470], [6.6, 330, 560]]),
          dict(img='o_pantau2.png', t=[8.6, 12.8], cap='Ringkasan harian<br><b class="pill">tiap malam</b>', notif=['Ringkasan hari ini', 'Rp285.000 · 12 pesanan', '#0E7C6E', 10.0]),
          dict(img='o_online2.png', t=[12.8, 16.8], cap='Pesanan online<br><b class="pill t">langsung tahu</b>', notif=['Pesanan online baru', 'Rina · Rp25.000 · QRIS', '#0E7C6E', 14.0])],
  benefit=dict(t=[16.8, 20.0], judul='Nggak perlu <b class="pill">nanya kasir</b>', chips=['Pesanan, pembatalan, selisih laci', 'Stok tipis & kasbon baru', 'Owner dan manager bisa terima']))
V[4] = dict(judul='Kasbon pelanggan tercatat', dur=23, hook=dict(type='chat', judul='Pelanggan bilang<br><b class="pill">"besok dibayar"</b>', items=[['Bu, catat dulu ya. Besok saya bayar', False], ['Iya Pak, nanti saya ingat', True], ['…seminggu kemudian, lupa siapa', False]]),
  scenes=[dict(img='k_kasbon_bayar.png', t=[3.4, 8.2], cap='Pilih <b class="pill">Kasbon</b>,<br>isi nama', taps=[[5.0, 72, 715]]),
          dict(img='k_kasbon_list.png', t=[8.2, 12.8], cap='Daftar kasbon<br><b class="pill">nggak lupa</b>', crop=dict(src='e_kasbon.png', at=9.6, top=980, w=880)),
          dict(img='o_pantau2_full.png', t=[12.8, 16.8], cap='Ingatkan lewat<br><b class="pill t">WhatsApp</b>', scroll=[1250, 1250], crop=dict(src='e_okasbon.png', at=14.2, top=1060, w=900), chip=['Owner lihat total kasbon', 15.0, 1420])],
  benefit=dict(t=[16.8, 20.0], judul='Utang pelanggan <b class="pill">tercatat rapi</b>', chips=['Nama & WA pelanggan', 'Cicil atau lunasi kapan saja', 'Tombol ingatkan via WA']))
V[5] = dict(judul='Pesan online dan PO', dur=23, hook=dict(type='chat', judul='Chat pesanan<br><b class="pill">numpuk</b> di WA?', items=[['Kak, ayam geprek 2 ya, ambil jam 5', False], ['Kak, es jeruk 1, bisa transfer?', False], ['Kak, PO untuk Sabtu masih bisa?', False]]),
  scenes=[dict(img='p_menu.png', t=[3.4, 8.0], cap='Pembeli pesan<br><b class="pill">sendiri</b>', taps=[[5.6, 100, 560]]),
          dict(img='p_checkout2.png', t=[8.0, 12.4], cap='Pilih <b class="pill">tanggal ambil</b><br>untuk PO', crop=dict(src='e_tglambil.png', sw=1110, x=0, y=360, cw=1110, ch=720, at=9.4, top=1000, w=900)),
          dict(img='o_online2.png', t=[12.4, 16.8], cap='Masuk ke<br><b class="pill t">kasir & owner</b>', crop=dict(src='e_onlrina.png', at=13.8, top=1040, w=880))],
  benefit=dict(t=[16.8, 20.0], judul='Pesanan <b class="pill">nggak kececer</b>', chips=['Menu bergambar & PO', 'QRIS, transfer, bayar di tempat', 'Link di bio IG & status WA']))
V[6] = dict(judul='QR meja, pembeli pesan sendiri', dur=23, hook=dict(type='tanya', judul='Pelanggan<br><b class="pill">nunggu</b><br>dipanggil?', items=['Antre ke kasir untuk pesan', 'Pesanan salah catat']),
  scenes=[dict(img='p_meja.png', t=[3.4, 8.2], cap='Cetak <b class="pill">QR tiap meja</b>', crop=dict(src='qr_meja.png', sw=2700, x=0, y=0, cw=2700, ch=2300, at=4.2, top=900, w=900)),
          dict(img='p_meja.png', t=[8.2, 12.6], cap='Pembeli scan,<br><b class="pill">pesan sendiri</b>', chip=['Nomor meja otomatis', 9.6, 1420], taps=[[10.6, 100, 560]]),
          dict(img='k_online.png', t=[12.6, 16.8], cap='Masuk ke kasir,<br><b class="pill t">siap diantar</b>')],
  benefit=dict(t=[16.8, 20.0], judul='Kasir <b class="pill">nggak repot</b>', chips=['QR meja siap cetak A4', 'Pesanan bertanda nomor meja', 'Bayar di kasir atau QRIS']))
V[7] = dict(judul='Diskon dan uang laci pakai PIN', dur=23, hook=dict(type='tanya', judul='Diskon & uang laci<br><b class="pill">tanpa izin?</b>', items=['Diskon "teman" kebablasan', 'Uang laci keluar, nggak jelas']),
  scenes=[dict(img='k_diskon_pin.png', t=[3.4, 8.4], cap='Diskon besar butuh<br><b class="pill">PIN manager</b>', crop=dict(src='e_diskon.png', at=5.0, top=960, w=820)),
          dict(img='k_keluar_pin.png', t=[8.4, 12.8], cap='Uang keluar laci<br><b class="pill">tercatat</b>', crop=dict(src='e_keluar_pin.png', at=9.8, top=980, w=860)),
          dict(img='o_pantau2_full.png', t=[12.8, 16.8], cap='Owner lihat<br><b class="pill t">semuanya</b>', scroll=[1700, 1700], crop=dict(src='e_odisk.png', at=14.2, top=1040, w=900))],
  benefit=dict(t=[16.8, 20.0], judul='Cegah <b class="pill">kebocoran kecil</b>', chips=['Batas diskon & uang keluar diatur owner', 'Di atas batas wajib PIN', 'Notifikasi keamanan ke HP owner']))
V[8] = dict(judul='Banyak kasir dan manager', dur=23, hook=dict(type='tanya', judul='Satu HP kasir<br><b class="pill">dipakai bareng?</b>', items=['Nggak tahu siapa yang jualan', 'PIN dipinjam teman']),
  scenes=[dict(img='k_login_isi.png', t=[3.4, 8.0], cap='Tiap kasir<br><b class="pill">PIN sendiri</b>', taps=[[6.0, 195, 397]]),
          dict(img='o_kasir2.png', t=[8.0, 12.6], cap='Satu kasir,<br><b class="pill">satu perangkat</b>', crop=dict(src='e_kasiraktif.png', at=9.4, top=1040, w=900)),
          dict(img='o_kasirpin2.png', t=[12.6, 16.8], cap='Manager bisa<br><b class="pill t">setujui & atur</b>', crop=dict(src='e_kasirpin.png', x=0, y=0, cw=1110, ch=800, sw=1110, at=13.8, top=960, w=840))],
  benefit=dict(t=[16.8, 20.0], judul='Toko bisa <b class="pill">autopilot</b>', chips=['Peran Manager untuk izin diskon', 'Keluarkan kasir dari jauh', 'Shift tercatat per kasir']))
V[9] = dict(judul='Internet putus tetap jualan', dur=23, hook=dict(type='offline', judul='Internet <b class="pill">mati</b>,<br>kasir ikut mati?'),
  scenes=[dict(img='k_offline.png', t=[3.4, 8.6], cap='Tetap bisa<br><b class="pill">jualan</b>', crop=dict(src='e_offline.png', at=5.2, top=1080, w=960)),
          dict(img='k_struk.png', t=[8.6, 12.6], cap='Struk tetap<br><b class="pill">keluar</b>', sfx=[[8.8, 'ding']]),
          dict(img='k_online_lagi.png', t=[12.6, 16.8], cap='Online lagi,<br><b class="pill t">terkirim sendiri</b>', chip=['Tidak ada pesanan yang hilang', 14.0, 1420])],
  benefit=dict(t=[16.8, 20.0], judul='Sinyal lemah? <b class="pill">Aman.</b>', chips=['Pesanan tersimpan di perangkat', 'Terkirim otomatis saat online', 'Aplikasi tetap terbuka']))
V[10] = dict(judul='Sekali bayar, tanpa langganan', dur=23.5, demo=True, hook=dict(type='vs', judul='Aplikasi kasir<br>bayar <b class="pill">tiap bulan?</b>', kiri=['Langganan', 'Bayar tiap bulan', 'Data di server mereka'], kanan=['Kasir Readyku', 'Sekali bayar', 'Data di Google Sheet-mu']),
  scenes=[dict(img='k_menu.png', t=[3.4, 7.6], cap='Kasir lengkap<br>di <b class="pill">HP & tablet</b>'),
          dict(img='o_pantau2.png', t=[7.6, 11.8], cap='Pantau<br><b class="pill">dari mana saja</b>'),
          dict(img='p_menu.png', t=[11.8, 16.0], cap='Pesan online<br><b class="pill t">tanpa komisi</b>')],
  benefit=dict(t=[16.0, 19.6], judul='Coba <b class="pill">gratis</b> dulu', chips=['Buka readyku.github.io/kasir/#demo', 'Mode contoh, tanpa daftar', 'Pasang sekali, sekitar 3 menit']))
for n, c in V.items():
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div id="stage"><div class="grid"></div>
<svg class="a cursor" id="cur" viewBox="0 0 24 24" style="left:0;top:0"><path d="M4 2l15 9.5-6.6 1.2 3.9 7.6-3 1.5-3.9-7.6L4 18.6z" fill="#fff" stroke="#12263A" stroke-width="1.4" stroke-linejoin="round"/></svg>
</div><script src="engine.js"></script><script>window.CFG = {json.dumps(c, ensure_ascii=False)};</script><script src="short.js"></script></body></html>'''
    open(f's{n:02d}.html', 'w').write(html)
json.dump({n: c['judul'] for n, c in V.items()}, open('shorts_judul.json', 'w'), ensure_ascii=False)
print('ok', len(V))
