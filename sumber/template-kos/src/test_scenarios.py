"""Scenario tests: fill the blank workbook like a real buyer, recalc in LibreOffice, compare with the reference model."""
import sys, os, random, datetime as dt, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD
import build_kos as B
import check as CK

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TMP = os.path.join(ROOT, "tmp", "scen"); os.makedirs(TMP, exist_ok=True)
C = SD.consts("ID")

def scenario(seed, d0, days, mode, fixd, grace, denda, tarif, admin, n_unit, n_ten, n_pay, cycles=None):
    r = random.Random(seed)
    ref = d0 + dt.timedelta(days=days)
    cycles = cycles or C["CYC"]
    units = []
    for i in range(n_unit):
        lis = r.choice([0, 0, 1, 2])
        harga = r.choice([500000, 650000, 900000, 1250000, 1750000])
        baru = mulai = None
        if r.random() < 0.3: baru, mulai = harga + 50000 * r.randint(1, 4), d0 + dt.timedelta(days=r.randint(20, days))
        units.append(dict(code=f"R{i + 1:02d}", harga=harga, baru=baru, mulai=mulai, lis=lis,
                          awal=(r.randint(1000, 9000) if (lis == 0 and r.random() < 0.85) else None)))
    readings = {}
    for i, U in enumerate(units):
        if U["lis"] != 0: continue
        last = U["awal"] or r.randint(1000, 9000)
        for k in range(SD.N_MON):
            if SD.mstart(k, d0) > ref: break
            if r.random() < 0.08: continue                      # forgot a month
            last += r.randint(0, 160)
            if r.random() < 0.02: last -= r.randint(50, 300)    # meter replaced / typo
            readings[(i, k)] = last
    tenants = []
    names = set()
    for t in range(n_ten):
        u = r.randrange(n_unit)
        masuk = d0 + dt.timedelta(days=r.randint(-420, days - 10))
        keluar = masuk + dt.timedelta(days=r.randint(25, 500)) if r.random() < 0.3 else None
        nm = f"Penghuni {t + 1} {seed}"
        cyc = r.choice([c[0] for c in cycles] + ["", "Bulanan", "Bulanan"])
        if r.random() < 0.03: cyc = "Mingguan"                   # unknown label -> 1 month
        kamar = units[u]["code"] if r.random() > 0.03 else "ZZ9"  # invalid room
        tenants.append(dict(nama=nm, kamar=kamar, masuk=masuk, cyc=cyc,
                            khusus=r.choice([None, None, None, 450000, 1100000]), tamb=r.choice([None, None, 75000, 150000]),
                            meter_in=(r.randint(1000, 9000) if r.random() < 0.4 else None), keluar=keluar,
                            deposit=r.choice([None, 500000, 1000000]), pot=None, dep_back=None))
    pays = []
    for _ in range(n_pay):
        t = r.randrange(n_ten)
        d = d0 + dt.timedelta(days=r.randint(-40, days + 5))
        amt = r.choice([100000, 250000, 500000, 650000, 900000, 1250000, 1750000, 2700000, 5250000])
        pays.append((d, t, amt, r.choice([0, 1, 2, 5])))
    pays.sort(key=lambda p: p[0])
    lain = []
    for _ in range(max(5, n_ten // 2)):
        t = r.randrange(n_ten); j = r.randrange(len(C["JENIS"]))
        d = d0 + dt.timedelta(days=r.randint(-20, days))
        a = r.choice([20000, 45000, 150000, 300000])
        lain.append((d, t, j, a))
    return dict(d0=d0, ref=ref, mode=mode, fixd=fixd, grace=grace, denda=denda, tarif=tarif, admin=admin, cycles=cycles,
                units=units, tenants=tenants, readings=readings, pays=pays, lain_raw=lain,
                lain=[(d, t, -abs(a) if C["JENIS"][j][1] else a) for (d, t, j, a) in lain])

def fill(path_in, path_out, S):
    wb = openpyxl.load_workbook(path_in)
    st = wb[B.SS]
    st["C10"] = S["d0"]; st["C11"] = S["ref"]; st["C12"] = C["MODE"][S["mode"]]; st["C13"] = S["fixd"]
    st["C14"] = S["grace"]; st["C15"] = S["denda"]; st["C16"] = S["tarif"]; st["C17"] = S["admin"]
    for i in range(6):
        lbl, m = S["cycles"][i] if i < len(S["cycles"]) else (None, None)
        st[f"B{B.LS0 + i}"] = lbl; st[f"C{B.LS0 + i}"] = m
    km = wb[B.SKR]; mt = wb[B.SMT]
    for i, U in enumerate(S["units"]):
        r = B.U0 + i
        km[f"B{r}"] = U["code"]; km[f"E{r}"] = U["harga"]; km[f"F{r}"] = U["baru"]; km[f"G{r}"] = U["mulai"]; km[f"H{r}"] = C["LIS"][U["lis"]]
        mt[f"E{r}"] = U["awal"]
    for (i, k), v in S["readings"].items():
        mt.cell(B.U0 + i, 6 + k).value = v
    pn = wb[B.STN]
    for t, P in enumerate(S["tenants"]):
        r = B.E0 + t
        for col, v in zip("BDEFGHJKM", [P["nama"], P["kamar"], P["masuk"], P["cyc"] or None, P["khusus"], P["tamb"], P["deposit"], P["meter_in"], P["keluar"]]):
            pn[f"{col}{r}"] = v
        pn[f"C{r}"] = "0812-0000-" + str(1000 + t)
    py = wb[B.SPY]
    for i, (d, t, a, m) in enumerate(S["pays"]):
        r = B.P0 + i
        py[f"B{r}"] = d; py[f"C{r}"] = S["tenants"][t]["nama"] if i % 97 else "Orang Lain"; py[f"D{r}"] = a; py[f"E{r}"] = C["BAY"][m]
    tl = wb[B.STL]
    for i, (d, t, j, a) in enumerate(S["lain_raw"]):
        r = B.TL0 + i
        tl[f"B{r}"] = d; tl[f"C{r}"] = S["tenants"][t]["nama"]; tl[f"D{r}"] = C["JENIS"][j][0]; tl[f"E{r}"] = a
    wb.save(path_out)
    # model must ignore the payments typed with a wrong name
    S["pays"] = [p for i, p in enumerate(S["pays"]) if i % 97]
    S["tenants"] = [dict(P, kamar=P["kamar"]) for P in S["tenants"]]

def run(tag, S, blank):
    p_in = os.path.join(TMP, f"{tag}.xlsx")
    fill(blank, p_in, S)
    subprocess.run([os.path.join(ROOT, "recalc.sh"), p_in, os.path.join(TMP, "rc")], check=True)
    wb = openpyxl.load_workbook(os.path.join(TMP, "rc", f"{tag}.xlsx"), data_only=True)
    n_err = CK.errors(wb)
    bad, R = CK.compare(wb, S, verbose=True)
    on = sum(1 for v in R["summ"].values() if v)
    bills = sum(1 for (t, k), row in R["led"].items() if row["bill"] > 0)
    dens = sum(1 for (t, k), row in R["led"].items() if row["den"] > 0)
    pros = sum(1 for (t, k), row in R["led"].items() if row["pro"] > 0)
    kwhs = sum(1 for (t, k), row in R["led"].items() if row["kwh"] > 0)
    print(f"[{tag}] tenants on {on}, bills {bills}, denda {dens}, prorata {pros}, listrik {kwhs}, errors {n_err}, mismatches {bad}")
    return n_err + bad

if __name__ == "__main__":
    blank = os.path.join(TMP, "blank_id.xlsx")
    B.build("kosong_id", blank)
    tot = 0
    tot += run("s1_masuk", scenario(101, dt.date(2026, 1, 1), 330, 0, 1, 3, 50000, 1444.7, 2500, 20, 30, 220), blank)
    tot += run("s2_tetap", scenario(202, dt.date(2026, 7, 1), 420, 1, 5, 0, 0, 1500, 0, 15, 25, 160), blank)
    tot += run("s3_tetap28", scenario(303, dt.date(2025, 3, 1), 700, 1, 28, 7, 25000, 1699, 0, 12, 22, 200,
                                       cycles=[("Bulanan", 1), ("2 Bulan", 2), ("3 Bulan", 3), ("Semester", 6), ("Tahunan", 12)]), blank)
    tot += run("s4_penuh", scenario(404, dt.date(2026, 1, 1), 1000, 0, 1, 5, 100000, 1500, 0, 60, 80, 1900), blank)
    print("SCENARIO TOTAL PROBLEMS:", tot)
