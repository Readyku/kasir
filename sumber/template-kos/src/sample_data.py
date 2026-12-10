"""Sample data + Python reference model for Readyku #15 Kelola Kos & Kontrakan."""
import datetime as dt, calendar, random
from decimal import Decimal, ROUND_HALF_UP

N_UNIT, N_TEN, N_MON = 60, 80, 36
N_PAY, N_TL, N_EX = 2000, 500, 1000
D0 = dt.date(2026, 1, 1)          # mulai pembukuan
REF = dt.date(2026, 12, 15)       # "hari ini" di file Contoh (Selasa)
FAR = dt.date(9999, 12, 31)


def consts(lang):
    en = lang == "EN"
    return dict(
        YES="Yes" if en else "Ya", NO="No" if en else "Tidak",
        LIS=["Meter", "Included", "Token"] if en else ["Meteran", "Termasuk", "Token"],
        MODE=["Move-in date", "Fixed day"] if en else ["Tanggal masuk", "Tanggal tetap"],
        CYC=[("Monthly", 1), ("3 months", 3), ("6 months", 6), ("Yearly", 12)] if en else
            [("Bulanan", 1), ("3 Bulan", 3), ("6 Bulan", 6), ("Tahunan", 12)],
        LOK=["Melati Girls' Kos", "Petak Rentals"] if en else ["Kos Putri Melati", "Kontrakan Petak"],
        TIPE=["Standard (shared bath)", "AC + private bath", "2-room unit"] if en else
             ["Standar (KM luar)", "AC + KM dalam", "Petak 2 kamar"],
        JENIS=[("Opening balance (old book)", 0), ("Final electricity", 0), ("Water", 0), ("Drinking water", 0), ("Laundry", 0),
               ("Parking", 0), ("Damage", 0), ("Manual late fee", 0), ("Discount", 1), ("Other", 0)] if en else
              [("Saldo awal (buku lama)", 0), ("Listrik akhir", 0), ("Air", 0), ("Galon", 0), ("Laundry", 0),
               ("Parkir", 0), ("Kerusakan", 0), ("Denda manual", 0), ("Potongan / diskon", 1), ("Lainnya", 0)],
        CAT=["Electricity (PLN)", "Water (PDAM)", "Wi-Fi & internet", "Cleaning & caretaker", "Repairs & upkeep",
             "Taxes & fees", "Supplies", "Other"] if en else
            ["Listrik PLN", "Air PDAM", "WiFi & internet", "Kebersihan & penjaga", "Perbaikan & perawatan",
             "Pajak & retribusi", "Perlengkapan", "Lainnya"],
        BAY=["Cash", "Bank transfer", "QRIS", "E-wallet", "", "From deposit"] if en else ["Tunai", "Transfer", "QRIS", "E-wallet", "", "Potong deposit"],
        DEPCUT="From deposit" if en else "Potong deposit",
    )


def edate(d, n):
    y = d.year + (d.month - 1 + n) // 12; m = (d.month - 1 + n) % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

