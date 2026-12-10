"""teks_posting.py -> out/Teks_Posting_Absen-Gajian-Karyawan.md (judul, deskripsi YouTube, komentar sematan, caption IG/TikTok, hashtag, jadwal)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
PRODUK = '{LINK_PRODUK}'          # ganti dengan link produk Lynk setelah dibuat
TUTOR = '{LINK_TUTORIAL}'         # ganti dengan link video tutorial YouTube
ALL = 'https://lynk.id/readykuid/9do6pe2mkq2m'
KATALOG = 'https://readykuid.lynk.id/'
BASE = ['#gajikaryawan', '#absensikaryawan', '#slipgaji', '#umkm', '#usahakecil', '#templateexcel', '#exceltips', '#googlesheets', '#pembukuanumkm',
        '#bisnisrumahan', '#warungmakan', '#karyawan', '#hrd', '#readyku']

V = [
    ('promo', 'Promo 55 dtk', 'Gajian karyawan tanpa hitung manual: absen, kasbon, slip WA, THR',
     'Gajian Sabtu masih dihitung manual sampai malam? Template Absen & Gajian Karyawan menghitung upah dari absen harian, lembur, kasbon yang dicicil, uang amplop, slip WA, sampai THR Lebaran.',
     'Gajian Sabtu masih dihitung manual sampai malam? Isi absen pakai satu huruf, gaji semua karyawan langsung jadi: upah, uang makan, lembur, potongan, cicilan kasbon, pecahan uang amplop, slip lewat WhatsApp, sampai THR Lebaran. Jalan di Excel dan Google Sheets, tanpa makro.',
     ['#kasbon', '#thr', '#payroll', '#tokokelontong', '#bengkel', '#laundry', '#konveksi']),
    ('s01', 'Kasbon dicicil', 'Kasbon karyawan dicicil otomatis, sisanya langsung kelihatan',
     'Catat kasbon sekali, cicilannya otomatis dipotong tiap gajian sampai lunas. Sisa kasbon tiap karyawan terpantau dan ikut tampil di slip serta pesan WA.',
     'Karyawan kasbon, lalu lupa dipotong? Catat sekali di sheet Kasbon, isi cicilan per gajian, dan potongannya jalan sendiri sampai lunas. Sisa kasbon ikut tampil di slip dan pesan WA.',
     ['#kasbon', '#kasbonkaryawan', '#catatanutang', '#warung']),
    ('s02', 'Gajian langsung jadi', 'Gaji 8 karyawan langsung jadi dari absen harian',
     'Pilih periode gajian, tabelnya langsung terisi: upah pokok, uang makan, lembur, potongan, cicilan kasbon, dan kolom DIBAYAR yang siap dibagikan.',
     'Gaji 8 karyawan minggu ini, dihitung otomatis dari absen. Pilih periode, tabel langsung jadi: upah, uang makan, lembur, potongan, kasbon, dan jumlah yang dibayar per orang.',
     ['#payroll', '#gajian', '#gajimingguan', '#rumahmakan']),
    ('s03', 'Pecahan amplop', 'Mau tukar uang buat amplop gaji? Ini daftar pecahannya',
     'Template tahu siapa yang dibayar tunai, lalu menghitung berapa lembar 100 ribu, 50 ribu, sampai koin yang perlu ditukar supaya semua amplop pas.',
     'Mau ke bank tukar uang buat amplop gaji, tapi bingung berapa lembar? Template menghitung pecahan uang dari semua karyawan yang dibayar tunai. Totalnya pas dengan gaji.',
     ['#amplopgaji', '#uangtunai', '#gajian', '#tokokelontong']),
    ('s04', 'Slip WA', 'Karyawan tanya rincian gaji? Kirim slip lewat WhatsApp',
     'Slip gaji rinci per orang: pendapatan, potongan, cicilan kasbon, jumlah dibayar, dan sisa kasbon. Klik tombol, WhatsApp terbuka dengan ringkasan gaji siap kirim.',
     'Karyawan tanya kenapa gajinya segini? Slip gaji rinci per orang langsung jadi. Klik tombol hijau, ringkasan gaji terbuka di WhatsApp, tinggal kirim.',
     ['#slipgajiwa', '#whatsappbisnis', '#transparansi', '#karyawanbahagia']),
    ('s05', 'THR prorata', 'THR Lebaran 2027 untuk karyawan: dihitung otomatis, termasuk prorata',
     'Lebaran 2027 jatuh 10 Maret, THR paling lambat H-7. Template menghitung THR tiap karyawan: 1 bulan upah untuk masa kerja 12 bulan atau lebih, prorata untuk yang kurang dari 12 bulan, rata-rata upah untuk pekerja harian dan borongan.',
     'Lebaran 2027 makin dekat. THR karyawan sudah siap? Template menghitung THR per orang, termasuk prorata untuk yang baru bekerja beberapa bulan dan rata-rata upah untuk pekerja harian.',
     ['#thr', '#thrlebaran', '#thr2027', '#lebaran2027']),
    ('s06', 'Telat dan alpa', 'Karyawan telat dan alpa, potongan gaji otomatis',
     'Isi kode absen: T telat, A alpa, ½ setengah hari. Aturan potongan per kode bisa diatur sendiri, dan gaji terpotong otomatis saat gajian.',
     'Pagi-pagi chat karyawan masuk: telat, nggak masuk, izin setengah hari. Cukup isi kode absen, aturan potongannya bisa kamu atur, dan gaji terpotong otomatis.',
     ['#absensi', '#disiplinkerja', '#telat', '#absenharian']),
    ('s07', 'Borongan per pcs', 'Gaji kurir per antaran (borongan) dihitung otomatis',
     'Untuk karyawan borongan, isi jumlah pcs per hari. Upah dihitung dari tarif per pcs di data karyawan dan langsung masuk tabel gajian, slip, dan WA.',
     'Gaji kurir dihitung per antaran? Isi jumlah pcs tiap hari, upah borongan langsung jadi: 85 pcs x Rp8.000. Karyawan harian, tetap, dan borongan bisa dalam satu file.',
     ['#borongan', '#upahborongan', '#kurir', '#konveksi']),
    ('s08', 'Lembur', 'Lembur karyawan: jam x tarif, langsung masuk gaji',
     'Ketik jam lembur per hari, boleh desimal. Tarif lembur per orang diambil dari data karyawan, dan totalnya langsung masuk tabel gajian dan slip.',
     'Sabtu ramai, banyak yang lembur. Ketik jam lembur per hari, jam x tarif dihitung otomatis dan langsung masuk gaji. Contoh: Dina lembur 5 jam = Rp60.000.',
     ['#lembur', '#upahlembur', '#jamkerja', '#restoran']),
    ('s09', 'Biaya gaji vs omzet', 'Biaya gaji vs omzet: usahamu masih sehat?',
     'Dashboard bulanan menampilkan biaya gaji, total dibayar, kehadiran, lembur, telat, dan kasbon. Isi omzet bulanan untuk melihat persentase biaya gaji dan batas sehat yang bisa kamu atur.',
     'Biaya gaji Desember Rp17.760.000, sehat atau kebanyakan? Dashboard membandingkan biaya gaji dengan omzet bulanan dan menampilkan tren 12 bulan.',
     ['#dashboard', '#omzet', '#keuanganusaha', '#manajemenusaha']),
    ('s10', 'Tanda terima', 'Karyawan bilang belum digaji? Pakai daftar tanda terima',
     'Setiap gajian, cetak daftar tanda terima berisi nama, cara bayar, dan jumlah dibayar. Minta tanda tangan saat membayar dan simpan sebagai bukti.',
     'Karyawan bilang belum digaji, padahal sudah? Cetak daftar tanda terima tiap gajian, minta tanda tangan saat membayar. Bukti bayar tersimpan rapi.',
     ['#buktibayar', '#tandaterima', '#administrasi', '#tokobangunan']),
]
HARI = ['Senin 14 Des 2026', 'Selasa 15 Des', 'Rabu 16 Des', 'Kamis 17 Des', 'Jumat 18 Des', 'Sabtu 19 Des', 'Minggu 20 Des', 'Senin 21 Des', 'Selasa 22 Des',
        'Rabu 23 Des', 'Kamis 24 Des']
URUT = ['promo', 's02', 's01', 's03', 's06', 's04', 's07', 's08', 's10', 's09', 's05']   # hook terkuat dulu, THR terakhir (makin dekat Lebaran makin relevan)


def fname(k, nama):
    if k == 'promo': return 'Promo_Absen-Gajian-Karyawan_9x16.mp4'
    return f'Short_{URUT.index(k):02d}_' + re.sub('[^A-Za-z0-9]+', '-', nama).strip('-') + '.mp4'


def tags(extra):
    t = []
    for x in extra + BASE:
        if x not in t: t.append(x)
    t = t[:30]
    s = ' '.join(t)
    while len(s) > 500: t.pop(); s = ' '.join(t)
    return s


def no_emoji(s): return not re.search('[\U0001F000-\U0001FFFF☀-➿]', s)


out = ['# Teks posting: Absen & Gajian Karyawan (promo + 10 Shorts + tutorial)', '',
       'Semua teks tanpa emoji. Ganti `{LINK_PRODUK}` dengan link produk Lynk setelah produk dibuat, dan `{LINK_TUTORIAL}` dengan link video tutorial YouTube.',
       'Hashtag: satu blok per video, maksimal 30 tag dan 500 karakter. Harga tidak disebut di video maupun caption.', '',
       '## Usulan jadwal tayang (YouTube Shorts, Instagram Reels, TikTok)', '',
       '| Hari | Jam (WIB) | Video | File |', '|---|---|---|---|',
       f'| {HARI[0]} | 09.00 | Tutorial 16:9 (YouTube saja, boleh Tidak publik/Unlisted; dipakai QR di PDF Mulai di Sini) | Tutorial_Absen-Gajian-Karyawan_16x9.mp4 |']
for i, k in enumerate(URUT):
    v = next(x for x in V if x[0] == k)
    out.append(f'| {HARI[i]} | 19.00 | {v[1]} | {fname(k, v[1])} |')
out += ['', 'Catatan jadwal: produk Lynk harus sudah tayang sebelum promo. Di YouTube, isi "Video terkait" (Related video) tiap Short dengan video tutorial. Kalau ingin lebih rapat, tayangkan 2 Short per hari (12.00 dan 19.00) mulai hari ke-2.', '']

for k in URUT:
    _, nama, judul, desk, cap, extra = next(x for x in V if x[0] == k)
    h = tags(extra)
    f = fname(k, nama)
    yt = (f'{desk}\n\nTemplate Absen & Gajian Karyawan (Excel & Google Sheets):\n{PRODUK}\n\nCara pakai lengkap (tutorial):\n{TUTOR}\n\n'
          f'Semua template Readyku, termasuk yang rilis sampai akhir 2027 (All-Access):\n{ALL}\n\nKatalog Readyku:\n{KATALOG}\n\nData di video adalah data contoh.\n\n{h}')
    kom = f'Template Absen & Gajian Karyawan ada di sini:\n{PRODUK}\nCara pakainya (video tutorial):\n{TUTOR}'
    capt = f'{cap}\n\nTemplate Absen & Gajian Karyawan, cek link di bio.\n\n{h}'
    assert len(judul) <= 100 and all(no_emoji(x) for x in (judul, yt, kom, capt)), k
    out += [f'## {f}', '', f'**Judul (YouTube Shorts, {len(judul)} karakter)**', '', '```', judul, '```', '',
            '**Deskripsi YouTube**', '', '```', yt, '```', '', '**Komentar sematan (YouTube)**', '', '```', kom, '```', '',
            '**Caption Instagram / TikTok**', '', '```', capt, '```', '', f'**Hashtag ({len(h)} karakter, {len(h.split())} tag)**', '', '```', h, '```', '']

# tutorial 16:9
bab = [('0:00', 'Pembuka'), ('0:05', 'Pilih file yang tepat (Excel / Google Sheets)'), ('0:19', 'Isi Pengaturan'), ('0:33', 'Daftarkan karyawan'), ('0:47', 'Isi absen setiap hari'),
       ('1:01', 'Catat lembur & borongan'), ('1:15', 'Kasbon, bonus, potongan'), ('1:29', 'Hari gajian'), ('1:44', 'Slip gaji & WhatsApp'), ('1:58', 'Tanda terima'),
       ('2:12', 'THR Lebaran'), ('2:26', 'Dashboard & Rekap'), ('2:40', 'Penutup')]
h = tags(['#tutorialexcel', '#carapakai', '#kasbon', '#thr'])
yt = ('Cara memakai template Absen & Gajian Karyawan dari Readyku, langkah demi langkah: pilih file, isi pengaturan, data karyawan, absen harian, lembur dan borongan, '
      'kasbon, hari gajian, slip & WhatsApp, tanda terima, THR Lebaran, dashboard dan rekap.\n\n' + '\n'.join(f'{a} {b}' for a, b in bab) +
      f'\n\nTemplate Absen & Gajian Karyawan:\n{PRODUK}\n\nAll-Access semua template Readyku:\n{ALL}\n\nKatalog Readyku:\n{KATALOG}\n\nData di video adalah data contoh.\n\n{h}')
assert no_emoji(yt)
out += ['## Tutorial_Absen-Gajian-Karyawan_16x9.mp4 (YouTube, video biasa 16:9)', '', '**Judul**', '', '```', 'Cara pakai template Absen & Gajian Karyawan (Excel & Google Sheets)', '```', '',
        '**Deskripsi YouTube (dengan bab/chapter)**', '', '```', yt, '```', '', '**Komentar sematan**', '', '```',
        f'Template-nya ada di sini:\n{PRODUK}\nAda pertanyaan soal cara pakai? Tulis di komentar.', '```', '']
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'Teks_Posting_Absen-Gajian-Karyawan.md'), 'w').write('\n'.join(out))
print('ok', len(out), 'baris')
for k in URUT:
    v = next(x for x in V if x[0] == k); print(k, len(v[2]), len(tags(v[5])), len(tags(v[5]).split()))

import json
json.dump({k: fname(k, next(x for x in V if x[0] == k)[1]) for k in URUT}, open(os.path.join(HERE, 'out', 'nama_file.json'), 'w'), indent=1)
