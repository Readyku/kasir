import os
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = '/home/claude/media/panduan/img/'
SHOTS = {'salin': 9.6, 'mulai': 17.0, 'otorisasi': 21.5, 'akun': 26.5, 'lanjutan': 33.6, 'izin': 40.2, 'isian': 48.9, 'terbit': 70.0,
         'deploy': 79.4, 'deployment': 82.6, 'link': 87.6, 'berhasil': 93.5}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file://' + os.path.abspath('tutorial.html')); pg.wait_for_function('window.E && E.siap'); pg.evaluate('document.fonts.ready')
    for n, t in SHOTS.items():
        pg.evaluate(f'seek({t})'); pg.screenshot(path='/tmp/x.png', clip={'x': 740, 'y': 150, 'width': 1110, 'height': 820})
        im = Image.open('/tmp/x.png').convert('RGB'); im = im.resize((888, 656), Image.LANCZOS); im.save(OUT + n + '.jpg', quality=82)
    b.close()
for n in ['o_login', 'o_pantau', 'o_lisensi', 'o_atur', 'o_edmenu', 'o_kasirpin', 'o_qrkasir', 'o_online', 'o_notif', 'o_kasir', 'k_login', 'k_menu', 'k_opsi', 'k_keranjang', 'k_bayar_qris', 'k_struk', 'k_online', 'p_menu', 'p_checkout', 'p_selesai', 'p_meja']:
    im = Image.open(f'/home/claude/media/cap/{n}.png').convert('RGB'); im = im.resize((390, 844), Image.LANCZOS); im.save(OUT + n + '.jpg', quality=80)
im = Image.open('/home/claude/media/cap/qr_meja.png').convert('RGB'); im.thumbnail((700, 1000)); im.save(OUT + 'qr_meja.jpg', quality=80)
print(sum(os.path.getsize(OUT + f) for f in os.listdir(OUT)) // 1024, 'KB', len(os.listdir(OUT)), 'file')
