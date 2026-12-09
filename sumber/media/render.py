"""render.py page.html W H out.mp4 [fps] [t_awal t_akhir] -> frame via CDP JPEG, pipa ke ffmpeg, lalu SFX dicampur."""
import sys, json, subprocess, base64, time, os
from playwright.sync_api import sync_playwright
page_f, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 30
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--force-color-profile=srgb', '--hide-scrollbars'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.abspath(page_f)); pg.wait_for_function('window.E && E.siap', timeout=60000); pg.evaluate('document.fonts.ready')
    if errs: print('JS error:', errs); sys.exit(1)
    dur = pg.evaluate('E.dur'); ev = pg.evaluate('E.ev')
    t0 = float(sys.argv[6]) if len(sys.argv) > 6 else 0; t1 = float(sys.argv[7]) if len(sys.argv) > 7 else dur
    json.dump(ev, open(out + '.events.json', 'w'))
    cdp = pg.context.new_cdp_session(pg)
    vid = out + '.video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    n = int(round((t1 - t0) * fps)); st = time.time()
    for i in range(n):
        t = t0 + i / fps
        pg.evaluate(f'seek({t:.4f})')
        d = cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 93, 'fromSurface': True})
        ff.stdin.write(base64.b64decode(d['data']))
        if i % 300 == 0: print(f'  frame {i}/{n}  {time.time() - st:.0f}s', flush=True)
    ff.stdin.close(); ff.wait(); b.close()
subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx.py'), out + '.events.json', str(t1 - t0 if t0 == 0 else dur), out + '.sfx.wav'], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', out + '.sfx.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print('selesai', out, f'{dur:.1f}s', f'{time.time() - st:.0f}s render')
