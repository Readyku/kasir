"""Verifikasi workbook hasil recalc: 0 error rumus + kolom otomatis & ringkasan = model Python.
usage: check.py file.xlsx LANG [blank]"""
import sys, os, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD
import build_titip as B

EPOCH = dt.date(1899, 12, 30)
def dnum(d): return None if d is None else (d - EPOCH).days
def asnum(v):
    if isinstance(v, dt.datetime): return (v.date() - EPOCH).days
    if isinstance(v, dt.date): return (v - EPOCH).days
    return v
def TOL(a, b, t=0.51):
    a = asnum(a); b = asnum(b)
    if b is None or b == "": return a in (None, "")
    return isinstance(a, (int, float)) and abs(a - b) <= t


def errors(wb):
    errs = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("#") and (c.value[1:4].isupper() or c.value.startswith("#N/A")):
                    errs.setdefault(ws.title, []).append((c.coordinate, c.value))
    for k, v in errs.items(): print("ERR", k, len(v), v[:8])
    n = sum(len(v) for v in errs.values()); print("errors total:", n)
    return n


def selkey_of(wb):
    return int(wb[B.SDB]["T5"].value)


def compare(wb, S, verbose=True, sel=None):
    R = SD.model(S)
    bad = 0
    def B_(tag, a, b):
        nonlocal bad
        if not TOL(a, b):
            bad += 1
            if verbose and bad <= 25: print("BAD", tag, a, b)
    v = wb[B.SKJ]
    for i, r in enumerate(R["rows"]):
        if r is None: continue
        rr = B.V0 + i
        for col, k in (("J", "J"), ("K", "K"), ("L", "L"), ("M", "M"), ("N", "N")):
            B_(f"vis r{rr} {col}", v[f"{col}{rr}"].value, r[k])
    m = wb[B.SMI]
    for i, x in enumerate(R["mit"]):
        if x is None: continue
        rr = B.M0 + i
        B_(f"mit {i} stok", m[f"O{rr}"].value, x["stok"]); B_(f"mit {i} nilai", m[f"P{rr}"].value, x["nilai"])
        B_(f"mit {i} owe", m[f"Q{rr}"].value, x["owe"]); B_(f"mit {i} last", m[f"M{rr}"].value, x["lastv"])
        B_(f"mit {i} next", m[f"N{rr}"].value, x["next"]); B_(f"mit {i} lpay", m[f"R{rr}"].value, x["lastpay"])
        B_(f"mit {i} show", m[f"Y{rr}"].value, 1 if x["show"] else 0)
    # dashboard (bulan pilihan)
    sk = sel or selkey_of(wb)
    o = R["by_month"].get(sk, dict(kirim=0, laku=0, basi=0, tarik=0, nilai=0, hpp=0, rugi=0))
    d = wb[B.SDB]
    kp = {d[f"S{r}"].value: d[f"T{r}"].value for r in range(8, 22)}
    mits = [x for x in R["mit"] if x is not None]
    owe = sum(x["owe"] for x in mits if x["owe"] > 0.5)
    exp = dict(KP_LAKU=o["laku"], KP_NILAI=o["nilai"], KP_IN=R["pays_m"].get(sk, 0), KP_OWE=owe, KP_STOK=sum(x["stok"] for x in mits),
               KP_STOKV=sum(x["nilai"] for x in mits), KP_BASI=o["basi"], KP_RUGI=o["rugi"], KP_HPP=o["hpp"], KP_BIAYA=R["cost_m"].get(sk, 0),
               KP_LABA=o["nilai"] - o["hpp"] - o["rugi"] - R["cost_m"].get(sk, 0))
    for k_, val in exp.items(): B_(f"dash {k_}", kp.get(k_), val)
    # laporan tahun
    lp = wb[B.SLP]; y = int(wb[B.SLP]["Z5"].value)
    for mth in range(1, 13):
        rr = B.LP_M0 + mth - 1; k = y * 100 + mth
        o = R["by_month"].get(k, dict(kirim=0, laku=0, basi=0, tarik=0, nilai=0, hpp=0, rugi=0))
        laba = o["nilai"] - o["hpp"] - o["rugi"] - R["cost_m"].get(k, 0)
        for col, val in (("C", o["kirim"]), ("D", o["laku"]), ("E", o["basi"]), ("G", o["nilai"]), ("H", R["pays_m"].get(k, 0)), ("L", laba)):
            B_(f"lp {k} {col}", lp[f"{col}{rr}"].value, val)
    for i, mm in enumerate(S["mitra"]):
        rr = B.LP_K0 + i
        if not mm["nama"]: continue
        o = R["by_mitra_year"].get((mm["nama"], y), dict(kirim=0, laku=0, basi=0, tarik=0, nilai=0, hpp=0, rugi=0))
        laba = o["nilai"] - o["hpp"] - o["rugi"] - R["cost_mit_y"].get((mm["nama"], y), 0)
        for col, val in (("D", o["laku"]), ("E", o["basi"]), ("G", o["nilai"]), ("L", laba)):
            B_(f"lpm {i} {col}", lp[f"{col}{rr}"].value, val)
    for j, pp in enumerate(S["produk"]):
        rr = B.LP_P0 + j
        if not pp["nama"]: continue
        o = R["by_prod_year"].get((pp["nama"], y), dict(kirim=0, laku=0, basi=0, tarik=0, nilai=0, hpp=0, rugi=0))
        for col, val in (("D", o["laku"]), ("E", o["basi"]), ("G", o["nilai"]), ("J", o["nilai"] - o["hpp"] - o["rugi"])):
            B_(f"lpp {j} {col}", lp[f"{col}{rr}"].value, val)
    if verbose: print("model mismatches:", bad)
    return bad, R


