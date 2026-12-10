"""Build Readyku #14 Absen & Gajian Karyawan UMKM (no macros, Excel 2016+, bilingual)."""
import sys, os, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.formatting.rule import FormulaRule, DataBarRule
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.drawing.image import Image as XLImage
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as CL
from kamus import K
import sample_data as SD

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# ---------- theme: indigo + amber envelope, Readyku navy/teal ----------
PRI, PRI2, ACC, NAVY, TEAL, GOLD = "283593", "5C6BC0", "E8862A", "12263A", "0E7C6E", "F5A524"
CREAM, CREAM2, LILAC, GREY, LINE, MUTED = "F6F7FC", "E4E8F8", "EEF0FA", "F1F2F6", "D9DCEA", "5F6478"
RED_L, AMB_L, GRN_L, BLU_L = "FDE2E1", "FFF1D6", "DDF3E8", "E3EEFF"
RED, AMB, GRN, BLU = "B42318", "9A5B00", "146C43", "1D4ED8"
FONT = "Arial"

N_EMP, N_DAYS, N_PER, N_LOG, N_CODE, N_MON = SD.N_EMP, SD.N_DAYS, SD.N_PER, 500, 10, 13
A0 = 7; A1 = A0 + N_DAYS - 1                  # grid rows (Absen, Lembur)
G0COL = 4; G1COL = G0COL + N_EMP - 1          # grid cols D..AG
E0 = 6; E1 = E0 + N_EMP - 1                   # Karyawan rows
KB0 = 6; KB1 = KB0 + N_LOG - 1                # Kasbon rows
PT0 = 5; PT1 = PT0 + N_PER - 1                # period table rows (Hitung)
L0 = 70; L1 = L0 + N_PER * N_EMP - 1          # ledger rows
KD0 = 20; KD1 = KD0 + N_CODE - 1              # code table (Settings)
OM0 = 35; OM1 = OM0 + N_MON - 1               # omzet table
JB0, JB1 = 35, 54                              # jabatan list
BY0, BY1 = 35, 38                              # cara bayar list
DN0, DN1 = 35, 42                              # pecahan list

SH = "Home"; SDB = "Dashboard"; SKY = "Karyawan | Staff"; SAB = "Absen | Attendance"; SLB = "Lembur | Overtime"
SKB = "Kasbon & Bonus | Advances"; SGJ = "Gajian | Payday"; SSL = "Slip | Payslip"; STT = "Tanda Terima | Receipt"
STH = "THR"; SRK = "Rekap | Summary"; SS = "Pengaturan | Settings"; SKM = "Kamus"; SHT = "Hitung"

def q(name): return f"'{name}'"
def lab(key):
    assert key in K, key
    return f'VLOOKUP("{key}",KAMUS,LANG_COL,FALSE)'
def L(key): return "=" + lab(key)
def MON(x): return f'VLOOKUP("m"&MONTH({x}),KAMUS,LANG_COL,FALSE)'
def DTXT(x): return f'DAY({x})&" "&{MON(x)}&" "&YEAR({x})'
def RP(x): return f'CUR&FIXED({x},0)'


def ENC(x):
    """URL-encode tanpa ENCODEURL (tidak ada di Excel Mac & Excel untuk web): SUBSTITUTE berantai untuk karakter yang muncul di pesan."""
    for a, b in [(" · ", " "), ("–", "-"), ("%", "%25"), ("&", "%26"), ("#", "%23"), ("+", "%2B"), ("?", "%3F"), (" ", "%20"), ("·", "%C2%B7"), ("–", "%E2%80%93"), ("—", "%E2%80%94"), ('""', "%22")]:
        x = f'SUBSTITUTE({x},"{a}","{b}")'
    return f'SUBSTITUTE({x},CHAR(10),"%0A")'

def fill(c): return PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
inp_side = Side(style="thin", color="9FA8DA")
INBOX = Border(left=inp_side, right=inp_side, top=inp_side, bottom=inp_side)
med = Side(style="medium", color=GOLD)
MEDBOX = Border(left=med, right=med, top=med, bottom=med)
def F(size=10, bold=False, color="1F2933", italic=False): return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)
UNLOCK = Protection(locked=False)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFTC = Alignment(horizontal="left", vertical="center", wrap_text=False)
LEFTW = Alignment(horizontal="left", vertical="center", wrap_text=True)
RIGHTC = Alignment(horizontal="right", vertical="center")
TOPW = Alignment(horizontal="left", vertical="top", wrap_text=True)

def setw(ws, widths):
    for col, w in widths.items(): ws.column_dimensions[col].width = w
def link(cell, sheet, ref="A1"): cell.hyperlink = Hyperlink(ref=cell.coordinate, location=f"{q(sheet)}!{ref}")

def band(ws, title_key, desc_key, last_col, menu=True):
    for r in (1, 2):
        ws.row_dimensions[r].height = 22
        for c in range(1, last_col + 1): ws.cell(r, c).fill = fill(PRI)
    ws.row_dimensions[3].height = 32
    ws.merge_cells(start_row=1, start_column=2, end_row=2, end_column=last_col - 2)
    c = ws.cell(1, 2, L(title_key)); c.font = F(18, True, "FFFFFF"); c.alignment = LEFTC
    if menu:
        ws.merge_cells(start_row=1, start_column=last_col - 1, end_row=2, end_column=last_col)
        m = ws.cell(1, last_col - 1, L("back")); m.font = F(11, True, NAVY); m.alignment = CENTER
        for rr in (1, 2):
            for cc in (last_col - 1, last_col): ws.cell(rr, cc).fill = fill(GOLD)
        link(m, SH)
    ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=last_col)
    d = ws.cell(3, 2, f'={lab(desc_key)}&"   ·   "&{lab("legend")}')
    d.font = F(9, False, MUTED, True); d.alignment = LEFTW
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 2

def header_row(ws, row, cols, keys, height=34, color=PRI):
    ws.row_dimensions[row].height = height
    for col, key in zip(cols, keys):
        c = ws[f"{col}{row}"]
        c.value = key if (isinstance(key, str) and key.startswith("=")) else L(key)
        c.font = F(9, True, "FFFFFF"); c.fill = fill(color); c.alignment = CENTER; c.border = BOX

def style_range(ws, cols, r0, r1, kind, numfmt=None, align=None):
    for col in cols:
        for r in range(r0, r1 + 1):
            c = ws[f"{col}{r}"]
            c.border = BOX if kind == "calc" else INBOX
            c.font = F(10)
            if kind == "calc": c.fill = fill(GREY)
            else: c.protection = UNLOCK
            if numfmt: c.number_format = numfmt
            if align: c.alignment = align

def group_label(ws, rng, key, auto=False):
    ws.merge_cells(rng)
    c = ws[rng.split(":")[0]]
    c.value = key if key.startswith("=") else L(key)
    c.font = F(9, True, PRI if auto else ACC); c.alignment = CENTER; c.fill = fill(LILAC if auto else "FFF3E6")

def protect(ws, allow_filter=False):
    p = ws.protection
    p.sheet = True; p.formatColumns = False; p.formatRows = False
    p.selectLockedCells = False; p.selectUnlockedCells = False
    if allow_filter: p.autoFilter = False

def add_dv(ws, sqref, formula, prompt_id, prompt_en, kind="list", allow_blank=True, op=None, f2=None, err=True):
    dv = DataValidation(type=kind, formula1=formula, formula2=f2, operator=op, allow_blank=allow_blank, showDropDown=False)
    dv.promptTitle = "Readyku"; dv.prompt = f"{prompt_id} / {prompt_en}"[:255]; dv.showInputMessage = True
    dv.errorTitle = "Readyku"
    dv.error = "Isian tidak valid. Pilih dari daftar atau periksa angka. / Invalid entry. Choose from the list or check the number."
    dv.showErrorMessage = err; dv.errorStyle = "stop" if err else "information"
    ws.add_data_validation(dv)
    for part in sqref.split(): dv.add(part)
    return dv

def chk(conds, ok="✓"):
    out = f'"{ok}"'
    for cond, val in reversed(conds):
        msg = val if val.startswith("=") else lab(val)
        if val.startswith("="): msg = val[1:]
        out = f'IF({cond},"⚠ "&{msg},{out})'
    return out

def cf_check(ws, rng, first):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT(${first},1)="⚠"'], fill=fill(AMB_L), font=Font(color=AMB, bold=True)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'${first}="✓"'], font=Font(color=GRN, bold=True)))


