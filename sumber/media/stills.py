import sys, os
from playwright.sync_api import sync_playwright
from PIL import Image
f, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ts = [float(x) for x in sys.argv[4].split(',')]; out = sys.argv[5]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': W, 'height': H})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.abspath(f)); pg.wait_for_function('window.E && E.siap', timeout=60000); pg.evaluate('document.fonts.ready')
    ims = []
    for t in ts:
        pg.evaluate(f'seek({t})'); pg.screenshot(path='/tmp/st.png'); ims.append(Image.open('/tmp/st.png').convert('RGB'))
    print('errors', errs, 'dur', pg.evaluate('E.dur'))
    b.close()
cols = 5 if W < H else 3; sc = 0.25 if W < H else 0.3
tw, th = int(W * sc), int(H * sc); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (tw * cols, th * rows), 'white')
for i, im in enumerate(ims): S.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
S.save(out, quality=85)
