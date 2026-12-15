"""5 gambar listing 1024x1024 (ID & EN) dari potongan layar asli template Titip Jual ke Warung & Toko.
Tabel disusun dari potongan kolom/baris asli (geom.py) supaya terbaca di HP. Angka = file Contoh."""
import os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import geom
A = os.path.join(ROOT, "assets")
TMP = os.path.join(ROOT, "tmp", "listing"); os.makedirs(TMP, exist_ok=True)

def blk(lang, name, cols=None, rows=None, box=None, gap=5, wipe=()):
    """potong crop: cols = [(c0,c1),...], rows = [(r0,r1),...] (kolom/baris Excel), disusun rapat dengan garis tipis."""
    im = Image.open(os.path.join(A, "crops", lang, name + ".png")).convert("RGB")
    W, H = im.size
    if wipe:
        from PIL import ImageDraw
        g0 = geom.G(name, lang); d = ImageDraw.Draw(im)
        for c, r in wipe: d.rectangle((g0["c"][c][0], g0["r"][r][0], g0["c"][c][1], g0["r"][r][1] - 1), fill=(255, 255, 255))
    if box: im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    elif cols or rows:
        g = geom.G(name, lang)
        xs = [(g["c"][a][0], g["c"][b][1]) for a, b in cols] if cols else [(0, W)]
        ys = [(g["r"][a][0], g["r"][b][1]) for a, b in rows] if rows else [(0, H)]
        tw = sum(x1 - x0 for x0, x1 in xs) + gap * (len(xs) - 1); th = sum(y1 - y0 for y0, y1 in ys) + gap * (len(ys) - 1)
        out = Image.new("RGB", (tw, th), (214, 196, 178)); y = 0
        for y0, y1 in ys:
            x = 0
            for x0, x1 in xs:
                out.paste(im.crop((x0, y0, x1, y1)), (x, y)); x += x1 - x0 + gap
            y += y1 - y0 + gap
        im = out
    key = f"{lang}_{name}_{abs(hash((str(cols), str(rows), str(box)))) % 999999}.png"
    p = os.path.join(TMP, key); im.save(p)
    return "file://" + p, im.size

CSS = f"""
@font-face{{font-family:PJ;src:url(file://{A}/PJS-800.ttf);font-weight:800}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-700.ttf);font-weight:700}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-500.ttf);font-weight:500}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1024px;height:1024px;overflow:hidden}}
.c{{position:relative;width:1024px;height:1024px;overflow:hidden;font-family:PJ,sans-serif;color:#fff;
 background:radial-gradient(900px 700px at 50% 18%,#b8733a 0%,#7B3F1E 45%,#2a1408 100%)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:48px 48px}}
.ab{{position:absolute}}
.t{{position:absolute;left:56px;right:56px;top:52px;font-weight:800;font-size:64px;line-height:1.07;letter-spacing:-1px}}
.st{{position:absolute;left:56px;right:56px;font-weight:500;font-size:28px;color:#F3DCC6;line-height:1.35}}
.pill{{display:inline-block;background:#F5A524;color:#2A1408;border-radius:16px;padding:0 14px}}
.pill.g{{background:#14b8a6;color:#062a26}}
.win{{position:absolute;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 34px 80px rgba(20,8,2,.55);border:3px solid #fff}}
.win .bar{{height:30px;background:#F6EEE4;display:flex;align-items:center;gap:8px;padding:0 14px;color:#6B5E55;font-size:15px;font-weight:700}}
.win .bar i{{width:11px;height:11px;border-radius:50%;background:#D9C4AE;display:inline-block}}
.win .bar span{{margin-left:8px}}
.win img{{display:block}}
.chip{{display:inline-flex;align-items:center;gap:10px;background:#fff;color:#2A1408;border-radius:999px;padding:11px 20px;font-size:23px;font-weight:700;box-shadow:0 10px 30px rgba(0,0,0,.25);margin:0 8px 12px 0}}
.chip i{{width:13px;height:13px;border-radius:50%;background:#F5A524}}
.brand{{position:absolute;right:44px;bottom:36px;display:flex;align-items:center;gap:12px}}
.brand img{{height:34px}}
.big{{position:absolute;background:#fff;color:#2A1408;border-radius:26px;padding:20px 28px;box-shadow:0 30px 70px rgba(0,0,0,.4)}}
.big small{{display:block;font-size:19px;font-weight:700;color:#6B5E55;letter-spacing:1px}}
.big b{{display:block;font-size:54px;font-weight:800;line-height:1.1;color:#C2621F}}
.f{{display:flex;align-items:center;gap:14px;background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:20px;padding:0 22px;height:76px;font-size:25px;font-weight:700;width:440px;position:absolute;white-space:nowrap}}
.f i{{width:18px;height:18px;border-radius:6px;background:#F5A524;flex:none}}
"""

