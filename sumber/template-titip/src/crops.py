"""Render exact cell ranges of the sample workbook to PNG crops (assets/crops/<lang>/<name>.png) at 300 dpi."""
import os, sys, json, subprocess, glob
from PIL import Image, ImageChops
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import build_titip as B
lang = sys.argv[1] if len(sys.argv) > 1 else "ID"
variant = "contoh_id" if lang == "ID" else "sample_en"
ORDER = ["Home", B.SDB, B.SJD, B.SNT, B.SKP, B.SKJ, B.SST, B.SMI, B.SPR, B.SHK, B.SBY, B.SLP, B.SS]
RUNS = [
    {"Home": ("home", "A1:M36"), B.SDB: ("dash_full", "A1:Q46"), B.SJD: ("jd_full", "A1:M21"), B.SNT: ("nt_doc", "B8:J37"), B.SKP: ("kp_full", "B5:L38"),
     B.SKJ: ("vi", "B4:O30"), B.SST: ("st", "B4:H24"), B.SMI: ("mi", "B4:S15"), B.SPR: ("pr", "B4:O11"), B.SHK: ("hk", "B4:G8"), B.SBY: ("ex", "B4:H18"),
     B.SLP: ("lp_month", "B7:M21"), B.SS: ("set_top", "B5:M12")},
    {B.SDB: ("dash_tiles", "B5:P16"), B.SJD: ("jd_table", "B12:M21"), B.SNT: ("nt_wa", "B39:J51"), B.SKP: ("kp_head", "B5:L17"), B.SKJ: ("vi_left", "B4:I30"),
     B.SMI: ("mi_left", "B4:L15"), B.SLP: ("lp_mitra", "B24:M35"), B.SS: ("set_lists", "B17:M29")},
    {B.SDB: ("dash_chart", "B19:I34"), B.SJD: ("jd_tiles", "B5:M10"), B.SNT: ("nt_table", "B12:J16"), B.SKP: ("kp_table", "B18:L31"), B.SKJ: ("vi_auto", "J4:O30"),
     B.SMI: ("mi_auto", "M4:S15"), B.SLP: ("lp_prd", "B88:L95")},
    {B.SDB: ("dash_lists", "K19:P44"), B.SKP: ("kp_prd", "B33:I38"), B.SNT: ("nt_sum", "B28:J34"), B.SKJ: ("vi_one", "B4:O14")},
]
RUNS_VID = [{B.SKJ: ("v_vis", "B4:O2476"), B.SST: ("v_set", "B4:H854")}]
if os.environ.get("ONLYVID"): RUNS = []
RUNS = RUNS + [dict(r, _vid=1) for r in RUNS_VID]
out = os.path.join(ROOT, "assets", "crops", lang); os.makedirs(out, exist_ok=True)
tmp = os.path.join(ROOT, "tmp", "crops"); os.makedirs(tmp, exist_ok=True)
for i, run in enumerate(RUNS):
    vid = run.pop("_vid", 0)
    env = dict(os.environ, RENDER="1", CROPS=json.dumps({k: v[1] for k, v in run.items()}))
    if vid: env["VIDCROP"] = "1"
    x = os.path.join(tmp, f"run{i}.xlsx")
    subprocess.run(["python3", os.path.join(ROOT, "src", "build_titip.py"), variant, x], env=env, check=True, stdout=subprocess.DEVNULL)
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
