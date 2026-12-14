"""Render exact cell ranges of the sample workbook to PNG crops (assets/crops/<lang>/<name>.png) at 300 dpi."""
import os, sys, json, subprocess, glob
from PIL import Image, ImageChops
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import build_kos as B
lang = sys.argv[1] if len(sys.argv) > 1 else "ID"
variant = "contoh_id" if lang == "ID" else "sample_en"
ORDER = ["Home", B.SDB, B.SBL, B.SKW, B.SKP, B.SKR, B.STN, B.SMT, B.SPY, B.STL, B.SEX, B.SLP, B.SS]
RUNS = [
    {"Home": ("home", "A1:M36"), B.SDB: ("dash_tiles", "B5:P16"), B.SBL: ("bl_full", "A1:Q95"), B.SKW: ("kw_doc", "B8:G44"), B.SKP: ("kp_full", "B5:L50"),
     B.SKR: ("km", "B4:O19"), B.STN: ("tn_left", "B4:J22"), B.SMT: ("mt", "B4:Q19"), B.SPY: ("py", "B4:K24"), B.STL: ("tl", "B4:I13"), B.SEX: ("ex", "B4:I20"),
     B.SLP: ("lp_month", "B7:O31"), B.SS: ("set_top", "B5:N17")},
    {B.SDB: ("dash_chart", "B19:I34"), B.SBL: ("bl_tiles", "B5:Q10"), B.SKW: ("kw_wa", "I8:I25"), B.SKP: ("kp_head", "B5:L11"), B.STN: ("tn_right", "P4:V22"),
     B.SLP: ("lp_room", "B33:O48"), B.SS: ("set_lists", "B19:N33")},
    {B.SDB: ("dash_lists", "K19:P40"), B.SBL: ("bl_name", "B13:E26"), B.SKW: ("kw_top", "B8:G28"), B.SKP: ("kp_table", "B13:L50"), B.STN: ("tn_full", "B4:V22")},
    {B.SBL: ("bl_mid", "F13:K26"), B.SKW: ("kw_pay", "B28:G44"), B.SDB: ("dash_empty", "B36:H42")},
    {B.SBL: ("bl_right", "L13:Q26"), B.SDB: ("dash_full", "A1:Q44")},
    {B.SBL: ("bl_table", "B13:Q94"), B.SS: ("set_rules", "B6:D17")},
]
out = os.path.join(ROOT, "assets", "crops", lang); os.makedirs(out, exist_ok=True)
tmp = os.path.join(ROOT, "tmp", "crops"); os.makedirs(tmp, exist_ok=True)
for i, run in enumerate(RUNS):
    env = dict(os.environ, RENDER="1", CROPS=json.dumps({k: v[1] for k, v in run.items()}))
    x = os.path.join(tmp, f"run{i}.xlsx")
    subprocess.run(["python3", os.path.join(ROOT, "src", "build_kos.py"), variant, x], env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["soffice", "-env:UserInstallation=file:///tmp/lo_profile_" + ("id" if lang == "ID" else "en"), "--headless", "--convert-to", "pdf", "--outdir", tmp, x],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in glob.glob(os.path.join(tmp, f"run{i}-*.png")): os.remove(f)
    subprocess.run(["pdftoppm", "-r", "300", "-png", os.path.join(tmp, f"run{i}.pdf"), os.path.join(tmp, f"run{i}")], check=True, stderr=subprocess.DEVNULL)
    pages = sorted(glob.glob(os.path.join(tmp, f"run{i}-*.png")))
    names = [run[s][0] for s in ORDER if s in run]
    assert len(pages) == len(names), (len(pages), names)
    for pth, nm in zip(pages, names):
        im = Image.open(pth).convert("RGB")
        bb = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L").point(lambda v: 255 if v > 10 else 0).getbbox()
        im = im.crop((max(0, bb[0] - 6), max(0, bb[1] - 6), min(im.width, bb[2] + 6), min(im.height, bb[3] + 6)))
        im.save(os.path.join(out, nm + ".png")); print(nm, im.size)
