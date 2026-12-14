# -*- coding: utf-8 -*-
"""Data contoh + model acuan Python untuk Readyku #16 Titip Jual ke Warung & Toko.
Model meniru rumus template baris per baris (stok sebelum, laku, harga setor, nilai, stok sekarang)
lalu menghitung ringkasan (mitra, jadwal, dashboard, laporan, nota, kartu)."""
import datetime as dt, random
from decimal import Decimal, ROUND_HALF_UP

N_MIT, N_PRD, N_HK, N_VIS, N_SET, N_EX = 60, 30, 300, 8000, 2000, 1000
REF = dt.date(2026, 12, 17)          # "hari ini" di file Contoh (Kamis)
D0 = dt.date(2026, 1, 5)             # mulai titip
EPOCH = dt.date(1899, 12, 30)


def xround(x, nd=0):
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def consts(lang):
    en = lang == "EN"
    return dict(
        SKEMA=["Fixed price", "Commission %"] if en else ["Harga titip", "Komisi %"],
        STATUS=["Active", "Stopped"] if en else ["Aktif", "Berhenti"],
        JENIS=(["Food stall", "Canteen", "Souvenir shop", "Cafe", "Minimarket", "Co-op store", "Other"] if en else
               ["Warung", "Kantin", "Toko oleh-oleh", "Kafe", "Minimarket", "Koperasi", "Lainnya"]),
        BAYAR=["Cash", "Bank transfer", "QRIS", "Other"] if en else ["Tunai", "Transfer", "QRIS", "Lainnya"],
        KAT=(["Fuel & delivery", "Parking", "Bags & packaging", "Shelf / display", "Other"] if en else
             ["Bensin & ongkir", "Parkir", "Plastik & kemasan", "Rak / display", "Lainnya"]),
        SAT=["pcs", "pack", "box", "bottle", "jar"] if en else ["pcs", "bks", "kotak", "botol", "toples"],
        BIZ="Lia's Kitchen" if en else "Dapur Mbak Lia",
    )


# nama ID, nama EN, satuan idx, HPP, harga titip, harga jual, umur simpan (hari)
PRODUCTS = [
    ("Roti Sobek Cokelat", "Chocolate Pull-Apart Bread", 0, 6200, 8500, 10000, 3),
    ("Donat Kentang Gula", "Potato Sugar Donut", 0, 1700, 2500, 3000, 2),
    ("Bolu Pandan Potong", "Pandan Sponge Slice", 0, 2600, 4000, 5000, 3),
    ("Pisang Molen", "Banana Molen", 0, 1600, 2500, 3000, 2),
    ("Keripik Singkong Balado 150 g", "Spicy Cassava Chips 150 g", 1, 6500, 10000, 12000, 60),
    ("Kacang Bawang 200 g", "Garlic Peanuts 200 g", 1, 9000, 14000, 17000, 90),
]

