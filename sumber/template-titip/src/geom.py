"""geom.py: cell geometry -> pixel boundaries in a crop (assets/crops/<lang>/<name>.png).
G(name) returns dict(r={excel_row:(y0,y1)}, c={col_letter:(x0,x1)}) scaled to the crop (6 px padding)."""
import os, re, sys, json
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as CI, get_column_letter as CL
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import build_titip as B
_WB = {}
CROPMAP = {}
src = open(os.path.join(ROOT, "src", "crops.py")).read()
for m in re.finditer(r'(B\.\w+|"Home"): \("(\w+)", "([A-Z]+\d+:[A-Z]+\d+)"\)', src):
    sh = "Home" if m.group(1) == '"Home"' else getattr(B, m.group(1)[2:])
    CROPMAP[m.group(2)] = (sh, m.group(3))

def wb(lang, vid=False):
    k = (lang, vid)
    if k not in _WB:
        p = os.path.join(ROOT, "tmp", f"geom_{lang}{'_v' if vid else ''}.xlsx")
        if not os.path.exists(p):
            os.environ["RENDER"] = "1"; os.environ.pop("CROPS", None)
            if vid: os.environ["VIDCROP"] = "1"
            else: os.environ.pop("VIDCROP", None)
            B.build("contoh_id" if lang == "ID" else "sample_en", p)
            os.environ.pop("VIDCROP", None)
        _WB[k] = load_workbook(p)
    return _WB[k]

def G(name, lang="ID"):
    sh, rng = CROPMAP[name]
    ws = wb(lang, name.startswith("v_"))[sh]
    a, b = rng.split(":")
    c0, r0 = re.match(r"([A-Z]+)(\d+)", a).groups(); c1, r1 = re.match(r"([A-Z]+)(\d+)", b).groups()
    cols = [CL(i) for i in range(CI(c0), CI(c1) + 1)]
    cw = {c: (ws.column_dimensions[c].width if ws.column_dimensions[c].width else 8.43) for c in cols}
    cw = {c: (0 if ws.column_dimensions[c].hidden else w) for c, w in cw.items()}
    rows = list(range(int(r0), int(r1) + 1))
    rh = {r: (0 if ws.row_dimensions[r].hidden else (ws.row_dimensions[r].height or 15)) for r in rows}
    W, H = Image.open(os.path.join(ROOT, "assets", "crops", lang, name + ".png")).size
    sx = (W - 12) / sum(cw.values()); sy = (H - 12) / sum(rh.values())
    out = dict(r={}, c={}); x = 6
    for c in cols: out["c"][c] = (round(x), round(x + cw[c] * sx)); x += cw[c] * sx
    y = 6
    for r in rows: out["r"][r] = (round(y), round(y + rh[r] * sy)); y += rh[r] * sy
    return out

if __name__ == "__main__":
    g = G(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ID")
    print({k: v for k, v in list(g["r"].items())[:8]}); print(g["c"])
