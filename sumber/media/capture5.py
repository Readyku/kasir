"""Tangkap bagian 'Kasir & PIN' (terbuka) di Atur Owner untuk Short #8."""
import json, base64, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
API = 'http://localhost:8789'; APP = 'http://localhost:8788/kasir/'; OUT = '/home/claude/media/cap/'
st = json.loads(urllib.request.urlopen(f'{API}/__ctl?ping=1').read())
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, timezone_id='Asia/Jakarta', locale='id-ID'); O = c.new_page()
    O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.wait_for_selector('#lgPin')
    O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo'); O.wait_for_selector('#v-pantau.on', timeout=10000); O.wait_for_timeout(2000)
    O.click('#tabs button[data-v=atur]'); O.wait_for_selector('#aturBody details.ac', timeout=10000); O.wait_for_timeout(1200)
    O.evaluate("document.querySelectorAll('#aturBody details').forEach(d => d.open = false); const d = document.querySelector('[data-sec=kasir]'); d.open = true;")
    O.wait_for_timeout(600)
    O.evaluate("const d = document.querySelector('[data-sec=kasir]'); window.scrollTo(0, d.getBoundingClientRect().top + scrollY - 150)")
    O.wait_for_timeout(600); O.screenshot(path=OUT + 'o_kasirpin2.png'); print('o_kasirpin2')
    r = O.evaluate("(() => { const d = document.querySelector('[data-sec=kasir]'); d.scrollIntoView({block:'start'}); window.scrollBy(0, -10); const r = d.getBoundingClientRect(); return {x:r.left, y:r.top, w:r.width, h:r.height}; })()")
    O.wait_for_timeout(400); print(r)
    O.screenshot(path=OUT + 'e_kasirpin.png', clip={'x': max(0, r['x'] - 6), 'y': max(0, r['y'] - 6), 'width': min(390, r['w'] + 12), 'height': min(r['h'] + 12, 830 - r['y'])}); print('e_kasirpin')
    print(O.inner_text('[data-sec=kasir]')[:600])
    b.close()
