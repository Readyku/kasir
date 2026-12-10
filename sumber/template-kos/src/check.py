"""Verify a recalculated workbook: zero formula errors + ledger & summaries match the Python reference model.
usage: check.py file.xlsx LANG [blank]   (or import compare(wb, S) from scenario tests)"""
import sys, os, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD
import build_kos as B

TOL = lambda a, b: isinstance(a, (int, float)) and abs(a - b) <= 0.01 + 1e-9 * abs(b)
EPOCH = dt.date(1899, 12, 30)
def dnum(d): return 0 if d is None else (d - EPOCH).days
def asnum(v):
    if isinstance(v, dt.datetime): return (v.date() - EPOCH).days
    if isinstance(v, dt.date): return (v - EPOCH).days
    return v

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

def compare(wb, S, verbose=True):
    R = SD.model(S)
    ht = wb[B.SHT]
    bad = 0
    fields = dict(sewa="sewa", pro="pro", kwh="kwh", lis="lis", lain="lain", bill="bill", den="den", tot="tot", cum="U", pay="V", bal="X",
                  ydue="Y", unp="Z", upc="AA", occe="occe")
    for t in range(len(S["tenants"])):
        if R["summ"].get(t) is None: continue
        for k in range(SD.N_MON):
            r = B.L0 + t * SD.N_MON + k
            m = R["led"][(t, k)]
            for col_k, mk in fields.items():
                mv = m["T"] if mk == "tot" else m[mk]
                if isinstance(mv, bool): mv = int(mv)
                v = asnum(ht[f"{B.LC[col_k]}{r}"].value)
                if not TOL(v, mv):
                    bad += 1
                    if verbose and bad < 20: print("BAD ledger", S["tenants"][t]["nama"], k, col_k, v, mv)
            v = asnum(ht[f"{B.LC['due']}{r}"].value); mv = dnum(m["due"])
            if not TOL(v, mv):
                bad += 1
                if verbose and bad < 20: print("BAD due", S["tenants"][t]["nama"], k, v, mv)
    pn = wb[B.STN]
    for t in range(len(S["tenants"])):
        s = R["summ"].get(t)
        if s is None: continue
        r = B.E0 + t
        for col, val in (("AN", s["owed"]), ("AO", s["nunp"]), ("AL", s["payref"]), ("AI", s["PRO"])):
            v = pn[f"{col}{r}"].value
            if not TOL(v, val):
                bad += 1
                if verbose: print("BAD summ", S["tenants"][t]["nama"], col, v, val)
        for col, val in (("AQ", s["next"]), ("AP", s["old"])):
            v = asnum(pn[f"{col}{r}"].value); mv = "" if val is None else dnum(val)
            if v is None: v = ""
            if not (v == mv or TOL(v, mv)):
                bad += 1
                if verbose: print("BAD date", S["tenants"][t]["nama"], col, v, mv)
    if verbose: print("model mismatches:", bad)
    return bad, R

if __name__ == "__main__":
    f, lang = sys.argv[1], sys.argv[2]
    blank = len(sys.argv) > 3 and sys.argv[3] == "blank"
    wb = openpyxl.load_workbook(f, data_only=True)
    n = errors(wb)
    if blank:
        print("blank bills B6:", wb[B.SBL]["B6"].value, "| dash B6:", wb[B.SDB]["B6"].value); sys.exit(0)
    S = SD.sample_inputs(lang)
    bad, R = compare(wb, S)
    pn = wb[B.STN]
    for t in range(len(SD.TENANTS)):
        r = B.E0 + t
        print("  ", [pn[f"{c}{r}"].value for c in "BDPQRSTUV"])
    b = wb[B.SBL]
    print("Bills:", b["B6"].value, "| tiles", b["B9"].value, b["F9"].value, b["I9"].value, b["L9"].value, b["O9"].value)
    for r in range(B.B0, B.B0 + 15):
        row = [b[f"{c}{r}"].value for c in "BCDEFGHIJKLMNOP"]
        if row[0] != "" and row[0] is not None: print("  ", row)
    print("  WA:", b[f"Q{B.B0 + 1}"].value)
    d = wb[B.SDB]
    print("Dash:", d["B6"].value, [d[c].value for c in ("B9", "B11", "F9", "J9", "N9", "N11", "B14", "F14", "J14", "N14", "N16")])
    print("  owed:", [(d[f"K{r}"].value, d[f"N{r}"].value, d[f"O{r}"].value) for r in range(20, 28)])
    print("  due7:", [(d[f"K{r}"].value, d[f"N{r}"].value, d[f"O{r}"].value) for r in range(30, 35)])
    print("  kontrak:", [(d[f"K{r}"].value, d[f"N{r}"].value) for r in range(37, 41)])
    print("  empty:", [(d[f"B{r}"].value, d[f"E{r}"].value, d[f"G{r}"].value) for r in range(37, 43)])
    k = wb[B.SKW]
    print("Kuitansi:", k["B10"].value, k["E10"].value, [k[f"C{r}"].value for r in (12, 13, 14, 15)])
    for r in range(18, 38):
        if k[f"B{r}"].value not in (None, ""): print("  ", k[f"B{r}"].value, "|", k[f"F{r}"].value)
    print("  B39:", k["B39"].value, "| B42:", k["B42"].value)
    print("  WA:", [k[f"I{r}"].value for r in range(10, 24)])
    print("  link:", k["I25"].value)
    kp = wb[B.SKP]
    print("Kartu:", [kp.cell(8, c).value for c in (2, 5, 8, 10)], [kp.cell(11, c).value for c in (2, 5, 8, 10)])
    for r in range(14, 28): print("  ", [kp[f"{c}{r}"].value for c in "BCDEFGHIJKL"])
    lp = wb[B.SLP]
    for r in range(8, 32): print("  LP", lp[f"B{r}"].value, [lp.cell(r, c).value for c in range(3, 16)])
    km = wb[B.SKR]
    for r in range(B.U0, B.U0 + 14): print("  KM", [km[f"{c}{r}"].value for c in "BJKLMNO"])
    mt = wb[B.SMT]
    print("  MT check:", [mt.cell(r, 6 + SD.N_MON).value for r in range(B.U0, B.U0 + 14)])
    py = wb[B.SPY]
    print("  PAY:", [[py[f"{c}{r}"].value for c in "BCDGHIJK"] for r in (6, 7, 8)])
    print("TOTAL MISMATCHES:", bad)