def win(src, x, y, w, r=0, title=None):
    bar = f'<div class="bar"><i></i><i></i><i></i><span>{title}</span></div>' if title is not None else ''
    return (f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)">{bar}<img src="{src}" style="width:{w - 6}px"></div>')

def big(k, v, x, y, r=2): return f'<div class="big" style="left:{x}px;top:{y}px;transform:rotate({r}deg)"><small>{k}</small><b>{v}</b></div>'
def brand(): return f'<div class="brand"><img src="file://{A}/readyku_logo_dark.png"></div>'

SH = {"ID": dict(db="Dashboard", vi="Kunjungan", jd="Jadwal Keliling", nt="Nota", lp="Laporan"),
      "EN": dict(db="Dashboard", vi="Visits", jd="Visit Route", nt="Note", lp="Report")}

TX = {
 "ID": dict(
  t1='Titip Jual ke<br><span class="pill">Warung &amp; Toko</span>', s1="Barang laku dan setoran keluar sendiri.<br>Barang basi, jadwal keliling, nota WA.",
  c1=["Excel &amp; Google Sheets", "Tanpa makro", "2 bahasa", "Sampai 60 toko"], k1="LABA BERSIH DESEMBER", v1="Rp976.100",
  t2='Berapa yang <span class="pill">laku</span><br>di tiap toko?', s2="Cukup catat sisa di rak tiap kunjungan. Laku, nilai setoran, dan stok di toko keluar sendiri.",
  k2="LAKU = STOK SEBELUM − SISA", v2="13 − 1 = 12",
  t3='Jadwal keliling<br><span class="pill g">sebelum basi</span>', s3="Mitra urut dari yang paling mendesak. Jadwal maju sendiri kalau ada kue yang cepat basi.",
  k3="KAFE KOPI SENJA", v3="Lewat 2 hari",
  t4='Nota +<br><span class="pill g">pesan WhatsApp</span>', s4="Pilih mitra, nota jadi. Teks WA siap salin, tombol WA sekali klik.",
  t5='Ramai belum<br>tentu <span class="pill">untung</span>', s5="Laku, basi, tingkat laku, dan laba tiap toko kelihatan di Kartu Mitra dan Laporan.",
  k5="WARUNG PAK DARMO · BASI 1.425 PCS", v5="Laba Rp637.600"),
 "EN": dict(
  t1='Consignment<br><span class="pill">Tracker</span>', s1="Units sold and amounts due, worked out for you.<br>Spoilage, visit route, WhatsApp notes.",
  c1=["Excel &amp; Google Sheets", "No macros", "2 languages", "Up to 60 shops"], k1="NET PROFIT DECEMBER", v1="Rp976,100",
  t2='How many <span class="pill">sold</span><br>at each shop?', s2="Just count what is left on the shelf at each visit. Units sold, amount due and stock at the shop follow.",
  k2="SOLD = STOCK BEFORE − LEFT", v2="13 − 1 = 12",
  t3='Visit route,<br><span class="pill g">before it spoils</span>', s3="Partners sorted by urgency. The next visit moves up when short-life items are on the shelf.",
  k3="KOPI SENJA CAFE", v3="Overdue 2 days",
  t4='Note +<br><span class="pill g">WhatsApp message</span>', s4="Pick a partner, the note is ready. Copy the text or tap the WhatsApp button.",
  t5='Busy is not<br>always <span class="pill">profit</span>', s5="Sold, spoiled, sell-through rate and profit for every shop, in the Partner Card and Report.",
  k5="PAK DARMO STALL · 1,425 SPOILED", v5="Profit Rp637,600"),
}

