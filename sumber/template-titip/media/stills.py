"""stills.py page.html W H out.jpg t1 t2 ... -> kontak lembar (skala 0.4) untuk cek tata letak sebelum render penuh."""
import sys, os, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
page_f, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
ts = [float(x) for x in sys.argv[5:]]
sc = float(os.environ.get('SC', '0.4'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--force-color-profile=srgb', '--hide-scrollbars'])
    pg = b.new_page(viewport={'width': W, 'height': H})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.abspath(page_f)); pg.wait_for_function('window.E && E.siap', timeout=60000); pg.evaluate('document.fonts.ready')
    if errs: print('JS error:', errs); sys.exit(1)
    print('dur', pg.evaluate('E.dur'))
    ims = []
    for t in ts:
        pg.evaluate(f'seek({t})'); pg.wait_for_timeout(60)
        im = Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=85))).convert('RGB')
        ims.append(im.resize((int(W * sc), int(H * sc))))
    b.close()
cols = min(len(ims), int(os.environ.get('COLS', '5')))
rows = (len(ims) + cols - 1) // cols
w, h = ims[0].size
sheet = Image.new('RGB', (cols * (w + 8), rows * (h + 30)), 'white'); d = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate(zip(ts, ims)):
    x, y = (i % cols) * (w + 8), (i // cols) * (h + 30)
    sheet.paste(im, (x, y + 26)); d.text((x + 4, y + 6), f't={t}', fill='red')
sheet.save(out, quality=85); print(out, sheet.size)