# nama ID, nama EN, jenis, PIC, WA, area, skema (0 harga titip / 1 komisi), komisi, interval hari, mulai, berhenti,
# produk {idx: (permintaan per hari buka, faktor stok)}, pola bayar, jenis hari buka
MITRA = [
    ("Warung Bu Ani", "Bu Ani Food Stall", 0, "Bu Ani", "0812-1111-2201", "RT 03 Tambun", 0, None, 2, D0, None,
     {0: (2.2, 1.05), 1: (6.0, 1.05), 3: (4.5, 1.05)}, "visit", "all"),
    ("Kantin SDN 3 Tambun", "SDN 3 School Canteen", 1, "Pak Joko", "0813-2222-3302", "Jl. Pendidikan", 0, None, 2, D0, None,
     {1: (9.0, 1.0), 2: (5.0, 1.0), 3: (6.0, 1.0)}, "visit", "school"),
    ("Toko Oleh-Oleh Sari Rasa", "Sari Rasa Souvenir Shop", 2, "Bu Sari", "0857-3333-4403", "Jl. Raya Tambun", 1, 0.20, 10, D0, None,
     {4: (1.6, 1.15), 5: (1.1, 1.15)}, "monthly5", "all"),
    ("Kafe Kopi Senja", "Kopi Senja Cafe", 3, "Mas Dimas", "0821-4444-5504", "Ruko Grand Tambun", 1, 0.25, 3, dt.date(2026, 1, 12), None,
     {0: (2.6, 1.0), 2: (3.2, 1.0)}, "lag1", "all"),
    ("Warung Pak Darmo", "Pak Darmo Stall", 0, "Pak Darmo", "0812-5555-6605", "Pasar Tambun", 0, None, 3, D0, None,
     {1: (6.0, 1.05), 3: (5.0, 1.05), 4: (0.8, 1.3)}, "partial", "all"),
    ("Koperasi Kantor Kelurahan", "Village Office Co-op", 5, "Bu Ratna", "0813-6666-7706", "Kantor Kelurahan", 0, None, 7, dt.date(2026, 2, 2), None,
     {4: (1.3, 1.1), 5: (0.9, 1.1)}, "visit", "office"),
    ("Minimarket Barokah", "Barokah Minimarket", 4, "Pak Hadi", "0819-7777-8807", "Jl. Sultan Hasanudin", 1, 0.15, 7, D0, None,
     {4: (2.0, 1.1), 5: (1.5, 1.1)}, "monthly10", "all"),
    ("Kantin Kampus Teknik", "Engineering Campus Canteen", 1, "Mbak Wulan", "0838-8888-9908", "Kampus Teknik", 0, None, 2, D0, None,
     {0: (3.0, 1.0), 1: (7.0, 1.0), 2: (4.0, 1.0)}, "visit", "campus"),
    ("Warung Mbok Sum", "Mbok Sum Stall", 0, "Mbok Sum", "0812-9999-1009", "Gg. Mawar", 0, None, 2, D0, dt.date(2026, 8, 14),
     {1: (1.6, 1.3), 3: (1.5, 1.3)}, "visit", "all"),
    ("Warkop Mang Ujang", "Mang Ujang Coffee Stall", 0, "Mang Ujang", "0812-1010-2010", "Perum Griya Asri", 0, None, 2, dt.date(2026, 9, 7), None,
     {1: (3.5, 1.05), 2: (2.5, 1.05), 3: (3.0, 1.05)}, "skip4", "all"),
]

# harga khusus: (mitra idx, produk idx, harga setor per pcs)
HK = [(1, 1, 2200), (7, 0, 8000)]


SKIP = {(3, dt.date(2026, 12, 15))}      # Kafe Kopi Senja terlewat 15 Des -> lewat jadwal di "hari ini"


def closed(kind, d):
    if dt.date(2026, 3, 18) <= d <= dt.date(2026, 3, 25): return True          # libur Lebaran
    if kind == "school":
        if d.weekday() >= 5: return True
        return (dt.date(2026, 3, 16) <= d <= dt.date(2026, 3, 28) or dt.date(2026, 6, 22) <= d <= dt.date(2026, 7, 11)
                or d >= dt.date(2026, 12, 19))
    if kind == "campus":
        if d.weekday() >= 5: return True
        return dt.date(2026, 7, 3) <= d <= dt.date(2026, 8, 23)
    if kind == "office":
        return d.weekday() >= 5
    return d.weekday() == 6 and False


def gen():
    """Simulasi titip jual 5 Jan - 17 Des 2026: kunjungan (baris per produk), setoran, biaya."""
    rnd_ = random.Random(1616)
    visits = []   # (date, mi, pi, sisa, basi, tarik, kirim)
    for mi, M in enumerate(MITRA):
        intv, start, stop, prods, kind = M[8], M[9], M[10], M[11], M[13]
        stock = {p: 0 for p in prods}
        last = None
        d = start
        while closed(kind, d): d += dt.timedelta(days=1)
        while d <= REF:
            final = stop is not None and d >= stop
            nxt = d + dt.timedelta(days=intv)
            while closed(kind, nxt): nxt += dt.timedelta(days=1)
            if (mi, d) in SKIP:
                d = nxt; continue
            for p, (lam, fac) in prods.items():
                umur = PRODUCTS[p][6]
                if last is None:
                    sold = 0; rem = 0; basi = 0
                else:
                    span = (d - last).days if umur > 3 else min((d - last).days, umur)
                    opend = sum(1 for k in range(span) if not closed(kind, last + dt.timedelta(days=k)))
                    dem = int(round(lam * opend * rnd_.uniform(0.7, 1.3)))
                    sold = min(stock[p], dem); rem = stock[p] - sold
                    if umur <= 3:
                        basi = rem if (d - last).days >= umur else 0
                    else:
                        basi = 1 if (rem > 0 and rnd_.random() < 0.06) else 0
                tarik = 0; kirim = 0
                if final:
                    tarik = rem - basi
                else:
                    cover = sum(1 for k in range((nxt - d).days) if not closed(kind, d + dt.timedelta(days=k)))
                    if umur <= 3 and (nxt - d).days > intv + 2:
                        cover = 0                                   # libur panjang: tidak kirim barang basah
                    par = int(round(lam * max(cover, 0) * fac))
                    if umur > 3: par = max(par, int(round(lam * intv * fac)))
                    kirim = max(0, par - (rem - basi))
                visits.append((d, mi, p, rem if last is not None else None, basi, tarik, kirim))
                stock[p] = rem - basi - tarik + kirim
            if final: break
            last = d
            d = nxt
    visits.sort(key=lambda v: (v[0], v[1], v[2]))
    return visits


