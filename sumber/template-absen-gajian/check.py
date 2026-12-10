"""Verify recalculated workbook: zero formula errors + key numbers match the Python reference model."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD

f, lang = sys.argv[1], sys.argv[2]
sample = len(sys.argv) < 4 or sys.argv[3] != "blank"
wb = openpyxl.load_workbook(f, data_only=True)
errs = {}
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("#") and (c.value[1:4].isupper() or c.value.startswith("#N/A")):
                errs.setdefault(ws.title, []).append((c.coordinate, c.value))
for k, v in errs.items(): print("ERR", k, len(v), v[:8])
print("errors total:", sum(len(v) for v in errs.values()))
if not sample:
    g = wb["Gajian | Payday"]; print("blank gajian B6:", g["B6"].value)
    sys.exit(0)
att, lmb = SD.attendance(); P, led = SD.model(att, lmb)
TOL = lambda a, b: isinstance(a, (int, float)) and abs(a - b) <= 0.01 + 1e-9 * abs(b)
bad = 0
ht = wb["Hitung"]
cols = dict(pokok="R", makan="S", lembur="T", tunj="U", bonus="V", kotor="W", potk="X", potl="Y", net0="Z", kb="AA", by="AB",
            out="AD", cic="AE", pk="AF", sisa="AG", bersih="AH", dib="AI", hadir="M", telat="AL", alpa="AM", work="AN", blank="P", qty="Q")
nb = 0
for p in range(1, 54):
    for e in range(len(SD.EMPS)):
        r = 70 + (p - 1) * 30 + e
        m = led[(p, e)]
        for k, col in cols.items():
            v = ht[f"{col}{r}"].value
            if not TOL(v, m[k]):
                nb += 1
                if nb < 15: print("BAD ledger", p, SD.EMPS[e][1], k, v, m[k])
print("ledger mismatches:", nb); bad += nb
g = wb["Gajian | Payday"]
print("Gajian B6:", g["B6"].value)
tot = 0
for k in range(9):
    r = 14 + k
    row = [g[f"{c}{r}"].value for c in "CFGHIJKLMNOPQRSTV"]
    print(row)
print("tiles:", g["B9"].value, g["G9"].value, g["K9"].value, g["O9"].value, g["S9"].value)
print("cash:", [(g[f"C{r}"].value, g[f"D{r}"].value) for r in range(49, 57)], g["E57"].value, g["C58"].value)
d = wb["Dashboard"]
print("dash:", d["B6"].value, [d[c].value for c in ("B9", "F9", "J9", "N9", "B14", "F14", "J14", "N14")], d["B18"].value)
print("dash kas:", [(d[f"K{r}"].value, d[f"N{r}"].value) for r in range(21, 26)])
print("dash telat:", [(d[f"K{r}"].value, d[f"N{r}"].value) for r in range(28, 33)])
s = wb["Slip | Payslip"]
print("slip:", [s[f"{c}{r}"].value for c, r in (("B8", 0), ("E10", 0), ("C12", 0), ("B17", 0))] if False else [s["B8"].value, s["E10"].value, s["C12"].value, s["B17"].value])
for r in range(20, 43):
    if s[f"B{r}"].value: print("  ", s[f"B{r}"].value, "|", s[f"C{r}"].value, "|", s[f"F{r}"].value)
print("  WA:", [s[f"I{r}"].value for r in range(11, 25)])
print("  link:", s["I26"].value)
t = wb["THR"]
print("THR:", t["D5"].value, t["G5"].value, t["J5"].value)
for r in range(10, 19): print("  ", [t[f"{c}{r}"].value for c in "CDEFGIJKL"])
kb = wb["Kasbon & Bonus | Advances"]
print("kasbon summary:", [(kb[f"K{r}"].value, kb[f"L{r}"].value, kb[f"M{r}"].value) for r in range(7, 16)], kb["K5"].value)
rk = wb["Rekap | Summary"]
print("rekap:", [rk.cell(7, c).value for c in range(2, 17)])
print("rekap r8:", [rk.cell(8, c).value for c in range(2, 17)])
print("TOTAL MISMATCHES:", bad)
