"""Sample data + Python reference model for Readyku #14 Absen & Gajian Karyawan UMKM."""
import datetime as dt, random, math

N_EMP, N_DAYS, N_PER = 30, 371, 53
D0 = dt.date(2026, 1, 4)          # Sunday, start of P1
REF = dt.date(2026, 12, 19)       # Saturday, payday P50
LEBARAN = dt.date(2027, 3, 10)

def consts(lang):
    en = lang == "EN"
    return dict(
        YES="Yes" if en else "Ya", NO="No" if en else "Tidak",
        HARIAN="Daily" if en else "Harian", TETAP="Fixed" if en else "Tetap", BORONGAN="Piece rate" if en else "Borongan",
        AKTIF="Active" if en else "Aktif", KELUAR="Left" if en else "Keluar",
        CYC=["Weekly", "Biweekly", "Monthly"] if en else ["Mingguan", "2 Mingguan", "Bulanan"],
        JENIS=["Advance", "Advance repaid", "Bonus", "Deduction"] if en else ["Kasbon", "Bayar kasbon", "Bonus", "Potongan"],
        BAYAR=["Cash", "Bank transfer", "E-wallet"] if en else ["Tunai", "Transfer", "E-wallet"],
        MEAS=["Paid out", "Gross pay", "Days present", "Overtime hrs / pcs", "Advance deducted"] if en else
             ["Dibayar", "Gaji kotor", "Hari hadir", "Lembur (jam) / pcs", "Potong kasbon"],
    )

# code table: (code_id, code_en, meaning_id, meaning_en, factor, workday, meal, deduction_rp, present)
CODES = [
    ("H", "P", "Hadir", "Present", 1, 1, 1, 0, 1),
    ("T", "L", "Telat", "Late", 1, 1, 1, 10000, 1),
    ("½", "½", "Setengah hari", "Half day", 0.5, 1, 1, 0, 1),
    ("I", "U", "Izin (tidak dibayar)", "Unpaid leave", 0, 1, 0, 0, 0),
    ("S", "S", "Sakit (dibayar)", "Sick (paid)", 1, 1, 0, 0, 0),
    ("C", "PL", "Cuti / izin dibayar", "Paid leave", 1, 1, 0, 0, 0),
    ("A", "A", "Alpa (bolos)", "Absent (no notice)", 0, 1, 0, 0, 0),
    ("L", "O", "Libur / jadwal off", "Day off", 0, 0, 0, 0, 0),
]
JAB = [("Kepala Toko", "Store Lead"), ("Kasir", "Cashier"), ("Pelayan", "Waiter"), ("Juru Masak", "Cook"),
       ("Asisten Dapur", "Kitchen Helper"), ("Kurir Antar", "Courier"), ("Cuci & Bersih", "Cleaner"), ("Admin", "Admin"),
       ("Gudang", "Warehouse"), ("Produksi", "Production"), ("Penjahit", "Tailor"), ("Montir", "Mechanic")]
DENOM = [100000, 50000, 20000, 10000, 5000, 2000, 1000, 500]

