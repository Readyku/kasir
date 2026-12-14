"""SFX sintesis dari events.json (whoosh/pop/click/ding/thud/swish/tick) - turunan claude/kode/sfx.py."""
import json, sys, wave
import numpy as np
SR = 48000
rng = np.random.default_rng(7)
def env(n, a=0.005, d=None, curve=6.0):
    t = np.linspace(0, 1, n); e = np.exp(-curve * t); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def lowpass(x, alpha):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += alpha * (v - acc); y[i] = acc
    return y
def whoosh(dur=0.42):
    n = int(dur * SR); noise = rng.standard_normal(n); t = np.linspace(0, 1, n); out = np.zeros(n); acc = 0.0
    alpha = 0.02 + 0.25 * np.sin(np.pi * t) ** 2
    for i in range(n): acc += alpha[i] * (noise[i] - acc); out[i] = acc
    hp = out - lowpass(out, 0.01); return hp * np.sin(np.pi * t) ** 1.6 * 0.9
def swish(dur=0.22): return whoosh(dur) * 0.8
def pop(f0=520, f1=980, dur=0.09):
    n = int(dur * SR); f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * env(n, 0.002, curve=9) * 0.55
def click(dur=0.03):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * env(n, 0.0005, curve=40) + rng.standard_normal(n) * env(n, 0.0002, curve=80) * 0.3) * 0.5
def tick(dur=0.025):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3400 * t) * env(n, 0.0003, curve=60) + rng.standard_normal(n) * env(n, 0.0002, curve=120) * 0.25) * 0.35
def ding(dur=0.7):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t)) * env(n, 0.003, curve=5) * 0.28
def thud(dur=0.45):
    n = int(dur * SR); f = np.linspace(110, 45, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * env(n, 0.002, curve=7) + lowpass(rng.standard_normal(n), 0.05) * env(n, 0.001, curve=25) * 2) * 0.85
def notif(dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR; a = np.sin(2 * np.pi * 880 * t) * env(n, 0.002, curve=10); b = np.zeros(n); k = int(0.12 * SR)
    b[k:] = np.sin(2 * np.pi * 1318.5 * t[:n - k]) * env(n - k, 0.002, curve=8); return (a + b) * 0.3
GEN = {"whoosh": whoosh, "swish": swish, "pop": pop, "click": click, "ding": ding, "thud": thud, "tick": tick, "notif": notif}
GAIN = {"whoosh": 0.55, "swish": 0.45, "pop": 0.42, "click": 0.6, "ding": 0.5, "thud": 0.8, "tick": 0.35, "notif": 0.55}
events = json.load(open(sys.argv[1])); dur = float(sys.argv[2]); out = sys.argv[3]
mix = np.zeros(int(dur * SR) + SR); cache = {}
for i, ev in enumerate(sorted(events, key=lambda e: e["t"])):
    k = ev["k"]
    s = pop(480 + (i % 4) * 45, 900 + (i % 3) * 70) if k == "pop" else cache.setdefault(k, GEN[k]())
    st = int(ev["t"] * SR)
    if k == "whoosh": st = max(0, st - int(0.12 * SR))
    mix[st:st + len(s)] += s * GAIN[k]
mix = mix[: int(dur * SR)]; peak = np.max(np.abs(mix)) or 1; mix = mix / peak * 0.6
pcm = (np.stack([mix, mix], axis=1) * 32767).astype(np.int16)
with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("events", len(events), "->", out)
