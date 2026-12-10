"""8 gambar listing 1024x1024 (ID & EN) dari potongan layar asli template."""
import os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets")
TMP = os.path.join(ROOT, "tmp", "listing"); os.makedirs(TMP, exist_ok=True)

def sub(lang, name, box=(0, 0, 1, 1)):
    im = Image.open(os.path.join(A, "crops", lang, name + ".png")).convert("RGB")
    W, H = im.size
    im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    p = os.path.join(TMP, f"{lang}_{name}_{'_'.join(str(int(b * 100)) for b in box)}.png"); im.save(p)
    return "file://" + p, im.size

CSS = f"""
@font-face{{font-family:PJ;src:url(file://{A}/PJS-800.ttf);font-weight:800}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-700.ttf);font-weight:700}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-500.ttf);font-weight:500}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1024px;height:1024px;overflow:hidden}}
.c{{position:relative;width:1024px;height:1024px;overflow:hidden;font-family:PJ,sans-serif;color:#fff;
 background:radial-gradient(900px 700px at 50% 18%,#3a47a8 0%,#283593 45%,#151c4d 100%)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:48px 48px}}
.ab{{position:absolute}}
.t{{position:absolute;left:56px;right:56px;top:52px;font-weight:800;font-size:64px;line-height:1.07;letter-spacing:-1px}}
.st{{position:absolute;left:56px;right:56px;font-weight:500;font-size:28px;color:#dfe3fb;line-height:1.35}}
.pill{{display:inline-block;background:#F5A524;color:#12263A;border-radius:16px;padding:0 14px}}
.pill.g{{background:#14b8a6;color:#062a26}}
.win{{position:absolute;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 34px 80px rgba(5,8,30,.55);border:3px solid #fff}}
.win .bar{{height:30px;background:#eef0fa;display:flex;align-items:center;gap:8px;padding:0 14px}}
.win .bar i{{width:11px;height:11px;border-radius:50%;background:#cfd3e6;display:inline-block}}
.win img{{display:block}}
.chip{{display:inline-flex;align-items:center;gap:10px;background:#fff;color:#12263A;border-radius:999px;padding:11px 20px;font-size:23px;font-weight:700;box-shadow:0 10px 30px rgba(0,0,0,.25);margin:0 8px 12px 0}}
.chip i{{width:13px;height:13px;border-radius:50%;background:#F5A524}}
.brand{{position:absolute;right:44px;bottom:36px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:24px;color:#fff}}
.brand img{{height:34px}}
.big{{position:absolute;background:#fff;color:#12263A;border-radius:26px;padding:22px 30px;box-shadow:0 30px 70px rgba(0,0,0,.4)}}
.big small{{display:block;font-size:20px;font-weight:700;color:#5F6478;letter-spacing:1px}}
.big b{{display:block;font-size:56px;font-weight:800;line-height:1.1}}
.f{{display:flex;align-items:center;gap:14px;background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:20px;padding:0 22px;height:76px;font-size:26px;font-weight:700;width:440px;position:absolute;white-space:nowrap}}
.f i{{width:18px;height:18px;border-radius:6px;background:#F5A524;flex:none}}
.wa{{position:absolute;background:#e7f6ec;border-radius:22px;padding:6px;box-shadow:0 30px 70px rgba(0,0,0,.45)}}
"""

def win(src, x, y, w, r=0, bar=True):
    return (f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)">'
            + ('<div class="bar"><i></i><i></i><i></i></div>' if bar else '') + f'<img src="{src}" style="width:{w - 6}px"></div>')

def brand(): return f'<div class="brand"><img src="file://{A}/readyku_logo_dark.png"></div>'