# employees: kode, nama, jab_idx, wa, masuk, status_keluar_date, skema(1H/2T/3B), upah, makan, tunj, lembur, upah_baru, mulai, bayar_idx, rek, off_weekday(Mon=0)
EMPS = [
    ("K01", "Sari Wulandari", 0, "0812-3456-7801", dt.date(2023, 3, 1), None, 2, 850000, 0, 50000, 15000, None, None, 1, "BCA 1234567801", 6),
    ("K02", "Dina Marlina", 1, "0812-3456-7802", dt.date(2024, 6, 10), None, 1, 110000, 15000, 0, 12000, None, None, 0, "", 0),
    ("K03", "Rudi Hartono", 2, "0812-3456-7803", dt.date(2025, 2, 3), None, 1, 100000, 15000, 0, 12000, None, None, 0, "", 1),
    ("K04", "Tini Suryani", 3, "0812-3456-7804", dt.date(2022, 8, 15), None, 1, 140000, 15000, 0, 15000, 150000, dt.date(2026, 7, 1), 1, "BRI 1234567804", 2),
    ("K05", "Agus Setiawan", 4, "0812-3456-7805", dt.date(2025, 9, 1), None, 1, 95000, 15000, 0, 10000, None, None, 0, "", 3),
    ("K06", "Wawan Prasetyo", 2, "0812-3456-7806", dt.date(2026, 11, 2), None, 1, 90000, 15000, 0, 10000, None, None, 0, "", 4),
    ("K07", "Darto", 5, "0812-3456-7807", dt.date(2024, 1, 8), None, 3, 8000, 15000, 0, 0, None, None, 2, "DANA 081234567807", 6),
    ("K08", "Yuni Lestari", 6, "0812-3456-7808", dt.date(2025, 5, 12), None, 1, 85000, 15000, 0, 10000, None, None, 0, "", 0),
    ("K09", "Fajar Nugroho", 2, "0812-3456-7809", dt.date(2025, 10, 6), dt.date(2026, 8, 15), 1, 95000, 15000, 0, 10000, None, None, 0, "", 1),
]

# kasbon & bonus log: date, emp_idx(0-based), jenis_idx(0 Kasbon,1 Bayar,2 Bonus,3 Potongan), amount, cicilan, note_id, note_en
LOG = [
    (dt.date(2026, 1, 4), 3, 0, 400000, 50000, "Saldo kasbon dari buku lama", "Balance from the old notebook"),
    (dt.date(2026, 3, 2), 4, 0, 300000, 50000, "Biaya sekolah anak", "School fees"),
    (dt.date(2026, 4, 11), 2, 3, 20000, None, "Piring pecah", "Broken plate"),
    (dt.date(2026, 6, 20), 2, 0, 250000, 50000, "Servis motor", "Motorbike repair"),
    (dt.date(2026, 6, 27), 0, 2, 100000, None, "Bonus omzet Juni", "June sales bonus"),
    (dt.date(2026, 8, 10), 8, 0, 200000, 100000, "Keperluan keluarga", "Family needs"),
    (dt.date(2026, 8, 15), 8, 1, 100000, None, "Dilunasi saat keluar", "Repaid when leaving"),
    (dt.date(2026, 9, 26), 3, 2, 75000, None, "Katering 200 porsi", "Catering 200 portions"),
    (dt.date(2026, 11, 1), 3, 0, 1500000, 150000, "Renovasi dapur rumah", "Home kitchen repair"),
    (dt.date(2026, 11, 25), 4, 0, 300000, 50000, "Berobat", "Medical bill"),
    (dt.date(2026, 12, 2), 1, 0, 500000, 100000, "Bayar kontrakan", "Rent"),
    (dt.date(2026, 12, 5), 4, 1, 100000, None, "Bayar tunai", "Paid in cash"),
    (dt.date(2026, 12, 10), 6, 0, 150000, 75000, "Ganti ban motor", "New motorbike tyre"),
    (dt.date(2026, 12, 15), 2, 0, 200000, None, "Pinjam dulu, potong gajian", "Short loan, deduct on payday"),
    (dt.date(2026, 12, 16), 5, 3, 25000, None, "Gelas pecah", "Broken glasses"),
    (dt.date(2026, 12, 19), 0, 2, 100000, None, "Omzet tembus target", "Sales target reached"),
]
OMZET = {202601: 96500000, 202602: 91200000, 202603: 118400000, 202604: 99800000, 202605: 101300000, 202606: 103900000,
         202607: 106700000, 202608: 104100000, 202609: 102600000, 202610: 108300000, 202611: 109900000, 202612: 84200000}