def _skema(m):
    return m["skema"] if m.get("skema") in (0, 1) else 0


def price_of(S, mi, pi):
    m = S["mitra"][mi]; p = S["produk"][pi]
    hk = S["hk"].get((m["nama"], p["nama"]))
    if hk is not None: return hk
    if _skema(m) == 1:
        return (p.get("jual") or 0) * (1 - (m.get("komisi") or 0))
    return p.get("titip") or 0


def index_maps(S):
    mi_of, pi_of = {}, {}
    for i, m in enumerate(S["mitra"]):
        if m["nama"] and m["nama"] not in mi_of: mi_of[m["nama"]] = i
    for i, p in enumerate(S["produk"]):
        if p["nama"] and p["nama"] not in pi_of: pi_of[p["nama"]] = i
    return mi_of, pi_of


def model_rows(S):
    """Hitung kolom otomatis Kunjungan baris per baris (seperti rumus)."""
    mi_of, pi_of = index_maps(S)
    cnt, last_stok, last_date = {}, {}, {}
    out = []
    for v in S["visits"]:
        d, mn, pn, sisa, basi, tarik, kirim = v
        if not mn or not pn:
            out.append(None); continue
        key = (mn, pn)
        cnt[key] = cnt.get(key, 0) + 1
        J = 0 if cnt[key] == 1 else last_stok[key]
        prevd = None if cnt[key] == 1 else last_date[key]
        se = J if sisa is None else sisa
        K = max(0, J - se)
        mi, pi = mi_of.get(mn), pi_of.get(pn)
        if mi is None or pi is None:
            Lp = None; M = None
        else:
            Lp = price_of(S, mi, pi); M = xround(K * Lp)
        N = max(0, se - (basi or 0) - (tarik or 0)) + (kirim or 0)
        hpp = (S["produk"][pi].get("hpp") or 0) if pi is not None else 0
        out.append(dict(d=d, m=mn, p=pn, mi=mi, pi=pi, J=J, K=K, L=Lp, M=M, N=N, se=se,
                        basi=basi or 0, tarik=tarik or 0, kirim=kirim or 0, prevd=prevd, hpp=hpp))
        last_stok[key] = N; last_date[key] = d
    return out


