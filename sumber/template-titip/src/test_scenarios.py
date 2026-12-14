"""Uji skenario pembeli acak: isi template seperti pembeli sungguhan (termasuk salah ketik), recalc LibreOffice, cocokkan dengan model Python.
usage: test_scenarios.py [nomor...]"""
import sys, os, random, datetime as dt, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
import sample_data as SD
import build_titip as B
import check as CK

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TMP = os.path.join(ROOT, "tmp", "scen"); os.makedirs(TMP, exist_ok=True)


def scenario(seed, n_mit, n_prd, n_vis, d0, days, lang="ID", messy=True):
    r = random.Random(seed)
    C = SD.consts(lang)
    ref = d0 + dt.timedelta(days=days)
    produk = []
    for j in range(n_prd):
        hpp = r.choice([800, 1500, 2600, 4000, 6500, 9000, 15000])
        titip = hpp + r.choice([300, 700, 1200, 2500, 4000])
        jual = titip + r.choice([0, 500, 1000, 2500, 3000])
        umur = r.choice([1, 2, 2, 3, 3, 4, 7, 14, 30, 60, 90, 180])
        p = dict(nama=f"Produk {j + 1} s{seed}", sat=r.choice(C["SAT"]), hpp=hpp, titip=titip, jual=jual, umur=umur)
        if messy and r.random() < 0.05: p["umur"] = None           # lupa isi umur
        if messy and r.random() < 0.04: p["jual"] = None           # lupa harga jual
        produk.append(p)
    mitra = []
    for i in range(n_mit):
        sk = r.choice([0, 0, 1])
        m = dict(nama=f"Toko {i + 1} s{seed}", jenis=r.choice(C["JENIS"]), pic=r.choice(["Bu Ani", "Pak Joko", "", "Mbak Rina"]),
                 wa=r.choice(["0812-1234-5678", "+62 813 2222 3333", "", "0857.1111.2222"]), area=r.choice(["Pasar", "RT 05", ""]),
                 skema=sk, komisi=(r.choice([0.1, 0.15, 0.2, 0.25, 0.3]) if sk == 1 else None),
                 intv=r.choice([None, 1, 2, 3, 4, 7, 10, 14]), mulai=d0 + dt.timedelta(days=r.randint(-30, days // 2)),
                 status=r.choice([0, 0, 0, 0, 1]))
        if messy and r.random() < 0.05: m["skema"] = "Bagi hasil"   # teks di luar daftar -> dianggap Harga titip
        if messy and sk == 1 and r.random() < 0.1: m["komisi"] = None
        if messy and r.random() < 0.05: m["status"] = "Libur"       # teks di luar daftar -> dianggap Aktif
        if messy and r.random() < 0.08: m["mulai"] = None
        mitra.append(m)
    hk = {}
    for _ in range(max(2, n_mit // 3)):
        a, b = r.randrange(n_mit), r.randrange(n_prd)
        key = (mitra[a]["nama"], produk[b]["nama"])
        if key not in hk: hk[key] = r.choice([1000, 2500, 5000, 12000])
    # kunjungan: urut tanggal, tiap mitra punya 1-5 produk
    assign = {i: r.sample(range(n_prd), k=min(n_prd, r.randint(1, 5))) for i in range(n_mit)}
    visits = []
    stock = {}
    dd = d0
    while len(visits) < n_vis:
        i = r.randrange(n_mit)
        for j in assign[i]:
            key = (i, j)
            prev = stock.get(key, 0)
            first = key not in stock
            sisa = None if first else r.randint(0, prev)
            if messy and not first and r.random() < 0.03: sisa = None              # lupa hitung sisa
            if messy and not first and r.random() < 0.02: sisa = prev + r.randint(1, 4)   # salah hitung (lebih)
            se = prev if sisa is None else sisa
            basi = r.choice([0, 0, 0, 1, 2]) if se > 0 else 0
            tarik = r.choice([0, 0, 0, 0, 1]) if se > basi else 0
            if messy and r.random() < 0.02: tarik = se + 3                          # tarik lebih dari sisa
            kirim = r.choice([0, 3, 5, 10, 12, 20])
            mn, pn = mitra[i]["nama"], produk[j]["nama"]
            if messy and r.random() < 0.01: mn = "Toko Salah Ketik"
            if messy and r.random() < 0.01: pn = "Produk Hilang"
            d_ = dd if not (messy and r.random() < 0.01) else dd - dt.timedelta(days=r.randint(1, 9))   # tanggal mundur
            visits.append((d_, mn, pn, sisa, basi or None, tarik or None, kirim or None))
            if mn == mitra[i]["nama"] and pn == produk[j]["nama"]:
                stock[key] = max(0, se - basi - tarik) + kirim
            if len(visits) >= n_vis: break
        if r.random() < 0.35: dd += dt.timedelta(days=1)
    pays = []
    for _ in range(max(10, n_vis // 4)):
        d_ = d0 + dt.timedelta(days=r.randint(0, days + 5))
        mn = r.choice(mitra)["nama"] if r.random() > 0.01 else "Toko Salah Ketik"
        pays.append((d_, mn, r.choice([5000, 12500, 25000, 47500, 100000, 250000]), r.randrange(len(C["BAYAR"]))))
    pays.sort(key=lambda x: x[0])
    costs = []
    for _ in range(max(5, n_vis // 40)):
        d_ = d0 + dt.timedelta(days=r.randint(0, days))
        costs.append((d_, r.choice(C["KAT"]), r.choice([None, None, r.choice(mitra)["nama"]]), "uji", r.choice([10000, 25000, 60000, 150000])))
    costs.sort(key=lambda x: x[0])
    return dict(mitra=mitra, produk=produk, hk=hk, visits=visits, pays=pays, costs=costs, ref=ref, intv_def=r.choice([3, 5, 7]), batas=14)


SCEN = {
    1: dict(seed=101, n_mit=8, n_prd=5, n_vis=700, d0=dt.date(2026, 3, 1), days=120),
    2: dict(seed=202, n_mit=25, n_prd=12, n_vis=2500, d0=dt.date(2026, 1, 1), days=300),
    3: dict(seed=303, n_mit=12, n_prd=8, n_vis=1500, d0=dt.date(2027, 2, 10), days=200, lang="EN"),
    4: dict(seed=404, n_mit=60, n_prd=30, n_vis=SD.N_VIS, d0=dt.date(2026, 1, 1), days=400),
}


def run(k):
    cfg = dict(SCEN[k]); lang = cfg.get("lang", "ID")
    S = scenario(**cfg)
    variant = "blank_en" if lang == "EN" else "kosong_id"
    f = os.path.join(TMP, f"scen{k}.xlsx")
    B.build(variant, f, S_in=S)
    subprocess.run(["bash", os.path.join(ROOT, "recalc.sh"), f, os.path.join(TMP, "rc")], check=True)
    wb = openpyxl.load_workbook(os.path.join(TMP, "rc", f"scen{k}.xlsx"), data_only=True)
    n = CK.errors(wb)
    bad, R = CK.compare(wb, S, verbose=True)
    warn = sum(1 for row in wb[B.SKJ].iter_rows(min_row=B.V0, max_row=B.V0 + len(S["visits"]) - 1, min_col=15, max_col=15)
               if isinstance(row[0].value, str) and row[0].value.startswith("⚠"))
    print(f"SCENARIO {k}: rows {len(S['visits'])} mitra {len(S['mitra'])} produk {len(S['produk'])} -> errors {n}, mismatches {bad}, baris bertanda cek {warn}")
    return n + bad


if __name__ == "__main__":
    ks = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]
    tot = 0
    for k in ks: tot += run(k)
    print("ALL SCENARIOS TOTAL PROBLEMS:", tot)