def attendance():
    """returns att[(e, date)] = code_idx (0..7) and lmb[(e,date)] = qty"""
    rnd = random.Random(1448)
    att, lmb = {}, {}
    d = D0
    while d <= REF:
        for e, E in enumerate(EMPS):
            if d < E[4] or (E[5] and d > E[5]):
                continue
            if d.weekday() == E[15]:
                c = 7
            else:
                x = rnd.random()
                if E[6] == 2:
                    c = 1 if x < 0.02 else (3 if x < 0.03 else 0)
                else:
                    c = 1 if x < 0.05 else 2 if x < 0.065 else 3 if x < 0.08 else 4 if x < 0.092 else 6 if x < 0.10 else 0
            att[(e, d)] = c
            if c in (0, 1, 2):
                if E[6] == 3:
                    lmb[(e, d)] = rnd.randint(12, 20) if d.weekday() in (4, 5) else rnd.randint(8, 15)
                else:
                    y = rnd.random()
                    if d.weekday() in (4, 5) and y < 0.30:
                        lmb[(e, d)] = rnd.choice([2, 2, 3])
                    elif y < 0.06:
                        lmb[(e, d)] = 1
        d += dt.timedelta(days=1)
    # controlled demo week P50: 13-19 Dec 2026
    wk = [dt.date(2026, 12, 13) + dt.timedelta(days=i) for i in range(7)]
    plan = {
        0: "LHHHHHH", 1: "HLHTHHH", 2: "HHLHAHH", 3: "HHHLHHH", 4: "HHHHLIH", 5: "HHHH½LH", 6: "LHHHHHH", 7: "HLHHHHH",
    }
    # weekday of 13 Dec = Sunday; strings indexed Sun..Sat; respect off days
    m = {"H": 0, "T": 1, "½": 2, "I": 3, "S": 4, "C": 5, "A": 6, "L": 7}
    for e, s in plan.items():
        for i, ch in enumerate(s):
            att[(e, wk[i])] = m[ch]
            lmb.pop((e, wk[i]), None)
    lm = {(1, wk[6]): 3, (1, wk[5]): 2, (3, wk[6]): 3, (0, wk[6]): 2, (7, wk[6]): 2, (2, wk[5]): 2}
    lmb.update(lm)
    pcs = [0, 11, 13, 12, 14, 17, 18]
    for i in range(7):
        if att[(6, wk[i])] in (0, 1, 2): lmb[(6, wk[i])] = pcs[i]
    return att, lmb

# ---------------- reference model ----------------
def periods(cyc=1):
    out = []
    for p in range(1, N_PER + 1):
        if cyc == 3:
            y, mth = D0.year + (D0.month - 1 + p - 1) // 12, (D0.month - 1 + p - 1) % 12 + 1
            s = dt.date(y, mth, D0.day)
            y2, m2 = D0.year + (D0.month - 1 + p) // 12, (D0.month - 1 + p) % 12 + 1
            e = dt.date(y2, m2, D0.day) - dt.timedelta(days=1)
        else:
            L = 14 if cyc == 2 else 7
            s = D0 + dt.timedelta(days=L * (p - 1)); e = s + dt.timedelta(days=L - 1)
        out.append(dict(p=p, s=s, e=e, valid=(e - D0).days <= 370, mkey=e.year * 100 + e.month))
    return out

def per_of(d, P):
    k = 1
    for x in P:
        if x["s"] <= d: k = x["p"]
    return k

def model(att, lmb, hk=6, rnd_step=1000, ref=REF, emps=None, log=None, d0=None, cyc=1, codes=None):
    global D0
    EMPS_, LOG_, CODES_ = emps or EMPS, log or LOG, codes or CODES
    _d0 = D0
    if d0: D0 = d0
    try:
        return _model(att, lmb, hk, rnd_step, ref, EMPS_, LOG_, cyc, CODES_)
    finally:
        D0 = _d0