def model(S):
    R = {}
    rows = model_rows(S); R["rows"] = rows
    ref = S["ref"]
    mi_of, pi_of = index_maps(S)
    allr = [r for r in rows if r is not None]
    pair = {}
    for r in allr:
        if r["mi"] is not None and r["pi"] is not None: pair[(r["mi"], r["pi"])] = r
    mit = []
    for mi, m in enumerate(S["mitra"]):
        if not m["nama"]:
            mit.append(None); continue
        mr = [r for r in allr if r["m"] == m["nama"]]
        prs = [pi for pi in range(len(S["produk"])) if (mi_of.get(m["nama"]), pi) in pair and S["produk"][pi]["nama"]]
        own = mi_of.get(m["nama"])
        stok = sum(pair[(own, pi)]["N"] for pi in prs)
        nilai = sum(pair[(own, pi)]["N"] * price_of(S, own, pi) for pi in prs)
        due = sum((r["M"] or 0) for r in mr if r["d"] <= ref)
        paid = sum(a for (d, mn, a, c) in S["pays"] if mn == m["nama"] and d <= ref)
        owe = due - paid
        lastv = max((r["d"] for r in mr), default=None)
        lastpay = max((d for (d, mn, a, c) in S["pays"] if mn == m["nama"] and d <= ref), default=None)
        intv = m.get("intv") or S["intv_def"]
        umurs = [S["produk"][pi]["umur"] for pi in prs if pair[(own, pi)]["N"] > 0 and (S["produk"][pi].get("umur") or 0) > 0]
        step = min([intv] + umurs)
        if lastv is None: nxt = m.get("mulai") or ref
        else: nxt = lastv + dt.timedelta(days=step)
        st = m.get("status") if m.get("status") in (0, 1) else 0
        show = (st == 0) or stok > 0 or owe > 0.5
        mit.append(dict(stok=stok, nilai=nilai, due=due, paid=paid, owe=owe, lastv=lastv, lastpay=lastpay, next=nxt, step=step, show=show))
    R["mit"] = mit
    def agg(key, flt=lambda r: True):
        out = {}
        for r in allr:
            if not flt(r): continue
            k = key(r)
            o = out.setdefault(k, dict(kirim=0, laku=0, basi=0, tarik=0, nilai=0, hpp=0, rugi=0))
            o["kirim"] += r["kirim"]; o["laku"] += r["K"]; o["basi"] += r["basi"]; o["tarik"] += r["tarik"]
            o["nilai"] += (r["M"] or 0)
            if r["pi"] is not None: o["hpp"] += r["K"] * r["hpp"]; o["rugi"] += r["basi"] * r["hpp"]
        return out
    R["by_month"] = agg(lambda r: r["d"].year * 100 + r["d"].month)
    R["by_mitra_year"] = agg(lambda r: (r["m"], r["d"].year))
    R["by_prod_year"] = agg(lambda r: (r["p"], r["d"].year))
    pays_m, cost_m, cost_mit_y = {}, {}, {}
    for (d, mn, a, c) in S["pays"]:
        k = d.year * 100 + d.month; pays_m[k] = pays_m.get(k, 0) + a
    for (d, kat, mn, ket, a) in S["costs"]:
        k = d.year * 100 + d.month; cost_m[k] = cost_m.get(k, 0) + a
        if mn: cost_mit_y[(mn, d.year)] = cost_mit_y.get((mn, d.year), 0) + a
    R["pays_m"], R["cost_m"], R["cost_mit_y"] = pays_m, cost_m, cost_mit_y
    return R


