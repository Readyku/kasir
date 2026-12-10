"""Render exact cell ranges of the sample workbook to PNG crops (assets/crops/<lang>/<name>.png)."""
import os, sys, json, subprocess, glob
from PIL import Image, ImageChops
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
lang = sys.argv[1] if len(sys.argv) > 1 else "ID"
variant = "contoh_id" if lang == "ID" else "sample_en"
G, A, K, L, B, S, T, H, D, R, P, M = ("Gajian | Payday", "Absen | Attendance", "Karyawan | Staff", "Lembur | Overtime", "Kasbon & Bonus | Advances",
                                     "Slip | Payslip", "THR", "Tanda Terima | Receipt", "Dashboard", "Rekap | Summary", "Pengaturan | Settings", "Home")
ORDER = ["Home", "Dashboard", K, A, L, B, G, S, H, T, R, P]
RUNS = [
    {G: ("gj_full", "A1:V22"), A: ("ab_week", "A4:L358"), B: ("kb_log", "B5:I21"), S: ("slip", "B8:G46"), T: ("thr", "B5:L19"),
     D: ("dash_tiles", "B5:P18"), K: ("emp", "B5:M14"), P: ("set_codes", "B17:I27"), H: ("tt", "B5:I39"), R: ("rk", "B7:P17"), M: ("home", "A1:M36"), L: ("lb_week", "A4:L358")},
    {G: ("gj_left", "B12:M22"), B: ("kb_sum", "K5:M15"), S: ("slip_wa", "I8:K27"), D: ("dash_chart", "B20:P35"), P: ("set_top", "B5:N15"), K: ("emp_right", "N5:U14")},
    {G: ("gj_right", "N12:V22"), D: ("dash_table", "B36:P46"), S: ("slip_top", "B8:G25")},
    {G: ("gj_tiles", "B5:V10")},
    {G: ("gj_cash", "B47:F58"), S: ("slip_kas", "B33:G42")},
    {G: ("gj_namepay", "B12:F22")},
]
out = os.path.join(ROOT, "assets", "crops", lang); os.makedirs(out, exist_ok=True)
tmp = os.path.join(ROOT, "tmp", "crops"); os.makedirs(tmp, exist_ok=True)
for i, run in enumerate(RUNS):
    env = dict(os.environ, RENDER="1", CROPS=json.dumps({k: v[1] for k, v in run.items()}))
    x = os.path.join(tmp, f"run{i}.xlsx")
    subprocess.run(["python3", os.path.join(ROOT, "src", "build_gaji.py"), variant, x], env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["soffice", "-env:UserInstallation=file:///tmp/lo_profile_" + ("id" if lang == "ID" else "en"), "--headless", "--convert-to", "pdf", "--outdir", tmp, x],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in glob.glob(os.path.join(tmp, f"run{i}-*.png")): os.remove(f)
    subprocess.run(["pdftoppm", "-r", "300", "-png", os.path.join(tmp, f"run{i}.pdf"), os.path.join(tmp, f"run{i}")], check=True, stderr=subprocess.DEVNULL)
    pages = sorted(glob.glob(os.path.join(tmp, f"run{i}-*.png")))
    names = [run[s][0] for s in [s for s in ["Home", "Dashboard", K, A, L, B, G, S, H, T, R, P] if s in run]]
    assert len(pages) == len(names), (len(pages), names)
    for pth, nm in zip(pages, names):
        im = Image.open(pth).convert("RGB")
        bb = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L").point(lambda v: 255 if v > 10 else 0).getbbox()
        im = im.crop((max(0, bb[0] - 6), max(0, bb[1] - 6), min(im.width, bb[2] + 6), min(im.height, bb[3] + 6)))
        im.save(os.path.join(out, nm + ".png")); print(nm, im.size)
