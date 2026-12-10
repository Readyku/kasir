# Rilis perbaikan Kasir Readyku (pembaruan otomatis)

Pembeli tidak perlu pasang ulang. Ada dua bagian yang diperbarui:

- **Aplikasi (HP/tablet/laptop)**: dari GitHub Pages `readyku.github.io/kasir`. Begitu `main` di-push, aplikasi yang terbuka mendapat versi baru: service worker baru aktif, lalu halaman dimuat ulang sendiri saat aman (keranjang kosong, tidak sedang mengisi form). Kalau belum aman, muncul bilah "Versi baru aplikasi siap · Muat ulang". Naikkan `CACHE` di `sw.js` setiap kali ada perubahan berkas aplikasi.
- **Backend (Apps Script di Google Sheet pembeli)**: Sheet pembeli memeriksa `pembaruan/kasir.json` paling sering tiap 3 jam, yaitu saat aplikasi Kasir/Owner dipakai dan lewat pemicu jam-an. Sheet mengunduh `pembaruan/kasir-<REV>.js`, mencocokkan SHA-256 dan tanda tangan Readyku, menguji kodenya bisa jalan, lalu menyimpannya di Script Properties. Kode itu dijalankan di setiap eksekusi oleh baris terakhir `Code.gs` (`muatPembaruan_()`). **Tidak perlu Deploy ulang.** Owner toko juga bisa menekan tab Atur > Versi & pembaruan > Periksa pembaruan sekarang, atau memakai menu Sheet Readyku > Periksa pembaruan.

## Langkah rilis

1. Perbaiki `app/apps-script/Code.gs`. Naikkan `var REV = N;`. Kalau perlu pekerjaan sekali jalan pada data lama, tulis `MIGRASI[N] = function () { ... };` di bagian Pembaruan otomatis. Sheet, kolom, dan baris Setelan baru tidak butuh migrasi karena `buatStruktur()` jalan sendiri saat REV berubah.
2. Jalankan semua uji: `node test/backend.test.js`, `node test/pembaruan.test.js`, `node test/lisensi.test.js`, `node test/backtest.js`. Lalu `node test/server.js` dan jalankan `e2e.py`, `notif_e2e.py`, `fitur_e2e.py`, `atur_e2e.py`.
3. `node alat/rilis.js siapkan`. Perintah ini menyalin Code.gs ke `deploy/pembaruan/kasir-N.js` dan mencetak baris `N|sha256`.
4. Buka Sheet **"Lisensi Readyku (khusus owner Readyku)"** (akun readyku.id), pilih menu **Lisensi Readyku > Tanda tangani pembaruan Kasir**, tempel baris tadi, lalu salin tanda tangannya. Tanda tangan juga tercatat di sheet "Rilis Kasir". Kunci rahasia tidak pernah keluar dari Sheet itu.
5. `node alat/rilis.js terbit <tanda-tangan> uji "<catatan singkat untuk owner toko>"`. Alat ini menolak tanda tangan yang tidak sah. Commit dan push `deploy` (main).
6. Toko yang Setelan `Pembaruan otomatis`-nya diisi `Uji` (misalnya toko pilot) mendapat rilis saluran uji lebih dulu. Pilot saat ini masih `Ya`: ubah selnya di sheet Setelan pilot kalau mau dipakai sebagai toko uji. Cek `URL_WEB_APP?v=1`. Hasilnya harus `{"rev":N}` setelah menekan Periksa pembaruan atau setelah paling lama 3 jam.
7. Kalau aman: `node alat/rilis.js terbit <tanda-tangan yang sama> stabil "<catatan>"`, lalu push. Semua pembeli mendapat rilis itu dalam beberapa jam.
8. Sesekali perbarui juga kode di Sheet master, lalu jalankan `siapkanMasterReadyku`, supaya pembeli baru mulai dari rilis terbaru. Ini tidak wajib karena Sheet baru akan memperbarui diri sendiri.

## Menarik rilis yang bermasalah

Terbitkan ulang rilis lama ke `stabil` (`kasir.json` menunjuk REV lebih kecil). Sheet pembeli turun ke rilis itu, atau kembali ke kode bawaannya kalau REV-nya ≤ kode bawaan. Cara yang lebih rapi: buat rilis N+1 berisi perbaikannya. Rilis yang gagal dijalankan di sebuah Sheet ditandai buruk di Sheet itu dan tidak dicoba lagi sampai ada rilis yang lebih baru.

## Batasan (tidak bisa otomatis)

- **Izin Google baru** (`oauthScopes` di `appsscript.json`, misalnya kirim email atau akses Drive): manifest tidak ikut terunduh. Rilis yang butuh izin baru harus dibuat dengan cadangan (fitur mati bila izin belum ada) dan pembeli diminta menyalin `appsscript.json` baru + klik Izinkan. Hindari sebisa mungkin.
- **Pengaturan web app** (executeAs/access) dan **pemuat pembaruan di versi yang sudah di-Deploy**: web app menjalankan `muatPembaruan_` dari versi Deploy pembeli. Jangan mengubah format penyimpanan (`pb_rev`, `pb_n`, `pb_0..`, `pb_zsha`, gzip+base64) atau nama `muatPembaruan_`, `REV`, `globalThis.__rkMuat`.
- **API backend harus tetap cocok dengan aplikasi lama dan baru**: aplikasi di GitHub Pages bisa lebih dulu baru (backend menyusul paling lama ±3 jam), dan sebaliknya. Tambahkan field/aksi baru, jangan ubah arti yang lama. Kalau aplikasi butuh fitur backend tertentu, cek `cfg.rev`.
- Baris terakhir `Code.gs` harus `muatPembaruan_();` (dicek oleh alat rilis). Bagian top-level Code.gs hanya `var` dan `function` (jangan `let`/`const` di top-level, karena akan bentrok saat kode baru dijalankan).
