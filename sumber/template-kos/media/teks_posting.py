"""teks_posting.py -> out/Teks_Posting_Kelola-Kos-Kontrakan.md (judul, deskripsi YouTube, komentar sematan, caption IG/TikTok, hashtag, jadwal)
+ out/nama_file.json (nama file final per video, nomor Short = urutan tayang)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
PRODUK = '{LINK_PRODUK}'          # ganti dengan link produk Lynk setelah dibuat
TUTOR = '{LINK_TUTORIAL}'         # ganti dengan link video tutorial YouTube
PANDUAN = 'https://readyku.github.io/kasir/kos/'
ALL = 'https://lynk.id/readykuid/9do6pe2mkq2m'
KATALOG = 'https://readykuid.lynk.id/'
APP = 'Kelola Kos & Kontrakan'
BASE = ['#kos', '#kosan', '#kost', '#bisniskos', '#juragankos', '#pemilikkos', '#kontrakan', '#rumahkontrakan', '#bisnisproperti',
        '#templateexcel', '#exceltips', '#googlesheets', '#pembukuan', '#umkm', '#readyku']

# (kode, nama pendek, judul YouTube, deskripsi YouTube, caption IG/TikTok, hashtag tambahan)
V = [
    ('promo', 'Promo', 'Nagih kos tanpa buku catatan: tagihan, denda, listrik, kuitansi WA',
     'Tanggal muda, nagih penghuni kos satu-satu? Template Kelola Kos & Kontrakan menghitung tagihan sewa tiap penghuni, denda telat, listrik per kWh dari meteran, bayar nyicil, kuitansi + pesan WhatsApp, sampai laba bersih bulanan.',
     'Tanggal muda, masih nagih penghuni kos satu-satu? Tagihan tiap penghuni keluar sendiri, lengkap dengan status lunas atau telat, denda otomatis, listrik per kWh dari meteran, kuitansi dan pesan WhatsApp, sampai laba bersih kos. Jalan di Excel dan Google Sheets, tanpa makro.',
     ['#tagihankos', '#bayarkos', '#anakkos']),
    ('s01', 'Siapa belum bayar', '13 kamar terisi. Siapa yang belum bayar kos bulan ini?',
     'Buka sheet Tagihan Bulan Ini: semua penghuni tampil per kamar dengan status LUNAS, jatuh tempo, telat berapa hari, atau nunggak berapa tagihan. Ringkasan lunas dan belum lunas langsung ada.',
     'Kos 13 kamar, siapa yang belum bayar bulan ini? Tidak perlu buka buku atau scroll chat transfer. Satu layar: lunas, jatuh tempo, telat, nunggak, plus tombol WA tagih.',
     ['#tagihankos', '#bayarkos', '#kosputri']),
    ('s02', 'Denda telat', 'Penghuni telat bayar kos? Denda masuk tagihan otomatis',
     'Atur sekali di Pengaturan: toleransi berapa hari dan denda berapa. Tagihan yang belum lunas setelah lewat toleransi otomatis kena denda, sekali per tagihan. Contoh: jatuh tempo 10 Des, toleransi 3 hari, belum bayar 15 Des = sewa 800.000 + denda 50.000.',
     'Penghuni lewat jatuh tempo, dendanya berapa? Atur toleransi dan nominal denda sekali, lalu denda masuk ke tagihan sendiri. Contoh Dewi: telat 5 hari, tagihan jadi Rp850.000.',
     ['#dendakos', '#telatbayar', '#aturankos']),
    ('s03', 'Listrik meteran', 'Listrik kos per kWh dari meteran, masuk tagihan sendiri',
     'Untuk kamar dengan meteran sendiri: catat angka meteran akhir bulan, pemakaian dikali tarif per kWh dan masuk tagihan bulan berikutnya. Contoh A07: 4.308 - 4.200 = 108 kWh x Rp1.500 = Rp162.000.',
     'Listrik kamar AC dihitung pakai kalkulator tiap bulan? Catat angka meteran, pemakaian x tarif langsung masuk tagihan berikutnya. A07: 108 kWh = Rp162.000.',
     ['#listrikkos', '#meteranlistrik', '#kosac']),
    ('s04', 'Bayar nyicil', 'Penghuni kos bayar nyicil? Sisanya tidak akan lupa',
     'Catat setiap uang masuk apa adanya. Pembayaran otomatis menutup tagihan paling lama dulu, sisanya terbawa ke bulan berikutnya dan terlihat di Tagihan Bulan Ini serta Kartu Penghuni.',
     'Penghuni bayar setengah dulu, sisanya nanti. Catat yang masuk saja: sisa tagihan terbawa sendiri dan kelihatan sampai lunas. Contoh Siti: bayar 500.000, sisa 350.000.',
     ['#bayarnyicil', '#anakkos', '#catatankeuangan']),
    ('s05', 'Kuitansi WA', 'Penghuni minta bukti bayar kos? Kuitansi + WhatsApp sekali klik',
     'Pilih penghuni dan bulan. Lembar kuitansi berubah sendiri jadi KUITANSI LUNAS bila sudah lunas, lengkap dengan rincian sewa, listrik, pembayaran, dan nomor kuitansi. Teks WhatsApp siap salin dan tombol WA membuka chat penghuni.',
     'Penghuni minta bukti bayar? Pilih nama, kuitansi lunas langsung jadi: sewa, listrik, tanggal bayar, nomor kuitansi. Kirim lewat WhatsApp sekali klik.',
     ['#kuitansi', '#buktibayar', '#whatsappbisnis']),
    ('s06', 'Deposit', 'Penghuni pindah, deposit dikembalikan berapa?',
     'Saat penghuni keluar: catat kerusakan atau galon di Tagihan Lain, potong tunggakan lewat cara bayar Potong deposit, dan Deposit kembali (saran) dihitung otomatis. Contoh Novi: deposit 750.000 - kerusakan 150.000 - galon 20.000 = Rp580.000.',
     'Penghuni pindah, deposit dibalikin berapa? Kerusakan dan tagihan terakhir dipotong, sisanya dihitung sendiri. Novi: deposit 750.000, kembali Rp580.000.',
     ['#depositkos', '#pindahkos', '#anakkos']),
    ('s07', 'Kamar kosong', 'Kamar kos kosong sejak September, rugi berapa?',
     'Sheet Kamar menunjukkan status tiap kamar: terisi, kosong, dan sejak kapan. Dashboard menghitung okupansi bulan ini dan potensi sewa yang hilang dari kamar kosong.',
     'Kamar kosong sejak September, sudah hilang berapa? Status setiap kamar kelihatan, okupansi dan potensi sewa yang hilang muncul di Dashboard.',
     ['#kamarkosong', '#okupansi', '#bisnissewa']),
    ('s08', 'Jatuh tempo', 'Tanggal bayar kos beda-beda tiap penghuni? Ini cara mengingatnya',
     'Jatuh tempo otomatis mengikuti tanggal masuk masing-masing penghuni (atau semua di tanggal tetap dengan prorata bulan pertama). Dashboard menampilkan siapa yang jatuh tempo 7 hari ke depan dan kontrak yang habis dalam 30 hari.',
     'Masuk tanggal 3, 10, 18, 25: tanggal bayarnya beda-beda. Jatuh tempo ikut tanggal masuk, dan pengingat 7 hari ke depan muncul sendiri.',
     ['#jatuhtempo', '#bayarkos', '#manajemenkos']),
    ('s09', 'Laba bersih', 'Untung kos setahun berapa? Laporan per bulan dan per kamar',
     'Catat pengeluaran (listrik PLN, air, WiFi, penjaga, perbaikan). Laporan Tahunan menghitung tagihan, uang masuk, pengeluaran, laba bersih dan margin per bulan, plus hasil bersih per kamar. Contoh 2026: laba bersih Rp125.075.000.',
     'Bisnis kos sebenarnya untung berapa setahun? Uang masuk dikurangi pengeluaran, per bulan dan per kamar, langsung jadi laporan.',
     ['#labakos', '#laporankeuangan', '#investasiproperti']),
    ('s10', 'Kontrakan tahunan', 'Kontrakan bayar setahun, kapan tagih lagi?',
     'Siklus bayar dipilih per penghuni: Bulanan, 3 Bulan, 6 Bulan, atau Tahunan, dengan harga khusus bila perlu. Tanggal dan jumlah tagihan berikutnya langsung terlihat. Contoh: kontrakan tahunan berikutnya 1 Jul 2027, 12 x 1.400.000.',
     'Kontrakan dibayar setahun sekali, gampang lupa kapan tagih lagi. Pilih siklus Tahunan, tagihan berikutnya langsung terjadwal: 1 Jul 2027, Rp16.800.000.',
     ['#kontrakantahunan', '#rumahpetak', '#sewarumah']),
]
URUT = ['promo'] + [f's{i:02d}' for i in range(1, 11)]   # nomor Short = urutan tayang
HARI = ['Sabtu 26 Des 2026', 'Minggu 27 Des', 'Senin 28 Des', 'Selasa 29 Des', 'Rabu 30 Des', 'Kamis 31 Des', 'Jumat 1 Jan 2027', 'Sabtu 2 Jan',
        'Minggu 3 Jan', 'Senin 4 Jan', 'Selasa 5 Jan']

def fname(k, nama):
    if k == 'promo': return 'Promo_Kelola-Kos-Kontrakan_9x16.mp4'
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
       'Alasan: seri #14 Absen & Gajian tayang 14–24 Des pukul 19.00, jadi seri ini mulai sesudahnya. Pemilik kos menagih di awal bulan, jadi Short tentang tagihan, denda, dan kuitansi jatuh di akhir Desember sampai awal Januari.', '',
       '| Hari | Jam (WIB) | Video | File |', '|---|---|---|---|',
       f'| {HARI[0]} | 09.00 | Tutorial 16:9 (YouTube saja, boleh Tidak publik/Unlisted; halaman panduan sudah memuat videonya) | Tutorial_Kelola-Kos-Kontrakan_16x9.mp4 |']
for i, k in enumerate(URUT):
    v = next(x for x in V if x[0] == k)
    out.append(f'| {HARI[i]} | 19.00 | {v[1]} | {fname(k, v[1])} |')
out += ['', 'Catatan jadwal: produk Lynk harus sudah tayang sebelum promo. Di YouTube, isi "Video terkait" (Related video) setiap Short dengan video tutorial. '
        'Kalau ingin lebih cepat, Short bisa tayang pukul 12.00 berdampingan dengan seri #14 mulai 15 Des.', '']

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

bab = [('0:00', 'Pembuka'), ('0:05', 'Pilih file yang tepat (Excel / Google Sheets)'), ('0:18', 'Isi Pengaturan: jatuh tempo, denda, tarif listrik'), ('0:31', 'Daftarkan kamar'),
       ('0:44', 'Daftarkan penghuni'), ('0:58', 'Catat setiap pembayaran & tagihan lain'), ('1:11', 'Isi meteran listrik'), ('1:24', 'Tagihan bulan ini & WA tagih'),
       ('1:38', 'Kuitansi & WhatsApp'), ('1:51', 'Kartu penghuni & deposit'), ('2:04', 'Dashboard & laporan'), ('2:17', 'Penutup')]
h = tags(['#tutorialexcel', '#carapakai', '#tagihankos'])
yt = (f'Cara memakai template {APP} dari Readyku, langkah demi langkah: pilih file, isi pengaturan, daftar kamar dan penghuni, catat pembayaran, '
      'meteran listrik, tagihan bulan ini, kuitansi WhatsApp, kartu penghuni dan deposit, dashboard dan laporan.\n\n' + '\n'.join(f'{a} {b}' for a, b in bab) +
      f'\n\nTemplate {APP}:\n{PRODUK}\n\nPanduan bergambar (PDF & online):\n{PANDUAN}\n\nAll-Access semua template Readyku:\n{ALL}\n\nKatalog Readyku:\n{KATALOG}\n\nData di video adalah data contoh.\n\n{h}')
assert no_emoji(yt)
out += [f'## Tutorial_Kelola-Kos-Kontrakan_16x9.mp4 (YouTube, video biasa 16:9)', '', '**Judul**', '', '```', f'Cara pakai template {APP} (Excel & Google Sheets)', '```', '',
        '**Deskripsi YouTube (dengan bab/chapter)**', '', '```', yt, '```', '', '**Komentar sematan**', '', '```',
        f'Template-nya ada di sini:\n{PRODUK}\nAda pertanyaan soal cara pakai? Tulis di komentar.', '```', '']
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'Teks_Posting_Kelola-Kos-Kontrakan.md'), 'w').write('\n'.join(out))
print('ok', len(out), 'baris')
for k in URUT:
    v = next(x for x in V if x[0] == k); t = tags(v[5]); print(k, fname(k, v[1]), len(v[2]), len(t), len(t.split()))
json.dump({k: fname(k, next(x for x in V if x[0] == k)[1]) for k in URUT}, open(os.path.join(HERE, 'out', 'nama_file.json'), 'w'), indent=1)