def mstart(k, d0=D0): return edate(dt.date(d0.year, d0.month, 1), k)
def mkey(d): return d.year * 100 + d.month
def mnum(d): return d.year * 12 + d.month
def xround(x, nd=0):
    q = Decimal(1).scaleb(-nd) if nd >= 0 else Decimal(10) ** (-nd)
    v = Decimal(str(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP) if nd == 0 else (Decimal(str(x)) / q).quantize(Decimal(1), rounding=ROUND_HALF_UP) * q
    return float(v)


# ---------------- sample inputs ----------------
# units: code, lok_idx, tipe_idx, harga, baru, mulai, lis_idx (0 Meteran,1 Termasuk,2 Token), fasilitas_id, fasilitas_en, meter_awal
UNITS = []
for i in range(1, 7):
    UNITS.append((f"A{i:02d}", 0, 0, 750000, 800000, dt.date(2026, 7, 1), 1, "Kasur, lemari, kipas", "Bed, wardrobe, fan", None))
for i, ma in zip(range(7, 11), (3120, 5480, 2210, 4015)):
    UNITS.append((f"A{i:02d}", 0, 1, 1200000, None, None, 0, "AC, KM dalam, kasur, lemari", "AC, private bath, bed, wardrobe", ma))
for i in range(1, 5):
    UNITS.append((f"K{i}", 1, 2, 1500000, None, None, 2, "2 kamar, dapur, carport", "2 rooms, kitchen, carport", None))

# tenants: nama, wa, kamar, masuk, cyc_idx, khusus, tamb, tamb_ket(id,en), deposit, meter_in, kontrak, keluar, pot_dep, dep_back, note(id,en), strategy
T = dt.date
TENANTS = [
    ("Rina Agustina", "0812-3456-1101", "A01", T(2025, 2, 3), 0, None, None, None, 750000, None, None, None, None, None, None, "ontime"),
    ("Dewi Lestari", "0812-3456-1102", "A02", T(2025, 8, 10), 0, None, None, None, 750000, None, None, None, None, None, ("Sering telat", "Often late"), "late"),
    ("Siti Rahmawati", "0812-3456-1103", "A03", T(2026, 3, 1), 0, None, None, None, 750000, None, None, None, None, None, None, "nyicil"),
    ("Novi Andriani", "0812-3456-1104", "A04", T(2025, 9, 20), 0, None, None, None, 750000, None, None, T(2026, 9, 19), None, T(2026, 9, 20),
     None, "ontime"),
    ("Putri Ayu Ningsih", "0812-3456-1105", "A05", T(2026, 1, 5), 1, None, None, None, 750000, None, None, None, None, None, None, "ontime"),
    ("Yuli Astuti", "0812-3456-1106", "A06", T(2025, 4, 7), 0, None, None, None, 750000, None, None, T(2026, 9, 30), 0, T(2026, 10, 1), None, "ontime"),
    ("Maya Sari", "0812-3456-1107", "A06", T(2026, 10, 18), 0, None, None, None, 800000, None, T(2027, 10, 17), None, None, None, None, "ontime"),
    ("Anisa Rahmawati", "0812-3456-1108", "A07", T(2025, 6, 1), 0, None, None, None, 1200000, None, None, None, None, None, None, "ontime"),
    ("Fitri Handayani", "0812-3456-1109", "A08", T(2026, 4, 12), 0, None, None, None, 1200000, 5481, None, None, None, None, None, "ontime"),
    ("Laras Wulandari", "0812-3456-1110", "A09", T(2025, 12, 20), 2, None, None, None, 1200000, None, T(2026, 12, 19), None, None, None,
     ("Bayar per 6 bulan", "Pays every 6 months"), "ontime"),
    ("Wulan Sari", "0812-3456-1111", "A10", T(2025, 5, 15), 0, None, None, None, 1200000, None, None, T(2026, 10, 31), 0, T(2026, 11, 5), None, "ontime"),
    ("Intan Permata", "0812-3456-1112", "A10", T(2026, 11, 25), 0, None, None, None, 1200000, 5307, None, None, None, None, None, "ontime"),
    ("Bambang Sutrisno", "0812-3456-1113", "K1", T(2025, 7, 1), 3, 1400000, None, None, 1500000, None, T(2027, 6, 30), None, None, None,
     ("Harga khusus bayar setahun", "Special yearly price"), "yearly"),
    ("Eko Prasetyo", "0812-3456-1114", "K2", T(2026, 2, 14), 0, None, 100000, ("Parkir mobil", "Car parking"), 1500000, None, None, None, None, None, None, "ontime"),
    ("Yoga Pratama", "0812-3456-1115", "K3", T(2025, 11, 1), 0, None, None, None, 1500000, None, None, T(2026, 5, 31), 0, T(2026, 6, 1), None, "ontime"),
    ("Wartini", "0812-3456-1116", "K3", T(2026, 6, 15), 1, None, None, None, 1500000, None, T(2027, 6, 14), None, None, None, None, "ontime"),
    ("Rudi Hermawan", "0812-3456-1117", "K4", T(2026, 9, 1), 0, None, None, None, None, None, None, None, None, None, ("Deposit belum dibayar", "Deposit not paid yet"), "rudi"),
]

# meter readings at end of month k (k = 0 -> Jan 2026) for A07..A10 (unit idx 6..9)
def readings():
    r = random.Random(15)
    out = {}
    use = {6: (95, 125), 7: (80, 110), 8: (70, 100), 9: (100, 140)}
    last = {6: 3120, 7: 5480, 8: 2210, 9: 4015}
    for k in range(11):  # Jan..Nov 2026
        for u in (6, 7, 8, 9):
            lo, hi = use[u]
            if u == 7 and k < 3: inc = 0                                  # A08 empty Jan-Mar
            elif u == 7 and k == 3: inc = r.randint(52, 60) + 1            # Fitri from Apr 12 (meter_in 5481)
            elif u == 9 and k == 10: inc = 2 + r.randint(16, 22)            # A10 empty 1-24 Nov, Intan from 25 Nov (meter_in last+2)
            else: inc = r.randint(lo, hi)
            last[u] += inc
            out[(u, k)] = last[u]
    return out

def _fix_meter_in(rd):
    # Fitri meter_in = reading end Mar (5480 + 0) + 1 ; Intan meter_in = end Oct reading + 2
    return {"Fitri Handayani": rd[(7, 2)] + 1, "Intan Permata": rd[(9, 9)] + 2}

# Tagihan lain: date, tenant name, jenis_idx, amount, ket_id, ket_en
LAIN = [
    (T(2026, 1, 1), "Dewi Lestari", 0, 150000, "Sisa Desember 2025", "December 2025 balance"),
    (T(2026, 5, 6), "Anisa Rahmawati", 4, 45000, "Laundry 3 kg", "Laundry 3 kg"),
    (T(2026, 9, 19), "Novi Andriani", 6, 150000, "Noda cat dinding", "Wall paint stains"),
    (T(2026, 9, 19), "Novi Andriani", 3, 20000, "Galon 1x", "1 water refill"),
    (T(2026, 10, 2), "Fitri Handayani", 8, 50000, "AC rusak 3 hari", "AC broken for 3 days"),
    (T(2026, 11, 4), "Anisa Rahmawati", 4, 60000, "Laundry 4 kg", "Laundry 4 kg"),
    (T(2026, 12, 2), "Eko Prasetyo", 3, 40000, "Galon 2x", "2 water refills"),
    (T(2026, 11, 30), "Anisa Rahmawati", 4, 60000, "Laundry 4 kg", "Laundry 4 kg"),
]

# expenses: date, cat_idx, unit or None, ket_id, ket_en, amount, bay_idx
def expenses():
    r = random.Random(7)
    out = []
    for m in range(1, 13):
        def d(day): return T(2026, m, day)
        if d(3) <= REF: out.append((d(3), 2, None, "WiFi 50 Mbps", "Wi-Fi 50 Mbps", 385000, 1))
        if d(5) <= REF: out.append((d(5), 0, None, "Token & tagihan PLN bersama", "Shared PLN bill", 1050000 + 10000 * r.randint(0, 15), 1))
        if d(10) <= REF: out.append((d(10), 1, None, "PDAM", "PDAM water", 180000 + 5000 * r.randint(0, 12), 1))
        if d(28) <= REF: out.append((d(28), 3, None, "Gaji penjaga + iuran sampah", "Caretaker pay + waste fee", 900000, 0))
    out += [(T(2026, 3, 15), 4, "A03", "Ganti kran kamar mandi", "Replace bathroom tap", 85000, 0),
            (T(2026, 6, 9), 6, None, "Sapu, pel, sabun", "Brooms, mops, soap", 120000, 0),
            (T(2026, 8, 20), 5, None, "PBB 2026", "Property tax 2026", 1350000, 1),
            (T(2026, 9, 22), 4, "A04", "Cat ulang kamar", "Repaint room", 650000, 0),
            (T(2026, 10, 10), 4, "A08", "Servis AC", "AC service", 250000, 0),
            (T(2026, 11, 22), 4, "A10", "Ganti lampu & kunci", "New lamp & lock", 140000, 0)]
    return sorted(out, key=lambda x: x[0])


# ---------------- reference model ----------------
def model(S):
    """S: dict(d0, ref, mode(0 masuk/1 tetap), fixd, grace, denda, tarif, admin, cycles[(lbl,m)], units, tenants, readings, lain, pays)
    units: list of dict(code, harga, baru, mulai, lis, awal)
    tenants: list of dict(nama, kamar, masuk, cyc(label), khusus, tamb, meter_in, keluar, deposit, pot, dep_back)
    readings: {(u,k): value}; lain: list of (date, t, val); pays: list of (date, t, amount)"""
    d0, ref = S["d0"], S["ref"]
    d0 = dt.date(d0.year, d0.month, 1)
    MS = [mstart(k, d0) for k in range(N_MON)]
    KEYS = [mkey(m) for m in MS]
    units = S["units"]; code_idx = {}
    for i, u in enumerate(units):
        if u["code"] and u["code"] not in code_idx: code_idx[u["code"]] = i
    cyc = {}
    for lbl, m in S["cycles"]:
        if lbl and lbl not in cyc: cyc[lbl] = m
    # meter usage
    USE = {}
    for i, u in enumerate(units):
        last = u.get("awal")
        for k in range(N_MON):
            R = S["readings"].get((i, k))
            if R is None or last is None: USE[(i, k)] = 0
            else: USE[(i, k)] = max(0, R - last)
            if R is not None: last = R
    pays_t = {}
    for p in S["pays"]:
        d, t, a = p[0], p[1], p[2]
        if t is None or d is None: continue
        pays_t.setdefault(t, []).append((d, a))
    lain_tk = {}
    for (d, t, v) in S["lain"]:
        if t is None or d is None: continue
        lain_tk[(t, mkey(d))] = lain_tk.get((t, mkey(d)), 0) + v
    led, summ = {}, {}
    for t, P in enumerate(S["tenants"]):
        on = bool(P["nama"]) and isinstance(P.get("masuk"), dt.date) and P.get("kamar") in code_idx
        if not on:
            summ[t] = None; continue
        u = code_idx[P["kamar"]]; U = units[u]
        m = cyc.get(P.get("cyc"), 1)
        masuk = P["masuk"]
        if S["mode"] == 1:
            fx = max(1, min(28, int(S["fixd"] or 1)))
            A = dt.date(masuk.year, masuk.month, fx) if masuk.day <= fx else edate(dt.date(masuk.year, masuk.month, fx), 1)
        else: A = masuk
        outd = P.get("keluar") or FAR
        if P.get("khusus"): H0 = H1 = P["khusus"]; HM = FAR
        else:
            H0 = U["harga"] or 0
            if U.get("baru") and U.get("mulai"): H1, HM = U["baru"], U["mulai"]
            else: H1, HM = H0, FAR
        TB = P.get("tamb") or 0
        rate = lambda d: H1 if d >= HM else H0
        PRO = 0
        if S["mode"] == 1 and masuk < A:
            PRO = xround((rate(masuk) + TB) * (A - masuk).days / (A - edate(A, -1)).days, -3)
        inkey = mkey(masuk); mtr = U["lis"] == 0; MIN = P.get("meter_in")
        pays = pays_t.get(t, [])
        payref = sum(a for d, a in pays if d <= ref)
        Uc = Wc = 0
        rows = []
        for k in range(N_MON):
            ms = MS[k]; key = KEYS[k]
            d = mnum(ms) - mnum(A)
            cs = None
            if d >= 0 and d % m == 0 and edate(A, d) < outd: cs = edate(A, d)
            sewa = (rate(cs) + TB) * m if cs else 0
            pro = PRO if (PRO > 0 and inkey == key) else 0
            due = masuk if pro > 0 else (edate(A, d) if d >= 0 else None)
            prev = ms - dt.timedelta(days=1)
            occ = k > 0 and masuk <= prev and outd >= prev
            kwh = 0
            if occ and mtr:
                if inkey == KEYS[k - 1] and MIN is not None:
                    R = S["readings"].get((u, k - 1)); kwh = 0 if R is None else max(0, R - MIN)
                else: kwh = USE[(u, k - 1)]
            lis = kwh * S["tarif"] + S["admin"] if kwh > 0 else 0
            lain = lain_tk.get((t, key), 0) if k > 0 else sum(v for (tt, kk), v in lain_tk.items() if tt == t and kk <= key)
            bill = sewa + pro + lis
            Pc = Uc + bill
            dl = due + dt.timedelta(days=S["grace"]) if (bill > 0 and due) else None
            den = 0
            if S["denda"] > 0 and (sewa + pro) > 0 and dl and dl < ref:
                pd = sum(a for dd, a in pays if dd <= dl)
                if pd < Pc - 0.5: den = S["denda"]
            Tt = bill + lain + den
            Uc += Tt
            V = sum(a for dd, a in pays if (mkey(dd) == key if k > 0 else mkey(dd) <= key))
            Wc += V
            X = Uc - Wc
            due0 = due or dt.date(1899, 12, 30)
            if ms > ref: Y = 0
            elif due0 > ref: Y = lain + den
            else: Y = Tt
            Z = 1 if (bill > 0 and due0 <= ref and payref < Pc - 0.5) else 0
            AA = 1 if (bill > 0 and due0 > ref) else 0
            Xd = min(edate(ms, 1) - dt.timedelta(days=1), ref)
            occe = 1 if (ms <= ref and masuk <= Xd and outd >= Xd) else 0
            row = dict(ms=ms, key=key, cs=cs, sewa=sewa, pro=pro, due=due, occ=occ, kwh=kwh, lis=lis, lain=lain, bill=bill, P=Pc,
                       dl=dl, den=den, T=Tt, U=Uc, V=V, W=Wc, X=X, Y=Y, Z=Z, AA=AA, u=u, occe=occe)
            led[(t, k)] = row; rows.append(row)
        duenow = sum(r["Y"] for r in rows)
        nunp = sum(r["Z"] for r in rows)
        old = next((r["due"] for r in rows if r["Z"] == 1), None)
        nxt = next((r for r in rows if r["AA"] == 1), None)
        active = masuk <= ref <= outd
        summ[t] = dict(u=u, m=m, A=A, outd=outd, PRO=PRO, payref=payref, duenow=duenow, owed=duenow - payref, nunp=nunp, old=old,
                       next=nxt["due"] if nxt else None, nextamt=nxt["bill"] if nxt else None, active=active,
                       late=(ref - old).days if (nunp > 0 and old) else None)
    return dict(MS=MS, KEYS=KEYS, USE=USE, led=led, summ=summ, code_idx=code_idx)


def sample_inputs(lang="ID", pays=None):
    C = consts(lang); en = lang == "EN"
    rd = readings(); mi = _fix_meter_in(rd)
    units = [dict(code=u[0], harga=u[3], baru=u[4], mulai=u[5], lis=u[6], awal=u[9]) for u in UNITS]
    tenants = []
    for P in TENANTS:
        tenants.append(dict(nama=P[0], kamar=P[2], masuk=P[3], cyc=C["CYC"][P[4]][0], khusus=P[5], tamb=P[6],
                            meter_in=mi.get(P[0], P[9]), keluar=P[11], deposit=P[8], pot=P[12], dep_back=P[13]))
    tid = {P[0]: i for i, P in enumerate(TENANTS)}
    lain = []
    for (d, nm, j, a, *_ ) in LAIN:
        v = -abs(a) if C["JENIS"][j][1] else a
        lain.append((d, tid[nm], v))
    S = dict(d0=D0, ref=REF, mode=0, fixd=1, grace=3, denda=50000, tarif=1500, admin=0, cycles=C["CYC"], units=units,
             tenants=tenants, readings=rd, lain=lain, pays=pays if pays is not None else PAYS())
    return S


_PAYS = None
def PAYS():
    """Simulated payments (cached): list of (date, t, amount, method_idx). Method 5 = Potong deposit."""
    global _PAYS
    if _PAYS is not None: return _PAYS
    r = random.Random(1501)
    pays = []
    S = sample_inputs("ID", pays=pays)
    base = model(S)
    events = []
    for t, P in enumerate(TENANTS):
        strat = P[15]
        for k in range(N_MON):
            row = base["led"][(t, k)]
            if row["ms"] > REF: break
            if row["bill"] <= 0 or not row["due"] or row["due"] > REF: continue
            due = row["due"]
            if P[11] and row["sewa"] == 0 and P[11] < due:      # left: settle from deposit
                continue
            if strat == "ontime": events.append((due - dt.timedelta(days=r.randint(0, 3)), t, 1.0, due))
            elif strat == "yearly": events.append((due - dt.timedelta(days=3), t, 1.0, due))
            elif strat == "late":
                if due >= dt.date(2026, 12, 1): continue
                events.append((due + dt.timedelta(days=r.choice([0, 1, 2, 5, 6, 8])), t, 1.0, due))
            elif strat == "nyicil":
                if due >= dt.date(2026, 12, 1): events.append((dt.date(2026, 12, 12), t, 500000, due)); continue
                if k % 2 == 0:
                    events.append((due + dt.timedelta(days=2), t, 0.6, due)); events.append((due + dt.timedelta(days=16), t, 1.0, due))
                else: events.append((due - dt.timedelta(days=1), t, 1.0, due))
            elif strat == "rudi":
                if due.month == 9: events.append((due, t, 1.0, due))
                elif due.month == 10:
                    events.append((dt.date(2026, 10, 8), t, 1000000, due)); events.append((dt.date(2026, 10, 30), t, 1.0, due))
                elif due.month == 11: events.append((dt.date(2026, 11, 20), t, 500000, due))
    # deposit settlements for tenants who left
    for t, P in enumerate(TENANTS):
        if P[11] and P[13]: events.append((P[13], t, "dep", P[13] + dt.timedelta(days=40)))
    events.sort(key=lambda e: (e[0], e[1]))
    for (d, t, f, due) in events:
        if d > REF: continue
        S2 = dict(S, ref=max(d, due) if f != "dep" else due, pays=pays)
        owed = model(S2)["summ"][t]["owed"]
        if owed <= 0: continue
        P = TENANTS[t]
        if f == "dep": pays.append((d, t, owed, 5)); continue
        if f > 1: amt = min(f, owed)
        elif f >= 1.0: amt = owed
        else: amt = max(50000, int(owed * f / 50000) * 50000)
        if P[15] == "rudi": meth = 0
        elif P[2].startswith("K"): meth = 1
        else: meth = r.choice([1, 1, 2, 0])
        pays.append((d, t, amt, meth))
    _PAYS = pays
    return pays
