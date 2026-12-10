"""Scenario tests: fill the blank workbook like a real buyer, recalc in LibreOffice, compare with the reference model."""
import sys, os, random, datetime as dt, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD
import build_gaji as B

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TMP = os.path.join(ROOT, "tmp", "scen"); os.makedirs(TMP, exist_ok=True)
C = SD.consts("ID")
CODES = list(SD.CODES)

def scenario(seed, cyc, d0, ref, n_emp, hk, rnd, extra_code=False, lang="ID"):
    r = random.Random(seed)
    codes = list(CODES)
    if extra_code:
        codes.append(("LB", "OT", "Libur nasional dibayar", "Paid holiday", 1, 1, 0, 0, 0))
    emps = []
    for i in range(n_emp):
        sk = r.choice([1, 1, 1, 2, 3])
        masuk = d0 + dt.timedelta(days=r.choice([-400, -100, 0, 5, 30, 90]))
        out = None
        if r.random() < 0.2: out = d0 + dt.timedelta(days=r.randint(20, 300))
        upah = {1: r.choice([75000, 90000, 110000, 125000]), 2: r.choice([700000, 900000, 3200000]), 3: r.choice([2500, 8000, 12000])}[sk]
        ub, mulai = (None, None)
        if r.random() < 0.3: ub, mulai = upah + 10000 * r.randint(1, 5), d0 + dt.timedelta(days=r.randint(30, 250))
        emps.append((f"K{i + 1:02d}", f"Tes {chr(65 + i)} {seed}", 0, "08123" + str(r.randint(1000000, 9999999)), masuk, out, sk, upah,
                     r.choice([0, 10000, 15000]), r.choice([0, 0, 25000]), r.choice([0, 10000, 15000]), ub, mulai, r.randint(0, 2), "", r.randint(0, 6)))
    att, lmb = {}, {}
    d = d0
    while d <= ref:
        for e, E in enumerate(emps):
            if r.random() < 0.03: continue  # forgotten entries
            if d < E[4] or (E[5] and d > E[5]):
                if r.random() < 0.05: att[(e, d)] = len(codes) - 1 if extra_code else 7  # stray code outside employment
                continue
            c = r.choices(range(len(codes)), weights=[70, 6, 3, 3, 2, 2, 2, 12] + ([3] if extra_code else []))[0]
            att[(e, d)] = c
            if c in (0, 1, 2) and r.random() < 0.3:
                lmb[(e, d)] = r.choice([1, 1.5, 2, 3]) if E[6] != 3 else r.randint(5, 40)
        d += dt.timedelta(days=1)
    log = []
    for _ in range(r.randint(10, 40)):
        e = r.randrange(n_emp); j = r.choices([0, 1, 2, 3], weights=[4, 2, 2, 2])[0]
        date = d0 + dt.timedelta(days=r.randint(-10, (ref - d0).days))
        amt = r.choice([50000, 100000, 250000, 500000, 1500000]) if j in (0, 1) else r.choice([20000, 75000, 300000, 2000000])
        cic = r.choice([None, 50000, 100000, 125000]) if j == 0 else None
        log.append((date, e, j, amt, cic, f"tes {j}", "test"))
    return dict(cyc=cyc, d0=d0, ref=ref, emps=emps, att=att, lmb=lmb, log=log, hk=hk, rnd=rnd, codes=codes)