def _model(att, lmb, hk, rnd_step, ref, EMPS, LOG, cyc, CODES):
    P = periods(cyc)
    NC = len(CODES)
    led = {}
    prev_sisa = {e: 0 for e in range(len(EMPS))}
    logp = [(per_of(L[0], P), L) for L in LOG]
    keyed = []
    for i, L in enumerate(LOG):
        if L[2] == 0: keyed.append(((L[0] - dt.date(1899, 12, 30)).days + (i + 6) / 1e6, i))
    for x in P:
        p = x["p"]
        for e, E in enumerate(EMPS):
            s, en = x["s"], x["e"]
            act = x["valid"] and s <= ref and E[4] <= en and (E[5] is None or E[5] >= s)
            r = dict(act=act)
            rate = E[7]
            if E[11] and en >= E[12]: rate = E[11]
            days = [s + dt.timedelta(days=i) for i in range((en - s).days + 1)]
            codes = [att.get((e, d)) for d in days]
            cnt = [sum(1 for c in codes if c == k) for k in range(NC)]
            paid = sum(cnt[k] * CODES[k][4] for k in range(NC))
            meal = sum(cnt[k] * CODES[k][6] for k in range(NC))
            hadir = sum(cnt[k] * CODES[k][8] for k in range(NC))
            ded = sum(cnt[k] * (1 - CODES[k][4]) * CODES[k][5] for k in range(NC))
            potrp = sum(cnt[k] * CODES[k][7] for k in range(NC))
            work = sum(cnt[k] * CODES[k][5] for k in range(NC))
            qty = sum(lmb.get((e, d), 0) for d in days)
            empdays = (min(en, E[5] or en) - max(s, E[4])).days + 1 if act else 0
            perdays = len(days)
            if not act:
                pokok = makan = lembur = tunj = potk = 0; qty = 0
            else:
                if E[6] == 1: pokok = paid * rate
                elif E[6] == 2: pokok = max(0, rate * empdays / perdays - ded * rate / hk)
                else: pokok = qty * rate
                makan = meal * E[8]
                lembur = 0 if E[6] == 3 else qty * E[10]
                tunj = E[9] * empdays / perdays
                potk = potrp
            bonus = sum(L[3] for pp, L in logp if pp == p and L[1] == e and L[2] == 2)
            potl = sum(L[3] for pp, L in logp if pp == p and L[1] == e and L[2] == 3)
            kb = sum(L[3] for pp, L in logp if pp == p and L[1] == e and L[2] == 0)
            by = sum(L[3] for pp, L in logp if pp == p and L[1] == e and L[2] == 1)
            kotor = pokok + makan + lembur + tunj + bonus
            net0 = kotor - potk - potl
            out = max(0, prev_sisa[e] + kb - by)
            lk = [(k, i) for k, i in keyed if LOG[i][1] == e and per_of(LOG[i][0], P) <= p]
            cic = 0
            if lk and out > 0:
                k, i = max(lk); cic = LOG[i][4] or 0
            pk = 0 if (out <= 0 or net0 <= 0) else min(out, cic if cic > 0 else out, net0)
            sisa = out - pk
            bersih = net0 - pk
            dib = 0 if bersih <= 0 else (round_half_up(bersih / rnd_step) * rnd_step if rnd_step else round_half_up(bersih))
            blank = 0
            if act:
                a, b = max(s, E[4]), min(en, E[5] or en, ref)
                if b >= a:
                    blank = sum(1 for i in range((b - a).days + 1) if (e, a + dt.timedelta(days=i)) not in att)
            r.update(rate=rate if act else 0, paid=paid if act else 0, hadir=hadir if act else 0, qty=qty, pokok=pokok, makan=makan,
                     lembur=lembur, tunj=tunj, bonus=bonus, kotor=kotor, potk=potk, potl=potl, net0=net0, kb=kb, by=by,
                     out=out, cic=cic, pk=pk, sisa=sisa, bersih=bersih, dib=dib, telat=cnt[1] if act else 0,
                     alpa=cnt[6] if act else 0, work=work if act else 0, blank=blank, mkey=x["mkey"], cnt=cnt, empdays=empdays,
                     perdays=perdays)
            led[(p, e)] = r
            prev_sisa[e] = sisa
    return P, led

def round_half_up(x):
    return math.floor(x + 0.5)

def denoms(amount):
    out = []
    for d in DENOM:
        n = int(amount // d); out.append(n); amount -= n * d
    return out, amount
