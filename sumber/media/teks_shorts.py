"""teks_shorts.py -> Teks_Posting_Shorts_Kasir-Readyku.md (judul, caption, komentar sematan, hashtag per video)."""
import json
J = json.load(open('/home/claude/media/vid/shorts_judul.json'))
DEMO = 'Mau coba dulu? Buka readyku.github.io/kasir/#demo di HP. Mode contoh langsung jalan, tanpa daftar dan tanpa pasang apa pun.'
BASE = '#aplikasikasir #kasirumkm #kasirwarung #umkmindonesia #readyku'
V = {
1: ('Tutup toko tanpa hitung nota satu-satu: rekap kasir otomatis | Kasir Readyku',
    'Tutup toko masih hitung nota satu-satu? Di Kasir Readyku, kasir cukup tekan Tutup shift.\n\nAplikasi menghitung uang yang seharusnya ada di laci: tunai, QRIS, transfer, kasbon, dan uang keluar. Kasir tinggal isi uang yang benar-benar ada, selisihnya langsung kelihatan. Ringkasannya bisa langsung dikirim ke WA owner, dan selisih laci masuk sebagai notifikasi.\n\nCek link di bio.',
    DEMO, '#tutupkasir #rekapharian #selisihkas #warungmakan #usahakuliner #kasironline #googlesheets'),
2: ('Cek omzet toko dari rumah, langsung dari HP owner | Kasir Readyku',
    'Lagi di rumah tapi penasaran omzet toko hari ini? Buka aplikasi Owner di HP.\n\nOmzet, jumlah pesanan, rata-rata per pesanan, menu terlaris, dan cara bayar diperbarui otomatis tiap 20 detik. Kamu juga bisa lihat siapa yang sedang jaga kasir.\n\nCek link di bio.',
    DEMO, '#omzettoko #pantautoko #bisnisumkm #warungmakan #kedaikopi #usahakuliner #googlesheets'),
3: ('Notifikasi toko langsung ke HP owner: pesanan, stok, selisih laci | Kasir Readyku',
    'HP bunyi, toko laku. Kasir Readyku mengirim notifikasi ke HP owner, walau aplikasinya sedang ditutup.\n\nPilih sendiri yang mau kamu terima: pesanan baru, pesanan online, stok menipis, pesanan dibatalkan, selisih laci, dan ringkasan harian di jam yang kamu pilih.\n\nCek link di bio.',
    DEMO, '#notifikasi #pantautoko #ownerumkm #bisnisumkm #warungmakan #usahakuliner #kasironline'),
4: ('Kasbon pelanggan tercatat rapi, ingatkan lewat WhatsApp | Kasir Readyku',
    'Pelanggan bilang besok dibayar, lalu lupa? Di Kasir Readyku, kasbon dicatat saat bayar, lengkap dengan nama pelanggan.\n\nDaftar kasbon belum lunas selalu ada di kasir. Saat pelanggan bayar, tekan Terima bayar. Mau mengingatkan? Tekan Ingatkan via WA. Owner juga bisa lihat total kasbon dari HP.\n\nCek link di bio.',
    DEMO, '#kasbon #catatanutang #warungkelontong #warungmakan #bisnisumkm #usahakuliner #kasironline'),
5: ('Terima pesanan online dan PO tanpa chat numpuk di WhatsApp | Kasir Readyku',
    'Chat pesanan numpuk di WhatsApp? Kasih pembeli link pesan online dari Kasir Readyku.\n\nPembeli pilih menu sendiri, bisa pilih tanggal ambil untuk PO. Pesanan masuk rapi ke aplikasi, kamu tinggal terima atau tolak, lalu chat pembeli kalau perlu. Tanpa potongan komisi.\n\nCek link di bio.',
    DEMO, '#pesananonline #preorder #jualanonline #katering #kuemurah #usahakuliner #bisnisumkm'),
6: ('QR meja: pembeli pesan sendiri, pesanan langsung masuk kasir | Kasir Readyku',
    'Pelanggan nunggu lama untuk dipanggil? Tempel QR di tiap meja.\n\nPembeli scan, pilih menu sendiri, dan nomor mejanya terisi otomatis. Pesanan langsung masuk ke aplikasi kasir. QR untuk semua meja bisa dicetak dari aplikasi Owner.\n\nCek link di bio.',
    DEMO, '#qrmeja #selforder #kafe #kedaikopi #restoran #warungmakan #usahakuliner'),
7: ('Diskon besar dan uang keluar laci wajib PIN owner | Kasir Readyku',
    'Diskon teman kebablasan, uang laci keluar tanpa jelas? Di Kasir Readyku, owner yang atur batasnya.\n\nDiskon di atas batas dan uang keluar di atas batas wajib PIN owner atau manager. Uang keluar tercatat dengan nama kasir, jam, dan keterangannya, dan owner bisa lihat semuanya dari HP.\n\nCek link di bio.',
    DEMO, '#keamanantoko #uanglaci #diskon #ownerumkm #bisnisumkm #warungmakan #usahakuliner'),
8: ('Banyak kasir, satu toko: PIN sendiri dan peran manager | Kasir Readyku',
    'Satu HP kasir dipakai bareng dan tidak tahu siapa yang jualan? Di Kasir Readyku, tiap kasir punya PIN sendiri dan shift-nya tercatat.\n\nSatu kasir hanya aktif di satu perangkat. Owner bisa mengeluarkan kasir dari jauh. Peran Manager bisa memberi izin diskon dan uang keluar.\n\nCek link di bio.',
    DEMO, '#karyawan #shiftkasir #manajementoko #ownerumkm #bisnisumkm #warungmakan #kedaikopi'),
9: ('Internet putus, kasir tetap jalan: aplikasi kasir mode offline | Kasir Readyku',
    'Internet mati, kasir ikut mati? Tidak dengan Kasir Readyku.\n\nSaat sinyal hilang, kasir tetap bisa mencatat pesanan dan struk tetap muncul. Pesanan disimpan di perangkat, lalu terkirim sendiri begitu internet kembali.\n\nCek link di bio.',
    DEMO, '#kasiroffline #sinyallemah #warungmakan #pasar #usahakuliner #bisnisumkm #kasironline'),
10: ('Aplikasi kasir sekali bayar, tanpa langganan bulanan | Kasir Readyku',
    'Aplikasi kasir yang bayar tiap bulan? Kasir Readyku cukup sekali bayar.\n\nKasir di HP atau tablet, pantau toko dari HP owner, dan pesan online tanpa komisi. Datanya tersimpan di Google Sheet milikmu sendiri. Coba dulu mode contohnya: readyku.github.io/kasir/#demo\n\nCek link di bio.',
    'Panduan pasang bergambar ada di readyku.github.io/kasir/panduan.html. Pasang sekali sekitar 3 menit, setelah itu semua diatur dari HP.', '#tanpalangganan #sekalibayar #googlesheets #posumkm #warungmakan #kedaikopi #usahakuliner'),
}
out = ['# Teks posting 10 Shorts Kasir Readyku', '', 'Semua video 1080x1920, sekitar 23 detik, versi SFX. Thumbnail 9:16 ada di folder thumbnail dengan nomor yang sama.', '']
for n, (judul, cap, pin, tag) in V.items():
    tags = BASE + ' ' + tag
    assert len(judul) <= 100, (n, len(judul)); assert len(tags) <= 500
    for t in (judul, cap, pin, tags): assert all(ord(ch) < 0x1F000 and ch not in '✓✔' for ch in t), n
    out += [f'## {n:02d}. {J[str(n)]}', f'File: Short_Kasir_{n:02d}_{J[str(n)].replace(",", "").replace(" ", "-")}_SFX.mp4', '',
            '**Judul YouTube Shorts**', judul, '', '**Caption Instagram / TikTok / YouTube**', cap, '', '**Komentar sematan**', pin, '',
            '**Hashtag (satu blok, siap salin)**', tags, '', '---', '']
open('/home/claude/media/out/shorts/Teks_Posting_Shorts_Kasir-Readyku.md', 'w').write('\n'.join(out))
print('ok', max(len(BASE + ' ' + v[3]) for v in V.values()), max(len(v[0]) for v in V.values()))