def sample_inputs(lang):
    C = consts(lang); en = lang == "EN"
    produk = [dict(nama=(p[1] if en else p[0]), sat=C["SAT"][p[2]], hpp=p[3], titip=p[4], jual=p[5], umur=p[6]) for p in PRODUCTS]
    mitra = []
    for M in MITRA:
        mitra.append(dict(nama=(M[1] if en else M[0]), jenis=C["JENIS"][M[2]], pic=M[3], wa=M[4], area=M[5], skema=M[6], komisi=M[7],
                          intv=M[8], mulai=M[9], status=1 if M[10] else 0))
    hk = {(mitra[a]["nama"], produk[b]["nama"]): h for a, b, h in HK}
    vis = gen()
    visits = [(d, mitra[mi]["nama"], produk[pi]["nama"], sisa, basi or None, tarik or None, kirim or None) for (d, mi, pi, sisa, basi, tarik, kirim) in vis]
    S = dict(mitra=mitra, produk=produk, hk=hk, visits=visits, ref=REF, intv_def=7, batas=14, pays=[], costs=[])
    # setoran mengikuti pola bayar tiap mitra
    rows = model_rows(S)
    pays = []
    per_visit = {}
    for r in rows:
        per_visit.setdefault((r["mi"], r["d"]), 0)
        per_visit[(r["mi"], r["d"])] += r["M"]
    vis_by_m = {}
    for (mi, d), v in sorted(per_visit.items(), key=lambda x: (x[0][1], x[0][0])): vis_by_m.setdefault(mi, []).append((d, v))
    rnd_ = random.Random(77)
    for mi, M in enumerate(MITRA):
        mode = M[12]; lst = vis_by_m.get(mi, []); nm = mitra[mi]["nama"]
        if mode == "visit":
            for d, v in lst:
                if v > 0: pays.append((d, nm, v, 0))
        elif mode == "lag1":
            for k in range(1, len(lst)):
                if lst[k - 1][1] > 0: pays.append((lst[k][0], nm, lst[k - 1][1], 2))
        elif mode == "skip4":
            carry = 0
            for k, (d, v) in enumerate(lst):
                carry += v
                if k % 4 == 3: continue
                if carry > 0: pays.append((d, nm, carry, 0)); carry = 0
        elif mode == "partial":
            owed = 0
            for d, v in lst:
                owed += v
                pay = int(owed * rnd_.uniform(0.55, 0.85) / 1000) * 1000
                if pay > 0: pays.append((d, nm, pay, 0)); owed -= pay
        elif mode in ("monthly5", "monthly10"):
            day = 5 if mode == "monthly5" else 10
            mon = {}
            for d, v in lst: mon[d.year * 100 + d.month] = mon.get(d.year * 100 + d.month, 0) + v
            for k, v in sorted(mon.items()):
                y, m_ = divmod(k, 100); y2, m2 = (y + 1, 1) if m_ == 12 else (y, m_ + 1)
                pd_ = dt.date(y2, m2, day)
                if pd_ <= REF and v > 0: pays.append((pd_, nm, v, 1))
    pays.sort(key=lambda x: (x[0], x[1]))
    S["pays"] = pays
    # biaya
    costs = []
    d = D0
    while d <= REF:
        costs.append((d, 0, None, "Bensin minggu ini" if not en else "Fuel this week", 60000 + 5000 * rnd_.randint(0, 6)))
        d += dt.timedelta(days=7)
    for k in range(12):
        dd = dt.date(2026, k + 1, 1) + dt.timedelta(days=1)
        if dd > REF: break
        costs.append((dd, 2, None, "Plastik, mika, stiker" if not en else "Bags, boxes, stickers", 120000 + 10000 * rnd_.randint(0, 6)))
        costs.append((dt.date(2026, k + 1, 25) if dt.date(2026, k + 1, 25) <= REF else REF, 1, None, "Parkir sebulan" if not en else "Parking this month", 40000 + 5000 * rnd_.randint(0, 4)))
    costs.append((dt.date(2026, 9, 7), 3, mitra[9]["nama"], "Rak kecil untuk display" if not en else "Small display rack", 150000))
    costs.append((dt.date(2026, 4, 14), 3, mitra[1]["nama"], "Toples kaca 3 buah" if not en else "3 glass jars", 90000))
    costs.sort(key=lambda x: x[0])
    S["costs"] = [(d, C["KAT"][c], mn, ket, a) for (d, c, mn, ket, a) in costs]
    S["costs_raw"] = costs
    return S


if __name__ == "__main__":
    S = sample_inputs("ID")
    R = model(S)
    print("visit rows", len(S["visits"]), "pays", len(S["pays"]), "costs", len(S["costs"]))
    for i, m in enumerate(S["mitra"]):
        x = R["mit"][i]
        print(f'{m["nama"][:24]:24s} last {x["lastv"]} next {x["next"]} stok {x["stok"]:4d} nilai {x["nilai"]:9.0f} owe {x["owe"]:9.0f} lastpay {x["lastpay"]}')
    for k in sorted(R["by_month"]):
        o = R["by_month"][k]
        laba = o["nilai"] - o["hpp"] - o["rugi"] - R["cost_m"].get(k, 0)
        print(k, o["kirim"], o["laku"], o["basi"], int(o["nilai"]), int(R["pays_m"].get(k, 0)), "laba", int(laba))
    for (mn, y), o in sorted(R["by_mitra_year"].items()):
        laba = o["nilai"] - o["hpp"] - o["rugi"] - R["cost_mit_y"].get((mn, y), 0)
        tl = o["laku"] / max(1, o["laku"] + o["basi"] + o["tarik"])
        print(mn[:22], o["laku"], o["basi"], int(o["nilai"]), "laba", int(laba), f"{tl:.1%}")
