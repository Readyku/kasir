import json, re, subprocess, sys
names = sys.argv[1:]
for n in names:
    cfg = json.loads(re.search(r"window.CFG=(.*?);</script>", open(f'html/{n}.html').read(), re.S).group(1))
    ts = [round(cfg['hookEnd'] - 0.4, 2)]
    for sc in cfg['scenes']:
        a, b = sc['t']; ts += [round(a + (b - a) * 0.45, 2), round(b - 0.6, 2)]
    if 'benefit' in cfg: ts.append(round(cfg['benefit']['t'][1] - 0.5, 2))
    ts.append(round(cfg['dur'] - 0.6, 2))
    subprocess.run(['python3', 'stills.py', f'html/{n}.html', '1080', '1920', f'stills/{n}.jpg'] + [str(t) for t in ts], env={'SC': '0.25', 'COLS': '9', 'PATH': '/usr/bin:/bin:/usr/local/bin', 'HOME': '/root'}, capture_output=True)
    print(n, ts)
