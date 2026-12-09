import json, base64, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
API='http://localhost:8789'; APP='http://localhost:8788/kasir/'
def ctl(**kw): return json.loads(urllib.request.urlopen(f'{API}/__ctl?{urllib.parse.urlencode(kw)}').read())
def link(page, frag, obj): return APP + page + '#' + frag + '=' + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip('=')
st = ctl(); ctl(set='Kode lisensi:')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, timezone_id='Asia/Jakarta'); O = c.new_page()
    O.goto(link('owner.html', 'o', {'u': API + '/exec', 'o': st['okey']})); O.fill('#lgDev', 'HP Owner'); O.fill('#lgPin', '1234'); O.click('#lgGo')
    O.wait_for_selector('#v-lic.on', timeout=10000); O.wait_for_timeout(800); O.screenshot(path='cap/o_lisensi.png')
    print(O.get_attribute('#licMinta', 'href')[:160])
    b.close()