def build(variant, out_path):
    lang = "EN" if variant in ("sample_en", "blank_en") else "ID"
    sample = variant in ("contoh_id", "sample_en")
    en = lang == "EN"; li = 1 if en else 0
    C = SD.consts(lang)
    YES, NO = C["YES"], C["NO"]
    HARIAN, TETAP, BORONGAN = C["HARIAN"], C["TETAP"], C["BORONGAN"]
    AKTIF, KELUAR = C["AKTIF"], C["KELUAR"]
    JEN, BAY, CYCL, MEAS = C["JENIS"], C["BAYAR"], C["CYC"], C["MEAS"]
    money = "#,##0"
    mfmt = '#,##0;-#,##0;"–"'
    pct = "0.0%"
    datefmt = "dd mmm yyyy"
    qtyf = '#,##0.##;-#,##0.##;"–"'
    if sample:
        att, lmb = SD.attendance()
        MN = ["Jan", "Feb", "Mar", "Apr", "May" if en else "Mei", "Jun", "Jul", "Aug" if en else "Agu", "Sep", "Oct" if en else "Okt", "Nov", "Dec" if en else "Des"]
        P50LBL = f"P50 · 13 {MN[11]} – 19 {MN[11]} 2026"

    wb = Workbook()
    wsH = wb.active; wsH.title = SH
    names = [SDB, SKY, SAB, SLB, SKB, SGJ, SSL, STT, STH, SRK, SS, SKM, SHT]
    ws_ = {n: wb.create_sheet(n) for n in names}
    wsD, wsK, wsA, wsL, wsB, wsG, wsSl, wsT, wsTh, wsR, wsS, wsKM, wsHT = (ws_[n] for n in names)
    tabs = {wsH: GOLD, wsD: PRI, wsK: ACC, wsA: ACC, wsL: ACC, wsB: ACC, wsG: TEAL, wsSl: TEAL, wsT: TEAL, wsTh: PRI2, wsR: PRI2, wsS: NAVY}
    for w, c in tabs.items(): w.sheet_properties.tabColor = c

    def name(n, ref): wb.defined_names[n] = DefinedName(n, attr_text=ref)
    def rng(sheet, col, r0, r1): return f"{q(sheet)}!${col}${r0}:${col}${r1}"
    def cell(sheet, a):
        col = "".join(ch for ch in a if ch.isalpha()); row = "".join(ch for ch in a if ch.isdigit())
        return f"{q(sheet)}!${col}${row}"

    # ---------------- Kamus ----------------
    wsKM["A1"], wsKM["B1"], wsKM["C1"] = "key", "ID", "EN"
    for i, (k, (vid, ven)) in enumerate(K.items(), start=2):
        wsKM.cell(i, 1, k); wsKM.cell(i, 2, vid); wsKM.cell(i, 3, ven)
    name("KAMUS", f"{SKM}!$A$2:$C${len(K) + 1}")
    wsKM.sheet_state = "hidden"; protect(wsKM)

    # ---------------- global names ----------------
    gc = lambda c: CL(c)
    name("AB_GRID", f"{q(SAB)}!${gc(G0COL)}${A0}:${gc(G1COL)}${A1}")
    name("LB_GRID", f"{q(SLB)}!${gc(G0COL)}${A0}:${gc(G1COL)}${A1}")
    for n, col in [("EMP_KODE", "B"), ("EMP_NAMA", "C"), ("EMP_JAB", "D"), ("EMP_WA", "E"), ("EMP_IN", "F"), ("EMP_STAT", "G"),
                   ("EMP_OUT", "H"), ("EMP_SK", "I"), ("EMP_UPAH", "J"), ("EMP_MAKAN", "K"), ("EMP_TUNJ", "L"), ("EMP_LEMBUR", "M"),
                   ("EMP_UPAHB", "N"), ("EMP_MULAI", "O"), ("EMP_BAYAR", "P"), ("EMP_REK", "Q"), ("EMP_RATE", "S"), ("EMP_WA62", "V")]:
        name(n, rng(SKY, col, E0, E1))
    for n, col in [("KB_TGL", "B"), ("KB_NAMA", "C"), ("KB_JML", "E"), ("KB_CIC", "F"), ("KB_EMP", "U"), ("KB_JEN", "V"),
                   ("KB_PER", "W"), ("KB_KEY", "X"), ("KB_MKEY", "Y")]:
        name(n, rng(SKB, col, KB0, KB1))
    for n, col in [("KODE_LIST", "B"), ("KD_KEY", "P"), ("KD_F", "Q"), ("KD_MK", "R"), ("KD_HD", "S"), ("KD_DED", "T"), ("KD_RP", "U"),
                   ("KD_HK", "V"), ("KD_MEAN", "W")]:
        name(n, rng(SS, col, KD0, KD1))
    name("CODE_T", cell(SS, f"P{KD0 + 1}")); name("CODE_A", cell(SS, f"P{KD0 + 6}"))
    name("JAB_LIST", rng(SS, "F", JB0, JB1)); name("BAYAR_LIST", rng(SS, "H", BY0, BY1)); name("DEN_LIST", rng(SS, "J", DN0, DN1))
    name("OMZ_KEY", rng(SS, "P", OM0, OM1)); name("OMZ_VAL", rng(SS, "C", OM0, OM1))
    for n, col in [("PER_P", "A"), ("PER_START", "B"), ("PER_END", "C"), ("PER_VALID", "D"), ("PER_LABEL", "E"), ("PER_MKEY", "F")]:
        name(n, rng(SHT, col, PT0, PT1))
    LCOLS = dict(p="A", e="B", nama="C", act="D", sk="E", rate="F", rs="G", re="H", empd="I", perd="J", paid="K", meal="L",
                 hadir="M", ded="N", potrp="O", blank="P", qty="Q", pokok="R", makan="S", lembur="T", tunj="U", bonus="V",
                 kotor="W", potk="X", potl="Y", net0="Z", kb="AA", by="AB", sisa0="AC", out="AD", cic="AE", pk="AF", sisa="AG",
                 bersih="AH", dib="AI", bulat="AJ", mkey="AK", telat="AL", alpa="AM", work="AN", lkey="AO", ljam="AP", lpcs="AQ")
    for k, col in LCOLS.items():
        name("HT_" + k.upper(), rng(SHT, col, L0, L1))

    # ======================= SETTINGS =======================
    ws = wsS
    LASTS = 14
    band(ws, "set_title", "set_desc", LASTS)
    setw(ws, {"B": 34, "C": 16, "D": 16, "E": 12, "F": 20, "G": 10, "H": 16, "I": 10, "J": 14, "K": 4, "L": 12, "M": 12, "N": 12})
    ws.merge_cells("B5:H5"); ws["B5"] = L("set_sec1"); ws["B5"].font = F(11, True, ACC)
    prof = [("set_addr", "h_addr", "Jl. Kenanga No. 12, Sleman" if sample else None, "@"),
            ("set_wa", "h_wa", "0812-3456-7800" if sample else None, "@"),
            ("set_cur", "h_cur", "Rp", "@"),
            ("set_cycle", "h_cycle", CYCL[0], "@"),
            ("set_start", "h_start", SD.D0 if sample else dt.date(2027, 1, 3), datefmt),
            ("set_hk", "h_hk", 6, "0"),
            ("set_round", "h_round", 1000, "#,##0"),
            ("set_ref", "h_ref", SD.REF if sample else None, datefmt),
            ("set_leb", "h_leb", SD.LEBARAN, datefmt),
            ("set_ratio", "h_ratio", 30, '0"%"')]
    for i, (lk, hk, val, fmt) in enumerate(prof):
        r = 6 + i
        ws.row_dimensions[r].height = 24
        a = ws.cell(r, 2, L(lk)); a.font = F(10, True); a.alignment = LEFTC; a.fill = fill(CREAM); a.border = BOX
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        b = ws.cell(r, 3, val); b.font = F(11, True, NAVY); b.border = INBOX; b.protection = UNLOCK; b.number_format = fmt; b.alignment = LEFTC
        ws.cell(r, 4).border = INBOX; ws.cell(r, 4).protection = UNLOCK
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=LASTS)
        h = ws.cell(r, 5, L(hk)); h.font = F(9, False, MUTED, True); h.alignment = LEFTW
    add_dv(ws, "C9", '"' + ",".join(CYCL) + '"', "Siklus gajian toko", "Pay cycle")
    add_dv(ws, "C10 C13 C14", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, "C11", "1", "Hari kerja dalam satu periode gajian (1–31)", "Working days in one pay period (1–31)", kind="whole", op="between", f2="31")
    add_dv(ws, "C12", '"0,100,500,1000"', "Pembulatan gaji dibayar. 0 = tidak dibulatkan", "Round take-home pay. 0 = no rounding")
    add_dv(ws, "C15", "0", "Persen 0–100", "Percent 0–100", kind="decimal", op="between", f2="100")

    # code table
    ws.merge_cells(f"B{KD0 - 3}:N{KD0 - 3}"); ws[f"B{KD0 - 3}"] = L("set_sec2"); ws[f"B{KD0 - 3}"].font = F(11, True, ACC)
    ws.merge_cells(f"B{KD0 - 2}:N{KD0 - 2}"); ws[f"B{KD0 - 2}"] = L("set_kd_hint"); ws[f"B{KD0 - 2}"].font = F(9, False, MUTED, True)
    ws[f"B{KD0 - 2}"].alignment = LEFTW; ws.row_dimensions[KD0 - 2].height = 42
    header_row(ws, KD0 - 1, list("BCDEFGHI"), ["c_kode", "c_arti_id", "c_arti_en", "c_faktor", "c_hk", "c_makan_ok", f'={lab("c_potrp")}&CHAR(10)&"("&CUR&")"',
                                               "c_hadir_ok"], height=44)
    style_range(ws, ["B"], KD0, KD1, "input", "@", CENTER)
    style_range(ws, ["C", "D"], KD0, KD1, "input", "@", LEFTC)
    style_range(ws, ["E"], KD0, KD1, "input", "0.##", CENTER)
    style_range(ws, ["F", "G", "I"], KD0, KD1, "input", "@", CENTER)
    style_range(ws, ["H"], KD0, KD1, "input", money, RIGHTC)
    for i, cd in enumerate(SD.CODES):
        r = KD0 + i
        ws[f"B{r}"] = cd[1] if en else cd[0]; ws[f"C{r}"] = cd[2]; ws[f"D{r}"] = cd[3]; ws[f"E{r}"] = cd[4]
        ws[f"F{r}"] = YES if cd[5] else NO; ws[f"G{r}"] = YES if cd[6] else NO; ws[f"H{r}"] = cd[7] if cd[7] else None
        ws[f"I{r}"] = YES if cd[8] else NO
        ws[f"B{r}"].font = F(12, True, PRI)
    for r in range(KD0, KD1 + 1):
        ws[f"P{r}"] = f'=IF(TRIM($B{r})="","§none{r}§",TRIM($B{r}))'
        ws[f"Q{r}"] = f'=IF($P{r}="§none{r}§",0,MAX(0,MIN(1,N($E{r}))))'
        ws[f"R{r}"] = f'=IF(AND($P{r}<>"§none{r}§",$G{r}="{YES}"),1,0)'
        ws[f"S{r}"] = f'=IF(AND($P{r}<>"§none{r}§",$I{r}="{YES}"),1,0)'
        ws[f"V{r}"] = f'=IF(AND($P{r}<>"§none{r}§",$F{r}<>"{NO}"),1,0)'
        ws[f"T{r}"] = f"=(1-Q{r})*V{r}"
        ws[f"U{r}"] = f'=IF($P{r}="§none{r}§",0,N($H{r}))'
        ws[f"W{r}"] = f'=IF($B{r}="","",IF(LANG_COL=3,IF($D{r}="",$C{r},$D{r}),IF($C{r}="",$D{r},$C{r})))'
    add_dv(ws, f"E{KD0}:E{KD1}", "0", "Faktor upah 0–1 (1 = dibayar penuh, 0,5 = setengah, 0 = tidak dibayar)", "Pay factor 0–1 (1 = full, 0.5 = half, 0 = unpaid)", kind="decimal", op="between", f2="1")
    add_dv(ws, f"F{KD0}:G{KD1} I{KD0}:I{KD1}", f'"{YES},{NO}"', "Ya / Tidak", "Yes / No")
    add_dv(ws, f"H{KD0}:H{KD1}", "0", "Potongan per kejadian (angka ≥ 0)", "Deduction per occurrence (≥ 0)", kind="decimal", op="greaterThanOrEqual")
    ws.conditional_formatting.add(f"B{KD0}:B{KD1}", FormulaRule(formula=[f'AND($B{KD0}<>"",COUNTIF($B${KD0}:$B${KD1},$B{KD0})>1)'], fill=fill(RED_L)))

    # omzet + lists
    ws.merge_cells(f"B{OM0 - 3}:D{OM0 - 3}"); ws[f"B{OM0 - 3}"] = L("set_sec3"); ws[f"B{OM0 - 3}"].font = F(11, True, ACC)
    ws.merge_cells(f"B{OM0 - 2}:D{OM0 - 2}"); ws[f"B{OM0 - 2}"] = L("set_om_hint"); ws[f"B{OM0 - 2}"].font = F(9, False, MUTED, True)
    ws[f"B{OM0 - 2}"].alignment = LEFTW; ws.row_dimensions[OM0 - 2].height = 44
    header_row(ws, OM0 - 1, ["B", "C"], ["c_bulan", f'={lab("c_omzet")}&" ("&CUR&")"'], height=28)
    style_range(ws, ["B"], OM0, OM1, "calc", None, LEFTC)
    style_range(ws, ["C"], OM0, OM1, "input", money, RIGHTC)
    for k in range(N_MON):
        r = OM0 + k
        ws[f"P{r}"] = f"=YEAR(DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k},1))*100+MONTH(DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k},1))"
        ws[f"B{r}"] = f'=VLOOKUP("M"&MOD(P{r},100),KAMUS,LANG_COL,FALSE)&" "&INT(P{r}/100)'
        if sample:
            key = (SD.D0.year * 100 + SD.D0.month) if k == 0 else None
            y, m = SD.D0.year + (SD.D0.month - 1 + k) // 12, (SD.D0.month - 1 + k) % 12 + 1
            v = SD.OMZET.get(y * 100 + m)
            if v: ws[f"C{r}"] = v
    add_dv(ws, f"C{OM0}:C{OM1}", "0", "Omzet bulan itu (opsional)", "Revenue that month (optional)", kind="decimal", op="greaterThanOrEqual")
    for col, k_, r0, r1, vals in [("F", "c_jab_list", JB0, JB1, [j[li] for j in SD.JAB]), ("H", "c_bayar_list", BY0, BY1, BAY),
                                   ("J", "c_den_list", DN0, DN1, SD.DENOM)]:
        ws.merge_cells(f"{col}{r0 - 3}:{col}{r0 - 2}") if False else None
        header_row(ws, r0 - 1, [col], [k_], height=28, color=PRI2)
        style_range(ws, [col], r0, r1, "input", "#,##0" if col == "J" else "@", RIGHTC if col == "J" else LEFTC)
        for i, v in enumerate(vals): ws[f"{col}{r0 + i}"] = v
    ws.merge_cells(f"F{JB0 - 3}:J{JB0 - 2}"); ws[f"F{JB0 - 3}"] = L("set_sec4"); ws[f"F{JB0 - 3}"].font = F(11, True, ACC)
    ws[f"F{JB0 - 3}"].alignment = TOPW

    # system values (hidden Y:Z)
    sysrows = [
        ("LANG_COL", '=IF(Home!$F$10="EN",3,2)'),
        ("CUR", '=IF($C$8="","",$C$8)'),
        ("BIZ", f'=IF(Home!$F$11="",{lab("biz_placeholder")},Home!$F$11)'),
        ("CYC", f'=IF($C$9="{CYCL[2]}",3,IF($C$9="{CYCL[1]}",2,1))'),
        ("TGLMULAI", "=IF(ISNUMBER($C$10),INT($C$10),DATE(2027,1,3))"),
        ("HK", "=IF(N($C$11)>0,$C$11,IF(CYC=3,26,IF(CYC=2,12,6)))"),
        ("RND", '=IFERROR(VALUE($C$12&""),0)'),
        ("REF_D", "=IF(ISNUMBER($C$13),INT($C$13),TODAY())"),
        ("LEB", "=IF(ISNUMBER($C$14),INT($C$14),DATE(2027,3,10))"),
        ("RATIO", "=IF(ISNUMBER($C$15),$C$15,30)/100"),
        ("CYCF", "=IF(CYC=3,1,IF(CYC=2,26/12,52/12))"),
        ("NPERV", f"=SUM({q(SHT)}!$D${PT0}:$D${PT1})"),
        ("CUR_P", "=MAX(1,MIN(NPERV,IFERROR(MATCH(REF_D,PER_START,1),1)))"),
        ("ADDR", '=$C$6&""'),
        ("OWNWA", '=$C$7&""'),
    ]
    ws["Y5"] = "SYSTEM"; ws["Y5"].font = F(8, True, MUTED)
    for i, (nm, f) in enumerate(sysrows):
        r = 6 + i
        ws[f"Y{r}"] = nm; ws[f"Z{r}"] = f
        ws[f"Y{r}"].font = F(8, False, MUTED); ws[f"Z{r}"].font = F(8, False, MUTED)
        name(nm, f"{q(SS)}!$Z${r}")
    for col in "OPQRSTUVWXYZ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "A5"
    protect(ws)

    # ======================= HITUNG (hidden calc) =======================
    ws = wsHT
    ws["A3"] = "PERIODS"; ws["A69"] = "LEDGER"
    for i, h in enumerate(["p", "start", "end", "valid", "label", "mkey"]): ws.cell(4, 1 + i, h)
    for k in range(N_PER):
        r = PT0 + k; p = k + 1
        ws[f"A{r}"] = p
        ws[f"B{r}"] = f"=IF(CYC=3,DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+A{r}-1,DAY(TGLMULAI)),TGLMULAI+(A{r}-1)*IF(CYC=2,14,7))"
        ws[f"C{r}"] = f"=IF(CYC=3,DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+A{r},DAY(TGLMULAI))-1,B{r}+IF(CYC=2,13,6))"
        ws[f"D{r}"] = f"=IF(C{r}<=TGLMULAI+{N_DAYS - 1},1,0)"
        ws[f"E{r}"] = (f'=IF(D{r}=0,"","P"&A{r}&" · "&DAY(B{r})&" "&{MON(f"B{r}")}&IF(YEAR(B{r})<>YEAR(C{r})," "&YEAR(B{r}),"")'
                       f'&" – "&DAY(C{r})&" "&{MON(f"C{r}")}&" "&YEAR(C{r}))')
        ws[f"F{r}"] = f"=YEAR(C{r})*100+MONTH(C{r})"
    for i, h in enumerate(LCOLS.keys()): ws.cell(L0 - 1, 1 + i, h)
    c = LCOLS
    for p in range(1, N_PER + 1):
        for e in range(1, N_EMP + 1):
            r = L0 + (p - 1) * N_EMP + (e - 1)
            g = lambda k: f"{c[k]}{r}"
            ps, pe = f"INDEX(PER_START,$A{r})", f"INDEX(PER_END,$A{r})"
            ein, eout = f"INDEX(EMP_IN,$B{r})", f"INDEX(EMP_OUT,$B{r})"
            RG = f"INDEX(AB_GRID,$G{r},$B{r}):INDEX(AB_GRID,$H{r},$B{r})"
            act = g("act")
            ws[f"A{r}"] = p; ws[f"B{r}"] = e
            ws[g("nama")] = f'=IF(INDEX(EMP_NAMA,$B{r})="","",INDEX(EMP_NAMA,$B{r}))'
            ws[g("act")] = (f'=IF(OR({g("nama")}="",INDEX(PER_VALID,$A{r})=0,{ps}>REF_D),0,IF(AND(N({ein})<={pe},OR(NOT(ISNUMBER({eout})),{eout}>={ps})),1,0))')
            ws[g("sk")] = f'=IF({act}=0,0,IF(INDEX(EMP_SK,$B{r})="{TETAP}",2,IF(INDEX(EMP_SK,$B{r})="{BORONGAN}",3,1)))'
            ws[g("rate")] = (f'=IF({act}=0,0,IF(AND(ISNUMBER(INDEX(EMP_MULAI,$B{r})),{pe}>=INDEX(EMP_MULAI,$B{r}),ISNUMBER(INDEX(EMP_UPAHB,$B{r}))),'
                             f'INDEX(EMP_UPAHB,$B{r}),N(INDEX(EMP_UPAH,$B{r}))))')
            ws[g("rs")] = f"=IF({act}=0,1,{ps}-TGLMULAI+1)"
            ws[g("re")] = f"=IF({act}=0,1,{pe}-TGLMULAI+1)"
            ws[g("empd")] = f"=IF({act}=0,0,MIN({pe},IF(ISNUMBER({eout}),{eout},{pe}))-MAX({ps},N({ein}))+1)"
            ws[g("perd")] = f"={pe}-{ps}+1"
            for k_, nm in (("paid", "KD_F"), ("meal", "KD_MK"), ("hadir", "KD_HD"), ("ded", "KD_DED"), ("potrp", "KD_RP"), ("work", "KD_HK")):
                ws[g(k_)] = f"=IF({act}=0,0,SUMPRODUCT(COUNTIF({RG},KD_KEY)*{nm}))"
            a_ = f"MAX({ps},N({ein}))"; b_ = f"MIN({pe},IF(ISNUMBER({eout}),{eout},{pe}),REF_D)"
            ws[g("blank")] = (f"=IF({act}=0,0,IF({b_}<{a_},0,COUNTBLANK(INDEX(AB_GRID,{a_}-TGLMULAI+1,$B{r}):INDEX(AB_GRID,{b_}-TGLMULAI+1,$B{r}))))")
            ws[g("qty")] = f"=IF({act}=0,0,SUM(INDEX(LB_GRID,$G{r},$B{r}):INDEX(LB_GRID,$H{r},$B{r})))"
            ws[g("pokok")] = (f'=IF({act}=0,0,IF({g("sk")}=1,{g("paid")}*{g("rate")},IF({g("sk")}=2,MAX(0,{g("rate")}*{g("empd")}/{g("perd")}-{g("ded")}*{g("rate")}/HK),'
                              f'{g("qty")}*{g("rate")})))')
            ws[g("makan")] = f"=IF({act}=0,0,{g('meal')}*N(INDEX(EMP_MAKAN,$B{r})))"
            ws[g("lembur")] = f"=IF(OR({act}=0,{g('sk')}=3),0,{g('qty')}*N(INDEX(EMP_LEMBUR,$B{r})))"
            ws[g("tunj")] = f"=IF({act}=0,0,N(INDEX(EMP_TUNJ,$B{r}))*{g('empd')}/{g('perd')})"
            sif = lambda j: f'IF({g("nama")}="",0,SUMIFS(KB_JML,KB_EMP,$B{r},KB_PER,$A{r},KB_JEN,{j}))'
            ws[g("bonus")] = "=" + sif(3)
            ws[g("kotor")] = f"={g('pokok')}+{g('makan')}+{g('lembur')}+{g('tunj')}+{g('bonus')}"
            ws[g("potk")] = f"=IF({act}=0,0,{g('potrp')})"
            ws[g("potl")] = "=" + sif(4)
            ws[g("net0")] = f"={g('kotor')}-{g('potk')}-{g('potl')}"
            ws[g("kb")] = "=" + sif(1)
            ws[g("by")] = "=" + sif(2)
            ws[g("sisa0")] = "=0" if p == 1 else f"={c['sisa']}{r - N_EMP}"
            ws[g("out")] = f"=MAX(0,{g('sisa0')}+{g('kb')}-{g('by')})"
            ws[g("lkey")] = f'=IF(OR({g("nama")}="",{g("out")}<=0),0,SUMPRODUCT(MAX((KB_EMP=$B{r})*(KB_JEN=1)*(KB_PER<=$A{r})*KB_KEY)))'
            ws[g("cic")] = f"=IF({g('lkey')}=0,0,N(INDEX(KB_CIC,MATCH({g('lkey')},KB_KEY,0))))"
            ws[g("pk")] = f"=IF(OR({g('out')}<=0,{g('net0')}<=0),0,MIN({g('out')},IF({g('cic')}>0,{g('cic')},{g('out')}),{g('net0')}))"
            ws[g("sisa")] = f"={g('out')}-{g('pk')}"
            ws[g("bersih")] = f"={g('net0')}-{g('pk')}"
            ws[g("dib")] = f"=IF({g('bersih')}<=0,0,IF(RND>0,ROUND({g('bersih')}/RND,0)*RND,ROUND({g('bersih')},0)))"
            ws[g("bulat")] = f"=IF({g('bersih')}<=0,0,{g('dib')}-{g('bersih')})"
            ws[g("mkey")] = f"=INDEX(PER_MKEY,$A{r})"
            ws[g("telat")] = f"=IF({act}=0,0,COUNTIF({RG},CODE_T))"
            ws[g("alpa")] = f"=IF({act}=0,0,COUNTIF({RG},CODE_A))"
            ws[g("ljam")] = f"=IF({g('sk')}=3,0,{g('qty')})"
            ws[g("lpcs")] = f"=IF({g('sk')}=3,{g('qty')},0)"
    # month table for chart: 12 months ending selected dashboard month (BJ:BM rows 5..16)
    for i, h in enumerate(["key", "label", "kotor", "dibayar", "omzet"]): ws.cell(4, 62 + i, h)
    for k in range(1, 13):
        r = 4 + k
        ws[f"BJ{r}"] = f"=YEAR(DATE(INT(SELKEY/100),MOD(SELKEY,100)-12+{k},1))*100+MONTH(DATE(INT(SELKEY/100),MOD(SELKEY,100)-12+{k},1))"
        ws[f"BK{r}"] = f'=VLOOKUP("m"&MOD(BJ{r},100),KAMUS,LANG_COL,FALSE)&" "&RIGHT(INT(BJ{r}/100),2)'
        ws[f"BL{r}"] = f"=SUMIFS(HT_KOTOR,HT_MKEY,BJ{r})"
        ws[f"BM{r}"] = f"=SUMIFS(HT_DIB,HT_MKEY,BJ{r})"
        ws[f"BN{r}"] = f"=SUMIFS(OMZ_VAL,OMZ_KEY,BJ{r})"
    ws["BL4"] = L("k_kotor"); ws["BM4"] = L("k_dib")
    # employee x month pokok matrix (AU..BG, 13 months from TGLMULAI) rows 5..34; keys row 3, month-end row 4
    for k in range(N_MON):
        col = CL(47 + k)
        ws[f"{col}3"] = f"=YEAR(DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k},1))*100+MONTH(DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k},1))"
        ws[f"{col}4"] = f"=DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k}+1,1)-1"
        for e in range(1, N_EMP + 1):
            ws[f"{col}{4 + e}"] = f"=SUMIFS(HT_POKOK,HT_E,{e},HT_MKEY,{col}$3)"
    name("MX_KEY", f"{SHT}!$AU$3:${CL(47 + N_MON - 1)}$3"); name("MX_END", f"{SHT}!$AU$4:${CL(47 + N_MON - 1)}$4")
    ws.sheet_state = "hidden"; protect(ws)

    # ======================= KARYAWAN =======================
    ws = wsK
    LASTK = 21
    band(ws, "emp_title", "emp_desc", LASTK)
    group_label(ws, "B4:R4", "grp_input"); group_label(ws, "S4:U4", "grp_auto", True)
    cu = lambda k: f'={lab(k)}&CHAR(10)&"("&CUR&")"'
    header_row(ws, 5, list("BCDEFGHIJKLMNOPQR"), ["c_kode_k", "c_nama", "c_jab", "c_wa", "c_masuk", "c_status", "c_keluar", "c_skema",
                                                   cu("c_upah"), cu("c_makan"), cu("c_tunj"), cu("c_lembur"), cu("c_upahb"), "c_mulai",
                                                   "c_bayar", "c_rek", "c_note"], height=58)
    header_row(ws, 5, list("STU"), [cu("c_upah_now"), "c_masa", "c_check"], height=58, color=PRI2)
    setw(ws, {"B": 7, "C": 20, "D": 15, "E": 15, "F": 12, "G": 9, "H": 12, "I": 11, "J": 11, "K": 10, "L": 10, "M": 10, "N": 10,
              "O": 12, "P": 12, "Q": 20, "R": 18, "S": 11, "T": 12, "U": 30})
    style_range(ws, list("BCDEGIPQR"), E0, E1, "input", "@", LEFTC)
    style_range(ws, list("FHO"), E0, E1, "input", datefmt, CENTER)
    style_range(ws, list("JKLMN"), E0, E1, "input", money, RIGHTC)
    style_range(ws, ["S"], E0, E1, "calc", mfmt, RIGHTC)
    style_range(ws, ["T"], E0, E1, "calc", None, CENTER)
    style_range(ws, ["U"], E0, E1, "calc", None, LEFTC)
    for r in range(E0, E1 + 1):
        ws.row_dimensions[r].height = 20
        ws[f"C{r}"].font = F(10, True, NAVY)
        e = f'$C{r}=""'
        ws[f"S{r}"] = f'=IF({e},"",IF(AND(ISNUMBER($O{r}),REF_D>=$O{r},ISNUMBER($N{r})),$N{r},N($J{r})))'
        ws[f"T{r}"] = (f'=IF(OR({e},NOT(ISNUMBER($F{r}))),"",IFERROR(DATEDIF($F{r},IF(ISNUMBER($H{r}),MIN($H{r},REF_D),REF_D),"y")&" "&{lab("u_th")}&" "'
                       f'&DATEDIF($F{r},IF(ISNUMBER($H{r}),MIN($H{r},REF_D),REF_D),"ym")&" "&{lab("u_bln")},"–"))')
        sw = f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($E{r}," ",""),"-",""),"+",""),".",""),"(","")'
        ws[f"V{r}"] = f'=IF($E{r}="","",IF(LEFT({sw},1)="0","62"&MID({sw},2,20),{sw}))'
        ws[f"U{r}"] = (f'=IF(AND({e},$B{r}="",$J{r}=""),"",' + chk([
            (e, "chk_k_nama"),
            (f'COUNTIF($C${E0}:$C${E1},$C{r})>1', "chk_k_dup"),
            (f'$I{r}=""', "chk_k_skema"),
            (f'NOT(ISNUMBER($J{r}))', "chk_k_upah"),
            (f'NOT(ISNUMBER($F{r}))', "chk_k_masuk"),
            (f'AND($G{r}="{KELUAR}",NOT(ISNUMBER($H{r})))', "chk_k_keluar"),
            (f'AND(ISNUMBER($H{r}),ISNUMBER($F{r}),$H{r}<$F{r})', "chk_k_tgl"),
            (f'AND(ISNUMBER($N{r}),NOT(ISNUMBER($O{r})))', "chk_k_mulai")]) + ")")
    ws.column_dimensions["V"].hidden = True
    if sample:
        for i, E in enumerate(SD.EMPS):
            r = E0 + i
            vals = [E[0], E[1], SD.JAB[E[2]][li], E[3], E[4], KELUAR if E[5] else AKTIF, E[5], [HARIAN, TETAP, BORONGAN][E[6] - 1],
                    E[7], E[8] or None, E[9] or None, E[10] or None, E[11], E[12], BAY[E[13]], E[14] or None, None]
            if E[0] == "K04": vals[16] = "Naik upah mulai Juli" if not en else "Raise from July"
            if E[0] == "K07": vals[16] = "Upah per antar" if not en else "Pay per delivery"
            for col, v in zip("BCDEFGHIJKLMNOPQR", vals): ws[f"{col}{r}"] = v
    add_dv(ws, f"D{E0}:D{E1}", "JAB_LIST", "Pilih atau ketik jabatan", "Pick or type a job title", err=False)
    add_dv(ws, f"F{E0}:F{E1} H{E0}:H{E1} O{E0}:O{E1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"G{E0}:G{E1}", f'"{AKTIF},{KELUAR}"', "Kosong = Aktif. Jangan hapus baris karyawan yang keluar", "Blank = Active. Do not delete staff who left")
    add_dv(ws, f"I{E0}:I{E1}", f'"{HARIAN},{TETAP},{BORONGAN}"', "Harian = per hari · Tetap = per gajian · Borongan = per pcs/antar", "Daily = per day · Fixed = per pay period · Piece rate = per piece")
    add_dv(ws, f"J{E0}:N{E1}", "0", "Angka ≥ 0", "Number ≥ 0", kind="decimal", op="greaterThanOrEqual")
    add_dv(ws, f"P{E0}:P{E1}", "BAYAR_LIST", "Cara bayar gaji", "Payment method", err=False)
    cf_check(ws, f"U{E0}:U{E1}", f"U{E0}")
    ws.conditional_formatting.add(f"B{E0}:U{E1}", FormulaRule(formula=[f'$G{E0}="{KELUAR}"'], font=Font(color="9AA0B4", italic=True)))
    ws.conditional_formatting.add(f"C{E0}:C{E1}", FormulaRule(formula=[f'AND($C{E0}<>"",COUNTIF($C${E0}:$C${E1},$C{E0})>1)'], fill=fill(RED_L)))
    ws.merge_cells(f"B{E1 + 2}:U{E1 + 3}"); ws[f"B{E1 + 2}"] = L("emp_note"); ws[f"B{E1 + 2}"].font = F(9, False, MUTED, True); ws[f"B{E1 + 2}"].alignment = LEFTW
    ws.freeze_panes = "D6"
    protect(ws)

    # ======================= ABSEN + LEMBUR grids =======================
    def grid(ws, title, desc, is_absen):
        LASTG = G1COL + 3
        band(ws, title, desc, LASTG)
        ws.column_dimensions["B"].width = 12; ws.column_dimensions["C"].width = 6
        for cc in range(G0COL, G1COL + 1): ws.column_dimensions[CL(cc)].width = 5.2 if is_absen else 5.6
        ws.column_dimensions[CL(G1COL + 1)].width = 7; ws.column_dimensions[CL(G1COL + 2)].width = 22
        ws.row_dimensions[4].height = 30
        ws.merge_cells(start_row=4, start_column=2, end_row=4, end_column=LASTG)
        if is_absen:
            parts = "&\"   ·   \"&".join([f'INDEX(KODE_LIST,{i})&" = "&INDEX(KD_MEAN,{i})' for i in range(1, 9)])
            ws["B4"] = f'={lab("ab_legend")}&"  "&{parts}'
        else:
            ws["B4"] = L("lb_legend")
        ws["B4"].font = F(9, True, PRI); ws["B4"].alignment = LEFTW; ws["B4"].fill = fill(LILAC)
        ws.row_dimensions[5].height = 16; ws.row_dimensions[6].height = 96
        for col, key in (("B", "c_tgl"), ("C", "c_hari")):
            ws.merge_cells(f"{col}5:{col}6"); x = ws[f"{col}5"]; x.value = L(key); x.font = F(9, True, "FFFFFF"); x.fill = fill(PRI); x.alignment = CENTER
            ws[f"{col}6"].fill = fill(PRI)
        for k in range(1, N_EMP + 1):
            col = CL(G0COL + k - 1)
            top = ws[f"{col}5"]
            if is_absen:
                top.value = f'=IF(INDEX(EMP_KODE,{k})="","",INDEX(EMP_KODE,{k}))'
            else:
                top.value = f'=IF(INDEX(EMP_NAMA,{k})="","",IF(INDEX(EMP_SK,{k})="{BORONGAN}","pcs",{lab("u_jam")}))'
            top.font = F(7, True, "FFFFFF"); top.fill = fill(PRI2); top.alignment = CENTER
            h = ws[f"{col}6"]; h.value = f'=IF(INDEX(EMP_NAMA,{k})="","—",INDEX(EMP_NAMA,{k}))'
            h.font = F(9, True, "FFFFFF"); h.fill = fill(PRI); h.border = BOX
            h.alignment = Alignment(horizontal="center", vertical="bottom", text_rotation=90, wrap_text=False)
        sc = CL(G1COL + 1); nc = CL(G1COL + 2); hc = CL(G1COL + 3)
        for col, key in ((sc, "c_hadir_n" if is_absen else "c_total"), (nc, "c_catatan")):
            ws.merge_cells(f"{col}5:{col}6"); x = ws[f"{col}5"]; x.value = L(key); x.font = F(9, True, "FFFFFF"); x.fill = fill(PRI2 if col == sc else PRI); x.alignment = CENTER
            ws[f"{col}6"].fill = fill(PRI2 if col == sc else PRI)
        g0, g1 = CL(G0COL), CL(G1COL)
        for r in range(A0, A1 + 1):
            b = ws[f"B{r}"]; b.value = f"=TGLMULAI+{r - A0}"; b.number_format = datefmt; b.font = F(9, True, NAVY); b.fill = fill(GREY); b.border = BOX; b.alignment = CENTER
            cday = ws[f"C{r}"]; cday.value = f'=VLOOKUP("d"&WEEKDAY(B{r},2),KAMUS,LANG_COL,FALSE)'; cday.font = F(9, False, MUTED); cday.fill = fill(GREY); cday.border = BOX; cday.alignment = CENTER
            for cc in range(G0COL, G1COL + 1):
                x = ws.cell(r, cc); x.border = INBOX; x.protection = UNLOCK; x.alignment = CENTER
                x.font = F(10, True, NAVY) if is_absen else F(9, False, NAVY)
                if not is_absen: x.number_format = qtyf
            s = ws[f"{sc}{r}"]; s.border = BOX; s.fill = fill(GREY); s.font = F(9, True, PRI); s.alignment = CENTER
            s.value = (f'=IF(COUNTA({g0}{r}:{g1}{r})=0,"",SUMPRODUCT(COUNTIF({g0}{r}:{g1}{r},KD_KEY)*KD_HD))' if is_absen
                       else f'=IF(SUM({g0}{r}:{g1}{r})=0,"",SUM({g0}{r}:{g1}{r}))')
            n = ws[f"{nc}{r}"]; n.border = INBOX; n.protection = UNLOCK; n.font = F(9); n.alignment = LEFTC
            ws[f"{hc}{r}"] = f"=IF(B{r}=REF_D,1,IF(WEEKDAY(B{r},2)=7,2,0))"
        ws.column_dimensions[hc].hidden = True
        full = f"B{A0}:{nc}{A1}"
        ws.conditional_formatting.add(full, FormulaRule(formula=[f"${hc}{A0}=1"], fill=fill("FFE7B8"), font=Font(bold=True, color=NAVY)))
        ws.conditional_formatting.add(f"B{A0}:C{A1}", FormulaRule(formula=[f"${hc}{A0}=2"], fill=fill("E8EAF6"), font=Font(color=RED)))
        gr = f"{g0}{A0}:{g1}{A1}"
        if is_absen:
            cods = [cd[1] if en else cd[0] for cd in SD.CODES]
            colors = [(GRN_L, GRN), (AMB_L, AMB), ("FFF7CC", "8A6D00"), (BLU_L, BLU), (BLU_L, BLU), (BLU_L, BLU), (RED_L, RED), ("ECEDF2", "6B7280")]
            for cd, (bg, fg) in zip(cods, colors):
                ws.conditional_formatting.add(gr, FormulaRule(formula=[f'UPPER({g0}{A0})="{cd.upper()}"'], fill=fill(bg), font=Font(color=fg, bold=True)))
            add_dv(ws, gr, "KODE_LIST", "Pilih kode absen (lihat baris 4)", "Choose an attendance code (see row 4)")
        else:
            ws.conditional_formatting.add(gr, FormulaRule(formula=[f'AND(ISNUMBER({g0}{A0}),{g0}{A0}>0)'], fill=fill("FFF3E6"), font=Font(color=ACC, bold=True)))
            add_dv(ws, gr, "0", "Jam lembur (atau jumlah pcs untuk karyawan borongan)", "Overtime hours (or pieces for piece-rate staff)", kind="decimal", op="between", f2="10000")
        if sample:
            cods = [cd[1] if en else cd[0] for cd in SD.CODES]
            for (e, d), v in (att.items() if is_absen else lmb.items()):
                r = A0 + (d - SD.D0).days
                ws.cell(r, G0COL + e, cods[v] if is_absen else v)
        ws.freeze_panes = f"{CL(G0COL)}{A0}"
        protect(ws)
    grid(wsA, "ab_title", "ab_desc", True)
    grid(wsL, "lb_title", "lb_desc", False)

    # ======================= KASBON & BONUS =======================
    ws = wsB
    LASTB = 19
    band(ws, "kb_title", "kb_desc", LASTB)
    group_label(ws, "B4:G4", "grp_input"); group_label(ws, "H4:I4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFG"), ["c_tgl", "c_nama", "c_jenis", cu("c_jumlah"), cu("c_cicil"), "c_ket"], height=46)
    header_row(ws, 5, list("HI"), ["c_periode", "c_check"], height=46, color=PRI2)
    setw(ws, {"B": 12, "C": 20, "D": 15, "E": 12, "F": 12, "G": 30, "H": 8, "I": 28, "J": 2.5, "K": 20, "L": 13, "M": 12, "N": 2.5,
              "O": 2, "P": 2, "Q": 2, "R": 2, "S": 2})
    style_range(ws, ["B"], KB0, KB1, "input", datefmt, CENTER)
    style_range(ws, list("CDG"), KB0, KB1, "input", "@", LEFTC)
    style_range(ws, list("EF"), KB0, KB1, "input", money, RIGHTC)
    style_range(ws, ["H"], KB0, KB1, "calc", None, CENTER)
    style_range(ws, ["I"], KB0, KB1, "calc", None, LEFTC)
    for r in range(KB0, KB1 + 1):
        e = f'AND($B{r}="",$C{r}="",$D{r}="",$E{r}="")'
        ws[f"U{r}"] = f'=IF($C{r}="",0,IFERROR(MATCH($C{r},EMP_NAMA,0),0))'
        ws[f"V{r}"] = f'=IF($D{r}="{JEN[0]}",1,IF($D{r}="{JEN[1]}",2,IF($D{r}="{JEN[2]}",3,IF($D{r}="{JEN[3]}",4,0))))'
        ws[f"W{r}"] = f"=IF(NOT(ISNUMBER($B{r})),0,IFERROR(MATCH($B{r},PER_START,1),1))"
        ws[f"X{r}"] = f"=IF(AND($V{r}=1,ISNUMBER($B{r})),$B{r}+ROW()/1000000,0)"
        ws[f"Y{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"H{r}"] = f'=IF($W{r}=0,"","P"&$W{r})'
        ws[f"I{r}"] = (f'=IF({e},"",' + chk([
            (f'OR(NOT(ISNUMBER($B{r})),$C{r}="",$D{r}="",NOT(ISNUMBER($E{r})))', "chk_b_inc"),
            (f'$U{r}=0', "chk_b_nama"),
            (f'$V{r}=0', "chk_b_jenis"),
            (f'AND(ISNUMBER($F{r}),$V{r}<>1)', "chk_b_cic"),
            (f'$B{r}>TGLMULAI+{N_DAYS - 1}', "chk_b_range")]) + ")")
    for col in "UVWXY": ws.column_dimensions[col].hidden = True
    if sample:
        for i, Lg in enumerate(SD.LOG):
            r = KB0 + i
            ws[f"B{r}"] = Lg[0]; ws[f"C{r}"] = SD.EMPS[Lg[1]][1]; ws[f"D{r}"] = JEN[Lg[2]]; ws[f"E{r}"] = Lg[3]; ws[f"F{r}"] = Lg[4]
            ws[f"G{r}"] = Lg[6] if en else Lg[5]
    add_dv(ws, f"B{KB0}:B{KB1}", "36526", "Tanggal kasbon / bonus", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"C{KB0}:C{KB1}", "EMP_NAMA", "Pilih nama karyawan", "Pick a staff name")
    add_dv(ws, f"D{KB0}:D{KB1}", '"' + ",".join(JEN) + '"', "Kasbon = pinjam · Bayar kasbon = bayar tunai · Bonus · Potongan", "Advance · Advance repaid (cash) · Bonus · Deduction")
    add_dv(ws, f"E{KB0}:F{KB1}", "0", "Angka ≥ 0. Cicilan kosong = dipotong penuh di gajian berikutnya", "Number ≥ 0. Blank instalment = deduct in full next payday", kind="decimal", op="greaterThanOrEqual")
    cf_check(ws, f"I{KB0}:I{KB1}", f"I{KB0}")
    for j, colr in ((0, ACC), (1, TEAL), (2, GRN), (3, RED)):
        ws.conditional_formatting.add(f"D{KB0}:D{KB1}", FormulaRule(formula=[f'$D{KB0}="{JEN[j]}"'], font=Font(color=colr, bold=True)))
    # summary: sisa kasbon per karyawan (K:M)
    ws.merge_cells("K5:M5"); ws["K5"] = f'={lab("kb_sum")}&" "&INDEX(PER_LABEL,CUR_P)'; ws["K5"].font = F(10, True, ACC); ws["K5"].alignment = LEFTW
    ws.row_dimensions[5].height = 46
    header_row(ws, 6, list("KLM"), ["c_nama", cu("c_sisa"), cu("c_cicil_now")], height=34, color=ACC)
    for k in range(1, N_EMP + 1):
        r = 6 + k
        idx = f"(CUR_P-1)*{N_EMP}+{k}"
        ws[f"K{r}"] = f'=IF(INDEX(EMP_NAMA,{k})="","",IF(INDEX(HT_SISA,{idx})+INDEX(HT_PK,{idx})>0,INDEX(EMP_NAMA,{k}),""))'
        ws[f"L{r}"] = f'=IF($K{r}="","",INDEX(HT_SISA,{idx}))'
        ws[f"M{r}"] = f'=IF($K{r}="","",IF(INDEX(HT_SISA,{idx})<=0,{lab("lunas")},IF(INDEX(HT_CIC,{idx})>0,INDEX(HT_CIC,{idx}),{lab("full")})))'
        for col in "KLM":
            x = ws[f"{col}{r}"]; x.border = BOX; x.font = F(10); x.fill = fill("FFFFFF" if k % 2 else "FFF8F0")
        ws[f"L{r}"].number_format = mfmt; ws[f"M{r}"].number_format = mfmt; ws[f"L{r}"].font = F(10, True, ACC)
        ws[f"M{r}"].alignment = RIGHTC
    ws.freeze_panes = "C6"
    ws.auto_filter.ref = f"B5:I{KB1}"
    protect(ws, allow_filter=True)

    # ======================= GAJIAN =======================
    ws = wsG
    LASTG = 22
    band(ws, "gj_title", "gj_desc", LASTG)
    setw(ws, {"B": 4.5, "C": 18, "D": 12, "E": 9, "F": 7, "G": 8, "H": 11, "I": 10, "J": 10, "K": 10, "L": 9, "M": 11, "N": 10, "O": 9,
              "P": 10, "Q": 11, "R": 12, "S": 10, "T": 10, "U": 10, "V": 26})
    ws.row_dimensions[5].height = 28
    ws["B5"] = L("c_periode"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    ws.merge_cells("C5:F5")
    for col in "CDEF":
        x = ws[f"{col}5"]; x.fill = fill("FFE7B8"); x.protection = UNLOCK
        x.border = Border(top=med, bottom=med, left=med if col == "C" else None, right=med if col == "F" else None)
    ws["C5"].font = F(11, True, NAVY); ws["C5"].alignment = LEFTC
    if sample: ws["C5"] = P50LBL
    add_dv(ws, "C5", "PER_LABEL", "Pilih periode gajian. Kosong = periode berjalan", "Choose the pay period. Blank = current period")
    ws.merge_cells("G5:V5")
    ws["G5"] = f'="◀ "&{lab("gj_now")}&" "&INDEX(PER_LABEL,CUR_P)'
    ws["G5"].font = F(9, True, TEAL); ws["G5"].alignment = LEFTC
    ws["Z5"] = '=IF($C$5="",CUR_P,IFERROR(MATCH($C$5,PER_LABEL,0),IFERROR(MATCH(VALUE(SUBSTITUTE(UPPER(LEFT($C$5,FIND(" ",$C$5&" ")-1)),"P","")),PER_P,0),CUR_P)))'; name("SELP", f"{q(SGJ)}!$Z$5")
    ws.merge_cells("B6:V6"); ws.row_dimensions[6].height = 22
    ws["B6"] = (f'=BIZ&"  ·  "&INDEX(PER_LABEL,SELP)&"  ·  "&{lab("gj_payday")}&" "&{DTXT("INDEX(PER_END,SELP)")}'
                f'&IF(SUM(Z14:Z{13 + N_EMP})>0,"   ·   ⚠ "&SUM(Z14:Z{13 + N_EMP})&" "&{lab("gj_blank")},"")')
    ws["B6"].font = F(11, True, PRI)
    def tile(r, c0, c1, title_key, value_f, fmt, accent=PRI, sub_f=None):
        for rr in range(r, r + 3):
            for cc in range(c0, c1 + 1):
                ws.cell(rr, cc).fill = fill("FFFFFF" if rr > r else accent)
                ws.cell(rr, cc).border = Border(left=thin if cc == c0 else None, right=thin if cc == c1 else None,
                                                top=thin if rr == r else None, bottom=thin if rr == r + 2 else None)
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        ws.merge_cells(start_row=r + 1, start_column=c0, end_row=r + 1, end_column=c1)
        ws.merge_cells(start_row=r + 2, start_column=c0, end_row=r + 2, end_column=c1)
        t = ws.cell(r, c0, L(title_key)); t.font = F(9, True, "FFFFFF"); t.alignment = CENTER
        v = ws.cell(r + 1, c0, value_f); v.font = F(16, True, NAVY); v.alignment = CENTER; v.number_format = fmt
        s = ws.cell(r + 2, c0, sub_f if sub_f else f'=CUR'); s.font = F(8, False, MUTED, True); s.alignment = CENTER
    T0, T1 = 14, 13 + N_EMP
    tile(8, 2, 5, "k_dib", f"=SUM(R{T0}:R{T1})", mfmt, PRI, f'=CUR&" · "&COUNTIF(R{T0}:R{T1},">0")&" "&{lab("u_org")}')
    tile(8, 7, 9, "k_tunai", f'=SUMIF(S{T0}:S{T1},"{BAY[0]}",R{T0}:R{T1})', mfmt, ACC)
    tile(8, 11, 13, "k_trf", f'=SUM(R{T0}:R{T1})-SUMIF(S{T0}:S{T1},"{BAY[0]}",R{T0}:R{T1})', mfmt, TEAL)
    tile(8, 15, 17, "k_kaspot", f"=SUM(P{T0}:P{T1})", mfmt, PRI2)
    tile(8, 19, 22, "k_kassisa", f"=SUM(T{T0}:T{T1})", mfmt, RED, f'=CUR&" · "&{lab("ks_kassisa")}')
    for rr in (8, 9, 10): ws.row_dimensions[rr].height = 20
    ws.row_dimensions[9].height = 26
    group_label(ws, "B12:G12", "grp_emp", True); group_label(ws, "H12:M12", "grp_earn", True); group_label(ws, "N12:Q12", "grp_ded", True)
    group_label(ws, "R12:V12", "grp_pay")
    header_row(ws, 13, list("BCDEFG"), ["c_no", "c_nama", "c_jab", "c_skema", "c_hadir_n", "c_dibayar_n"], height=46, color=PRI)
    header_row(ws, 13, list("HIJKLM"), [cu("c_pokok"), cu("c_makan_s"), cu("c_lembur_s"), cu("c_tunj_s"), cu("c_bonus"), cu("c_kotor")], height=46, color=TEAL)
    header_row(ws, 13, list("NOPQ"), [cu("c_potk"), cu("c_potl"), cu("c_potkas"), cu("c_bersih")], height=46, color=RED)
    header_row(ws, 13, list("RSTUV"), [cu("c_dib"), "c_bayar", cu("c_sisa"), "c_wa", "c_check"], height=46, color=ACC)
    style_range(ws, list("BCDEFG"), T0, T1, "calc", None, CENTER)
    style_range(ws, list("HIJKLMNOPQRT"), T0, T1, "calc", mfmt, RIGHTC)
    style_range(ws, list("SU"), T0, T1, "calc", None, CENTER)
    style_range(ws, ["V"], T0, T1, "calc", None, LEFTC)
    def LV(k, idx): return f"INDEX(HT_{k.upper()},{idx})"
    for k in range(1, N_EMP + 1):
        r = T0 + k - 1
        ws.row_dimensions[r].height = 20
        idx = f"$W{r}"
        ws[f"W{r}"] = f"=(SELP-1)*{N_EMP}+{k}"
        ws[f"X{r}"] = (f'=IF(INDEX(EMP_NAMA,{k})="",0,IF(OR({LV("act", idx)}=1,{LV("out", idx)}>0,{LV("kb", idx)}>0,{LV("by", idx)}>0,'
                       f'{LV("bonus", idx)}>0,{LV("potl", idx)}>0),1,0))')
        ws[f"Z{r}"] = f"=IF($X{r}=1,{LV('blank', idx)},0)"
        sh = f"$X{r}=0"
        ws[f"B{r}"] = f'=IF({sh},"",{k})'
        ws[f"C{r}"] = f'=IF({sh},"",INDEX(EMP_NAMA,{k}))'
        ws[f"D{r}"] = f'=IF({sh},"",INDEX(EMP_JAB,{k})&"")'
        ws[f"E{r}"] = f'=IF({sh},"",INDEX(EMP_SK,{k})&"")'
        ws[f"F{r}"] = f'=IF({sh},"",{LV("hadir", idx)})'
        ws[f"G{r}"] = (f'=IF({sh},"",IF({LV("sk", idx)}=3,{LV("qty", idx)}&" pcs",IF({LV("sk", idx)}=2,IF({LV("ded", idx)}>0,"−"&{LV("ded", idx)}&" "&{lab("u_hari")},{lab("u_full")}),'
                       f'{LV("paid", idx)}&" "&{lab("u_hari")})))')
        for col, kk in zip("HIJKLMNOPQRT", ["pokok", "makan", "lembur", "tunj", "bonus", "kotor", "potk", "potl", "pk", "bersih", "dib", "sisa"]):
            ws[f"{col}{r}"] = f'=IF({sh},"",{LV(kk, idx)})'
        ws[f"S{r}"] = f'=IF({sh},"",IF(INDEX(EMP_BAYAR,{k})="","{BAY[0]}",INDEX(EMP_BAYAR,{k})))'
        msg = (f'{lab("wa_hi")}&" "&INDEX(EMP_NAMA,{k})&", "&{lab("wa_gaji")}&" "&INDEX(PER_LABEL,SELP)&": "&{RP(f"$R{r}")}'
               f'&IF(N($T{r})>0,". "&{lab("wa_sisa")}&" "&{RP(f"$T{r}")},"")&". "&{lab("wa_thx")}&" - "&BIZ')
        wa = f"INDEX(EMP_WA62,{k})"
        ws[f"U{r}"] = (f'=IF(OR({sh},{wa}=""),"",IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},{lab("c_wa_btn")}),'
                       f'HYPERLINK("https://wa.me/"&{wa},{lab("c_wa_btn")})))')
        ws[f"U{r}"].font = F(9, True, GRN)
        ws[f"V{r}"] = (f'=IF({sh},"",' + chk([
            (f'N($Z{r})>0', f'=$Z{r}&" "&{lab("chk_g_blank")}'),
            (f'{LV("net0", idx)}<0', "chk_g_neg"),
            (f'AND({LV("act", idx)}=1,{LV("rate", idx)}=0)', "chk_g_rate"),
            (f'AND({LV("out", idx)}>{LV("pk", idx)},{LV("pk", idx)}={LV("net0", idx)},{LV("net0", idx)}>0)', "chk_g_partial")]) + ")")
        ws[f"R{r}"].font = F(11, True, NAVY); ws[f"R{r}"].fill = fill("FFF3E6"); ws[f"C{r}"].alignment = LEFTC; ws[f"C{r}"].font = F(10, True, NAVY)
        ws[f"T{r}"].font = F(10, True, RED); ws[f"D{r}"].alignment = LEFTC; ws[f"D{r}"].font = F(9, False, MUTED)
    rt = T1 + 1
    ws.row_dimensions[rt].height = 24
    ws.merge_cells(f"B{rt}:G{rt}"); ws[f"B{rt}"] = L("c_total"); ws[f"B{rt}"].font = F(10, True, "FFFFFF"); ws[f"B{rt}"].alignment = CENTER
    for cc in range(2, 23):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX
    for col in "HIJKLMNOPQRT":
        x = ws[f"{col}{rt}"]; x.value = f"=SUM({col}{T0}:{col}{T1})"; x.number_format = mfmt; x.font = F(10, True, "FFFFFF"); x.alignment = RIGHTC
    ws[f"R{rt}"].fill = fill(ACC); ws[f"R{rt}"].font = F(11, True, "FFFFFF")
    cf_check(ws, f"V{T0}:V{T1}", f"V{T0}")
    ws.conditional_formatting.add(f"T{T0}:T{T1}", FormulaRule(formula=[f'AND(ISNUMBER($T{T0}),$T{T0}=0,$P{T0}>0)'], fill=fill(GRN_L), font=Font(color=GRN, bold=True)))
    # cash breakdown
    dcols = [CL(27 + j) for j in range(8)]  # AA..AH
    for k in range(1, N_EMP + 1):
        r = T0 + k - 1
        prev = f"IF($S{r}=\"{BAY[0]}\",N($R{r}),0)"
        for j, col in enumerate(dcols):
            used = "+".join(f"{dcols[i]}{r}*INDEX(DEN_LIST,{i + 1})" for i in range(j)) or "0"
            ws[f"{col}{r}"] = f"=IF(N(INDEX(DEN_LIST,{j + 1}))<=0,0,INT(({prev}-({used}))/INDEX(DEN_LIST,{j + 1})))"
    for col in ["W", "X", "Y", "Z"] + dcols: ws.column_dimensions[col].hidden = True
    rc = rt + 3
    ws.merge_cells(f"B{rc}:H{rc}"); ws[f"B{rc}"] = L("cash_title"); ws[f"B{rc}"].font = F(11, True, ACC)
    header_row(ws, rc + 1, ["C", "D", "E"], [f'={lab("c_pecahan")}&" ("&CUR&")"', "c_lembar", f'={lab("c_jumlah")}&" ("&CUR&")"'], height=26, color=ACC)
    ws.merge_cells(f"E{rc + 1}:F{rc + 1}")
    for j, col in enumerate(dcols):
        r = rc + 2 + j
        ws[f"C{r}"] = f"=INDEX(DEN_LIST,{j + 1})"; ws[f"D{r}"] = f"=SUM({col}{T0}:{col}{T1})"
        ws.merge_cells(f"E{r}:F{r}"); ws[f"E{r}"] = f"=C{r}*D{r}"
        for cc in "CDEF":
            x = ws[f"{cc}{r}"]; x.border = BOX; x.font = F(10); x.fill = fill("FFFFFF" if j % 2 else "FFF8F0")
        ws[f"C{r}"].number_format = money; ws[f"D{r}"].number_format = '#,##0;-#,##0;"–"'; ws[f"D{r}"].alignment = CENTER; ws[f"E{r}"].number_format = mfmt
        ws[f"D{r}"].font = F(11, True, ACC)
    re_ = rc + 10
    ws[f"C{re_}"] = L("c_total"); ws[f"C{re_}"].font = F(10, True)
    ws.merge_cells(f"E{re_}:F{re_}"); ws[f"E{re_}"] = f"=SUM(E{rc + 2}:E{rc + 9})"; ws[f"E{re_}"].number_format = mfmt; ws[f"E{re_}"].font = F(11, True, ACC)
    ws.merge_cells(f"C{re_ + 1}:H{re_ + 1}")
    ws[f"C{re_ + 1}"] = f'=IF(H9-E{re_}>0,{lab("cash_rest")}&" "&{RP(f"H9-E{re_}")},{lab("cash_ok")})'
    ws[f"C{re_ + 1}"].font = F(9, False, MUTED, True)
    ws.merge_cells(f"J{rc}:V{rc + 9}"); ws[f"J{rc}"] = L("gj_howto"); ws[f"J{rc}"].font = F(9, False, NAVY); ws[f"J{rc}"].alignment = TOPW
    ws[f"J{rc}"].fill = fill(LILAC)
    ws.freeze_panes = "D14"
    protect(ws)

    # ======================= SLIP =======================
    ws = wsSl
    band(ws, "sl_title", "sl_desc", 13)
    setw(ws, {"B": 22, "C": 22, "D": 12, "E": 4, "F": 13, "G": 14, "H": 3, "I": 22, "J": 22, "K": 12, "L": 4, "M": 4})
    for r, key, rng_, dvp in ((5, "c_periode", "PER_LABEL", ("Pilih periode. Kosong = periode di sheet Gajian", "Choose a period. Blank = period in Payday")),
                              (6, "c_nama", "EMP_NAMA", ("Pilih karyawan", "Choose staff"))):
        ws[f"B{r}"] = L(key); ws[f"B{r}"].font = F(9, True, MUTED); ws[f"B{r}"].alignment = RIGHTC
        ws.merge_cells(f"C{r}:D{r}")
        for col in "CD":
            x = ws[f"{col}{r}"]; x.fill = fill("FFE7B8"); x.protection = UNLOCK
            x.border = Border(top=med, bottom=med, left=med if col == "C" else None, right=med if col == "D" else None)
        ws[f"C{r}"].font = F(11, True, NAVY)
        add_dv(ws, f"C{r}", rng_, *dvp)
        ws.row_dimensions[r].height = 24
    if sample: ws["C6"] = SD.EMPS[1][1]; ws["C5"] = P50LBL
    ws["Z5"] = '=IF($C$5="",SELP,IFERROR(MATCH($C$5,PER_LABEL,0),IFERROR(MATCH(VALUE(SUBSTITUTE(UPPER(LEFT($C$5,FIND(" ",$C$5&" ")-1)),"P","")),PER_P,0),SELP)))'; ws["Z6"] = '=IF($C$6="",1,IFERROR(MATCH($C$6,EMP_NAMA,0),1))'
    ws["Z7"] = f"=(Z5-1)*{N_EMP}+Z6"
    name("SLP", f"{q(SSL)}!$Z$5"); name("SLE", f"{q(SSL)}!$Z$6"); name("SLI", f"{q(SSL)}!$Z$7")
    for c_ in ("Z",): ws.column_dimensions[c_].hidden = True
    V = lambda k: f"INDEX(HT_{k.upper()},SLI)"
    # slip frame B8:G44
    for rr in range(8, 47):
        for cc in range(2, 8):
            ws.cell(rr, cc).fill = fill("FFFFFF")
    for cc in range(2, 8):
        ws.cell(8, cc).fill = fill(PRI); ws.cell(9, cc).fill = fill(PRI); ws.cell(10, cc).fill = fill(PRI)
    ws.merge_cells("B8:G8"); ws["B8"] = "=BIZ"; ws["B8"].font = F(14, True, "FFFFFF"); ws["B8"].alignment = LEFTC
    ws.merge_cells("B9:G9"); ws["B9"] = '=ADDR&IF(OWNWA="",""," · WA "&OWNWA)'; ws["B9"].font = F(9, False, "D6DAF5")
    ws.merge_cells("B10:D10"); ws["B10"] = L("sl_head"); ws["B10"].font = F(12, True, GOLD)
    ws.merge_cells("E10:G10"); ws["E10"] = "=INDEX(PER_LABEL,SLP)"; ws["E10"].font = F(10, True, "FFFFFF"); ws["E10"].alignment = RIGHTC
    for rr in (8, 9, 10): ws.row_dimensions[rr].height = 22
    info = [(12, "c_nama", "=INDEX(EMP_NAMA,SLE)&\"\"", "c_kode_k", "=INDEX(EMP_KODE,SLE)&\"\""),
            (13, "c_jab", "=INDEX(EMP_JAB,SLE)&\"\"", "c_skema", "=INDEX(EMP_SK,SLE)&\"\""),
            (14, "c_bayar", f'=IF(INDEX(EMP_BAYAR,SLE)="","{BAY[0]}",INDEX(EMP_BAYAR,SLE))&IF(INDEX(EMP_REK,SLE)="",""," · "&INDEX(EMP_REK,SLE))',
             "c_payday", f'={DTXT("INDEX(PER_END,SLP)")}')]
    for r, k1, v1, k2, v2 in info:
        ws[f"B{r}"] = L(k1); ws[f"B{r}"].font = F(9, False, MUTED)
        ws[f"C{r}"] = v1; ws[f"C{r}"].font = F(10, True, NAVY)
        ws.merge_cells(f"D{r}:E{r}"); ws[f"D{r}"] = L(k2); ws[f"D{r}"].font = F(9, False, MUTED); ws[f"D{r}"].alignment = RIGHTC
        ws.merge_cells(f"F{r}:G{r}"); ws[f"F{r}"] = v2; ws[f"F{r}"].font = F(10, True, NAVY); ws[f"F{r}"].alignment = RIGHTC
    ws["C12"].font = F(12, True, PRI)
    ws.merge_cells("B16:G16"); ws["B16"] = L("sl_att"); ws["B16"].font = F(9, True, "FFFFFF"); ws["B16"].fill = fill(PRI2)
    for cc in range(2, 8): ws.cell(16, cc).fill = fill(PRI2)
    rg_sl = "INDEX(AB_GRID,INDEX(HT_RS,SLI),SLE):INDEX(AB_GRID,INDEX(HT_RE,SLI),SLE)"
    parts = "&\"   \"&".join([f'IF(INDEX(KODE_LIST,{i})="","",INDEX(KODE_LIST,{i})&" "&COUNTIF({rg_sl},INDEX(KD_KEY,{i})))' for i in range(1, 9)])
    ws.merge_cells("B17:G17"); ws["B17"] = f'=IF(INDEX(HT_ACT,SLI)=0,{lab("sl_noact")},{parts})'; ws["B17"].font = F(11, True, NAVY); ws["B17"].alignment = CENTER
    ws.row_dimensions[17].height = 24
    def sec(r, key, color):
        ws.merge_cells(f"B{r}:G{r}"); ws[f"B{r}"] = L(key); ws[f"B{r}"].font = F(9, True, "FFFFFF")
        for cc in range(2, 8): ws.cell(r, cc).fill = fill(color)
    def line(r, key, detail, val, bold=False, color=NAVY):
        ws[f"B{r}"] = L(key) if not key.startswith("=") else key; ws[f"B{r}"].font = F(10, bold)
        ws.merge_cells(f"C{r}:E{r}"); ws[f"C{r}"] = detail; ws[f"C{r}"].font = F(9, False, MUTED, True)
        ws.merge_cells(f"F{r}:G{r}"); ws[f"F{r}"] = val; ws[f"F{r}"].number_format = mfmt; ws[f"F{r}"].font = F(11 if bold else 10, bold, color)
        ws[f"F{r}"].alignment = RIGHTC
        for cc in range(2, 8): ws.cell(r, cc).border = Border(bottom=Side(style="hair", color=LINE))
    sec(19, "sl_earn", TEAL)
    sk = V("sk")
    line(20, "c_pokok", (f'=IF({sk}=1,{V("paid")}&" "&{lab("u_hari")}&" × "&FIXED({V("rate")},0),IF({sk}=3,{V("qty")}&" pcs × "&FIXED({V("rate")},0),'
                         f'IF({sk}=2,IF({V("ded")}>0,FIXED({V("rate")},0)&" − "&{V("ded")}&" "&{lab("u_hari")},{lab("u_full")}&" "&FIXED({V("rate")},0)),"")))'), f"={V('pokok')}")
    line(21, "c_makan_s", f'=IF({V("meal")}>0,{V("meal")}&" × "&FIXED(INDEX(EMP_MAKAN,SLE),0),"")', f"={V('makan')}")
    line(22, "c_lembur_s", f'=IF({V("ljam")}>0,{V("ljam")}&" "&{lab("u_jam")}&" × "&FIXED(INDEX(EMP_LEMBUR,SLE),0),"")', f"={V('lembur')}")
    line(23, "c_tunj_s", "", f"={V('tunj')}")
    line(24, "c_bonus", "", f"={V('bonus')}")
    line(25, "sl_tearn", "", f"={V('kotor')}", True, TEAL)
    sec(27, "sl_ded", RED)
    line(28, "c_potk", f'=IF({V("telat")}>0,{V("telat")}&"× "&INDEX(KD_MEAN,2),"")', f"={V('potk')}")
    line(29, "c_potl", "", f"={V('potl')}")
    line(30, "c_potkas", f'=IF({V("cic")}>0,{lab("sl_cic")}&" "&FIXED({V("cic")},0),"")', f"={V('pk')}")
    line(31, "sl_tded", "", f"={V('potk')}+{V('potl')}+{V('pk')}", True, RED)
    line(33, "c_bersih", "", f"={V('bersih')}", True)
    line(34, "sl_round", "", f"={V('bulat')}")
    ws.row_dimensions[35].height = 30
    ws.merge_cells("B35:E35"); ws["B35"] = L("sl_paid"); ws["B35"].font = F(13, True, "FFFFFF")
    ws.merge_cells("F35:G35"); ws["F35"] = f"={V('dib')}"; ws["F35"].number_format = '"' + "" + '"#,##0'; ws["F35"].font = F(16, True, "FFFFFF"); ws["F35"].alignment = RIGHTC
    for cc in range(2, 8): ws.cell(35, cc).fill = fill(ACC)
    ws["F35"].number_format = mfmt
    sec(37, "sl_kas", PRI2)
    line(38, "sl_k0", "", f"={V('sisa0')}")
    line(39, "sl_k1", "", f"={V('kb')}")
    line(40, "sl_k2", "", f"={V('by')}")
    line(41, "sl_k3", "", f"={V('pk')}")
    line(42, "sl_k4", "", f'=IF(AND({V("sisa")}=0,{V("pk")}>0),{lab("lunas")},{V("sisa")})', True, RED)
    for r, k1 in ((44, "sl_sig1"), (44, "sl_sig2")):
        pass
    ws["B44"] = L("sl_sig1"); ws["B44"].font = F(9, False, MUTED); ws.merge_cells("F44:G44"); ws["F44"] = L("sl_sig2"); ws["F44"].font = F(9, False, MUTED); ws["F44"].alignment = CENTER
    ws["B46"] = "=INDEX(EMP_NAMA,SLE)&\"\""; ws["B46"].font = F(10, True, NAVY); ws.merge_cells("F46:G46"); ws["F46"] = "=BIZ"; ws["F46"].font = F(10, True, NAVY); ws["F46"].alignment = CENTER
    ws.row_dimensions[45].height = 34
    for cc in range(2, 8):
        ws.cell(8, cc).border = Border(top=Side(style="medium", color=PRI)); ws.cell(46, cc).border = Border(bottom=Side(style="medium", color=PRI))
    # WA text block I8:K28
    ws.merge_cells("I8:K8"); ws["I8"] = L("sl_wa_title"); ws["I8"].font = F(11, True, GRN)
    ws.merge_cells("I9:K10"); ws["I9"] = L("sl_wa_hint"); ws["I9"].font = F(9, False, MUTED, True); ws["I9"].alignment = TOPW
    lines = [
        f'="*"&{lab("sl_head")}&" - "&BIZ&"*"',
        f'={lab("c_periode")}&": "&INDEX(PER_LABEL,SLP)',
        f'={lab("c_nama")}&": "&INDEX(EMP_NAMA,SLE)',
        '="-----"',
        f'={lab("c_pokok")}&": "&{RP(V("pokok"))}',
        f'={lab("c_makan_s")}&": "&{RP(V("makan"))}',
        f'={lab("c_lembur_s")}&": "&{RP(V("lembur"))}',
        f'={lab("wa_tb")}&": "&{RP(V("tunj") + "+" + V("bonus"))}',
        f'={lab("wa_pot")}&": "&{RP(V("potk") + "+" + V("potl"))}',
        f'={lab("c_potkas")}&": "&{RP(V("pk"))}',
        f'="*"&{lab("sl_paid")}&": "&{RP(V("dib"))}&"*"',
        f'=IF({V("sisa")}>0,{lab("c_sisa")}&": "&{RP(V("sisa"))},IF({V("pk")}>0,{lab("c_sisa")}&": "&{lab("lunas")},"-"))',
        '="-----"',
        f'={lab("wa_thx2")}',
    ]
    for i, f_ in enumerate(lines):
        r = 11 + i
        ws.merge_cells(f"I{r}:K{r}"); ws[f"I{r}"] = f_; ws[f"I{r}"].font = F(10, False, "1F2933"); ws[f"I{r}"].fill = fill("E7F6EC")
        ws[f"I{r}"].border = Border(left=Side(style="thin", color="A7D7B5"), right=Side(style="thin", color="A7D7B5"))
    ws["I11"].border = Border(left=Side(style="thin", color="A7D7B5"), right=Side(style="thin", color="A7D7B5"), top=Side(style="thin", color="A7D7B5"))
    ws["I24"].border = Border(left=Side(style="thin", color="A7D7B5"), right=Side(style="thin", color="A7D7B5"), bottom=Side(style="thin", color="A7D7B5"))
    msg = (f'{lab("wa_hi")}&" "&INDEX(EMP_NAMA,SLE)&", "&{lab("wa_gaji")}&" "&INDEX(PER_LABEL,SLP)&": "&{RP(V("dib"))}'
           f'&IF({V("sisa")}>0,". "&{lab("wa_sisa")}&" "&{RP(V("sisa"))},"")&". "&{lab("wa_thx")}&" - "&BIZ')
    wa = "INDEX(EMP_WA62,SLE)"
    ws.merge_cells("I26:K27")
    ws["I26"] = (f'=IF({wa}="",{lab("sl_nowa")},IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},"➜ "&{lab("sl_wa_btn")}),'
                 f'HYPERLINK("https://wa.me/"&{wa},"➜ "&{lab("sl_wa_btn")})))')
    ws["I26"].font = F(12, True, "FFFFFF"); ws["I26"].fill = fill("25A244"); ws["I26"].alignment = CENTER
    ws.merge_cells("I28:K30"); ws["I28"] = L("sl_wa_note"); ws["I28"].font = F(8, False, MUTED, True); ws["I28"].alignment = TOPW
    protect(ws)

    # ======================= TANDA TERIMA =======================
    ws = wsT
    band(ws, "tt_title", "tt_desc", 9)
    setw(ws, {"B": 5, "C": 22, "D": 15, "E": 12, "F": 14, "G": 13, "H": 18, "I": 6})
    ws.merge_cells("B5:I5"); ws["B5"] = "=BIZ"; ws["B5"].font = F(14, True, PRI)
    ws.merge_cells("B6:I6"); ws["B6"] = f'={lab("tt_head")}&"  ·  "&INDEX(PER_LABEL,SELP)&"  ·  "&{lab("gj_payday")}&" "&{DTXT("INDEX(PER_END,SELP)")}'
    ws["B6"].font = F(11, True, NAVY)
    ws.merge_cells("B7:I7"); ws["B7"] = L("tt_note"); ws["B7"].font = F(8, False, MUTED, True)
    header_row(ws, 8, list("BCDEFG"), ["c_no", "c_nama", "c_jab", "c_bayar", cu("c_dib"), cu("c_sisa")], height=36, color=PRI)
    ws.merge_cells("H8:I8"); header_row(ws, 8, ["H"], ["c_ttd"], height=36, color=PRI); ws["I8"].fill = fill(PRI)
    for k in range(1, N_EMP + 1):
        r = 8 + k; gr_ = 13 + k
        ws.row_dimensions[r].height = 26
        ws[f"B{r}"] = f"={q(SGJ)}!B{gr_}&\"\""; ws[f"C{r}"] = f"={q(SGJ)}!C{gr_}&\"\""; ws[f"D{r}"] = f"={q(SGJ)}!D{gr_}&\"\""
        ws[f"E{r}"] = f"={q(SGJ)}!S{gr_}&\"\""; ws[f"F{r}"] = f"={q(SGJ)}!R{gr_}"; ws[f"G{r}"] = f"={q(SGJ)}!T{gr_}"
        ws.merge_cells(f"H{r}:I{r}")
        for cc in range(2, 10):
            x = ws.cell(r, cc); x.border = BOX; x.font = F(10)
        ws[f"F{r}"].number_format = mfmt; ws[f"G{r}"].number_format = mfmt; ws[f"F{r}"].font = F(11, True, NAVY)
        ws[f"C{r}"].font = F(10, True, NAVY); ws[f"B{r}"].alignment = CENTER
    rt2 = 9 + N_EMP
    ws.merge_cells(f"B{rt2}:E{rt2}"); ws[f"B{rt2}"] = L("c_total"); ws[f"B{rt2}"].font = F(10, True, "FFFFFF"); ws[f"B{rt2}"].alignment = CENTER
    ws[f"F{rt2}"] = f"=SUM(F9:F{rt2 - 1})"; ws[f"G{rt2}"] = f"=SUM(G9:G{rt2 - 1})"
    for cc in range(2, 10): ws.cell(rt2, cc).fill = fill(NAVY); ws.cell(rt2, cc).border = BOX
    for col in "FG": ws[f"{col}{rt2}"].number_format = mfmt; ws[f"{col}{rt2}"].font = F(11, True, "FFFFFF")
    ws.merge_cells(f"B{rt2 + 2}:D{rt2 + 2}"); ws[f"B{rt2 + 2}"] = L("tt_by"); ws[f"B{rt2 + 2}"].font = F(9, False, MUTED)
    ws.merge_cells(f"B{rt2 + 5}:D{rt2 + 5}"); ws[f"B{rt2 + 5}"] = "=BIZ"; ws[f"B{rt2 + 5}"].font = F(10, True, NAVY)
    protect(ws)

    # ======================= THR =======================
    ws = wsTh
    band(ws, "thr_title", "thr_desc", 13)
    setw(ws, {"B": 5, "C": 20, "D": 13, "E": 12, "F": 10, "G": 14, "H": 14, "I": 13, "J": 9, "K": 14, "L": 26, "M": 4})
    ws.row_dimensions[5].height = 26
    for col, key, val, fmt in (("B", "thr_leb", "=LEB", datefmt), ("F", "thr_due", "=LEB-7", datefmt), ("I", "thr_total", f"=SUM(K10:K{9 + N_EMP})", mfmt)):
        pass
    ws.merge_cells("B5:C5"); ws["B5"] = L("thr_leb"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    ws["D5"] = "=LEB"; ws["D5"].number_format = datefmt; ws["D5"].font = F(12, True, PRI)
    ws.merge_cells("E5:F5"); ws["E5"] = L("thr_due"); ws["E5"].font = F(9, True, MUTED); ws["E5"].alignment = RIGHTC
    ws["G5"] = "=LEB-7"; ws["G5"].number_format = datefmt; ws["G5"].font = F(12, True, RED)
    ws.merge_cells("H5:I5"); ws["H5"] = f'={lab("thr_total")}&" ("&CUR&")"'; ws["H5"].font = F(9, True, MUTED); ws["H5"].alignment = RIGHTC
    ws.merge_cells("J5:K5"); ws["J5"] = f"=SUM(K10:K{9 + N_EMP})"; ws["J5"].number_format = mfmt; ws["J5"].font = F(16, True, ACC)
    ws.merge_cells("B6:L7"); ws["B6"] = L("thr_hint"); ws["B6"].font = F(9, False, MUTED, True); ws["B6"].alignment = LEFTW
    ws.row_dimensions[6].height = 22; ws.row_dimensions[7].height = 22
    group_label(ws, "B8:G8", "grp_auto", True); group_label(ws, "H8:H8", "grp_input"); group_label(ws, "I8:L8", "grp_auto", True)
    header_row(ws, 9, list("BCDEFG"), ["c_no", "c_nama", "c_skema", "c_masuk", "c_masa_b", cu("c_u1b")], height=46, color=PRI)
    header_row(ws, 9, ["H"], [cu("c_u1b_man")], height=46, color=ACC)
    header_row(ws, 9, list("IJKL"), [cu("c_dasar"), "c_porsi", cu("c_thr"), "c_ket"], height=46, color=PRI2)
    style_range(ws, list("BCDEF"), 10, 9 + N_EMP, "calc", None, CENTER)
    style_range(ws, ["G", "I", "K"], 10, 9 + N_EMP, "calc", mfmt, RIGHTC)
    style_range(ws, ["H"], 10, 9 + N_EMP, "input", money, RIGHTC)
    style_range(ws, ["J"], 10, 9 + N_EMP, "calc", "0%", CENTER)
    style_range(ws, ["L"], 10, 9 + N_EMP, "calc", None, LEFTC)
    lo = "(YEAR(LEB)*100+MONTH(LEB)-100)"; hi = "(YEAR(DATE(YEAR(LEB),MONTH(LEB)-1,1))*100+MONTH(DATE(YEAR(LEB),MONTH(LEB)-1,1)))"
    for k in range(1, N_EMP + 1):
        r = 9 + k
        ws.row_dimensions[r].height = 20
        row_ = f"{q(SHT)}!$AU${4 + k}:${CL(47 + N_MON - 1)}${4 + k}"
        mask = f"(MX_KEY>={lo})*(MX_KEY<={hi})*(MX_END<=REF_D)*({row_}>0)"
        ws[f"N{r}"] = f"=SUMPRODUCT({mask}*{row_})"
        ws[f"O{r}"] = f"=SUMPRODUCT({mask})"
        e_ = f'INDEX(EMP_NAMA,{k})=""'
        ein, eout = f"INDEX(EMP_IN,{k})", f"INDEX(EMP_OUT,{k})"
        ws[f"P{r}"] = f'=IF(OR({e_},NOT(ISNUMBER({ein}))),0,IF(LEB<{ein},0,DATEDIF({ein},LEB,"m")))'
        ws[f"B{r}"] = f'=IF({e_},"",{k})'
        ws[f"C{r}"] = f'=IF({e_},"",INDEX(EMP_NAMA,{k}))'
        ws[f"D{r}"] = f'=IF({e_},"",INDEX(EMP_SK,{k})&"")'
        ws[f"E{r}"] = f'=IF(OR({e_},NOT(ISNUMBER({ein}))),"",{ein})'; ws[f"E{r}"].number_format = datefmt
        ws[f"F{r}"] = f'=IF({e_},"",$P{r})'
        ws[f"G{r}"] = (f'=IF({e_},"",IF(INDEX(EMP_SK,{k})="{TETAP}",(N(INDEX(EMP_RATE,{k}))+N(INDEX(EMP_TUNJ,{k})))*CYCF,'
                       f'IF($O{r}>0,$N{r}/$O{r},0)))')
        ws[f"I{r}"] = f'=IF({e_},"",IF(ISNUMBER($H{r}),$H{r},$G{r}))'
        out_ = f"AND(ISNUMBER({eout}),{eout}<LEB)"
        ws[f"J{r}"] = f'=IF({e_},"",IF(OR({out_},$P{r}<1),0,MIN(1,$P{r}/12)))'
        ws[f"K{r}"] = f'=IF({e_},"",IF(RND>0,ROUND(N($I{r})*$J{r}/RND,0)*RND,ROUND(N($I{r})*$J{r},0)))'
        ws[f"L{r}"] = (f'=IF({e_},"",IF({out_},{lab("thr_out")},IF($P{r}<1,{lab("thr_new")},IF(AND(ISNUMBER($H{r})),{lab("thr_manual")},'
                       f'IF(AND(INDEX(EMP_SK,{k})<>"{TETAP}",$O{r}=0),{lab("thr_nodata")},IF(INDEX(EMP_SK,{k})="{TETAP}",{lab("thr_fixed")},'
                       f'{lab("thr_avg")}&" "&$O{r}&" "&{lab("u_bln")}))))))')
        ws[f"K{r}"].font = F(11, True, ACC); ws[f"C{r}"].font = F(10, True, NAVY); ws[f"C{r}"].alignment = LEFTC
    for col in "NOP": ws.column_dimensions[col].hidden = True
    rt3 = 10 + N_EMP
    ws.merge_cells(f"B{rt3}:J{rt3}"); ws[f"B{rt3}"] = L("c_total"); ws[f"B{rt3}"].font = F(10, True, "FFFFFF"); ws[f"B{rt3}"].alignment = CENTER
    for cc in range(2, 13): ws.cell(rt3, cc).fill = fill(NAVY)
    ws[f"K{rt3}"] = f"=SUM(K10:K{rt3 - 1})"; ws[f"K{rt3}"].number_format = mfmt; ws[f"K{rt3}"].font = F(11, True, "FFFFFF")
    add_dv(ws, f"H10:H{9 + N_EMP}", "0", "Isi bila data absen belum 12 bulan (opsional)", "Fill when attendance data is under 12 months (optional)", kind="decimal", op="greaterThanOrEqual")
    ws.conditional_formatting.add(f"L10:L{9 + N_EMP}", FormulaRule(formula=[f'$J10=0'], font=Font(color=MUTED, italic=True)))
    ws.freeze_panes = "D10"
    protect(ws)

    # ======================= REKAP =======================
    ws = wsR
    LASTR = 2 + 1 + N_MON + 1 + 1
    band(ws, "rk_title", "rk_desc", LASTR)
    setw(ws, {"B": 20})
    for k in range(N_MON): ws.column_dimensions[CL(3 + k)].width = 10.5
    ws.column_dimensions[CL(3 + N_MON)].width = 12.5
    ws["B5"] = L("rk_meas"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    ws.merge_cells("C5:F5")
    for col in "CDEF":
        x = ws[f"{col}5"]; x.fill = fill("FFE7B8"); x.protection = UNLOCK
        x.border = Border(top=med, bottom=med, left=med if col == "C" else None, right=med if col == "F" else None)
    ws["C5"] = MEAS[0]; ws["C5"].font = F(11, True, NAVY)
    add_dv(ws, "C5", '"' + ",".join(MEAS) + '"', "Pilih yang ingin direkap", "Choose what to summarise")
    ws["Z5"] = "=IFERROR(MATCH($C$5,{" + ",".join(f'"{m}"' for m in MEAS) + "},0),1)"
    ws.column_dimensions["Z"].hidden = True
    ws.row_dimensions[7].height = 30
    header_row(ws, 7, ["B"], ["c_nama"], height=30)
    for k in range(N_MON):
        col = CL(3 + k)
        ws[f"{col}7"] = f'=VLOOKUP("m"&MOD({q(SHT)}!{col.replace(col, CL(47 + k))}$3,100),KAMUS,LANG_COL,FALSE)&" "&RIGHT(INT({q(SHT)}!{CL(47 + k)}$3/100),2)'
        ws[f"{col}7"].font = F(9, True, "FFFFFF"); ws[f"{col}7"].fill = fill(PRI); ws[f"{col}7"].alignment = CENTER; ws[f"{col}7"].border = BOX
    tc = CL(3 + N_MON)
    header_row(ws, 7, [tc], ["c_total"], height=30, color=ACC)
    for e in range(1, N_EMP + 1):
        r = 7 + e
        ws[f"B{r}"] = f'=IF(INDEX(EMP_NAMA,{e})="","",INDEX(EMP_NAMA,{e}))'; ws[f"B{r}"].font = F(10, True, NAVY); ws[f"B{r}"].border = BOX
        for k in range(N_MON):
            col = CL(3 + k); key = f"{q(SHT)}!{CL(47 + k)}$3"
            sf = lambda rr: f"SUMIFS({rr},HT_E,{e},HT_MKEY,{key})"
            ws[f"{col}{r}"] = (f'=IF($B{r}="","",IF($Z$5=1,{sf("HT_DIB")},IF($Z$5=2,{sf("HT_KOTOR")},IF($Z$5=3,{sf("HT_HADIR")},'
                               f'IF($Z$5=4,{sf("HT_QTY")},{sf("HT_PK")})))))')
            x = ws[f"{col}{r}"]; x.number_format = mfmt; x.border = BOX; x.font = F(9); x.fill = fill("FFFFFF" if e % 2 else CREAM)
        ws[f"{tc}{r}"] = f'=IF($B{r}="","",SUM(C{r}:{CL(2 + N_MON)}{r}))'; ws[f"{tc}{r}"].number_format = mfmt
        ws[f"{tc}{r}"].font = F(10, True, ACC); ws[f"{tc}{r}"].border = BOX
    rt4 = 8 + N_EMP
    ws[f"B{rt4}"] = L("c_total"); ws[f"B{rt4}"].font = F(10, True, "FFFFFF")
    for cc in range(2, 4 + N_MON):
        x = ws.cell(rt4, cc); x.fill = fill(NAVY); x.border = BOX
        if cc > 2:
            x.value = f"=SUM({CL(cc)}8:{CL(cc)}{rt4 - 1})"; x.number_format = mfmt; x.font = F(10, True, "FFFFFF")
    ws.conditional_formatting.add(f"C8:{CL(2 + N_MON)}{rt4 - 1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="9FA8DA"))
    ws.freeze_panes = "C8"
    protect(ws)

    # ======================= DASHBOARD =======================
    ws = wsD
    LASTD = 17
    band(ws, "dash_title", "dash_desc", LASTD)
    setw(ws, {"B": 11, "C": 11, "D": 11, "E": 2.5, "F": 11, "G": 11, "H": 11, "I": 2.5, "J": 11, "K": 11, "L": 11,
              "M": 2.5, "N": 11, "O": 11, "P": 11, "Q": 2.5})
    ws.row_dimensions[5].height = 26
    for col, key in (("B", "dash_month"), ("D", "dash_year")):
        c_ = ws[f"{col}5"]; c_.value = L(key); c_.font = F(9, True, MUTED); c_.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
    for col, v in (("C", SD.REF.month if sample else None), ("F", SD.REF.year if sample else None)):
        c_ = ws[f"{col}5"]; c_.value = v; c_.font = F(12, True, NAVY); c_.fill = fill("FFE7B8"); c_.alignment = CENTER; c_.protection = UNLOCK
        c_.border = MEDBOX; c_.number_format = "0"
    add_dv(ws, "C5", "1", "Bulan 1–12. Kosong = bulan ini", "Month 1–12. Blank = this month", kind="whole", op="between", f2="12")
    add_dv(ws, "F5", "2000", "Tahun, contoh 2026. Kosong = tahun ini", "Year, e.g. 2026. Blank = this year", kind="whole", op="between", f2="2100")
    ws["S5"] = "SELKEY"
    ws["T5"] = "=IF(AND(ISNUMBER($C$5),$C$5>=1,$C$5<=12,ISNUMBER($F$5)),$F$5*100+$C$5,YEAR(REF_D)*100+MONTH(REF_D))"
    name("SELKEY", f"{q(SDB)}!$T$5")
    ws["S6"] = "MEND"; ws["T6"] = "=DATE(INT(SELKEY/100),MOD(SELKEY,100)+1,1)-1"
    ws["S7"] = "PL"; ws["T7"] = "=IFERROR(MATCH(MIN(T6,REF_D),PER_END,1),0)"
    ws.merge_cells("G5:P5"); ws["G5"] = f'={lab("dash_note")}'; ws["G5"].font = F(8, False, MUTED, True); ws["G5"].alignment = LEFTW
    ws.merge_cells("B6:P6")
    ws["B6"] = f'=BIZ&"  ·  "&VLOOKUP("M"&MOD(SELKEY,100),KAMUS,LANG_COL,FALSE)&" "&INT(SELKEY/100)'
    ws["B6"].font = F(12, True, PRI); ws.row_dimensions[6].height = 24
    def tile(r, c0, title_key, value_f, sub_f, fmt, accent=PRI):
        c1 = c0 + 2
        for rr in range(r, r + 4):
            for cc in range(c0, c1 + 1):
                ws.cell(rr, cc).fill = fill("FFFFFF" if rr > r else accent)
                ws.cell(rr, cc).border = Border(left=thin if cc == c0 else None, right=thin if cc == c1 else None,
                                                top=thin if rr == r else None, bottom=thin if rr == r + 3 else None)
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        ws.merge_cells(start_row=r + 1, start_column=c0, end_row=r + 2, end_column=c1)
        ws.merge_cells(start_row=r + 3, start_column=c0, end_row=r + 3, end_column=c1)
        t = ws.cell(r, c0, L(title_key)); t.font = F(9, True, "FFFFFF"); t.alignment = CENTER
        v = ws.cell(r + 1, c0, value_f); v.font = F(19, True, NAVY); v.alignment = CENTER; v.number_format = fmt
        s = ws.cell(r + 3, c0, sub_f); s.font = F(8, False, MUTED, True); s.alignment = CENTER
    PL = "$T$7"
    sis = f"IF({PL}=0,0,SUM(INDEX(HT_SISA,({PL}-1)*{N_EMP}+1):INDEX(HT_SISA,({PL}-1)*{N_EMP}+{N_EMP})))"
    kp = [("KP_KOTOR", "SUMIFS(HT_KOTOR,HT_MKEY,SELKEY)"), ("KP_DIB", "SUMIFS(HT_DIB,HT_MKEY,SELKEY)"),
          ("KP_HADIR", "SUMIFS(HT_HADIR,HT_MKEY,SELKEY)"), ("KP_WORK", "SUMIFS(HT_WORK,HT_MKEY,SELKEY)"),
          ("KP_JAM", "SUMIFS(HT_LJAM,HT_MKEY,SELKEY)"), ("KP_PCS", "SUMIFS(HT_LPCS,HT_MKEY,SELKEY)"),
          ("KP_TELAT", "SUMIFS(HT_TELAT,HT_MKEY,SELKEY)"), ("KP_ALPA", "SUMIFS(HT_ALPA,HT_MKEY,SELKEY)"),
          ("KP_KB", "SUMIFS(KB_JML,KB_JEN,1,KB_MKEY,SELKEY)"), ("KP_SISA", sis),
          ("KP_OMZ", "SUMIFS(OMZ_VAL,OMZ_KEY,SELKEY)"), ("KP_ACT", f"COUNTIF($Y$38:$Y${37 + N_EMP},\">0\")"),
          ("KP_PK", "SUMIFS(HT_PK,HT_MKEY,SELKEY)")]
    for i, (nm, f_) in enumerate(kp):
        r = 8 + i
        ws[f"S{r}"] = nm; ws[f"T{r}"] = "=" + f_
        name(nm, f"{q(SDB)}!$T${r}")
    tile(8, 2, "k_kotor", "=KP_KOTOR", f'=CUR&" · "&{lab("ks_kotor")}', mfmt, PRI)
    tile(8, 6, "k_dib", "=KP_DIB", f'=CUR&" · "&{lab("ks_dib")}', mfmt, ACC)
    tile(8, 10, "k_act", "=KP_ACT", L("ks_act"), "#,##0", TEAL)
    tile(8, 14, "k_hadir", "=IF(KP_WORK>0,KP_HADIR/KP_WORK,0)", f'=KP_HADIR&" / "&KP_WORK&" "&{lab("ks_hadir")}', pct, TEAL)
    tile(13, 2, "k_lembur", "=KP_JAM", f'=IF(KP_PCS>0,FIXED(KP_PCS,0)&" pcs · ","")&{lab("ks_lembur")}', '#,##0.#', PRI2)
    tile(13, 6, "k_telat", "=KP_TELAT", f'=KP_ALPA&" "&{lab("ks_alpa")}', "#,##0", RED)
    tile(13, 10, "k_kasbaru", "=KP_KB", f'=CUR&" · "&{lab("ks_kasbaru")}', mfmt, ACC)
    tile(13, 14, "k_kassisa", "=KP_SISA", f'=CUR&" · "&{lab("ks_kassisa2")}', mfmt, RED)
    for rr in (9, 10, 14, 15): ws.row_dimensions[rr].height = 17
    # ratio bar
    ws.row_dimensions[18].height = 26
    ws.merge_cells("B18:P18")
    ws["B18"] = (f'=IF(KP_OMZ>0,{lab("ratio_t")}&": "&ROUND(KP_KOTOR/KP_OMZ*100,1)&"% "&{lab("ratio_of")}&" "&{RP("KP_OMZ")}&"  ·  "'
                 f'&IF(KP_KOTOR/KP_OMZ<=RATIO,{lab("ratio_ok")},IF(KP_KOTOR/KP_OMZ<=RATIO+0.05,{lab("ratio_warn")},{lab("ratio_bad")}))'
                 f'&"  ("&{lab("ratio_lim")}&" "&ROUND(RATIO*100,0)&"%)",{lab("ratio_none")})')
    ws["B18"].font = F(11, True, NAVY); ws["B18"].alignment = LEFTC
    for cc in range(2, 17): ws.cell(18, cc).fill = fill(LILAC)
    ws["T30"] = "=IF(KP_OMZ>0,KP_KOTOR/KP_OMZ,0)"; ws["T31"] = "=RATIO"
    ws.conditional_formatting.add("B18:P18", FormulaRule(formula=["AND($T$30>0,$T$30>$T$31+0.05)"], fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add("B18:P18", FormulaRule(formula=["AND($T$30>0,$T$30>$T$31)"], fill=fill(AMB_L), font=Font(color=AMB, bold=True)))
    ws.conditional_formatting.add("B18:P18", FormulaRule(formula=["$T$30>0"], fill=fill(GRN_L), font=Font(color=GRN, bold=True)))
    # chart
    ws.merge_cells("B20:I20"); ws["B20"] = L("trend_title"); ws["B20"].font = F(11, True, PRI)
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = None
    ch.add_data(Reference(wsHT, min_col=64, min_row=4, max_row=16), titles_from_data=True)
    ch.add_data(Reference(wsHT, min_col=65, min_row=4, max_row=16), titles_from_data=True)
    ch.set_categories(Reference(wsHT, min_col=63, min_row=5, max_row=16))
    ch.series[0].graphicalProperties.solidFill = "9FA8DA"; ch.series[0].graphicalProperties.line.solidFill = "9FA8DA"
    ch.series[1].graphicalProperties.solidFill = ACC; ch.series[1].graphicalProperties.line.solidFill = ACC
    ch.legend.position = "b"; ch.height = 7.4; ch.width = 15.2; ch.gapWidth = 60
    ch.y_axis.numFmt = "#,##0"; ch.y_axis.majorGridlines = None; ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.add_chart(ch, "B21")
    # attention lists (K..P)
    ws.merge_cells("K20:P20"); ws["K20"] = L("att_kas"); ws["K20"].font = F(11, True, RED)
    ws.merge_cells("K27:P27"); ws["K27"] = L("att_telat"); ws["K27"].font = F(11, True, AMB)
    # per-employee table rows 38.. ; hidden helpers V..AA
    ws.merge_cells("B36:P36"); ws["B36"] = L("tb_title"); ws["B36"].font = F(11, True, PRI)
    cols_ = [("B", "D", "c_nama"), ("E", "F", "c_hadir_n"), ("G", "G", "c_telat"), ("H", "I", "c_alpa"), ("J", "J", "c_lj"),
             ("K", "K", "c_pcs"), ("L", "M", None), ("N", "N", None), ("O", "P", "c_kas_status")]
    hk_ = ["c_nama", "c_hadir_n", "c_telat", "c_alpa", "c_lj", "c_pcs", f'={lab("c_dib")}&" ("&CUR&")"', f'={lab("c_sisa")}&" ("&CUR&")"', "c_kas_status"]
    for (a_, b_, _), hk in zip(cols_, hk_):
        if a_ != b_: ws.merge_cells(f"{a_}37:{b_}37")
        header_row(ws, 37, [a_], [hk], height=30, color=PRI)
        for cc in range(ord(a_) - 64, ord(b_) - 63): ws.cell(37, cc).fill = fill(PRI)
    for e in range(1, N_EMP + 1):
        r = 37 + e
        sf = lambda rr: f"SUMIFS({rr},HT_E,{e},HT_MKEY,SELKEY)"
        ws[f"Y{r}"] = f"={sf('HT_ACT')}"
        ws[f"Z{r}"] = f"=IF({PL}=0,0,INDEX(HT_SISA,({PL}-1)*{N_EMP}+{e}))"
        ws[f"AA{r}"] = f'=IF(Z{r}>0,Z{r}+{e}/1000,"")'
        ws[f"AB{r}"] = f'=IF(Y{r}>0,IF({sf("HT_TELAT")}+{sf("HT_ALPA")}>0,{sf("HT_TELAT")}+2*{sf("HT_ALPA")}+{e}/1000,""),"")'
        show = f"OR($Y{r}>0,$Z{r}>0)"
        vals = [f'=IF({show},INDEX(EMP_NAMA,{e}),"")', f'=IF({show},{sf("HT_HADIR")},"")', f'=IF({show},{sf("HT_TELAT")},"")',
                f'=IF({show},{sf("HT_ALPA")},"")', f'=IF({show},{sf("HT_LJAM")},"")', f'=IF({show},{sf("HT_LPCS")},"")',
                f'=IF({show},{sf("HT_DIB")},"")', f'=IF({show},$Z{r},"")',
                f'=IF(NOT({show}),"",IF($Z{r}>0,{lab("kas_run")},IF({sf("HT_PK")}>0,{lab("lunas")},"–")))']
        for (a_, b_, _), v in zip(cols_, vals):
            if a_ != b_: ws.merge_cells(f"{a_}{r}:{b_}{r}")
            ws[f"{a_}{r}"] = v
            for cc in range(ord(a_) - 64, ord(b_) - 63):
                x = ws.cell(r, cc); x.border = BOX; x.font = F(10); x.fill = fill("FFFFFF" if e % 2 else CREAM)
        for a_ in "EGHJK": ws[f"{a_}{r}"].alignment = CENTER; ws[f"{a_}{r}"].number_format = '#,##0.#;-#,##0.#;"–"'
        ws[f"L{r}"].number_format = mfmt; ws[f"N{r}"].number_format = mfmt; ws[f"L{r}"].font = F(10, True, NAVY); ws[f"N{r}"].font = F(10, True, RED)
        ws[f"O{r}"].alignment = CENTER; ws[f"B{r}"].font = F(10, True, NAVY)
    ws.conditional_formatting.add(f"G38:I{37 + N_EMP}", FormulaRule(formula=['AND(ISNUMBER(G38),G38>=3)'], fill=fill(AMB_L), font=Font(color=AMB, bold=True)))
    yr = f"$AA$38:$AA${37 + N_EMP}"; zr = f"$AB$38:$AB${37 + N_EMP}"
    for k in range(1, 6):
        r = 20 + k; r2 = 27 + k
        ws[f"W{r}"] = f'=IFERROR(MATCH(LARGE({yr},{k}),{yr},0),"")'
        ws.merge_cells(f"K{r}:M{r}"); ws.merge_cells(f"N{r}:P{r}")
        ws[f"K{r}"] = f'=IF($W{r}="",IF({k}=1,{lab("att_none")},""),INDEX(EMP_NAMA,$W{r}))'
        ws[f"N{r}"] = f'=IF($W{r}="","",INDEX($Z$38:$Z${37 + N_EMP},$W{r}))'; ws[f"N{r}"].number_format = mfmt
        ws[f"W{r2}"] = f'=IFERROR(MATCH(LARGE({zr},{k}),{zr},0),"")'
        ws.merge_cells(f"K{r2}:M{r2}"); ws.merge_cells(f"N{r2}:P{r2}")
        ws[f"K{r2}"] = f'=IF($W{r2}="",IF({k}=1,{lab("att_none2")},""),INDEX(EMP_NAMA,$W{r2}))'
        ws[f"N{r2}"] = (f'=IF($W{r2}="","",INDEX($G$38:$G${37 + N_EMP},$W{r2})&" "&{lab("c_telat")}&" · "&INDEX($H$38:$H${37 + N_EMP},$W{r2})&" "&{lab("c_alpa")})')
        for rr, bg in ((r, "FFF5F5"), (r2, "FFF8EC")):
            for cc in range(11, 17):
                x = ws.cell(rr, cc); x.border = BOX; x.font = F(10); x.fill = fill(bg)
            ws[f"N{rr}"].alignment = RIGHTC
        ws[f"N{r}"].font = F(10, True, RED); ws[f"K{r}"].font = F(10, True, NAVY); ws[f"K{r2}"].font = F(10, True, NAVY)
    for col in ("S", "T", "W", "Y", "Z", "AA", "AB"): ws.column_dimensions[col].hidden = True
    ws.merge_cells(f"B{39 + N_EMP}:P{39 + N_EMP}"); ws[f"B{39 + N_EMP}"] = L("footer"); ws[f"B{39 + N_EMP}"].font = F(8, False, MUTED)
    ws.freeze_panes = "A7"
    protect(ws)

    # ======================= HOME =======================
    ws = wsH
    ws.sheet_view.showGridLines = False
    setw(ws, {"A": 3, "B": 12, "C": 12, "D": 12, "E": 2.5, "F": 12, "G": 12, "H": 12, "I": 2.5, "J": 12, "K": 12, "L": 12, "M": 3})
    for rr in range(1, 52):
        for cc in range(1, 14): ws.cell(rr, cc).fill = fill("FFFFFF")
    for cc in range(1, 14):
        for rr in (1, 2, 3, 4): ws.cell(rr, cc).fill = fill(PRI)
    for rr in (1, 2, 3, 4): ws.row_dimensions[rr].height = 16
    logo = XLImage(os.path.join(ASSETS, "readyku_logo_dark.png"))
    _w, _h = logo.width, logo.height; logo.height = 40; logo.width = int(40 * _w / _h)
    ws.add_image(logo, "B2")
    ws.merge_cells("H2:L3"); ws["H2"] = "Ready to use templates"; ws["H2"].font = F(10, False, "C5CAE9", True)
    ws["H2"].alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[6].height = 30; ws.row_dimensions[7].height = 20
    ws.merge_cells("B6:L7"); ws["B6"] = L("app_title"); ws["B6"].font = F(24, True, PRI); ws["B6"].alignment = LEFTC
    ws.merge_cells("B8:L8"); ws["B8"] = L("app_sub"); ws["B8"].font = F(10, False, MUTED); ws["B8"].alignment = LEFTW
    ws.row_dimensions[8].height = 40
    ws.row_dimensions[10].height = 28
    ws.merge_cells("B10:D10"); ws["B10"] = "Bahasa / Language"; ws["B10"].font = F(11, True, NAVY); ws["B10"].fill = fill(CREAM); ws["B10"].alignment = LEFTC
    for col in "CD": ws[f"{col}10"].fill = fill(CREAM)
    ws["F10"] = lang
    ws["F10"].font = F(14, True, NAVY); ws["F10"].fill = fill("FFE7B8"); ws["F10"].alignment = CENTER; ws["F10"].protection = UNLOCK
    ws["F10"].border = MEDBOX
    add_dv(ws, "F10", '"ID,EN"', "Pilih bahasa", "Choose language")
    ws.merge_cells("G10:L10"); ws["G10"] = L("lang_hint"); ws["G10"].font = F(10, True, ACC); ws["G10"].alignment = LEFTC
    ws.merge_cells("B11:D11"); ws["B11"] = L("biz_label"); ws["B11"].font = F(10, True, NAVY); ws["B11"].fill = fill(CREAM); ws["B11"].alignment = LEFTC
    for col in "CD": ws[f"{col}11"].fill = fill(CREAM)
    ws.merge_cells("F11:L11")
    for col in "FGHIJKL":
        x = ws[f"{col}11"]; x.fill = fill("FFE7B8"); x.protection = UNLOCK
        x.border = Border(top=med, bottom=med, left=med if col == "F" else None, right=med if col == "L" else None)
    ws["F11"] = ("Warung Makan Bu Sri" if not en else "Bu Sri's Eatery") if sample else None
    ws["F11"].font = F(12, True, NAVY); ws["F11"].alignment = LEFTC
    ws.row_dimensions[11].height = 24
    ws["B13"] = L("menu"); ws["B13"].font = F(10, True, MUTED)
    btns = [("btn_set", "d_set", SS, NAVY), ("btn_emp", "d_emp", SKY, ACC), ("btn_ab", "d_ab", SAB, ACC),
            ("btn_lb", "d_lb", SLB, ACC), ("btn_kb", "d_kb", SKB, ACC), ("btn_gj", "d_gj", SGJ, TEAL),
            ("btn_sl", "d_sl", SSL, TEAL), ("btn_tt", "d_tt", STT, TEAL), ("btn_thr", "d_thr", STH, PRI2),
            ("btn_dash", "d_dash", SDB, PRI), ("btn_rk", "d_rk", SRK, PRI2)]
    for i, (bk, dk, target, colr) in enumerate(btns):
        row0 = 14 + (i // 3) * 4
        c0 = [2, 6, 10][i % 3]
        ws.merge_cells(start_row=row0, start_column=c0, end_row=row0 + 1, end_column=c0 + 2)
        for rr in (row0, row0 + 1):
            for cc in range(c0, c0 + 3): ws.cell(rr, cc).fill = fill(colr)
        b = ws.cell(row0, c0, L(bk)); b.font = F(13, True, "FFFFFF"); b.alignment = CENTER
        link(b, target)
        ws.merge_cells(start_row=row0 + 2, start_column=c0, end_row=row0 + 2, end_column=c0 + 2)
        dd = ws.cell(row0 + 2, c0, L(dk)); dd.font = F(9, False, MUTED); dd.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
        ws.row_dimensions[row0].height = 22; ws.row_dimensions[row0 + 1].height = 22; ws.row_dimensions[row0 + 2].height = 30
    ws["B31"] = L("qs_title"); ws["B31"].font = F(10, True, MUTED)
    for i in range(4):
        rr = 32 + i; ws.row_dimensions[rr].height = 32
        n = ws.cell(rr, 2, i + 1); n.font = F(12, True, NAVY); n.fill = fill(GOLD); n.alignment = CENTER
        ws.merge_cells(start_row=rr, start_column=3, end_row=rr, end_column=12)
        t = ws.cell(rr, 3, L(f"qs{i + 1}")); t.font = F(10); t.alignment = LEFTW
    ws.merge_cells("B37:L37"); ws["B37"] = L("legend"); ws["B37"].font = F(9, True, ACC); ws["B37"].fill = fill(CREAM)
    ws.merge_cells("B38:L39"); ws["B38"] = L("footer2"); ws["B38"].font = F(8, False, MUTED, True); ws["B38"].alignment = LEFTW
    ws.row_dimensions[38].height = 18; ws.row_dimensions[39].height = 18
    ws.merge_cells("B41:L41"); ws["B41"] = L("footer"); ws["B41"].font = F(9, True, NAVY)
    protect(ws)

    # ---------- print setup ----------
    portrait = (wsH, wsSl, wsT, wsTh)
    for w in (wsH, wsD, wsK, wsA, wsL, wsB, wsG, wsSl, wsT, wsTh, wsR, wsS):
        w.page_setup.orientation = "portrait" if w in portrait else "landscape"
        w.page_setup.paperSize = w.PAPERSIZE_A4
        w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
        w.print_options.horizontalCentered = True
        w.page_margins.left = w.page_margins.right = 0.4
        w.oddFooter.center.text = "Readyku – readyku.id   &P / &N"
    wsK.print_title_rows = "5:5"; wsB.print_title_rows = "5:5"; wsA.print_title_rows = "5:6"; wsL.print_title_rows = "5:6"
    wsD.print_area = f"A1:Q{39 + N_EMP}"; wsG.print_area = f"A1:V{T1 + 14}"; wsSl.print_area = "A1:G46"; wsT.print_area = f"A1:I{rt2 + 5}"
    wsTh.print_area = f"A1:L{rt3}"; wsR.print_area = f"A1:{CL(3 + N_MON)}{rt4}"
    if os.environ.get("RENDER"):
        rows_e = 6 + len(SD.EMPS) + 1
        areas = {wsH: "A1:M41", wsD: "A1:Q48", wsK: f"A1:U{rows_e}", wsA: "A1:N26", wsL: "A1:N26", wsB: "A1:M24",
                 wsG: f"A1:V{14 + 9 + 1}", wsSl: "A1:K46", wsT: "A1:I20", wsTh: "A1:L20", wsR: f"A1:{CL(3 + N_MON)}18", wsS: "A1:N47"}
        for w, a in areas.items():
            w.print_area = a; w.print_title_rows = None; w.page_setup.fitToHeight = 1
            w.oddFooter.center.text = ""
            w.page_margins.top = w.page_margins.bottom = 0.2; w.page_margins.left = w.page_margins.right = 0.2
            w.page_setup.orientation = "landscape"
        if sample:
            ne = len(SD.EMPS)
            for rr in range(T0 + ne, T1 + 1): wsG.row_dimensions[rr].hidden = True
            wsG.print_area = f"A1:V{rc + 11}"
            for rr in range(9 + ne, 9 + N_EMP): wsT.row_dimensions[rr].hidden = True
            wsT.print_area = f"A1:I{rt2 + 5}"
            for rr in range(10 + ne, 10 + N_EMP): wsTh.row_dimensions[rr].hidden = True
            wsTh.print_area = f"A1:L{rt3}"
            for w in (wsA, wsL):
                w.row_dimensions.group(A0, A0 + (SD.REF - SD.D0).days - 13, hidden=True)
                w.print_area = f"A1:{CL(G1COL + 2)}{A0 + (SD.REF - SD.D0).days + 2}"
    wb.active = 0
    for w in wb.worksheets: w.sheet_view.tabSelected = (w is wsH)
    if os.environ.get("CROPS"):
        import json
        cm = json.loads(os.environ["CROPS"])
        first = None
        for w in wb.worksheets:
            if w.title in cm:
                w.print_area = cm[w.title]; w.print_title_rows = None
                w.page_setup.fitToHeight = 1; w.page_setup.fitToWidth = 1
                w.oddFooter.center.text = ""; w.print_options.horizontalCentered = False
                w.page_margins.top = w.page_margins.bottom = w.page_margins.left = w.page_margins.right = 0.1
                w.page_setup.orientation = "portrait" if w in (wsSl,) else "landscape"
                first = first or w
            else:
                w.sheet_state = "hidden"
                w.print_area = None
        wb.active = wb.worksheets.index(first)
        for w in wb.worksheets: w.sheet_view.tabSelected = (w is first)
    from openpyxl.workbook.properties import CalcProperties
    wb.calculation = CalcProperties(fullCalcOnLoad=True)
    wb.properties.creator = "Readyku (readyku.id)"
    wb.properties.title = "Readyku Absen & Gajian Karyawan UMKM"
    wb.save(out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
    print("saved", sys.argv[2])