def fill(path_in, path_out, S):
    wb = openpyxl.load_workbook(path_in)
    st = wb["Pengaturan | Settings"]
    st["C9"] = C["CYC"][S["cyc"] - 1]; st["C10"] = S["d0"]; st["C11"] = S["hk"]; st["C12"] = S["rnd"]; st["C13"] = S["ref"]
    for i, cd in enumerate(S["codes"]):
        rr = B.KD0 + i
        st[f"B{rr}"] = cd[0]; st[f"C{rr}"] = cd[2]; st[f"D{rr}"] = cd[3]; st[f"E{rr}"] = cd[4]
        st[f"F{rr}"] = C["YES"] if cd[5] else C["NO"]; st[f"G{rr}"] = C["YES"] if cd[6] else C["NO"]
        st[f"H{rr}"] = cd[7] or None; st[f"I{rr}"] = C["YES"] if cd[8] else C["NO"]
    ky = wb["Karyawan | Staff"]
    for i, E in enumerate(S["emps"]):
        rr = B.E0 + i
        vals = [E[0], E[1], "Kasir", E[3], E[4], C["KELUAR"] if E[5] else C["AKTIF"], E[5], [C["HARIAN"], C["TETAP"], C["BORONGAN"]][E[6] - 1],
                E[7], E[8] or None, E[9] or None, E[10] or None, E[11], E[12], C["BAYAR"][E[13]], None, None]
        for col, v in zip("BCDEFGHIJKLMNOPQR", vals): ky[f"{col}{rr}"] = v
    ab, lb = wb["Absen | Attendance"], wb["Lembur | Overtime"]
    for (e, d), v in S["att"].items():
        ab.cell(B.A0 + (d - S["d0"]).days, B.G0COL + e, S["codes"][v][0])
    for (e, d), v in S["lmb"].items():
        lb.cell(B.A0 + (d - S["d0"]).days, B.G0COL + e, v)
    kb = wb["Kasbon & Bonus | Advances"]
    for i, Lg in enumerate(S["log"]):
        rr = B.KB0 + i
        kb[f"B{rr}"] = Lg[0]; kb[f"C{rr}"] = S["emps"][Lg[1]][1]; kb[f"D{rr}"] = C["JENIS"][Lg[2]]; kb[f"E{rr}"] = Lg[3]; kb[f"F{rr}"] = Lg[4]
    wb.save(path_out)

def run(name, S):
    base = os.path.join(TMP, "blank.xlsx")
    if not os.path.exists(base): B.build("kosong_id", base)
    f = os.path.join(TMP, name + ".xlsx")
    fill(base, f, S)
    outdir = os.path.join(TMP, "rc"); os.makedirs(outdir, exist_ok=True)
    subprocess.run([os.path.join(ROOT, "recalc.sh"), f, outdir], check=True)
    wb = openpyxl.load_workbook(os.path.join(outdir, name + ".xlsx"), data_only=True)
    errs = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("#") and (c.value[1:4].isupper() or c.value.startswith("#N/A")):
                    errs += 1
                    if errs < 5: print("  ERR", ws.title, c.coordinate, c.value)
    P, led = SD.model(S["att"], S["lmb"], hk=S["hk"], rnd_step=S["rnd"], ref=S["ref"], emps=S["emps"], log=S["log"], d0=S["d0"], cyc=S["cyc"], codes=S["codes"])
    ht = wb["Hitung"]
    cols = dict(pokok="R", makan="S", lembur="T", tunj="U", bonus="V", kotor="W", potk="X", potl="Y", net0="Z", kb="AA", by="AB",
                out="AD", pk="AF", sisa="AG", bersih="AH", dib="AI", hadir="M", blank="P", qty="Q")
    nb = 0
    for p in range(1, 54):
        for e in range(len(S["emps"])):
            rr = 70 + (p - 1) * 30 + e
            m = led[(p, e)]
            for k, col in cols.items():
                v = ht[f"{col}{rr}"].value
                if not (isinstance(v, (int, float)) and abs(v - m[k]) <= 0.01 + 1e-9 * abs(m[k])):
                    nb += 1
                    if nb < 6: print("  BAD", name, "p", p, "e", e, k, v, m[k])
    nper = sum(1 for x in P if x["valid"])
    g = wb["Gajian | Payday"]
    print(f"{name}: periods={nper} errors={errs} mismatches={nb} payday={g['B6'].value[:70]} total={g['B9'].value}")
    return errs + nb

if __name__ == "__main__":
    bad = 0
    bad += run("s1_weekly", scenario(1, 1, dt.date(2026, 3, 2), dt.date(2026, 11, 20), 12, 6, 500))
    bad += run("s2_monthly", scenario(2, 3, dt.date(2026, 1, 25), dt.date(2026, 12, 31), 20, 26, 1000))
    bad += run("s3_biweekly", scenario(3, 2, dt.date(2026, 6, 6), dt.date(2027, 5, 1), 30, 12, 0, extra_code=True))
    bad += run("s4_weekly_full", scenario(4, 1, dt.date(2027, 1, 3), dt.date(2027, 12, 31), 30, 6, 100))
    print("SCENARIO FAILURES:", bad)