if __name__ == "__main__":
    f, lang = sys.argv[1], sys.argv[2]
    blank = len(sys.argv) > 3 and sys.argv[3] == "blank"
    wb = openpyxl.load_workbook(f, data_only=True)
    n = errors(wb)
    if blank:
        print("blank dash B6:", wb[B.SDB]["B6"].value, "| jadwal B5:", wb[B.SJD]["B5"].value); sys.exit(0)
    S = SD.sample_inputs(lang)
    bad, R = compare(wb, S)
    d = wb[B.SDB]
    print("Dash:", d["B6"].value, [d[c].value for c in ("B9", "B11", "F9", "J9", "N9", "N11", "B14", "B16", "F14", "F16", "J14", "N14")])
    for r in range(20, 26): print("  jadwal", [d[f"{c}{r}"].value for c in "KNO"])
    for r in range(28, 33): print("  owe", [d[f"{c}{r}"].value for c in "KNO"])
    for r in range(35, 39): print("  best", [d[f"{c}{r}"].value for c in "KNO"])
    for r in range(41, 45): print("  worst", [d[f"{c}{r}"].value for c in "KNO"])
    for r in range(37, 43): print("  prd", [d[f"{c}{r}"].value for c in "BEF"])
    j = wb[B.SJD]
    print("Jadwal:", j["B5"].value, [j[c].value for c in ("B8", "D8", "F8", "H8", "H10", "K8")])
    for r in range(B.JD0, B.JD0 + 11): print("  ", [j[f"{c}{r}"].value for c in "BCDEFGHIJKL"], j[f"AB{r}"].value)
    print("  WA:", j[f"M{B.JD0}"].value)
    nt = wb[B.SNT]
    print("Nota:", [nt[f"{c}{r}"].value for c, r in (("B", 8), ("B", 9), ("B", 10), ("G", 10), ("B", 11))])
    for r in range(B.NT0, B.NT1 + 2):
        if nt[f"B{r}"].value not in (None, ""): print("  ", [nt[f"{c}{r}"].value for c in "BCDEFGHIJ"])
    for r in range(B.NT1 + 3, B.NT1 + 8): print("  ", nt[f"D{r}"].value, nt[f"G{r}"].value)
    for r in range(B.NT1 + 14, B.NT1 + 40):
        if nt[f"B{r}"].value not in (None, ""): print("  WA|", nt[f"B{r}"].value)
    print("  walen:", nt["Z8"].value)
    k = wb[B.SKP]
    print("Kartu:", k["B7"].value, "|", k["B8"].value)
    print("  tiles", [k[c].value for c in ("B11", "D11", "F11", "H11", "J11", "B15", "E15", "H15", "B17", "E17", "H17")])
    for r in range(19, 32): print("  ", [k[f"{c}{r}"].value for c in "BCDEFGHIJKL"])
    for r in range(35, 40): print("  prd", [k[f"{c}{r}"].value for c in "BEFGHI"])
    m = wb[B.SMI]
    for r in range(B.M0, B.M0 + 10): print("  MI", [m[f"{c}{r}"].value for c in "BMNOPQRS"])
    p = wb[B.SPR]
    for r in range(B.P0, B.P0 + 6): print("  PR", [p[f"{c}{r}"].value for c in "BIJKLMNO"])
    v = wb[B.SKJ]
    print("  VIS:", [[v[f"{c}{r}"].value for c in "BCDEFGHJKLMNO"] for r in (6, 7, 40)])
    st = wb[B.SST]
    print("  SET:", [[st[f"{c}{r}"].value for c in "BCDEGH"] for r in (6, 7, 8)])
    lp = wb[B.SLP]
    for r in list(range(B.LP_M0, B.LP_M0 + 13)): print("  LP", [lp[f"{c}{r}"].value for c in "BCDEFGHIJKLM"])
    print("TOTAL MISMATCHES:", bad)