TX = {
 "ID": dict(
  t1='Absen & Gajian<br><span class="pill">Karyawan</span>', s1="Gaji harian, mingguan, bulanan & borongan.<br>Kasbon dipotong otomatis. Slip langsung ke WA.",
  c1=["Excel & Google Sheets", "Tanpa makro", "2 bahasa", "Sampai 30 karyawan"],
  t2='Gajian 8 karyawan<br><span class="pill">keluar sendiri</span>', s2="Upah, uang makan, lembur, bonus, potongan telat, cicilan kasbon.",
  k2="TOTAL DIBAYAR", v2="Rp5.389.000",
  t3='Kasbon dicicil<br>sampai <span class="pill g">LUNAS</span>', s3="Potongan tidak pernah melebihi gaji. Sisa kasbon terbawa otomatis.",
  t4='Uang amplop<br><span class="pill">pas, tanpa receh kurang</span>', s4="Tahu persis berapa lembar 100rb, 50rb, 20rb yang perlu diambil.",
  t5='Slip gaji +<br><span class="pill g">pesan WhatsApp</span>', s5="Karyawan tahu rincian gajinya. Tidak ada lagi “gajiku kok segini?”",
  t6='Absen tinggal<br><span class="pill">pilih kode</span>', s6="Hadir, telat, setengah hari, izin, sakit, alpa, libur. Aturannya bisa kamu ubah.",
  c6=["H Hadir", "T Telat", "½ Setengah", "A Alpa", "L Libur"],
  t7='THR Lebaran 2027<br><span class="pill">dihitung otomatis</span>', s7="Masa kerja & rata-rata upah karyawan harian. Bayar paling lambat 3 Maret 2027.",
  k7="TOTAL THR", v7="Rp20.649.000",
  t8='Yang kamu <span class="pill g">dapat</span>',
  f8=["Absen harian", "Lembur & borongan", "Kasbon & bonus", "Gajian + pecahan uang", "Slip + pesan WA", "Tanda terima", "THR Lebaran", "Dashboard & rekap",
      "4 file (contoh & kosong)", "Panduan PDF + video"],
  n8="Excel 2016+ · Google Sheets · Excel Online · Mac · tanpa makro · ID/EN"),
 "EN": dict(
  t1='Staff Attendance<br><span class="pill">& Payday</span>', s1="Daily, weekly, monthly & piece-rate pay.<br>Auto advance deductions. Payslips to WhatsApp.",
  c1=["Excel & Google Sheets", "No macros", "2 languages", "Up to 30 staff"],
  t2='Pay 8 people<br><span class="pill">in one click</span>', s2="Wages, meals, overtime, bonus, late deductions, advance instalments.",
  k2="TOTAL PAY OUT", v2="Rp5,389,000",
  t3='Advances repaid<br>until <span class="pill g">PAID OFF</span>', s3="Deductions never exceed pay. Balances carry over automatically.",
  t4='Exact cash<br><span class="pill">for every envelope</span>', s4="Know how many 100k, 50k, 20k notes to withdraw.",
  t5='Payslip +<br><span class="pill g">WhatsApp message</span>', s5="Staff see exactly how their pay was calculated.",
  t6='Attendance with<br><span class="pill">one code</span>', s6="Present, late, half day, leave, sick, absent, day off. Rules are editable.",
  c6=["P Present", "L Late", "½ Half day", "A Absent", "O Day off"],
  t7='Holiday allowance<br><span class="pill">calculated for you</span>', s7="Service months & average pay for daily staff. Lebaran 2027 THR due 3 March.",
  k7="TOTAL THR", v7="Rp20,649,000",
  t8='What you <span class="pill g">get</span>',
  f8=["Daily attendance", "Overtime & piece work", "Advances & bonus", "Payday + cash notes", "Payslip + WhatsApp", "Receipt list", "Holiday allowance",
      "Dashboard & summary", "4 files (sample & blank)", "PDF guide + video"],
  n8="Excel 2016+ · Google Sheets · Excel Online · Mac · no macros · EN/ID"),
}

