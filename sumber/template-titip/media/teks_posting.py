"""teks_posting.py -> out/Teks_Posting_Titip-Jual.md (judul, deskripsi YouTube, komentar sematan, caption IG/TikTok, hashtag, jadwal)
+ out/nama_file.json (nama file final per video, nomor Short = urutan tayang)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
PRODUK = '{LINK_PRODUK}'          # ganti dengan link produk Lynk setelah dibuat
TUTOR = '{LINK_TUTORIAL}'         # ganti dengan link video tutorial YouTube
PANDUAN = 'https://readyku.github.io/kasir/titip/'
ALL = 'https://lynk.id/readykuid/9do6pe2mkq2m'
KATALOG = 'https://readykuid.lynk.id/'
APP = 'Titip Jual ke Warung & Toko'
SLUG = 'Titip-Jual'
BASE = ['#titipjual', '#konsinyasi', '#titipkue', '#jualkue', '#kuerumahan', '#usahakue', '#usahamakanan', '#jajananpasar', '#idejualan',
        '#bisnisrumahan', '#templateexcel', '#googlesheets', '#pembukuan', '#umkm', '#readyku']

# (kode, nama pendek, judul YouTube, deskripsi YouTube, caption IG/TikTok, hashtag tambahan)
V = [
    ('promo', 'Promo', 'Titip kue di banyak warung? Laku, setoran, basi, dan nota WA beres',
     'Titip kue, roti, atau keripik di banyak warung, kantin, dan toko? Template Titip Jual ke Warung & Toko menghitung barang laku dari sisa di rak, nilai setoran, yang belum disetor, barang basi, jadwal keliling, nota + pesan WhatsApp, sampai laba bersih per toko dan per bulan.',
     'Titip kue di 10 warung, yang laku berapa? Cukup catat sisa di rak tiap kunjungan. Laku, setoran, yang belum disetor, barang basi, jadwal keliling, nota WhatsApp, sampai laba bersih keluar sendiri. Jalan di Excel dan Google Sheets, tanpa makro.',
     ['#titipwarung', '#kuebasah', '#jualanrumahan']),
    ('s01', 'Laku otomatis', 'Titip 13 donat, sisa 1. Laku berapa, setornya berapa?',
     'Tiap kunjungan cukup isi sisa di rak. Stok sebelum diambil dari kunjungan sebelumnya, jadi laku, harga setor, nilai setoran, dan stok sekarang terhitung sendiri. Contoh Warung Bu Ani 17 Des: donat stok 13, sisa 1, laku 12 x Rp2.500 = Rp30.000.',
     'Titip 13 donat, pas datang sisa 1. Laku 12, setor Rp30.000. Kamu cukup isi sisanya, hitungan laku dan setoran keluar sendiri per produk.',
     ['#donat', '#titipwarung', '#catatanjualan']),
    ('s02', 'Belum disetor', 'Warung bilang "nanti ya mbak"? Setoran yang belum masuk ketahuan',
     'Catat uang yang diterima di sheet Setoran, boleh sebagian. Belum disetor per mitra langsung terlihat di Mitra, Jadwal, Kartu Mitra, dan Dashboard. Contoh 17 Des: Rp1.547.200 masih di 4 mitra, terbesar Minimarket Barokah Rp853.400.',
     'Setoran "nanti ya mbak" lama-lama lupa. Catat yang masuk saja, sisanya kelihatan per toko. Contoh: Rp1.547.200 masih di tangan 4 mitra.',
     ['#setoran', '#titipwarung', '#catatankeuangan']),
    ('s03', 'Barang basi', 'Kue basi di warung, ruginya berapa sebulan?',
     'Barang basi atau rusak yang ditarik dicatat di kolom Tarik basi / rusak. Template menghitung rugi HPP-nya per bulan, per toko, dan per produk. Contoh Desember: 121 pcs basi, rugi HPP Rp227.500.',
     'Kue basi ditarik lalu dibuang, ruginya tidak pernah dihitung. Catat saat ditarik, rugi HPP per bulan dan per toko kelihatan. Desember: 121 pcs, Rp227.500.',
     ['#kuebasi', '#hpp', '#tipsjualan']),
    ('s04', 'Laris tapi tipis', 'Toko yang lebih laris belum tentu lebih untung',
     'Laporan per mitra membandingkan laku, basi, tingkat laku, dan laba tiap toko. Contoh 2026: Warung Pak Darmo laku 2.732 pcs tapi 1.425 pcs basi, laba Rp637.600. Minimarket Barokah laku 1.136 pcs, basi 4, laba Rp5.042.950.',
     'Warung A laku 2.732 pcs, minimarket B cuma 1.136. Mana yang lebih untung? Ternyata warung A basinya 1.425 pcs. Laba per toko kelihatan di laporan.',
     ['#untungrugi', '#evaluasiusaha', '#tipsusaha']),
    ('s05', 'Jadwal keliling', 'Kamis pagi, keliling titipan ke mana dulu?',
     'Jadwal Keliling mengurutkan mitra dari yang paling mendesak: lewat jadwal, hari ini, besok. Tombol Kirim WA membuka WhatsApp mitra dengan pesan siap kirim, termasuk setoran yang belum masuk. Contoh 17 Des: Kafe Kopi Senja lewat 2 hari, Warung Pak Darmo hari ini, 3 toko besok.',
     'Pagi-pagi bingung mau mampir ke toko mana dulu? Jadwal keliling urut dari yang paling mendesak, tinggal kabari mitra lewat WhatsApp.',
     ['#jadwal', '#rutekeliling', '#reseller']),
    ('s06', 'Nota WA', 'Pemilik warung minta nota titipan? Jadi sekali klik',
     'Pilih mitra, nota kunjungan terakhir langsung jadi: laku per produk, subtotal, yang ditarik dan dikirim, belum disetor sebelumnya, dibayar hari ini. Teks WhatsApp siap salin dan tombol WA. Contoh Warung Bu Ani 17 Des: Rp95.000 lunas.',
     'Pemilik warung minta nota? Pilih nama toko, nota titip jual langsung jadi dan bisa dikirim lewat WhatsApp. Tidak ada lagi selisih paham soal setoran.',
     ['#nota', '#whatsappbisnis', '#titipwarung']),
    ('s07', 'Komisi persen', 'Toko oleh-oleh minta komisi 15%, setornya berapa?',
     'Skema setoran dipilih per mitra: harga titip tetap per pcs, atau komisi persen dari harga jual. Harga setor dihitung sendiri. Contoh Minimarket Barokah komisi 15%: keripik Rp12.000 disetor Rp10.200 per bungkus.',
     'Ada toko pakai harga titip, ada yang minta komisi. Pilih skemanya sekali per toko, harga setor keluar sendiri. Keripik Rp12.000 komisi 15% = setor Rp10.200.',
     ['#komisi', '#tokooleholeh', '#keripik']),
    ('s08', 'Umur simpan', 'Donat cuma tahan 2 hari, kapan harus mampir lagi?',
     'Isi umur simpan tiap produk. Jadwal kunjungan berikutnya = kunjungan terakhir + jadwal rutin, tapi maju sendiri bila masih ada produk yang umurnya lebih pendek di toko. Contoh Warung Pak Darmo: rutin tiap 3 hari, ada donat (2 hari), jadi harus datang 17 Des.',
     'Donat cuma tahan 2 hari, padahal jadwal rutin tiap 3 hari. Isi umur simpan per produk, jadwal keliling maju sendiri sebelum kue basi.',
     ['#kuebasah', '#roti', '#jadwal']),
    ('s09', 'Stok di toko', 'Barangmu masih di rak toko, nilainya berapa?',
     'Stok sekarang per produk di tiap toko terhitung dari catatan kunjungan, lengkap dengan nilainya. Contoh 17 Des: 244 pcs senilai Rp1.463.600 masih di rak 9 toko.',
     'Modalmu masih nongkrong di rak toko orang. Berapa pcs, nilainya berapa? Contoh: 244 pcs, Rp1.463.600 di 9 toko, kelihatan tanpa harus keliling.',
     ['#stokbarang', '#modalusaha', '#titipwarung']),
    ('s10', 'Laba setahun', 'Titip jual setahun, untung bersihnya berapa?',
     'Laporan Tahunan menghitung barang laku, basi, tingkat laku, nilai setoran, uang diterima, HPP, rugi basi, biaya lain, dan laba bersih per bulan, per mitra, dan per produk. Contoh 2026: laba bersih Rp16.526.850, tingkat laku 87,9%.',
     'Sudah setahun titip kue di warung, sebenarnya untung berapa? Setelah HPP, barang basi, dan bensin: Rp16.526.850. Laporan per bulan, per toko, per produk.',
     ['#labausaha', '#laporankeuangan', '#usahakue']),
]
URUT = ['promo'] + [f's{i:02d}' for i in range(1, 11)]   # nomor Short = urutan tayang
HARI = ['Senin 11 Jan 2027', 'Selasa 12 Jan', 'Rabu 13 Jan', 'Kamis 14 Jan', 'Jumat 15 Jan', 'Sabtu 16 Jan', 'Minggu 17 Jan', 'Senin 18 Jan',
        'Selasa 19 Jan', 'Rabu 20 Jan', 'Kamis 21 Jan']

def fname(k, nama):
    if k == 'promo': return f'Promo_{SLUG}_9x16.mp4'
    return f'Short_{URUT.index(k):02d}_' + re.sub('[^A-Za-z0-9]+', '-', nama).strip('-') + '.mp4'

def tags(extra):
    t = []
    for x in extra + BASE:
        if x not in t: t.append(x)
    t = t[:30]; s = ' '.join(t)
    while len(s) > 500: t.pop(); s = ' '.join(t)
    return s

def no_emoji(s): return not re.search('[\U0001F000-\U0001FFFF☀-➿]', s)

out = [f'# Teks posting: {APP} (promo + 10 Shorts + tutorial)', '',
       'Semua teks tanpa emoji. Ganti `{LINK_PRODUK}` dengan link produk Lynk setelah produk dibuat, dan `{LINK_TUTORIAL}` dengan link video tutorial YouTube.',
       'Hashtag: satu blok per video, maksimal 30 tag dan 500 karakter. Harga tidak disebut di video maupun caption. CTA: cek link di bio.', '',
       '## Usulan jadwal tayang (YouTube Shorts, Instagram Reels, TikTok)', '',
       'Alasan: slot 19.00 terisi terus sampai 17 Jan (14 Short demo 13-26 Des, promo Kasir 27 Des, promo #14 28 Des, Short #14 29 Des-7 Jan, Short Kasir 8-17 Jan). Slot 12.00 terisi promo #15 31 Des dan Short #15 1-10 Jan. Jadi seri ini memakai slot 12.00 yang kosong mulai 11 Jan, tidak bentrok dengan seri mana pun. Pertengahan Januari juga pas: penjual kue bersiap menambah titipan menjelang Ramadan (mulai sekitar 8 Feb 2027, musim takjil).', '',
       '| Hari | Jam (WIB) | Video | File |', '|---|---|---|---|',
       f'| {HARI[0]} | 09.00 | Tutorial 16:9 (YouTube saja, boleh Tidak publik/Unlisted; halaman panduan sudah memuat videonya) | Tutorial_{SLUG}_16x9.mp4 |']
for i, k in enumerate(URUT):
    v = next(x for x in V if x[0] == k)
    out.append(f'| {HARI[i]} | 12.00 | {v[1]} | {fname(k, v[1])} |')
out += ['', 'Catatan jadwal: produk Lynk harus sudah tayang sebelum promo. Di YouTube, isi "Video terkait" (Related video) setiap Short dengan video tutorial. '
        'Kalau ingin lebih cepat, seri ini bisa tayang pukul 16.00 mulai 19 Des (jam itu kosong di semua seri), asalkan produk Lynk sudah dibuat.', '']

for k in URUT:
    _, nama, judul, desk, cap, extra = next(x for x in V if x[0] == k)
    h = tags(extra); f = fname(k, nama)
    yt = (f'{desk}\n\nTemplate {APP} (Excel & Google Sheets):\n{PRODUK}\n\nCara pakai lengkap (tutorial):\n{TUTOR}\n\n'
          f'Semua template Readyku, termasuk yang rilis sampai akhir 2027 (All-Access):\n{ALL}\n\nKatalog Readyku:\n{KATALOG}\n\nData di video adalah data contoh.\n\n{h}')
    kom = f'Template {APP} ada di sini:\n{PRODUK}\nCara pakainya (video tutorial):\n{TUTOR}'
    capt = f'{cap}\n\nTemplate {APP}, cek link di bio.\n\n{h}'
    assert len(judul) <= 100 and all(no_emoji(x) for x in (judul, yt, kom, capt)), k
    out += [f'## {f}', '', f'**Judul (YouTube Shorts, {len(judul)} karakter)**', '', '```', judul, '```', '',
            '**Deskripsi YouTube**', '', '```', yt, '```', '', '**Komentar sematan (YouTube)**', '', '```', kom, '```', '',
            '**Caption Instagram / TikTok**', '', '```', capt, '```', '', f'**Hashtag ({len(h)} karakter, {len(h.split())} tag)**', '', '```', h, '```', '']

bab = [('0:00', 'Pilih file yang tepat (Excel / Google Sheets)'), ('0:18', 'Pengaturan & produk: HPP, harga titip, umur simpan'), ('0:31', 'Daftarkan mitra: harga titip atau komisi'),
       ('0:45', 'Catat tiap kunjungan: sisa, tarik, kirim'), ('0:59', 'Catat setoran'), ('1:12', 'Jadwal keliling & WA'), ('1:25', 'Nota & WhatsApp'),
       ('1:38', 'Kartu mitra: laba per toko'), ('1:51', 'Dashboard & laporan')]
h = tags(['#tutorialexcel', '#carapakai', '#konsinyasi'])
yt = (f'Cara memakai template {APP} dari Readyku, langkah demi langkah: pilih file, isi produk dan mitra, catat kunjungan dan setoran, '
      'jadwal keliling, nota WhatsApp, kartu mitra, dashboard dan laporan.\n\n' + '\n'.join(f'{a} {b}' for a, b in bab) +
      f'\n\nTemplate {APP}:\n{PRODUK}\n\nPanduan bergambar (PDF & online):\n{PANDUAN}\n\nAll-Access semua template Readyku:\n{ALL}\n\nKatalog Readyku:\n{KATALOG}\n\nData di video adalah data contoh.\n\n{h}')
assert no_emoji(yt)
out += [f'## Tutorial_{SLUG}_16x9.mp4 (YouTube, video biasa 16:9)', '', '**Judul**', '', '```', f'Cara pakai template {APP} (Excel & Google Sheets)', '```', '',
        '**Deskripsi YouTube (dengan bab/chapter)**', '', '```', yt, '```', '', '**Komentar sematan**', '', '```',
        f'Template-nya ada di sini:\n{PRODUK}\nAda pertanyaan soal cara pakai? Tulis di komentar.', '```', '']
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', f'Teks_Posting_{SLUG}.md'), 'w').write('\n'.join(out))
print('ok', len(out), 'baris')
for k in URUT:
    v = next(x for x in V if x[0] == k); t = tags(v[5]); print(k, fname(k, v[1]), len(v[2]), len(t), len(t.split()))
json.dump({k: fname(k, next(x for x in V if x[0] == k)[1]) for k in URUT}, open(os.path.join(HERE, 'out', 'nama_file.json'), 'w'), indent=1)