def slides(lang):
    t = TX[lang]; s = SH[lang]; S = {}
    chips = lambda a: "".join(f'<span class="chip"><i></i>{x}</span>' for x in a)
    tiles, _ = blk(lang, "dash_tiles", [("B", "H")], [(8, 16)])
    wa, _ = blk(lang, "nt_wa", rows=[(39, 51)])
    S[1] = (f'<div class="t" style="font-size:68px">{t["t1"]}</div><div class="st" style="top:236px">{t["s1"]}</div>'
            f'<div class="ab" style="left:56px;top:340px;width:430px">{chips(t["c1"])}</div>'
            + win(tiles, 500, 330, 480, 3, s["db"]) + win(wa, 70, 610, 400, -4, s["nt"] + " · WhatsApp")
            + big(t["k1"], t["v1"], 530, 730) + brand())
    vi, _ = blk(lang, "v_vis", [("C", "E"), ("J", "K"), ("M", "M")], [(5, 5), (2470, 2476)])
    S[2] = (f'<div class="t">{t["t2"]}</div><div class="st" style="top:200px">{t["s2"]}</div>'
            + win(vi, 40, 330, 944, -1, s["vi"]) + big(t["k2"], t["v2"], 470, 760, 2) + brand())
    jd, _ = blk(lang, "jd_table", [("C", "C"), ("F", "H")], [(12, 19)])
    S[3] = (f'<div class="t">{t["t3"]}</div><div class="st" style="top:200px">{t["s3"]}</div>'
            + win(jd, 56, 300, 780, -1.5, s["jd"]) + big(t["k3"], t["v3"], 540, 780, 2) + brand())
    nt, _ = blk(lang, "nt_doc", [("B", "H")], [(8, 15), (28, 28), (30, 35)], gap=0, wipe=[("H", 10), ("G", 10)])
    S[4] = (f'<div class="t">{t["t4"]}</div><div class="st" style="top:200px">{t["s4"]}</div>'
            + win(nt, 28, 300, 610, -2, s["nt"]) + win(wa, 640, 440, 360, 2.5, s["nt"] + " · WhatsApp") + brand())
    lp, _ = blk(lang, "lp_mitra", [("B", "B"), ("D", "F"), ("L", "L")], [(25, 35)])
    S[5] = (f'<div class="t">{t["t5"]}</div><div class="st" style="top:200px">{t["s5"]}</div>'
            + win(lp, 56, 300, 900, -1, s["lp"]) + big(t["k5"], t["v5"], 300, 836, 2) + brand())
    return S

if __name__ == "__main__":
    langs = sys.argv[1:] or ["ID", "EN"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1024, "height": 1024}, device_scale_factor=2)
        for lang in langs:
            out = os.path.join(ROOT, "dist", "2_Gambar_Listing"); os.makedirs(out, exist_ok=True)
            for n, inner in slides(lang).items():
                hp = os.path.join(TMP, f"s_{lang}_{n}.html")
                open(hp, "w").write(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='c'><div class='grid'></div>{inner}</div></body></html>")
                pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
                raw = os.path.join(TMP, "raw.png"); pg.screenshot(path=raw)
                Image.open(raw).convert("RGB").resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, f"{lang}_{n:02d}.jpg"), quality=92)
            print(lang, "done")
        b.close()