def slides(lang):
    t = TX[lang]; S = {}
    chips = lambda a: "".join(f'<span class="chip"><i></i>{x}</span>' for x in a)
    np_, _ = sub(lang, "gj_namepay"); tl, _ = sub(lang, "gj_tiles", (0, 0.35, 1, 1))
    S[1] = (f'<div class="t" style="font-size:70px">{t["t1"]}</div><div class="st" style="top:236px">{t["s1"]}</div>'
            f'<div class="ab" style="left:56px;top:340px;width:420px">{chips(t["c1"])}</div>'
            + win(sub(lang, "dash_tiles", (0, 0.27, 1, 0.84))[0], 505, 345, 470, 3) + win(sub(lang, "slip_wa", (0, 0.2, 1, 1))[0], 120, 560, 360, -4)
            + f'<div class="big" style="left:560px;top:690px;transform:rotate(2deg)"><small>{t["k2"]}</small><b style="color:#E8862A">{t["v2"]}</b></div>' + brand())
    S[2] = (f'<div class="t">{t["t2"]}</div><div class="st" style="top:200px">{t["s2"]}</div>'
            + win(sub(lang, "gj_left", (0.0, 0, 0.62, 1))[0], 50, 300, 700, -2)
            + f'<div class="big" style="left:600px;top:700px;transform:rotate(2deg)"><small>{t["k2"]}</small><b style="color:#E8862A">{t["v2"]}</b></div>' + brand())
    S[3] = (f'<div class="t">{t["t3"]}</div><div class="st" style="top:200px">{t["s3"]}</div>'
            + win(sub(lang, "kb_sum", (0, 0.2, 1, 0.92))[0], 56, 290, 430, -3) + win(sub(lang, "slip_kas", (0, 0.36, 1, 1))[0], 420, 470, 560, 3) + brand())
    S[4] = (f'<div class="t">{t["t4"]}</div><div class="st" style="top:200px">{t["s4"]}</div>'
            + win(sub(lang, "gj_cash", (0.05, 0.1, 1, 1))[0], 230, 290, 560, -2, False) + brand())
    S[5] = (f'<div class="t">{t["t5"]}</div><div class="st" style="top:200px">{t["s5"]}</div>'
            + win(sub(lang, "slip_top")[0], 50, 300, 520, -3) + win(sub(lang, "slip_wa", (0, 0.2, 1, 1))[0], 560, 330, 420, 3) + brand())
    S[6] = (f'<div class="t">{t["t6"]}</div><div class="st" style="top:200px">{t["s6"]}</div>'
            + win(sub(lang, "ab_week", (0, 0.03, 1, 0.84))[0], 60, 300, 560, -2)
            + f'<div class="ab" style="left:660px;top:360px;width:330px">{chips(t["c6"])}</div>' + brand())
    S[7] = (f'<div class="t">{t["t7"]}</div><div class="st" style="top:200px">{t["s7"]}</div>'
            + win(sub(lang, "thr", (0, 0.2, 0.74, 1))[0], 50, 310, 900, -1)
            + f'<div class="big" style="left:560px;top:760px;transform:rotate(2deg)"><small>{t["k7"]}</small><b style="color:#E8862A">{t["v7"]}</b></div>' + brand())
    S[8] = (f'<div class="t">{t["t8"]}</div>'
            + "".join(f'<div class="f" style="left:{532 if i % 2 else 56}px;top:{180 + (i // 2) * 98}px"><i></i>{x}</div>' for i, x in enumerate(t["f8"]))
            + f'<div class="ab" style="left:56px;top:720px;right:56px;font-size:27px;font-weight:700;color:#dfe3fb;line-height:1.4">{t["n8"]}</div>' + brand())
    return S

if __name__ == "__main__":
    langs = sys.argv[1:] or ["ID", "EN"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1024, "height": 1024}, device_scale_factor=2)
        for lang in langs:
            out = os.path.join(ROOT, "dist", "2_Gambar_Listing", f"{lang}_1024"); os.makedirs(out, exist_ok=True)
            for n, inner in slides(lang).items():
                hp = os.path.join(TMP, f"s_{lang}_{n}.html")
                open(hp, "w").write(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='c'><div class='grid'></div>{inner}</div></body></html>")
                pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
                raw = os.path.join(TMP, "raw.png"); pg.screenshot(path=raw)
                Image.open(raw).convert("RGB").resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, f"{lang}_{n:02d}_1024.jpg"), quality=92)
            print(lang, "done")
        b.close()
