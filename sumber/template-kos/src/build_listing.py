"""8 gambar listing 1024x1024 (ID & EN) dari potongan layar asli template Kelola Kos & Kontrakan.
Tabel disusun dari potongan kolom/baris asli (geom.py) supaya terbaca di HP. Angka = file Contoh."""
import os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import geom
A = os.path.join(ROOT, "assets")
TMP = os.path.join(ROOT, "tmp", "listing"); os.makedirs(TMP, exist_ok=True)

def blk(lang, name, cols=None, rows=None, box=None, gap=5):
    """potong crop: cols = [(c0,c1),...], rows = [(r0,r1),...] (kolom/baris Excel), disusun rapat dengan garis tipis."""
    im = Image.open(os.path.join(A, "crops", lang, name + ".png")).convert("RGB")
    W, H = im.size
    if box: im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    elif cols or rows:
        g = geom.G(name, lang)
        xs = [(g["c"][a][0], g["c"][b][1]) for a, b in cols] if cols else [(0, W)]
        ys = [(g["r"][a][0], g["r"][b][1]) for a, b in rows] if rows else [(0, H)]
        tw = sum(x1 - x0 for x0, x1 in xs) + gap * (len(xs) - 1); th = sum(y1 - y0 for y0, y1 in ys) + gap * (len(ys) - 1)
        out = Image.new("RGB", (tw, th), (190, 205, 214)); y = 0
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
 background:radial-gradient(900px 700px at 50% 18%,#2c7d99 0%,#1F5E78 45%,#0d2a37 100%)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:48px 48px}}
.ab{{position:absolute}}
.t{{position:absolute;left:56px;right:56px;top:52px;font-weight:800;font-size:64px;line-height:1.07;letter-spacing:-1px}}
.st{{position:absolute;left:56px;right:56px;font-weight:500;font-size:28px;color:#CFE3EC;line-height:1.35}}
.pill{{display:inline-block;background:#F5A524;color:#12263A;border-radius:16px;padding:0 14px}}
.pill.g{{background:#14b8a6;color:#062a26}}
.win{{position:absolute;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 34px 80px rgba(5,8,30,.55);border:3px solid #fff}}
.win .bar{{height:30px;background:#e9f2f6;display:flex;align-items:center;gap:8px;padding:0 14px;color:#56656E;font-size:15px;font-weight:700}}
.win .bar i{{width:11px;height:11px;border-radius:50%;background:#bfd0d9;display:inline-block}}
.win .bar span{{margin-left:8px}}
.win img{{display:block}}
.chip{{display:inline-flex;align-items:center;gap:10px;background:#fff;color:#12263A;border-radius:999px;padding:11px 20px;font-size:23px;font-weight:700;box-shadow:0 10px 30px rgba(0,0,0,.25);margin:0 8px 12px 0}}
.chip i{{width:13px;height:13px;border-radius:50%;background:#F5A524}}
.brand{{position:absolute;right:44px;bottom:36px;display:flex;align-items:center;gap:12px}}
.brand img{{height:34px}}
.big{{position:absolute;background:#fff;color:#12263A;border-radius:26px;padding:20px 28px;box-shadow:0 30px 70px rgba(0,0,0,.4)}}
.big small{{display:block;font-size:19px;font-weight:700;color:#56656E;letter-spacing:1px}}
.big b{{display:block;font-size:54px;font-weight:800;line-height:1.1;color:#D9683A}}
.f{{display:flex;align-items:center;gap:14px;background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:20px;padding:0 22px;height:76px;font-size:25px;font-weight:700;width:440px;position:absolute;white-space:nowrap}}
.f i{{width:18px;height:18px;border-radius:6px;background:#F5A524;flex:none}}
"""

def win(src, x, y, w, r=0, title=None):
    bar = f'<div class="bar"><i></i><i></i><i></i><span>{title}</span></div>' if title is not None else ''
    return (f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)">{bar}<img src="{src}" style="width:{w - 6}px"></div>')

def big(k, v, x, y, r=2): return f'<div class="big" style="left:{x}px;top:{y}px;transform:rotate({r}deg)"><small>{k}</small><b>{v}</b></div>'
def brand(): return f'<div class="brand"><img src="file://{A}/readyku_logo_dark.png"></div>'

SH = {"ID": dict(bl="Tagihan", kp="Kartu Penghuni", mt="Meteran", kw="Kuitansi", tn="Penghuni", km="Kamar", lp="Laporan", db="Dashboard"),
      "EN": dict(bl="Bills", kp="Tenant Ledger", mt="Meter", kw="Receipt", tn="Tenants", km="Rooms", lp="Report", db="Dashboard")}

TX = {
 "ID": dict(
  t1='Kelola Kos &amp;<br><span class="pill">Kontrakan</span>', s1="Tagihan sewa tiap penghuni otomatis.<br>Denda telat, listrik per kWh, kuitansi ke WA.",
  c1=["Excel &amp; Google Sheets", "Tanpa makro", "2 bahasa", "Sampai 60 kamar"], k1="LABA BERSIH DESEMBER", v1="Rp7.662.500",
  t2='Siapa yang<br><span class="pill">belum bayar?</span>', s2="Lunas, jatuh tempo, telat, nunggak: kelihatan per penghuni. Tinggal klik WA tagih.",
  k2="TUNGGAKAN HARI INI", v2="Rp3.800.000",
  t3='Denda telat &amp;<br><span class="pill">bayar nyicil</span> beres', s3="Denda masuk sekali setelah toleransi. Bayar sebagian menutup tagihan terlama dulu.",
  k3="DEWI · TELAT 5 HARI", v3="Rp850.000",
  t4='Listrik per kWh<br><span class="pill g">dari meteran</span>', s4="Catat angka meteran akhir bulan. Pemakaiannya masuk tagihan bulan berikutnya.",
  k4="A07 · 108 KWH × RP1.500", v4="Rp162.000",
  t5='Kuitansi +<br><span class="pill g">pesan WhatsApp</span>', s5="Lembar berubah sendiri jadi KUITANSI LUNAS. Teks WA siap salin, tombol WA sekali klik.",
  t6='Deposit &amp; kamar<br><span class="pill">kosong terpantau</span>', s6="Deposit kembali dihitung otomatis. Kamar kosong dan sejak kapan, langsung kelihatan.",
  k6="DEPOSIT KEMBALI NOVI", v6="Rp580.000",
  t7='Untung kos<br><span class="pill">kelihatan jelas</span>', s7="Tagihan, uang masuk, pengeluaran, laba bersih per bulan, per kamar, setahun.",
  k7="LABA BERSIH 2026", v7="Rp125.075.000",
  t8='Yang kamu <span class="pill g">dapat</span>',
  f8=["Tagihan per penghuni", "Bayar nyicil &amp; denda", "Listrik meteran", "Kontrakan 3/6/12 bulan", "Kuitansi + pesan WA", "Kartu penghuni &amp; deposit",
      "Pengeluaran &amp; laba", "Dashboard &amp; laporan", "4 file (contoh &amp; kosong)", "Panduan PDF + video"],
  n8="Excel 2016+ · Google Sheets · Excel untuk web · Mac · tanpa makro · ID/EN"),
 "EN": dict(
  t1='Boarding House &amp;<br><span class="pill">Rental Manager</span>', s1="Rent bills per tenant, automatically.<br>Late fees, power per kWh, receipts to WhatsApp.",
  c1=["Excel &amp; Google Sheets", "No macros", "2 languages", "Up to 60 rooms"], k1="NET PROFIT DECEMBER", v1="Rp7,662,500",
  t2='Who has<br><span class="pill">not paid yet?</span>', s2="Paid, due, late, overdue: shown per tenant. One click sends a WhatsApp reminder.",
  k2="OWED TODAY", v2="Rp3,800,000",
  t3='Late fees &amp;<br><span class="pill">part payments</span> sorted', s3="A late fee is added once after the grace days. Part payments clear the oldest bill first.",
  k3="DEWI · LATE 5 DAYS", v3="Rp850,000",
  t4='Power per kWh<br><span class="pill g">from the meter</span>', s4="Write down each meter at month end. Usage is billed with next month's rent.",
  k4="A07 · 108 KWH × RP1,500", v4="Rp162,000",
  t5='Receipt +<br><span class="pill g">WhatsApp message</span>', s5="The sheet turns into RECEIPT · PAID by itself. Copy the text or tap the WhatsApp button.",
  t6='Deposits &amp; vacant<br><span class="pill">rooms tracked</span>', s6="Deposit to return is calculated for you. Vacant rooms and since when, at a glance.",
  k6="DEPOSIT TO RETURN · NOVI", v6="Rp580,000",
  t7='See your<br><span class="pill">real profit</span>', s7="Billed, received, expenses and net profit by month, by room and for the year.",
  k7="NET PROFIT 2026", v7="Rp125,075,000",
  t8='What you <span class="pill g">get</span>',
  f8=["Bills per tenant", "Part payments &amp; late fees", "Metered electricity", "3/6/12-month rentals", "Receipt + WhatsApp", "Tenant ledger &amp; deposit",
      "Expenses &amp; profit", "Dashboard &amp; report", "4 files (sample &amp; blank)", "PDF guide + video"],
  n8="Excel 2016+ · Google Sheets · Excel for the web · Mac · no macros · EN/ID"),
}

def slides(lang):
    t = TX[lang]; s = SH[lang]; S = {}
    chips = lambda a: "".join(f'<span class="chip"><i></i>{x}</span>' for x in a)
    tiles, _ = blk(lang, "dash_tiles", [("B", "H")], [(8, 16)])
    wa, _ = blk(lang, "kw_wa", rows=[(8, 21)])
    S[1] = (f'<div class="t" style="font-size:68px">{t["t1"]}</div><div class="st" style="top:236px">{t["s1"]}</div>'
            f'<div class="ab" style="left:56px;top:340px;width:430px">{chips(t["c1"])}</div>'
            + win(tiles, 500, 330, 480, 3, s["db"]) + win(wa, 90, 600, 360, -4, s["kw"])
            + big(t["k1"], t["v1"], 520, 720) + brand())
    bl, _ = blk(lang, "bl_table", [("C", "D"), ("M", "M"), ("P", "P")], [(13, 13), (14, 19), (26, 26)])
    S[2] = (f'<div class="t">{t["t2"]}</div><div class="st" style="top:200px">{t["s2"]}</div>'
            + win(bl, 56, 300, 800, -1.5, s["bl"]) + big(t["k2"], t["v2"], 540, 790) + brand())
    kp, _ = blk(lang, "kp_full", [("B", "B"), ("H", "L")], [(13, 13), (22, 25)])
    sit, _ = blk(lang, "bl_table", [("D", "D"), ("M", "O")], [(13, 13), (16, 16)])
    S[3] = (f'<div class="t">{t["t3"]}</div><div class="st" style="top:200px">{t["s3"]}</div>'
            + win(kp, 56, 300, 900, -1, s["kp"] + " · Dewi Lestari") + win(sit, 56, 640, 560, -2, s["bl"])
            + big(t["k3"], t["v3"], 650, 800, 2) + brand())
    mt, _ = blk(lang, "mt", [("B", "C"), ("O", "P")], [(5, 5), (12, 15)])
    blm, _ = blk(lang, "bl_table", [("D", "D"), ("G", "I")], [(13, 13), (19, 19)])
    S[4] = (f'<div class="t">{t["t4"]}</div><div class="st" style="top:200px">{t["s4"]}</div>'
            + win(mt, 56, 300, 700, -1.5, s["mt"]) + win(blm, 56, 670, 540, -1.5, s["bl"])
            + big(t["k4"], t["v4"], 620, 790, 2) + brand())
    kw, _ = blk(lang, "kw_doc", [("B", "G")], [(8, 15), (17, 21), (27, 28), (30, 31), (36, 37)], gap=0)
    S[5] = (f'<div class="t">{t["t5"]}</div><div class="st" style="top:200px">{t["s5"]}</div>'
            + win(kw, 56, 290, 520, -2, s["kw"]) + win(wa, 590, 330, 380, 2.5, s["kw"] + " · WhatsApp") + brand())
    tn, _ = blk(lang, "tn_full", [("B", "B"), ("J", "J"), ("U", "U")], [(5, 5), (6, 11)])
    km, _ = blk(lang, "km", [("B", "B"), ("J", "L")], [(5, 5), (7, 10)])
    S[6] = (f'<div class="t">{t["t6"]}</div><div class="st" style="top:200px">{t["s6"]}</div>'
            + win(tn, 56, 300, 500, -2, s["tn"]) + win(km, 575, 330, 410, 2.5, s["km"])
            + big(t["k6"], t["v6"], 590, 640, 2) + brand())
    lp, _ = blk(lang, "lp_month", [("B", "B"), ("M", "O")], [(8, 10), (25, 27)])
    S[7] = (f'<div class="t">{t["t7"]}</div><div class="st" style="top:200px">{t["s7"]}</div>'
            + win(lp, 56, 310, 900, -1, s["lp"]) + big(t["k7"], t["v7"], 470, 740) + brand())
    S[8] = (f'<div class="t">{t["t8"]}</div>'
            + "".join(f'<div class="f" style="left:{532 if i % 2 else 56}px;top:{180 + (i // 2) * 98}px"><i></i>{x}</div>' for i, x in enumerate(t["f8"]))
            + f'<div class="ab" style="left:56px;top:720px;right:56px;font-size:27px;font-weight:700;color:#CFE3EC;line-height:1.4">{t["n8"]}</div>' + brand())
    return S

if __name__ == "__main__":
    langs = sys.argv[1:] or ["ID", "EN"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1024, "height": 1024}, device_scale_factor=2)
        for lang in langs:
            out = os.path.join(ROOT, "dist", "2_Gambar_Listing", lang); os.makedirs(out, exist_ok=True)
            for n, inner in slides(lang).items():
                hp = os.path.join(TMP, f"s_{lang}_{n}.html")
                open(hp, "w").write(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='c'><div class='grid'></div>{inner}</div></body></html>")
                pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
                raw = os.path.join(TMP, "raw.png"); pg.screenshot(path=raw)
                Image.open(raw).convert("RGB").resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, f"{lang}_{n:02d}.jpg"), quality=92)
            print(lang, "done")
        b.close()
