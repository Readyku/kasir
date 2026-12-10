"""Build Readyku #15 Kelola Kos & Kontrakan (no macros, Excel 2016+, bilingual)."""
import sys, os, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.formatting.rule import FormulaRule, DataBarRule
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.drawing.image import Image as XLImage
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.utils import get_column_letter as CL
from kamus import K
import sample_data as SD

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# ---------- theme: deep sea-blue + terracotta (rumah), Readyku navy/teal ----------
PRI, PRI2, ACC, NAVY, TEAL, GOLD = "1F5E78", "3F8FA8", "D9683A", "12263A", "0E7C6E", "F5A524"
CREAM, CREAM2, LILAC, GREY, LINE, MUTED = "F4F8FA", "E1ECF1", "E9F2F6", "F1F3F5", "D3DEE4", "56656E"
RED_L, AMB_L, GRN_L, BLU_L = "FDE2E1", "FFF1D6", "DDF3E8", "E3EEFF"
RED, AMB, GRN, BLU = "B42318", "9A5B00", "146C43", "1D4ED8"
FONT = "Arial"

N_UNIT, N_TEN, N_MON = SD.N_UNIT, SD.N_TEN, SD.N_MON
U0 = 6; U1 = U0 + N_UNIT - 1                    # Kamar / Meteran rows
E0 = 6; E1 = E0 + N_TEN - 1                     # Penghuni rows
P0 = 6; P1 = P0 + SD.N_PAY - 1                  # Pembayaran
TL0 = 6; TL1 = TL0 + SD.N_TL - 1                # Tagihan Lain
X0 = 6; X1 = X0 + SD.N_EX - 1                   # Pengeluaran
B0 = 14; B1 = B0 + N_TEN - 1                    # Tagihan bulan ini rows
MT0 = 5; MT1 = MT0 + N_MON - 1                  # month table (Hitung)
L0 = 60; L1 = L0 + N_TEN * N_MON - 1            # ledger rows (Hitung)
LS0 = 22                                        # settings lists
LASTC0 = 6 + N_MON + 2                          # Meteran hidden LAST grid start col
USEC0 = LASTC0 + N_MON                          # Meteran hidden USE grid start col

SH = "Home"; SDB = "Dashboard"; SBL = "Tagihan | Bills"; SKW = "Kuitansi | Receipt"; SKP = "Kartu Penghuni | Ledger"
SKR = "Kamar | Rooms"; STN = "Penghuni | Tenants"; SMT = "Meteran | Meter"; SPY = "Pembayaran | Payments"; STL = "Tagihan Lain | Extras"
SEX = "Pengeluaran | Expenses"; SLP = "Laporan | Report"; SS = "Pengaturan | Settings"; SKM = "Kamus"; SHT = "Hitung"

LC = dict(t="A", k="B", ms="C", key="D", on="E", d="F", cs="G", sewa="H", pro="I", due="J", occ="K", kwh="L", lis="M", lain="N", bill="O",
          pc="P", dl="Q", pd="R", den="S", tot="T", cum="U", pay="V", cpay="W", bal="X", ydue="Y", unp="Z", upc="AA", unit="AB", year="AC", occe="AD")
TEN_COLS = dict(NAMA="B", WA="C", KAMAR="D", IN="E", CYC="F", DEP="J", KONTRAK="L", OUT="M", STATUS="P", ON="X", U="Y", M="Z", INKEY="AC",
                OUTD="AD", PAYREF="AL", OWED="AN", NUNP="AO", OLD="AP", NEXT="AQ", NEXTAMT="AR", ACTKAMAR="AS", WA62="AT", ACT="AU",
                DEPCUT="AV", DEPRET="AW", DBKEY="AX", DEPHELD="AY", OWEDKEY="AZ", DUE7KEY="BA", KONKEY="BB")

def q(name): return f"'{name}'"
def lab(key):
    assert key in K, key
    return f'VLOOKUP("{key}",KAMUS,LANG_COL,FALSE)'
def L(key): return "=" + lab(key)
def MON(x): return f'VLOOKUP("m"&MONTH({x}),KAMUS,LANG_COL,FALSE)'
def DTXT(x): return f'DAY({x})&" "&{MON(x)}&" "&YEAR({x})'
def RP(x): return f'CURSYM&FIXED({x},0)'


def ENC(x):
    """URL-encode tanpa ENCODEURL (tidak ada di Excel Mac & Excel untuk web): SUBSTITUTE berantai untuk karakter yang muncul di pesan."""
    for a, b in [(" · ", " "), ("–", "-"), ("%", "%25"), ("&", "%26"), ("#", "%23"), ("+", "%2B"), ("?", "%3F"), (" ", "%20"), ("·", "%C2%B7"), ("–", "%E2%80%93"), ("—", "%E2%80%94"), ('""', "%22")]:
        x = f'SUBSTITUTE({x},"{a}","{b}")'
    return f'SUBSTITUTE({x},CHAR(10),"%0A")'

def fill(c): return PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
inp_side = Side(style="thin", color="8FB8C8")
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
    LIS, MODE = C["LIS"], C["MODE"]
    money = "#,##0"
    mfmt = '#,##0;-#,##0;"–"'
    pct = "0.0%"
    datefmt = "dd mmm yyyy"
    qtyf = '#,##0;-#,##0;"–"'

    wb = Workbook()
    wsH = wb.active; wsH.title = SH
    names = [SDB, SBL, SKW, SKP, SKR, STN, SMT, SPY, STL, SEX, SLP, SS, SKM, SHT]
    ws_ = {n: wb.create_sheet(n) for n in names}
    wsD, wsB, wsK, wsKP, wsR, wsN, wsM, wsP, wsT, wsE, wsL, wsS, wsKM, wsHT = (ws_[n] for n in names)
    tabs = {wsH: GOLD, wsD: PRI, wsB: TEAL, wsK: TEAL, wsKP: TEAL, wsR: ACC, wsN: ACC, wsM: ACC, wsP: ACC, wsT: ACC, wsE: ACC, wsL: PRI2, wsS: NAVY}
    for w, c in tabs.items(): w.sheet_properties.tabColor = c

    def name(n, ref): wb.defined_names[n] = DefinedName(n, attr_text=ref)
    def rng(sheet, col, r0, r1): return f"{q(sheet)}!${col}${r0}:${col}${r1}"
    def cell(sheet, a):
        col = "".join(ch for ch in a if ch.isalpha()); row = "".join(ch for ch in a if ch.isdigit())
        return f"{q(sheet)}!${col}${row}"
    cu = lambda k: f'={lab(k)}&CHAR(10)&"("&CURSYM&")"'

    def selbox(ws, r, c0, c1, value=None):
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        for cc in range(c0, c1 + 1):
            x = ws.cell(r, cc); x.fill = fill("FFE7B8"); x.protection = UNLOCK
            x.border = Border(top=med, bottom=med, left=med if cc == c0 else None, right=med if cc == c1 else None)
        x = ws.cell(r, c0); x.value = value; x.font = F(11, True, NAVY); x.alignment = LEFTC
        ws.row_dimensions[r].height = 26

    # ---------------- Kamus ----------------
    wsKM["A1"], wsKM["B1"], wsKM["C1"] = "key", "ID", "EN"
    for i, (k, (vid, ven)) in enumerate(K.items(), start=2):
        wsKM.cell(i, 1, k); wsKM.cell(i, 2, vid); wsKM.cell(i, 3, ven)
    name("KAMUS", f"{SKM}!$A$2:$C${len(K) + 1}")
    wsKM.sheet_state = "hidden"; protect(wsKM)

    # ---------------- names ----------------
    for n, col in [("UNIT_CODE", "B"), ("UNIT_LOK", "C"), ("UNIT_TIPE", "D"), ("UNIT_HARGA", "E"), ("UNIT_BARU", "F"), ("UNIT_MULAI", "G"),
                   ("UNIT_LIS", "H"), ("UNIT_PEN", "K"), ("UNIT_OCCT", "P"), ("UNIT_Q", "Q"), ("UNIT_NOWP", "S"), ("UNIT_EMPK", "U")]:
        name(n, rng(SKR, col, U0, U1))
    for n, col in TEN_COLS.items(): name("TEN_" + n, rng(STN, col, E0, E1))
    for n, col in [("PAY_DATE", "B"), ("PAY_NAMA", "C"), ("PAY_AMT", "D"), ("PAY_MET", "E"), ("PAY_TEN", "L"), ("PAY_MKEY", "M"), ("PAY_KW", "N"),
                   ("PAY_UNIT", "P"), ("PAY_YEAR", "Q"), ("PAY_NO", "G")]:
        name(n, rng(SPY, col, P0, P1))
    for n, col in [("TL_DATE", "B"), ("TL_JEN", "D"), ("TL_KET", "F"), ("TL_VAL", "H"), ("TL_TEN", "J"), ("TL_MKEY", "K"), ("TL_KW", "L")]:
        name(n, rng(STL, col, TL0, TL1))
    for n, col in [("EX_DATE", "B"), ("EX_CAT", "C"), ("EX_UNIT", "D"), ("EX_AMT", "F"), ("EX_MKEY", "J"), ("EX_YEAR", "K")]:
        name(n, rng(SEX, col, X0, X1))
    for n, col in [("MON_K", "A"), ("MON_START", "B"), ("MON_END", "C"), ("MON_KEY", "D"), ("MON_LABEL", "E")]:
        name(n, rng(SHT, col, MT0, MT1))
    for k, col in LC.items(): name("HT_" + k.upper(), rng(SHT, col, L0, L1))
    name("MTR_GRID", f"{q(SMT)}!$F${U0}:${CL(5 + N_MON)}${U1}")
    name("USE_GRID", f"{q(SMT)}!${CL(USEC0)}${U0}:${CL(USEC0 + N_MON - 1)}${U1}")
    name("CYC_LIST", rng(SS, "B", LS0, LS0 + 5)); name("CYC_M", rng(SS, "C", LS0, LS0 + 5))
    name("LOK_LIST", rng(SS, "E", LS0, LS0 + 9)); name("TIPE_LIST", rng(SS, "F", LS0, LS0 + 9))
    name("JEN_LIST", rng(SS, "H", LS0, LS0 + 9)); name("JEN_POT", rng(SS, "I", LS0, LS0 + 9))
    name("CAT_LIST", rng(SS, "K", LS0, LS0 + 11)); name("BAYAR_LIST", rng(SS, "M", LS0, LS0 + 5))

    # ======================= SETTINGS =======================
    ws = wsS
    LASTS = 14
    band(ws, "set_title", "set_desc", LASTS)
    setw(ws, {"B": 30, "C": 19, "D": 19, "E": 18, "F": 18, "G": 3, "H": 22, "I": 10, "J": 3, "K": 22, "L": 3, "M": 16, "N": 12, "O": 12})
    ws.merge_cells("B5:H5"); ws["B5"] = L("set_sec1"); ws["B5"].font = F(11, True, ACC)
    prof = [("set_addr", "h_addr", "Gg. Melati No. 8, Depok, Sleman" if sample else None, "@"),
            ("set_wa", "h_wa", "0812-3456-1100" if sample else None, "@"),
            ("set_rek", "h_rek", ("BCA 1234567890 a.n. Ratna Dewi" if not en else "BCA 1234567890 (Ratna Dewi)") if sample else None, "@"),
            ("set_cur", "h_cur", "Rp", "@"),
            ("set_start", "h_start", SD.D0 if sample else dt.date(2027, 1, 1), datefmt),
            ("set_ref", "h_ref", SD.REF if sample else None, datefmt),
            ("set_mode", "h_mode", MODE[0], "@"),
            ("set_fixd", "h_fixd", 5, "0"),
            ("set_grace", "h_grace", 3, "0"),
            ("set_denda", "h_denda", 50000, "#,##0"),
            ("set_tarif", "h_tarif", 1500, "#,##0"),
            ("set_admin", "h_admin", 0, "#,##0")]
    for i, (lk, hk, val, fmt) in enumerate(prof):
        r = 6 + i
        ws.row_dimensions[r].height = 30 if hk in ("h_mode", "h_start", "h_denda") else 24
        a = ws.cell(r, 2, L(lk)); a.font = F(10, True); a.alignment = LEFTC; a.fill = fill(CREAM); a.border = BOX
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        b = ws.cell(r, 3, val); b.font = F(11, True, NAVY); b.border = INBOX; b.protection = UNLOCK; b.number_format = fmt; b.alignment = LEFTC
        ws.cell(r, 4).border = INBOX; ws.cell(r, 4).protection = UNLOCK
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=LASTS)
        h = ws.cell(r, 5, L(hk)); h.font = F(9, False, MUTED, True); h.alignment = LEFTW
    add_dv(ws, "C10 C11", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, "C12", '"' + ",".join(MODE) + '"', "Aturan jatuh tempo", "Due date rule")
    add_dv(ws, "C13", "1", "Tanggal 1–28", "Day 1–28", kind="whole", op="between", f2="28")
    add_dv(ws, "C14", "0", "Hari toleransi (0–31)", "Grace days (0–31)", kind="whole", op="between", f2="31")
    add_dv(ws, "C15:C17", "0", "Angka ≥ 0", "Number ≥ 0", kind="decimal", op="greaterThanOrEqual")
    # lists
    ws.merge_cells(f"B{LS0 - 3}:N{LS0 - 3}"); ws[f"B{LS0 - 3}"] = L("set_sec2"); ws[f"B{LS0 - 3}"].font = F(11, True, ACC)
    ws.merge_cells(f"B{LS0 - 2}:N{LS0 - 2}"); ws[f"B{LS0 - 2}"] = L("set_list_hint"); ws[f"B{LS0 - 2}"].font = F(9, False, MUTED, True)
    ws[f"B{LS0 - 2}"].alignment = LEFTW; ws.row_dimensions[LS0 - 2].height = 40
    header_row(ws, LS0 - 1, list("BCEFHIKM"), ["c_siklus", "c_bln_siklus", "c_lokasi", "c_tipe", "c_jenis", "c_pot", "c_kat", "c_bayar"], height=30, color=PRI2)
    style_range(ws, ["B"], LS0, LS0 + 5, "input", "@", LEFTC); style_range(ws, ["C"], LS0, LS0 + 5, "input", "0", CENTER)
    style_range(ws, ["E", "F", "H"], LS0, LS0 + 9, "input", "@", LEFTC); style_range(ws, ["I"], LS0, LS0 + 9, "input", "@", CENTER)
    style_range(ws, ["K"], LS0, LS0 + 11, "input", "@", LEFTC); style_range(ws, ["M"], LS0, LS0 + 4, "input", "@", LEFTC)
    style_range(ws, ["M"], LS0 + 5, LS0 + 5, "calc", "@", LEFTC)
    for i, (lbl, m) in enumerate(C["CYC"]): ws[f"B{LS0 + i}"] = lbl; ws[f"C{LS0 + i}"] = m
    if sample:
        for i, v in enumerate(C["LOK"]): ws[f"E{LS0 + i}"] = v
        for i, v in enumerate(C["TIPE"]): ws[f"F{LS0 + i}"] = v
    for i, (lbl, p) in enumerate(C["JENIS"]): ws[f"H{LS0 + i}"] = lbl; ws[f"I{LS0 + i}"] = YES if p else NO
    for i, v in enumerate(C["CAT"]): ws[f"K{LS0 + i}"] = v
    for i, v in enumerate(C["BAY"][:4]): ws[f"M{LS0 + i}"] = v
    ws[f"M{LS0 + 5}"] = C["DEPCUT"]; ws[f"M{LS0 + 5}"].font = F(10, True, ACC)
    add_dv(ws, f"C{LS0}:C{LS0 + 5}", "1", "Jumlah bulan per siklus (1–24)", "Months per cycle (1–24)", kind="whole", op="between", f2="24")
    add_dv(ws, f"I{LS0}:I{LS0 + 9}", f'"{YES},{NO}"', "Ya = mengurangi tagihan", "Yes = reduces the bill")
    sysrows = [
        ("LANG_COL", '=IF(Home!$F$10="EN",3,2)'),
        ("CURSYM", '=IF($C$9="","",$C$9)'),
        ("BIZNAME", f'=IF(Home!$F$11="",{lab("biz_placeholder")},Home!$F$11)'),
        ("TGLMULAI", "=IF(ISNUMBER($C$10),DATE(YEAR($C$10),MONTH($C$10),1),DATE(2027,1,1))"),
        ("REF_D", "=IF(ISNUMBER($C$11),INT($C$11),TODAY())"),
        ("MODE_T", f'=IF($C$12="{MODE[1]}",1,0)'),
        ("FIXD", "=MAX(1,MIN(28,IF(ISNUMBER($C$13),INT($C$13),1)))"),
        ("GRACE", "=MAX(0,N($C$14))"),
        ("DENDA", "=MAX(0,N($C$15))"),
        ("TARIF", "=MAX(0,N($C$16))"),
        ("ADMFEE", "=MAX(0,N($C$17))"),
        ("ADDR", '=$C$6&""'), ("OWNWA", '=$C$7&""'), ("REKBAYAR", '=$C$8&""'),
        ("DEPCUT", f"=$M${LS0 + 5}&\"\""),
        ("FARD", "=2958465"),
        ("REFKEY", "=YEAR(REF_D)*100+MONTH(REF_D)"),
        ("REFK", "=IFERROR(MATCH(REFKEY,MON_KEY,0),IF(REF_D<TGLMULAI,1,36))"),
    ]
    ws["Y5"] = "SYSTEM"; ws["Y5"].font = F(8, True, MUTED)
    for i, (nm, f) in enumerate(sysrows):
        r = 6 + i
        ws[f"Y{r}"] = nm; ws[f"Z{r}"] = f
        ws[f"Y{r}"].font = F(8, False, MUTED); ws[f"Z{r}"].font = F(8, False, MUTED)
        name(nm, f"{q(SS)}!$Z${r}")
    for col in "PQRSTUVWXYZ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "A5"
    protect(ws)

    # ======================= HITUNG =======================
    ws = wsHT
    ws["A3"] = "MONTHS"; ws[f"A{L0 - 2}"] = "LEDGER"
    for i, h in enumerate(["k", "start", "end", "key", "label"]): ws.cell(4, 1 + i, h)
    for k in range(N_MON):
        r = MT0 + k
        ws[f"A{r}"] = k + 1
        ws[f"B{r}"] = f"=DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k},1)"
        ws[f"C{r}"] = f"=DATE(YEAR(TGLMULAI),MONTH(TGLMULAI)+{k + 1},1)-1"
        ws[f"D{r}"] = f"=YEAR(B{r})*100+MONTH(B{r})"
        ws[f"E{r}"] = f'={MON(f"B{r}")}&" "&YEAR(B{r})'
    for i, h in enumerate(LC.keys()): ws.cell(L0 - 1, 1 + i, h)
    c = LC; pen = q(STN) + "!"
    for t in range(1, N_TEN + 1):
        tp = E0 + t - 1
        P = lambda col: f"{pen}${col}${tp}"
        for k in range(N_MON):
            r = L0 + (t - 1) * N_MON + k
            g = lambda kk: f"{c[kk]}{r}"
            ws[f"A{r}"] = t; ws[f"B{r}"] = k
            ws[g("ms")] = f"=INDEX(MON_START,{k + 1})"
            ws[g("key")] = f"=INDEX(MON_KEY,{k + 1})"
            ws[g("on")] = f"={P('X')}"
            ON = f"{g('on')}=0"
            ws[g("d")] = f"=IF({ON},0,YEAR({g('ms')})*12+MONTH({g('ms')})-{P('AB')})"
            ws[g("cs")] = (f"=IF({ON},0,IF({g('d')}<0,0,IF(MOD({g('d')},{P('Z')})<>0,0,IF(EDATE({P('AA')},{g('d')})<{P('AD')},EDATE({P('AA')},{g('d')}),0))))")
            ws[g("sewa")] = f"=IF({g('cs')}=0,0,(IF({g('cs')}>={P('AG')},{P('AF')},{P('AE')})+{P('AH')})*{P('Z')})"
            ws[g("pro")] = f"=IF({ON},0,IF(AND({P('AI')}>0,{P('AC')}={g('key')}),{P('AI')},0))"
            ws[g("due")] = f"=IF({ON},0,IF({g('pro')}>0,{P('E')},IF({g('d')}>=0,EDATE({P('AA')},{g('d')}),0)))"
            if k == 0:
                ws[g("occ")] = "=0"; ws[g("kwh")] = "=0"
            else:
                ws[g("occ")] = f"=IF({ON},0,IF(AND({P('E')}<={g('ms')}-1,{P('AD')}>={g('ms')}-1),1,0))"
                ws[g("kwh")] = (f"=IF(OR({g('occ')}=0,{P('AJ')}=0),0,IF(AND({P('AC')}=INDEX(MON_KEY,{k}),ISNUMBER({P('AK')})),"
                                f"IF(INDEX(MTR_GRID,{P('Y')},{k})=\"\",0,MAX(0,INDEX(MTR_GRID,{P('Y')},{k})-{P('AK')})),INDEX(USE_GRID,{P('Y')},{k})))")
            ws[g("lis")] = f"=IF({g('kwh')}>0,{g('kwh')}*TARIF+ADMFEE,0)"
            if k == 0: ws[g("lain")] = f'=IF({ON},0,SUMIFS(TL_VAL,TL_TEN,$A{r},TL_DATE,"<="&INDEX(MON_END,1)))'
            else: ws[g("lain")] = f"=IF({ON},0,SUMIFS(TL_VAL,TL_TEN,$A{r},TL_MKEY,{g('key')}))"
            ws[g("bill")] = f"={g('sewa')}+{g('pro')}+{g('lis')}"
            prevU = "0" if k == 0 else f"{c['cum']}{r - 1}"
            prevW = "0" if k == 0 else f"{c['cpay']}{r - 1}"
            ws[g("pc")] = f"={prevU}+{g('bill')}"
            ws[g("dl")] = f"=IF({g('bill')}>0,{g('due')}+GRACE,0)"
            cond = f"AND(DENDA>0,{g('sewa')}+{g('pro')}>0,{g('dl')}<REF_D)"
            ws[g("pd")] = f"=IF({cond},SUMIFS(PAY_AMT,PAY_TEN,$A{r},PAY_DATE,\"<=\"&{g('dl')}),0)"
            ws[g("den")] = f"=IF({cond},IF({g('pd')}<{g('pc')}-0.5,DENDA,0),0)"
            ws[g("tot")] = f"={g('bill')}+{g('lain')}+{g('den')}"
            ws[g("cum")] = f"={prevU}+{g('tot')}"
            if k == 0: ws[g("pay")] = f'=IF({ON},0,SUMIFS(PAY_AMT,PAY_TEN,$A{r},PAY_DATE,"<="&INDEX(MON_END,1)))'
            else: ws[g("pay")] = f"=IF({ON},0,SUMIFS(PAY_AMT,PAY_TEN,$A{r},PAY_MKEY,{g('key')}))"
            ws[g("cpay")] = f"={prevW}+{g('pay')}"
            ws[g("bal")] = f"={g('cum')}-{g('cpay')}"
            ws[g("ydue")] = f"=IF({g('ms')}>REF_D,0,IF({g('due')}>REF_D,{g('lain')}+{g('den')},{g('tot')}))"
            ws[g("unp")] = f"=IF(AND({g('bill')}>0,{g('due')}<=REF_D,{P('AL')}<{g('pc')}-0.5),1,0)"
            ws[g("upc")] = f"=IF(AND({g('bill')}>0,{g('due')}>REF_D),1,0)"
            ws[g("unit")] = f"=IF({ON},0,{P('Y')})"
            ws[g("year")] = f"=INT({g('key')}/100)"
            me = f"MIN(DATE(YEAR({g('ms')}),MONTH({g('ms')})+1,1)-1,REF_D)"
            ws[g("occe")] = f"=IF(OR({ON},{g('ms')}>REF_D),0,IF(AND({P('E')}<={me},{P('AD')}>={me}),1,0))"
    # 12-month chart table (H..K rows 5..16)
    for i, h in enumerate(["key", "label", "in", "ex"]): ws.cell(4, 8 + i, h)
    ws["J4"] = L("k_in_s"); ws["K4"] = L("k_ex_s")
    for k in range(1, 13):
        r = 4 + k
        ws[f"H{r}"] = f"=YEAR(DATE(INT(SELKEY/100),MOD(SELKEY,100)-12+{k},1))*100+MONTH(DATE(INT(SELKEY/100),MOD(SELKEY,100)-12+{k},1))"
        ws[f"I{r}"] = f'=VLOOKUP("m"&MOD(H{r},100),KAMUS,LANG_COL,FALSE)&" "&RIGHT(INT(H{r}/100),2)'
        ws[f"J{r}"] = f'=SUMIFS(PAY_AMT,PAY_MKEY,H{r})'
        ws[f"K{r}"] = f"=SUMIFS(EX_AMT,EX_MKEY,H{r})"
    ws.sheet_state = "hidden"; protect(ws)

    # ======================= KAMAR =======================
    ws = wsR
    LASTR = 16
    band(ws, "km_title", "km_desc", LASTR)
    group_label(ws, "B4:I4", "grp_input"); group_label(ws, "J4:O4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFGHI"), ["c_kode", "c_lokasi", "c_tipe", cu("c_harga"), cu("c_baru"), "c_mulai", "c_listrik", "c_fas"], height=46)
    header_row(ws, 5, list("JKLMNO"), ["c_status", "c_penghuni_now", "c_sejak", "c_next", cu("c_sisa"), "c_check"], height=46, color=PRI2)
    setw(ws, {"B": 9, "C": 17, "D": 18, "E": 12, "F": 12, "G": 12, "H": 11, "I": 24, "J": 10, "K": 18, "L": 12, "M": 12, "N": 12, "O": 26})
    style_range(ws, list("BCDHI"), U0, U1, "input", "@", LEFTC)
    style_range(ws, list("EF"), U0, U1, "input", money, RIGHTC)
    style_range(ws, ["G"], U0, U1, "input", datefmt, CENTER)
    style_range(ws, list("JKO"), U0, U1, "calc", None, LEFTC)
    style_range(ws, list("LM"), U0, U1, "calc", datefmt, CENTER)
    style_range(ws, ["N"], U0, U1, "calc", mfmt, RIGHTC)
    for r in range(U0, U1 + 1):
        ws.row_dimensions[r].height = 20
        ws[f"B{r}"].font = F(10, True, NAVY)
        e = f'$B{r}=""'
        ws[f"P{r}"] = f'=IF({e},"",IFERROR(MATCH($B{r},TEN_ACTKAMAR,0),""))'
        ws[f"Q{r}"] = f'=IF({e},0,COUNTIF(TEN_ACTKAMAR,$B{r}))'
        ws[f"S{r}"] = f'=IF({e},0,IF(AND(ISNUMBER($G{r}),REF_D>=$G{r},N($F{r})>0),$F{r},N($E{r})))'
        ws[f"T{r}"] = f'=IF({e},0,SUMPRODUCT(MAX((TEN_KAMAR=$B{r})*(TEN_OUTD<REF_D)*TEN_OUTD)))'
        ws[f"U{r}"] = f'=IF(AND($B{r}<>"",$Q{r}=0),{r - U0 + 1},"")'
        ws[f"J{r}"] = f'=IF({e},"",IF($Q{r}>0,{lab("st_isi")},{lab("st_kosong")}))'
        ws[f"K{r}"] = f'=IF({e},"",IF($P{r}="","–",INDEX(TEN_NAMA,$P{r})))'
        ws[f"L{r}"] = f'=IF({e},"",IF($P{r}<>"",INDEX(TEN_IN,$P{r}),IF($T{r}>0,$T{r}+1,"")))'
        ws[f"M{r}"] = f'=IF($P{r}="","",INDEX(TEN_NEXT,$P{r}))'
        ws[f"N{r}"] = f'=IF($P{r}="","",INDEX(TEN_OWED,$P{r}))'
        ws[f"O{r}"] = (f'=IF({e},"",' + chk([
            (f'COUNTIF($B${U0}:$B${U1},$B{r})>1', "chk_k_dup"),
            (f'NOT(ISNUMBER($E{r}))', "chk_k_harga"),
            (f'ISNA(MATCH($H{r},{{"{LIS[0]}","{LIS[1]}","{LIS[2]}"}},0))', "chk_k_lis"),
            (f'AND(N($F{r})>0,NOT(ISNUMBER($G{r})))', "chk_k_mulai"),
            (f'$Q{r}>1', "chk_k_two")]) + ")")
        ws[f"J{r}"].font = F(10, True)
    if sample:
        for i, U in enumerate(SD.UNITS):
            r = U0 + i
            vals = [U[0], C["LOK"][U[1]], C["TIPE"][U[2]], U[3], U[4], U[5], LIS[U[6]], U[8] if en else U[7]]
            for col, v in zip("BCDEFGHI", vals): ws[f"{col}{r}"] = v
    add_dv(ws, f"C{U0}:C{U1}", "LOK_LIST", "Pilih atau ketik lokasi", "Pick or type a location", err=False)
    add_dv(ws, f"D{U0}:D{U1}", "TIPE_LIST", "Pilih atau ketik tipe", "Pick or type a type", err=False)
    add_dv(ws, f"E{U0}:F{U1}", "0", "Angka ≥ 0", "Number ≥ 0", kind="decimal", op="greaterThanOrEqual")
    add_dv(ws, f"G{U0}:G{U1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"H{U0}:H{U1}", f'"{LIS[0]},{LIS[1]},{LIS[2]}"', "Meteran = per kWh · Termasuk = sudah di sewa · Token = beli sendiri", "Meter = per kWh · Included = in rent · Token = prepaid by tenant")
    cf_check(ws, f"O{U0}:O{U1}", f"O{U0}")
    ws.conditional_formatting.add(f"J{U0}:J{U1}", FormulaRule(formula=[f'$Q{U0}>0'], font=Font(color=GRN, bold=True), fill=fill(GRN_L)))
    ws.conditional_formatting.add(f"J{U0}:J{U1}", FormulaRule(formula=[f'AND($B{U0}<>"",$Q{U0}=0)'], font=Font(color=RED, bold=True), fill=fill(RED_L)))
    ws.conditional_formatting.add(f"N{U0}:N{U1}", FormulaRule(formula=[f'AND(ISNUMBER($N{U0}),$N{U0}>0.5)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"B{U0}:B{U1}", FormulaRule(formula=[f'AND($B{U0}<>"",COUNTIF($B${U0}:$B${U1},$B{U0})>1)'], fill=fill(RED_L)))
    ws.merge_cells(f"B{U1 + 2}:O{U1 + 3}"); ws[f"B{U1 + 2}"] = L("km_note"); ws[f"B{U1 + 2}"].font = F(9, False, MUTED, True); ws[f"B{U1 + 2}"].alignment = LEFTW
    for col in "PQRSTU": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= PENGHUNI =======================
    ws = wsN
    LASTN = 23
    band(ws, "tn_title", "tn_desc", LASTN)
    group_label(ws, "B4:O4", "grp_input"); group_label(ws, "P4:V4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFGHIJKLMNO"), ["c_nama", "c_wa", "c_kamar", "c_masuk", "c_siklus", cu("c_khusus"), cu("c_tamb"), "c_tamb_ket", cu("c_dep"),
                                                "c_meter_in", "c_kontrak", "c_keluar", "c_depback", "c_note"], height=58)
    header_row(ws, 5, list("PQRSTUV"), ["c_status", "c_next", cu("c_nextamt"), cu("c_sisa"), "c_telat", cu("c_depret"), "c_check"], height=58, color=PRI2)
    setw(ws, {"B": 19, "C": 14, "D": 8, "E": 12, "F": 10, "G": 11, "H": 10, "I": 13, "J": 11, "K": 10, "L": 12, "M": 12, "N": 12, "O": 18,
              "P": 20, "Q": 12, "R": 12, "S": 12, "T": 8, "U": 12, "V": 28})
    style_range(ws, list("BCDFIO"), E0, E1, "input", "@", LEFTC)
    style_range(ws, list("ELMN"), E0, E1, "input", datefmt, CENTER)
    style_range(ws, list("GHJ"), E0, E1, "input", money, RIGHTC)
    style_range(ws, ["K"], E0, E1, "input", "#,##0", RIGHTC)
    style_range(ws, list("PV"), E0, E1, "calc", None, LEFTC)
    style_range(ws, ["Q"], E0, E1, "calc", datefmt, CENTER)
    style_range(ws, list("RSU"), E0, E1, "calc", mfmt, RIGHTC)
    style_range(ws, ["T"], E0, E1, "calc", qtyf, CENTER)
    for t in range(1, N_TEN + 1):
        r = E0 + t - 1
        ws.row_dimensions[r].height = 20
        ws[f"B{r}"].font = F(10, True, NAVY)
        hr0, hr1 = L0 + (t - 1) * N_MON, L0 + t * N_MON - 1
        HR = lambda col: f"{q(SHT)}!${LC[col]}${hr0}:${LC[col]}${hr1}"
        X = f"$X{r}"
        ws[f"X{r}"] = f'=IF(AND($B{r}<>"",ISNUMBER($E{r}),$D{r}<>""),IF(ISNUMBER(MATCH($D{r},UNIT_CODE,0)),1,0),0)'
        ws[f"Y{r}"] = f"=IF({X}=1,MATCH($D{r},UNIT_CODE,0),0)"
        ws[f"Z{r}"] = f'=IF($F{r}="",1,MAX(1,IFERROR(INDEX(CYC_M,MATCH($F{r},CYC_LIST,0)),1)))'
        ws[f"AA{r}"] = (f"=IF({X}=0,0,IF(MODE_T=0,$E{r},IF(DAY($E{r})<=FIXD,DATE(YEAR($E{r}),MONTH($E{r}),FIXD),"
                        f"DATE(YEAR($E{r}),MONTH($E{r})+1,FIXD))))")
        ws[f"AB{r}"] = f"=IF({X}=0,0,YEAR($AA{r})*12+MONTH($AA{r}))"
        ws[f"AC{r}"] = f"=IF({X}=0,0,YEAR($E{r})*100+MONTH($E{r}))"
        ws[f"AD{r}"] = f"=IF(ISNUMBER($M{r}),$M{r},FARD)"
        newok = f"AND(N(INDEX(UNIT_BARU,$Y{r}))>0,ISNUMBER(INDEX(UNIT_MULAI,$Y{r})))"
        ws[f"AE{r}"] = f"=IF({X}=0,0,IF(N($G{r})>0,$G{r},N(INDEX(UNIT_HARGA,$Y{r}))))"
        ws[f"AF{r}"] = f"=IF({X}=0,0,IF(N($G{r})>0,$G{r},IF({newok},INDEX(UNIT_BARU,$Y{r}),$AE{r})))"
        ws[f"AG{r}"] = f"=IF({X}=0,FARD,IF(N($G{r})>0,FARD,IF({newok},INDEX(UNIT_MULAI,$Y{r}),FARD)))"
        ws[f"AH{r}"] = f"=N($H{r})"
        ws[f"AI{r}"] = (f"=IF(OR({X}=0,MODE_T=0),0,IF($E{r}<$AA{r},ROUND((IF($E{r}>=$AG{r},$AF{r},$AE{r})+$AH{r})*($AA{r}-$E{r})/($AA{r}-EDATE($AA{r},-1)),-3),0))")
        ws[f"AJ{r}"] = f'=IF({X}=0,0,IF(INDEX(UNIT_LIS,$Y{r})="{LIS[0]}",1,0))'
        ws[f"AK{r}"] = f'=IF(ISNUMBER($K{r}),$K{r},"")'
        ws[f"AL{r}"] = f'=IF($B{r}="",0,SUMIFS(PAY_AMT,PAY_TEN,{t},PAY_DATE,"<="&REF_D))'
        ws[f"AM{r}"] = f"=IF({X}=0,0,SUM({HR('ydue')}))"
        ws[f"AN{r}"] = f"=IF({X}=0,0,$AM{r}-$AL{r})"
        ws[f"AO{r}"] = f"=IF({X}=0,0,SUM({HR('unp')}))"
        ws[f"AP{r}"] = f'=IF($AO{r}>0,INDEX({HR("due")},MATCH(1,{HR("unp")},0)),"")'
        ws[f"AQ{r}"] = f'=IF({X}=0,"",IFERROR(INDEX({HR("due")},MATCH(1,{HR("upc")},0)),""))'
        ws[f"AR{r}"] = f'=IF($AQ{r}="","",INDEX({HR("bill")},MATCH(1,{HR("upc")},0)))'
        ws[f"AU{r}"] = f"=IF({X}=0,0,IF(AND($E{r}<=REF_D,$AD{r}>=REF_D),1,0))"
        ws[f"AS{r}"] = f'=IF($AU{r}=1,$D{r},"")'
        sw = f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($C{r}," ",""),"-",""),"+",""),".",""),"(","")'
        ws[f"AT{r}"] = f'=IF($C{r}="","",IF(LEFT({sw},1)="0","62"&MID({sw},2,20),{sw}))'
        ws[f"AV{r}"] = f'=IF($B{r}="",0,SUMIFS(PAY_AMT,PAY_TEN,{t},PAY_MET,DEPCUT))'
        ws[f"AW{r}"] = f"=IF(N($J{r})=0,0,MAX(0,$J{r}-$AV{r}-MAX(0,$AN{r})))"
        ws[f"AX{r}"] = f"=IF(ISNUMBER($N{r}),YEAR($N{r})*100+MONTH($N{r}),0)"
        ws[f"AY{r}"] = f"=IF(AND(N($J{r})>0,NOT(ISNUMBER($N{r}))),$J{r}-$AV{r},0)"
        ws[f"AZ{r}"] = f'=IF(AND({X}=1,$AN{r}>0.5),$AN{r}+{t}/10000,"")'
        ws[f"BA{r}"] = f'=IF(AND({X}=1,ISNUMBER($AQ{r})),IF($AQ{r}-REF_D<=7,$AQ{r}+{t}/1000,""),"")'
        ws[f"BB{r}"] = f'=IF(AND($AU{r}=1,ISNUMBER($L{r})),IF(AND($L{r}>=REF_D,$L{r}-REF_D<=30),$L{r}+{t}/1000,""),"")'
        e = f'$B{r}=""'
        st = (f'IF($E{r}>REF_D,{lab("st_soon")},IF($AD{r}<REF_D,{lab("st_out")}&IF($AN{r}>0.5," · "&{lab("st_owe")}&" "&{RP(f"$AN{r}")},""),'
              f'IF($AN{r}>0.5,IF($AO{r}>=2,{lab("st_nunggak")}&" "&$AO{r}&" "&{lab("u_tagihan")},IF($AO{r}=1,{lab("st_telat")}&" "&(REF_D-$AP{r})&" "&{lab("u_hari")},{lab("st_belum")})),'
              f'IF($AN{r}<-0.5,{lab("st_lebih")},{lab("st_lunas")}))))')
        ws[f"P{r}"] = f'=IF({e},"",IF({X}=0,"–",{st}))'
        ws[f"Q{r}"] = f'=IF({X}=0,"",$AQ{r})'
        ws[f"R{r}"] = f'=IF({X}=0,"",$AR{r})'
        ws[f"S{r}"] = f'=IF({X}=0,"",$AN{r})'
        ws[f"T{r}"] = f'=IF(OR({X}=0,$AO{r}=0),"",REF_D-$AP{r})'
        ws[f"U{r}"] = f'=IF(OR({e},N($J{r})=0),"",$AW{r})'
        ws[f"V{r}"] = (f'=IF(AND({e},$D{r}="",$E{r}=""),"",' + chk([
            (e, "chk_n_nama"),
            (f'COUNTIF($B${E0}:$B${E1},$B{r})>1', "chk_n_dup"),
            (f'NOT(ISNUMBER(MATCH($D{r},UNIT_CODE,0)))', "chk_n_kamar"),
            (f'NOT(ISNUMBER($E{r}))', "chk_n_masuk"),
            (f'AND($F{r}<>"",ISNA(MATCH($F{r},CYC_LIST,0)))', "chk_n_siklus"),
            (f'AND(ISNUMBER($M{r}),$M{r}<$E{r})', "chk_n_tgl"),
            (f'AND($AU{r}=1,COUNTIF($AS${E0}:$AS${E1},$D{r})>1)', "chk_n_two"),
            (f'AND($AJ{r}=1,$E{r}>=TGLMULAI,NOT(ISNUMBER($K{r})))', "chk_n_meter"),
            (f'AND(N($J{r})>0,$AD{r}<REF_D,NOT(ISNUMBER($N{r})))', "chk_n_dep")]) + ")")
        ws[f"P{r}"].font = F(10, True)
    if sample:
        rd = SD.readings(); mi = SD._fix_meter_in(rd)
        for i, P_ in enumerate(SD.TENANTS):
            r = E0 + i
            tk = P_[7][li] if P_[7] else None
            vals = [P_[0], P_[1], P_[2], P_[3], C["CYC"][P_[4]][0], P_[5], P_[6], tk, P_[8], mi.get(P_[0], P_[9]), P_[10], P_[11], P_[13],
                    P_[14][li] if P_[14] else None]
            for col, v in zip("BCDEFGHIJKLMNO", vals): ws[f"{col}{r}"] = v
    add_dv(ws, f"D{E0}:D{E1}", "UNIT_CODE", "Pilih kamar dari sheet Kamar", "Choose a room from Rooms")
    add_dv(ws, f"E{E0}:E{E1} L{E0}:N{E1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"F{E0}:F{E1}", "CYC_LIST", "Siklus bayar. Kosong = Bulanan", "Pay cycle. Blank = monthly")
    add_dv(ws, f"G{E0}:H{E1} J{E0}:K{E1}", "0", "Angka ≥ 0", "Number ≥ 0", kind="decimal", op="greaterThanOrEqual")
    cf_check(ws, f"V{E0}:V{E1}", f"V{E0}")
    ws.conditional_formatting.add(f"B{E0}:V{E1}", FormulaRule(formula=[f'AND(ISNUMBER($M{E0}),$M{E0}<REF_ROW_REF)'.replace("REF_ROW_REF", "$Z$2")],
                                                              font=Font(color="9AA0B4", italic=True)))
    ws["Z2"] = "=REF_D"; ws["Z2"].font = F(8, False, "FFFFFF")
    ws.conditional_formatting.add(f"P{E0}:P{E1}", FormulaRule(formula=[f'$S{E0}>0.5'], font=Font(color=RED, bold=True), fill=fill(RED_L)))
    ws.conditional_formatting.add(f"P{E0}:P{E1}", FormulaRule(formula=[f'AND($X{E0}=1,$S{E0}<=0.5,$AU{E0}=1)'], font=Font(color=GRN, bold=True)))
    ws.conditional_formatting.add(f"B{E0}:B{E1}", FormulaRule(formula=[f'AND($B{E0}<>"",COUNTIF($B${E0}:$B${E1},$B{E0})>1)'], fill=fill(RED_L)))
    ws.merge_cells(f"B{E1 + 2}:V{E1 + 4}"); ws[f"B{E1 + 2}"] = L("tn_note"); ws[f"B{E1 + 2}"].font = F(9, False, MUTED, True); ws[f"B{E1 + 2}"].alignment = LEFTW
    for col in ["W"] + [CL(i) for i in range(24, 55)]: ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= METERAN =======================
    ws = wsM
    LASTM = 5 + N_MON + 2
    band(ws, "mt_title", "mt_desc", 16)
    for rr in (1, 2):
        for cc in range(17, LASTM + 1): ws.cell(rr, cc).fill = fill(PRI)
    group_label(ws, "B4:D4", "grp_auto", True); group_label(ws, f"F4:{CL(5 + N_MON)}4", "grp_read")
    header_row(ws, 5, list("BCDE"), ["c_kamar", "c_penghuni_now", "c_listrik", "c_awal"], height=34, color=PRI2)
    header_row(ws, 5, ["E"], ["c_awal"], height=34, color=PRI)
    for j in range(N_MON):
        col = CL(6 + j)
        x = ws[f"{col}5"]; x.value = f"=INDEX(MON_LABEL,{j + 1})"; x.font = F(9, True, "FFFFFF"); x.fill = fill(PRI); x.alignment = CENTER; x.border = BOX
        ws.column_dimensions[col].width = 9
    header_row(ws, 5, [CL(6 + N_MON)], ["c_check"], height=34, color=PRI2)
    setw(ws, {"B": 8, "C": 18, "D": 10, "E": 10, CL(6 + N_MON): 30})
    style_range(ws, list("BCD"), U0, U1, "calc", None, LEFTC)
    style_range(ws, ["E"] + [CL(6 + j) for j in range(N_MON)], U0, U1, "input", "#,##0", RIGHTC)
    style_range(ws, [CL(6 + N_MON)], U0, U1, "calc", None, LEFTC)
    for i in range(1, N_UNIT + 1):
        r = U0 + i - 1
        ws.row_dimensions[r].height = 19
        ws[f"B{r}"] = f'=IF(INDEX(UNIT_CODE,{i})="","",INDEX(UNIT_CODE,{i}))'
        ws[f"C{r}"] = f'=IF($B{r}="","",INDEX(UNIT_PEN,{i}))'
        ws[f"D{r}"] = f'=IF($B{r}="","",INDEX(UNIT_LIS,{i})&"")'
        ws[f"B{r}"].font = F(10, True, NAVY)
        for j in range(N_MON):
            Rc = f"{CL(6 + j)}{r}"
            prevL = f'IF($E{r}="","",$E{r})' if j == 0 else f"{CL(LASTC0 + j - 1)}{r}"
            ws[f"{CL(LASTC0 + j)}{r}"] = f'=IF({Rc}="",{prevL},{Rc})'
            ws[f"{CL(USEC0 + j)}{r}"] = f'=IF(OR({Rc}="",{prevL}=""),0,MAX(0,{Rc}-{prevL}))'
        lastm = f"INDEX($F{r}:${CL(5 + N_MON)}{r},REFK-1)"
        ws[f"{CL(6 + N_MON)}{r}"] = (f'=IF(OR($B{r}="",$D{r}<>"{LIS[0]}"),"",' + chk([
            (f'$E{r}=""', "chk_m_awal"),
            (f'IF(REFK>1,AND($C{r}<>"–",{lastm}=""),FALSE)', "chk_m_miss")]) + ")")
    if sample:
        rd = SD.readings()
        for i, U in enumerate(SD.UNITS):
            r = U0 + i
            if U[9] is not None: ws[f"E{r}"] = U[9]
            for k in range(N_MON):
                v = rd.get((i, k))
                if v is not None: ws[f"{CL(6 + k)}{r}"] = v
    add_dv(ws, f"E{U0}:{CL(5 + N_MON)}{U1}", "0", "Angka meteran (kWh)", "Meter reading (kWh)", kind="decimal", op="greaterThanOrEqual")
    cf_check(ws, f"{CL(6 + N_MON)}{U0}:{CL(6 + N_MON)}{U1}", f"{CL(6 + N_MON)}{U0}")
    ws.conditional_formatting.add(f"E{U0}:{CL(5 + N_MON)}{U1}", FormulaRule(formula=[f'AND($B{U0}<>"",$D{U0}<>"{LIS[0]}")'], fill=fill("EEF1F3"), font=Font(color="A0A8B0")))
    ws.conditional_formatting.add(f"F{U0}:F{U1}", FormulaRule(formula=[f'AND(ISNUMBER(F{U0}),ISNUMBER($E{U0}),F{U0}<$E{U0})'], fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"G{U0}:{CL(5 + N_MON)}{U1}", FormulaRule(formula=[f'AND(ISNUMBER(G{U0}),ISNUMBER({CL(LASTC0)}{U0}),G{U0}<{CL(LASTC0)}{U0})'],
                                                                         fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.merge_cells(f"B{U1 + 2}:P{U1 + 3}"); ws[f"B{U1 + 2}"] = L("mt_note"); ws[f"B{U1 + 2}"].font = F(9, False, MUTED, True); ws[f"B{U1 + 2}"].alignment = LEFTW
    for j in range(LASTC0, USEC0 + N_MON): ws.column_dimensions[CL(j)].hidden = True
    ws.freeze_panes = "F6"
    protect(ws)

    # ======================= LOG SHEETS (Pembayaran, Tagihan Lain, Pengeluaran) =======================
    ws = wsP
    band(ws, "py_title", "py_desc", 11)
    group_label(ws, "B4:F4", "grp_input"); group_label(ws, "G4:K4", "grp_auto", True)
    header_row(ws, 5, list("BCDEF"), ["c_tgl", "c_nama", cu("c_jml"), "c_bayar", "c_note"], height=40)
    header_row(ws, 5, list("GHIJK"), ["c_kw", "c_kamar", "c_bulan", cu("c_sisa_after"), "c_check"], height=40, color=PRI2)
    setw(ws, {"B": 12, "C": 20, "D": 13, "E": 14, "F": 24, "G": 19, "H": 8, "I": 10, "J": 13, "K": 42})
    style_range(ws, ["B"], P0, P1, "input", datefmt, CENTER); style_range(ws, list("CEF"), P0, P1, "input", "@", LEFTC)
    style_range(ws, ["D"], P0, P1, "input", money, RIGHTC)
    style_range(ws, list("GHIK"), P0, P1, "calc", None, LEFTC); style_range(ws, ["J"], P0, P1, "calc", '#,##0;-#,##0;"0"', RIGHTC)
    for r in range(P0, P1 + 1):
        ws[f"L{r}"] = f'=IF(OR($C{r}="",NOT(ISNUMBER($D{r}))),"",IFERROR(MATCH($C{r},TEN_NAMA,0),""))'
        ws[f"M{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"N{r}"] = f'=IF(AND($L{r}<>"",$L{r}=KW_T,$M{r}=KW_KEY),COUNTIFS($L${P0}:$L{r},KW_T,$M${P0}:$M{r},KW_KEY),"")'
        ws[f"O{r}"] = f"=IF($M{r}=0,0,IF($B{r}<TGLMULAI,1,IFERROR(MATCH($M{r},MON_KEY,0),0)))"
        ws[f"P{r}"] = f'=IF($L{r}="",0,INDEX(TEN_U,$L{r}))'
        ws[f"Q{r}"] = f"=INT($M{r}/100)"
        ws[f"G{r}"] = f'=IF(OR(NOT(ISNUMBER($B{r})),$C{r}=""),"","KW-"&$M{r}&"-"&RIGHT("000"&{r - P0 + 1},4))'
        ws[f"H{r}"] = f'=IF($L{r}="","",INDEX(TEN_KAMAR,$L{r}))'
        ws[f"I{r}"] = f'=IF($M{r}=0,"",VLOOKUP("m"&MOD($M{r},100),KAMUS,LANG_COL,FALSE)&" "&INT($M{r}/100))'
        b = f"($L{r}-1)*{N_MON}"
        kp = f"$O{r}"
        chg = f"INDEX(HT_CUM,{b}+{kp})-IF(AND(INDEX(HT_DL,{b}+{kp})>0,INDEX(HT_DL,{b}+{kp})>=$B{r}),INDEX(HT_DEN,{b}+{kp}),0)"
        paid = f'SUMIFS(PAY_AMT,PAY_TEN,$L{r},PAY_DATE,"<"&$B{r})+SUMIFS($D${P0}:$D{r},$L${P0}:$L{r},$L{r},$B${P0}:$B{r},$B{r})'
        ws[f"J{r}"] = f'=IF(OR($L{r}="",{kp}=0),"",{chg}-({paid}))'
        ws[f"K{r}"] = (f'=IF(AND($B{r}="",$C{r}="",$D{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_p_tgl"),
            (f'AND($C{r}<>"",ISNA(MATCH($C{r},TEN_NAMA,0)))', "chk_p_nama"),
            (f'OR(NOT(ISNUMBER($D{r})),N($D{r})<=0)', "chk_p_jml"),
            (f'{kp}=0', "chk_p_out")]).replace('"✓"', f'IF(AND(ISNUMBER($J{r}),$J{r}<-0.5),"✓ "&{lab("chk_p_lebih")},"✓")') + ")")
    if sample:
        for i, (d, t, a, m) in enumerate(SD.PAYS()):
            r = P0 + i
            ws[f"B{r}"] = d; ws[f"C{r}"] = SD.TENANTS[t][0]; ws[f"D{r}"] = a; ws[f"E{r}"] = C["BAY"][m]
    add_dv(ws, f"B{P0}:B{P1}", "36526", "Tanggal bayar", "Payment date", kind="date", op="greaterThan")
    add_dv(ws, f"C{P0}:C{P1}", "TEN_NAMA", "Pilih penghuni", "Choose a tenant")
    add_dv(ws, f"D{P0}:D{P1}", "0", "Jumlah > 0", "Amount > 0", kind="decimal", op="greaterThan")
    add_dv(ws, f"E{P0}:E{P1}", "BAYAR_LIST", "Cara bayar. Potong deposit = diambil dari deposit", "Method. From deposit = taken from the deposit", err=False)
    cf_check(ws, f"K{P0}:K{P1}", f"K{P0}")
    ws.conditional_formatting.add(f"J{P0}:J{P1}", FormulaRule(formula=[f'AND(ISNUMBER($J{P0}),$J{P0}>0.5)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"J{P0}:J{P1}", FormulaRule(formula=[f'AND(ISNUMBER($J{P0}),$J{P0}<=0.5)'], font=Font(color=GRN, bold=True)))
    for col in "LMNOPQ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    ws = wsT
    band(ws, "tl_title", "tl_desc", 9)
    group_label(ws, "B4:F4", "grp_input"); group_label(ws, "G4:I4", "grp_auto", True)
    header_row(ws, 5, list("BCDEF"), ["c_tgl", "c_nama", "c_jenis", cu("c_jml"), "c_ket"], height=40)
    header_row(ws, 5, list("GHI"), ["c_kamar", cu("c_nilai"), "c_check"], height=40, color=PRI2)
    setw(ws, {"B": 12, "C": 20, "D": 22, "E": 12, "F": 26, "G": 8, "H": 13, "I": 28})
    style_range(ws, ["B"], TL0, TL1, "input", datefmt, CENTER); style_range(ws, list("CDF"), TL0, TL1, "input", "@", LEFTC)
    style_range(ws, ["E"], TL0, TL1, "input", money, RIGHTC)
    style_range(ws, list("GI"), TL0, TL1, "calc", None, LEFTC); style_range(ws, ["H"], TL0, TL1, "calc", mfmt, RIGHTC)
    for r in range(TL0, TL1 + 1):
        ws[f"J{r}"] = f'=IF(OR($C{r}="",NOT(ISNUMBER($E{r}))),"",IFERROR(MATCH($C{r},TEN_NAMA,0),""))'
        ws[f"K{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"L{r}"] = f'=IF(AND($J{r}<>"",$J{r}=KW_T,$K{r}=KW_KEY),COUNTIFS($J${TL0}:$J{r},KW_T,$K${TL0}:$K{r},KW_KEY),"")'
        ws[f"M{r}"] = f'=IF($D{r}="",0,IFERROR(IF(INDEX(JEN_POT,MATCH($D{r},JEN_LIST,0))="{YES}",1,0),0))'
        ws[f"G{r}"] = f'=IF($J{r}="","",INDEX(TEN_KAMAR,$J{r}))'
        ws[f"H{r}"] = f'=IF($J{r}="","",IF($M{r}=1,-ABS($E{r}),$E{r}))'
        ws[f"I{r}"] = (f'=IF(AND($B{r}="",$C{r}="",$E{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_p_tgl"),
            (f'AND($C{r}<>"",ISNA(MATCH($C{r},TEN_NAMA,0)))', "chk_p_nama"),
            (f'$D{r}=""', "chk_t_jenis"),
            (f'NOT(ISNUMBER($E{r}))', "chk_p_jml"),
            (f'AND($B{r}>=TGLMULAI,ISNA(MATCH($K{r},MON_KEY,0)))', "chk_p_out")]) + ")")
    if sample:
        tid = {P_[0]: i for i, P_ in enumerate(SD.TENANTS)}
        for i, (d, nm, j, a, kid, ken) in enumerate(SD.LAIN):
            r = TL0 + i
            ws[f"B{r}"] = d; ws[f"C{r}"] = nm; ws[f"D{r}"] = C["JENIS"][j][0]; ws[f"E{r}"] = a; ws[f"F{r}"] = ken if en else kid
    add_dv(ws, f"B{TL0}:B{TL1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"C{TL0}:C{TL1}", "TEN_NAMA", "Pilih penghuni", "Choose a tenant")
    add_dv(ws, f"D{TL0}:D{TL1}", "JEN_LIST", "Jenis tagihan (Potongan mengurangi tagihan)", "Charge type (Discount reduces the bill)")
    add_dv(ws, f"E{TL0}:E{TL1}", "0", "Angka ≥ 0 (potongan cukup tulis positif)", "Number ≥ 0 (enter discounts as positive)", kind="decimal", op="greaterThanOrEqual")
    cf_check(ws, f"I{TL0}:I{TL1}", f"I{TL0}")
    ws.conditional_formatting.add(f"H{TL0}:H{TL1}", FormulaRule(formula=[f'AND(ISNUMBER($H{TL0}),$H{TL0}<0)'], font=Font(color=GRN, bold=True)))
    for col in "JKLM": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    ws = wsE
    band(ws, "ex_title", "ex_desc", 9)
    group_label(ws, "B4:G4", "grp_input"); group_label(ws, "H4:I4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFG"), ["c_tgl", "c_kat_s", "c_kamar_opt", "c_ket", cu("c_jml"), "c_bayar"], height=40)
    header_row(ws, 5, list("HI"), ["c_bulan", "c_check"], height=40, color=PRI2)
    setw(ws, {"B": 12, "C": 22, "D": 10, "E": 28, "F": 13, "G": 13, "H": 10, "I": 24})
    style_range(ws, ["B"], X0, X1, "input", datefmt, CENTER); style_range(ws, list("CDEG"), X0, X1, "input", "@", LEFTC)
    style_range(ws, ["F"], X0, X1, "input", money, RIGHTC); style_range(ws, list("HI"), X0, X1, "calc", None, LEFTC)
    for r in range(X0, X1 + 1):
        ws[f"J{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"K{r}"] = f"=INT($J{r}/100)"
        ws[f"H{r}"] = f'=IF($J{r}=0,"",VLOOKUP("m"&MOD($J{r},100),KAMUS,LANG_COL,FALSE)&" "&INT($J{r}/100))'
        ws[f"I{r}"] = (f'=IF(AND($B{r}="",$F{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_p_tgl"), (f'$C{r}=""', "chk_e_kat"), (f'NOT(ISNUMBER($F{r}))', "chk_p_jml")]) + ")")
    if sample:
        for i, (d, ci, u, kid, ken, a, bi) in enumerate(SD.expenses()):
            r = X0 + i
            ws[f"B{r}"] = d; ws[f"C{r}"] = C["CAT"][ci]; ws[f"D{r}"] = u; ws[f"E{r}"] = ken if en else kid; ws[f"F{r}"] = a; ws[f"G{r}"] = C["BAY"][bi]
    add_dv(ws, f"B{X0}:B{X1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"C{X0}:C{X1}", "CAT_LIST", "Kategori pengeluaran", "Expense category", err=False)
    add_dv(ws, f"D{X0}:D{X1}", "UNIT_CODE", "Isi bila biaya khusus satu kamar", "Fill when the cost is for one room")
    add_dv(ws, f"F{X0}:F{X1}", "0", "Jumlah > 0", "Amount > 0", kind="decimal", op="greaterThan")
    add_dv(ws, f"G{X0}:G{X1}", "BAYAR_LIST", "Cara bayar", "Method", err=False)
    cf_check(ws, f"I{X0}:I{X1}", f"I{X0}")
    for col in "JK": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= TAGIHAN BULAN INI =======================
    ws = wsB
    LASTB = 18
    band(ws, "bl_title", "bl_desc", LASTB)
    setw(ws, {"B": 4.5, "C": 7, "D": 18, "E": 9, "F": 11, "G": 11, "H": 6, "I": 10, "J": 9, "K": 8, "L": 10, "M": 12, "N": 11, "O": 11, "P": 21, "Q": 10, "R": 3})
    ws["B5"] = L("c_periode"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    ws.merge_cells("B5:C5")
    selbox(ws, 5, 4, 6)
    add_dv(ws, "D5", "MON_LABEL", "Pilih bulan. Kosong = bulan ini", "Choose a month. Blank = this month")
    ws.merge_cells("G5:Q5"); ws["G5"] = f'="◀ "&{lab("bl_now")}&": "&INDEX(MON_LABEL,REFK)'; ws["G5"].font = F(9, True, TEAL); ws["G5"].alignment = LEFTC
    ws["Z5"] = '=IF($D$5="",REFK,IFERROR(MATCH($D$5,MON_LABEL,0),REFK))'; name("BL_M", f"{q(SBL)}!$Z$5")
    ws.merge_cells("B6:Q6"); ws.row_dimensions[6].height = 22
    ws["B6"] = f'=BIZNAME&"  ·  "&INDEX(MON_LABEL,BL_M)&"  ·  "&{lab("st_today")}&" "&{DTXT("REF_D")}'
    ws["B6"].font = F(11, True, PRI)
    def tile(ws_, r, c0, c1, title_key, value_f, fmt, accent=PRI, sub_f=None, big=16):
        for rr in range(r, r + 3):
            for cc in range(c0, c1 + 1):
                ws_.cell(rr, cc).fill = fill("FFFFFF" if rr > r else accent)
                ws_.cell(rr, cc).border = Border(left=thin if cc == c0 else None, right=thin if cc == c1 else None,
                                                 top=thin if rr == r else None, bottom=thin if rr == r + 2 else None)
        for rr in range(r, r + 3): ws_.merge_cells(start_row=rr, start_column=c0, end_row=rr, end_column=c1)
        t_ = ws_.cell(r, c0, L(title_key)); t_.font = F(9, True, "FFFFFF"); t_.alignment = CENTER
        v = ws_.cell(r + 1, c0, value_f); v.font = F(big, True, NAVY); v.alignment = CENTER; v.number_format = fmt
        s = ws_.cell(r + 2, c0, sub_f if sub_f else "=CURSYM"); s.font = F(8, False, MUTED, True); s.alignment = CENTER
    T0, T1 = B0, B1
    tile(ws, 8, 2, 5, "k_tagihan", f"=SUM(AH{T0}:AH{T1})", mfmt, PRI)
    tile(ws, 8, 6, 8, "k_dibayar", f"=SUM(N{T0}:N{T1})", mfmt, TEAL)
    tile(ws, 8, 9, 11, "k_sisa", f'=SUMIF(O{T0}:O{T1},">0")', mfmt, RED)
    tile(ws, 8, 12, 14, "k_lunas", f'=COUNTIF(AI{T0}:AI{T1},1)', "0", GRN, f'="/ "&COUNT(AF{T0}:AF{T1})&" "&{lab("u_org")}')
    tile(ws, 8, 15, 17, "k_telat", f'=COUNTIF(AI{T0}:AI{T1},3)', "0", ACC, f'={lab("u_org")}')
    ws.row_dimensions[9].height = 26
    hdr = ["c_no", "c_kamar", "c_nama", "c_siklus_s", "c_due", cu("c_sewa"), "c_kwh", cu("c_lis_rp"), cu("c_lain"), cu("c_denda"), cu("c_sisa_lalu"),
           cu("c_harus"), cu("c_dibayar"), cu("c_sisa2"), "c_status", "c_send"]
    header_row(ws, 13, list("BCDEFGHIJKLMNOPQ"), hdr, height=48, color=PRI)
    for col in "LMNO": ws[f"{col}13"].fill = fill(ACC)
    style_range(ws, list("BCDE"), T0, T1, "calc", None, CENTER)
    style_range(ws, ["F"], T0, T1, "calc", datefmt, CENTER)
    style_range(ws, list("GIJKLMNO"), T0, T1, "calc", mfmt, RIGHTC)
    style_range(ws, ["H"], T0, T1, "calc", qtyf, CENTER)
    style_range(ws, list("PQ"), T0, T1, "calc", None, LEFTC)
    for i in range(1, N_TEN + 1):
        r = T0 + i - 1
        ws.row_dimensions[r].height = 20
        # per-tenant helpers (row i = tenant i)
        ws[f"AA{r}"] = f"=({i}-1)*{N_MON}+BL_M"
        prevX = f"IF(BL_M=1,0,INDEX(HT_BAL,$AA{r}-1))"
        ws[f"AB{r}"] = (f"=IF(INDEX(TEN_ON,{i})=0,0,IF(OR(AND(INDEX(TEN_IN,{i})<=INDEX(MON_END,BL_M),INDEX(TEN_OUTD,{i})>=INDEX(MON_START,BL_M)),"
                        f"INDEX(HT_TOT,$AA{r})<>0,INDEX(HT_PAY,$AA{r})<>0,ABS({prevX})>0.5),1,0))")
        ws[f"AC{r}"] = f'=IF($AB{r}=1,INDEX(TEN_U,{i})*1000+{i},"")'
        # display row i
        ws[f"AD{r}"] = f'=IFERROR(SMALL($AC${T0}:$AC${T1},{i}),"")'
        ws[f"AE{r}"] = f'=IF($AD{r}="","",MOD($AD{r},1000))'
        ws[f"AF{r}"] = f'=IF($AE{r}="","",($AE{r}-1)*{N_MON}+BL_M)'
        sh = f'$AF{r}=""'
        V = lambda kk: f"INDEX(HT_{kk.upper()},$AF{r})"
        pX = f"IF(BL_M=1,0,INDEX(HT_BAL,$AF{r}-1))"
        ws[f"AG{r}"] = f'=IF({sh},"",{pX})'
        ws[f"AH{r}"] = f'=IF({sh},"",{V("tot")})'
        ws[f"B{r}"] = f'=IF({sh},"",{i})'
        ws[f"C{r}"] = f'=IF({sh},"",INDEX(TEN_KAMAR,$AE{r}))'
        ws[f"D{r}"] = f'=IF({sh},"",INDEX(TEN_NAMA,$AE{r}))'
        ws[f"E{r}"] = f'=IF({sh},"",IF(INDEX(TEN_CYC,$AE{r})="",INDEX(CYC_LIST,1),INDEX(TEN_CYC,$AE{r})))'
        ws[f"F{r}"] = f'=IF({sh},"",IF({V("bill")}=0,"",{V("due")}))'
        ws[f"G{r}"] = f'=IF({sh},"",{V("sewa")}+{V("pro")})'
        ws[f"H{r}"] = f'=IF({sh},"",{V("kwh")})'
        ws[f"I{r}"] = f'=IF({sh},"",{V("lis")})'
        ws[f"J{r}"] = f'=IF({sh},"",{V("lain")})'
        ws[f"K{r}"] = f'=IF({sh},"",{V("den")})'
        ws[f"L{r}"] = f'=IF({sh},"",$AG{r})'
        ws[f"M{r}"] = f'=IF({sh},"",$AG{r}+$AH{r})'
        ws[f"N{r}"] = f'=IF({sh},"",{V("pay")})'
        ws[f"O{r}"] = f'=IF({sh},"",{V("bal")})'
        # status code AI: 1 lunas, 2 belum jatuh tempo, 3 telat, 4 belum lunas (future/other)
        ws[f"AI{r}"] = (f'=IF({sh},"",IF($O{r}<=0.5,1,IF(AND({V("due")}>REF_D,$AG{r}<=0.5),2,IF(INDEX(MON_START,BL_M)>REF_D,4,3))))')
        old = f"INDEX(TEN_OLD,$AE{r})"
        ws[f"P{r}"] = (f'=IF({sh},"",CHOOSE($AI{r},IF($O{r}<-0.5,{lab("st_lebih")},{lab("st_lunas")}),{lab("st_due")}&" "&DAY({V("due")})&" "&{MON(V("due"))},'
                       f'IF(INDEX(TEN_NUNP,$AE{r})>=2,{lab("st_nunggak")}&" "&INDEX(TEN_NUNP,$AE{r})&" "&{lab("u_tagihan")},IF(ISNUMBER({old}),{lab("st_telat")}&" "&(REF_D-{old})&" "&{lab("u_hari")},{lab("st_belum")})),{lab("st_belum")}))')
        nm = f"INDEX(TEN_NAMA,$AE{r})"; km = f"INDEX(TEN_KAMAR,$AE{r})"; mon = "INDEX(MON_LABEL,BL_M)"
        msg_b = (f'{lab("wa_hi")}&" "&{nm}&", "&{lab("wa_tag")}&" "&{km}&" "&{mon}&": "&{RP(f"$O{r}")}'
                 f'&IF({V("due")}>0,". "&{lab("wa_due")}&" "&{DTXT(V("due"))},"")&". "&{lab("wa_thx")}&" - "&BIZNAME')
        msg_l = f'{lab("wa_hi")}&" "&{nm}&", "&{lab("wa_lunas")}&" "&{km}&" "&{mon}&" "&{lab("wa_lunas2")}&". "&{lab("wa_thx")}&" - "&BIZNAME'
        wa = f"INDEX(TEN_WA62,$AE{r})"
        msg = f"IF($O{r}>0.5,{msg_b},{msg_l})"
        ws[f"Q{r}"] = (f'=IF({sh},"",IF({wa}="","",IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},{lab("c_wa_btn")}),'
                       f'HYPERLINK("https://wa.me/"&{wa},{lab("c_wa_btn")}))))')
        ws[f"AJ{r}"] = f'=IF({sh},"",IF({wa}="","",LEN("https://wa.me/"&{wa}&"?text="&{ENC(msg)})))'
        ws[f"Q{r}"].font = F(9, True, GRN)
        ws[f"D{r}"].font = F(10, True, NAVY); ws[f"D{r}"].alignment = LEFTC; ws[f"C{r}"].font = F(10, True, PRI)
        ws[f"M{r}"].font = F(10, True, NAVY); ws[f"O{r}"].font = F(11, True, NAVY); ws[f"O{r}"].fill = fill("FFF3EC"); ws[f"P{r}"].font = F(10, True)
    rt = T1 + 1
    ws.row_dimensions[rt].height = 24
    ws.merge_cells(f"B{rt}:F{rt}"); ws[f"B{rt}"] = L("c_total"); ws[f"B{rt}"].font = F(10, True, "FFFFFF"); ws[f"B{rt}"].alignment = CENTER
    for cc in range(2, 18):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX
    for col in "GIJKLMNO":
        x = ws[f"{col}{rt}"]; x.value = f"=SUM({col}{T0}:{col}{T1})"; x.number_format = mfmt; x.font = F(10, True, "FFFFFF"); x.alignment = RIGHTC
    ws[f"H{rt}"] = f"=SUM(H{T0}:H{T1})"; ws[f"H{rt}"].number_format = qtyf; ws[f"H{rt}"].font = F(10, True, "FFFFFF"); ws[f"H{rt}"].alignment = CENTER
    ws.conditional_formatting.add(f"P{T0}:P{T1}", FormulaRule(formula=[f'$AI{T0}=1'], fill=fill(GRN_L), font=Font(color=GRN, bold=True)))
    ws.conditional_formatting.add(f"P{T0}:P{T1}", FormulaRule(formula=[f'$AI{T0}=2'], fill=fill(BLU_L), font=Font(color=BLU, bold=True)))
    ws.conditional_formatting.add(f"P{T0}:P{T1}", FormulaRule(formula=[f'$AI{T0}=3'], fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"O{T0}:O{T1}", FormulaRule(formula=[f'AND(ISNUMBER($O{T0}),$O{T0}>0.5)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"K{T0}:K{T1}", FormulaRule(formula=[f'AND(ISNUMBER($K{T0}),$K{T0}>0)'], font=Font(color=RED, bold=True)))
    ws.merge_cells(f"B{rt + 2}:Q{rt + 4}"); ws[f"B{rt + 2}"] = L("bl_howto"); ws[f"B{rt + 2}"].font = F(9, False, NAVY); ws[f"B{rt + 2}"].alignment = TOPW
    ws[f"B{rt + 2}"].fill = fill(LILAC)
    for col in ["Z", "AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ"]: ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "E14"
    protect(ws)

    # ======================= KUITANSI =======================
    ws = wsK
    band(ws, "kw_title", "kw_desc", 9)
    setw(ws, {"B": 14, "C": 16, "D": 12, "E": 12, "F": 4, "G": 16, "H": 3, "I": 56, "J": 3, "K": 3, "L": 3})
    for r, key, rng_, dvp in ((5, "kp_pick", "TEN_NAMA", ("Pilih penghuni", "Choose a tenant")), (6, "c_periode", "MON_LABEL", ("Pilih bulan. Kosong = bulan ini", "Choose a month. Blank = this month"))):
        ws[f"B{r}"] = L(key); ws[f"B{r}"].font = F(9, True, MUTED); ws[f"B{r}"].alignment = RIGHTC
        selbox(ws, r, 3, 5)
        add_dv(ws, f"C{r}", rng_, *dvp)
    if sample: ws["C5"] = "Anisa Rahmawati"
    ws["Z5"] = '=IF($C$5="",1,IFERROR(MATCH($C$5,TEN_NAMA,0),1))'; ws["Z6"] = '=IF($C$6="",REFK,IFERROR(MATCH($C$6,MON_LABEL,0),REFK))'
    ws["Z7"] = f"=(Z5-1)*{N_MON}+Z6"; ws["Z8"] = "=INDEX(MON_KEY,Z6)"
    name("KW_T", f"{q(SKW)}!$Z$5"); name("KW_M", f"{q(SKW)}!$Z$6"); name("KW_I", f"{q(SKW)}!$Z$7"); name("KW_KEY", f"{q(SKW)}!$Z$8")
    ws.column_dimensions["Z"].hidden = True
    V = lambda kk: f"INDEX(HT_{kk.upper()},KW_I)"
    PX = f"IF(KW_M=1,0,INDEX(HT_BAL,KW_I-1))"
    for rr in range(8, 45):
        for cc in range(2, 8): ws.cell(rr, cc).fill = fill("FFFFFF")
    for rr in (8, 9, 10):
        for cc in range(2, 8): ws.cell(rr, cc).fill = fill(PRI)
    ws.merge_cells("B8:G8"); ws["B8"] = "=BIZNAME"; ws["B8"].font = F(15, True, "FFFFFF"); ws["B8"].alignment = LEFTC
    ws.merge_cells("B9:G9"); ws["B9"] = '=ADDR&IF(OWNWA="",""," · WA "&OWNWA)'; ws["B9"].font = F(9, False, "D4E6EE")
    ws.merge_cells("B10:D10"); ws["B10"] = f'=IF({V("bal")}>0.5,{lab("kw_bill")},{lab("kw_paid")})'; ws["B10"].font = F(13, True, GOLD)
    ws.merge_cells("E10:G10"); ws["E10"] = f'={lab("kw_no")}&" INV-"&KW_KEY&"-"&INDEX(TEN_KAMAR,KW_T)'; ws["E10"].font = F(9, True, "FFFFFF")
    ws["E10"].alignment = RIGHTC
    ws.row_dimensions[8].height = 28; ws.row_dimensions[10].height = 24
    info = [(12, "kw_to", "=INDEX(TEN_NAMA,KW_T)"), (13, "kw_room", '=INDEX(TEN_KAMAR,KW_T)&IF(INDEX(TEN_U,KW_T)>0," · "&INDEX(UNIT_LOK,INDEX(TEN_U,KW_T)),"")'),
            (14, "kw_per", '=INDEX(MON_LABEL,KW_M)'), (15, "c_due", f'=IF({V("due")}=0,"–",{DTXT(V("due"))})')]
    for r, key, f_ in info:
        ws[f"B{r}"] = L(key); ws[f"B{r}"].font = F(9, True, MUTED)
        ws.merge_cells(f"C{r}:G{r}"); ws[f"C{r}"] = f_; ws[f"C{r}"].font = F(11, True, NAVY)
    ws["C12"].font = F(12, True, NAVY)
    def line(r, label_f, amt_f, bold=False, color=NAVY, bg=None):
        ws.merge_cells(f"B{r}:E{r}"); ws.merge_cells(f"F{r}:G{r}")
        ws[f"B{r}"] = label_f; ws[f"F{r}"] = amt_f
        ws[f"B{r}"].font = F(10, bold, color); ws[f"F{r}"].font = F(10 if not bold else 12, bold, color)
        ws[f"F{r}"].number_format = mfmt; ws[f"F{r}"].alignment = RIGHTC
        for cc in range(2, 8):
            ws.cell(r, cc).border = Border(bottom=thin)
            if bg: ws.cell(r, cc).fill = fill(bg)
        ws.row_dimensions[r].height = 19
    ws.merge_cells("B17:E17"); ws.merge_cells("F17:G17")
    ws["B17"] = L("kw_ket"); ws["F17"] = f'={lab("c_jml")}&" ("&CURSYM&")"'
    for cc in range(2, 8): ws.cell(17, cc).fill = fill(PRI2)
    ws["B17"].font = F(9, True, "FFFFFF"); ws["F17"].font = F(9, True, "FFFFFF"); ws["F17"].alignment = RIGHTC
    cs_ = V("cs")
    line(18, L("kw_prev"), f"={PX}")
    line(19, f'={lab("kw_sewa")}&IF({cs_}>0," · "&{DTXT(cs_)}&" – "&{DTXT(f"EDATE({cs_},INDEX(TEN_M,KW_T))-1")},"")', f"={V('sewa')}")
    line(20, L("kw_pro"), f"={V('pro')}")
    line(21, f'={lab("kw_lis")}&IF({V("kwh")}>0," · "&FIXED({V("kwh")},0)&" "&{lab("kw_rate")}&" "&FIXED(TARIF,0),"")', f"={V('lis')}")
    for j in range(1, 6):
        r = 21 + j
        m_ = f"MATCH({j},TL_KW,0)"
        ws_lbl = (f'=IFERROR(DAY(INDEX(TL_DATE,{m_}))&" "&{MON(f"INDEX(TL_DATE,{m_})")}&" · "&INDEX(TL_JEN,{m_})&IF(INDEX(TL_KET,{m_})="",""," · "&INDEX(TL_KET,{m_})),'
                  f'IF({j}=1,"–",""))')
        line(r, ws_lbl, f'=IFERROR(INDEX(TL_VAL,{m_}),"")')
    line(27, f'={lab("c_denda")}', f"={V('den')}")
    line(28, L("kw_total"), f"={PX}+{V('tot')}", True, "FFFFFF", PRI)
    ws.merge_cells("B30:G30"); ws["B30"] = L("kw_bayar"); ws["B30"].font = F(10, True, TEAL)
    for j in range(1, 6):
        r = 30 + j
        m_ = f"MATCH({j},PAY_KW,0)"
        lbl = (f'=IFERROR(DAY(INDEX(PAY_DATE,{m_}))&" "&{MON(f"INDEX(PAY_DATE,{m_})")}&" "&YEAR(INDEX(PAY_DATE,{m_}))&" · "&INDEX(PAY_MET,{m_})&" · "&INDEX(PAY_NO,{m_}),'
               f'IF({j}=1,{lab("kw_none")},""))')
        line(r, lbl, f'=IFERROR(INDEX(PAY_AMT,{m_}),"")', color=TEAL)
    line(36, L("kw_paid_tot"), f"={V('pay')}", True, TEAL)
    line(37, f'=IF({V("bal")}<-0.5,{lab("kw_lebih")},{lab("kw_sisa")})', f"=ABS({V('bal')})", True, "FFFFFF", ACC)
    ws.merge_cells("B39:G40"); ws["B39"] = f'={lab("kw_how")}&": "&IF(REKBAYAR="","–",REKBAYAR)'; ws["B39"].font = F(10, True, NAVY); ws["B39"].alignment = LEFTW
    for cc in range(2, 8):
        ws.cell(39, cc).fill = fill(LILAC); ws.cell(40, cc).fill = fill(LILAC)
    ws.merge_cells("E42:G42"); ws["E42"] = L("kw_sign"); ws["E42"].font = F(9, False, MUTED); ws["E42"].alignment = CENTER
    ws.merge_cells("E44:G44"); ws["E44"] = "=BIZNAME"; ws["E44"].font = F(10, True, NAVY); ws["E44"].alignment = CENTER
    ws["E44"].border = Border(top=thin)
    ws.merge_cells("B42:D44"); ws["B42"] = f'=IF({V("bal")}<=0.5,"✓ "&{lab("st_lunas")},"")'; ws["B42"].font = F(22, True, GRN); ws["B42"].alignment = CENTER
    # WhatsApp text (copy) + button
    ws["I8"] = L("kw_wa_head"); ws["I8"].font = F(10, True, TEAL)
    nm = "INDEX(TEN_NAMA,KW_T)"
    lines = [f'="*"&IF({V("bal")}>0.5,{lab("kw_bill")},{lab("kw_paid")})&" - "&BIZNAME&"*"',
             f'={lab("kw_to")}&": "&{nm}&" ("&INDEX(TEN_KAMAR,KW_T)&")"',
             f'={lab("kw_per")}&": "&INDEX(MON_LABEL,KW_M)',
             f'=IF(ABS({PX})>0.5,{lab("kw_prev")}&": "&{RP(PX)},"")',
             f'=IF({V("sewa")}+{V("pro")}>0,{lab("kw_sewa")}&": "&{RP(V("sewa") + "+" + V("pro"))},"")',
             f'=IF({V("lis")}>0,{lab("kw_lis")}&" "&FIXED({V("kwh")},0)&" kWh: "&{RP(V("lis"))},"")',
             f'=IF({V("lain")}<>0,{lab("c_lain")}&": "&{RP(V("lain"))},"")',
             f'=IF({V("den")}>0,{lab("c_denda")}&": "&{RP(V("den"))},"")',
             f'={lab("kw_total")}&": "&{RP(PX + "+" + V("tot"))}',
             f'={lab("kw_paid_tot")}&": "&{RP(V("pay"))}',
             f'=IF({V("bal")}>0.5,{lab("kw_sisa")}&": "&{RP(V("bal"))},"*"&{lab("st_lunas")}&"*")',
             f'=IF(AND({V("bal")}>0.5,{V("due")}>0),{lab("c_due")}&": "&{DTXT(V("due"))},"")',
             f'=IF(AND({V("bal")}>0.5,REKBAYAR<>""),{lab("kw_how")}&": "&REKBAYAR,"")',
             f'={lab("wa_thx")}']
    for j, f_ in enumerate(lines):
        r = 30 + j
        ws[f"Z{r}"] = f_; ws[f"AA{r}"] = f'=IF(Z{r}="","",{j + 1})'
    for j in range(len(lines)):
        r = 10 + j
        ws[f"I{r}"] = f'=IFERROR(INDEX($Z$30:$Z${29 + len(lines)},SMALL($AA$30:$AA${29 + len(lines)},{j + 1})),"")'
        ws[f"I{r}"].font = F(10, False, "1F2933"); ws[f"I{r}"].fill = fill("EAF7EF"); ws[f"I{r}"].alignment = LEFTC
        ws[f"I{r}"].border = Border(left=thin, right=thin)
    ws.column_dimensions["AA"].hidden = True
    ws["I10"].font = F(10, True, "1F2933")
    wa = "INDEX(TEN_WA62,KW_T)"
    msg = (f'IF({V("bal")}>0.5,{lab("wa_hi")}&" "&{nm}&", "&{lab("wa_tag")}&" "&INDEX(TEN_KAMAR,KW_T)&" "&INDEX(MON_LABEL,KW_M)&": "&{RP(V("bal"))}'
           f'&IF({V("due")}>0,". "&{lab("wa_due")}&" "&{DTXT(V("due"))},"")&". "&{lab("wa_thx")}&" - "&BIZNAME,'
           f'{lab("wa_hi")}&" "&{nm}&", "&{lab("wa_lunas")}&" "&INDEX(TEN_KAMAR,KW_T)&" "&INDEX(MON_LABEL,KW_M)&" "&{lab("wa_lunas2")}&". "&{lab("wa_thx")}&" - "&BIZNAME)')
    ws["I25"] = (f'=IF({wa}="",{lab("kw_nowa")},IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},"➜ "&{lab("kw_wa_btn")}),'
                 f'HYPERLINK("https://wa.me/"&{wa},"➜ "&{lab("kw_wa_btn")})))')
    ws["I25"].font = F(11, True, GRN); ws["I25"].fill = fill("DDF3E8"); ws.row_dimensions[25].height = 26
    ws["Z10"] = f'=IF({wa}="","",LEN("https://wa.me/"&{wa}&"?text="&{ENC(msg)}))'
    protect(ws)

    # ======================= KARTU PENGHUNI =======================
    ws = wsKP
    band(ws, "kp_title", "kp_desc", 13)
    setw(ws, {"B": 12, "C": 12, "D": 12, "E": 7, "F": 11, "G": 10, "H": 9, "I": 12, "J": 12, "K": 12, "L": 16, "M": 3})
    ws["B5"] = L("kp_pick"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    selbox(ws, 5, 3, 5)
    add_dv(ws, "C5", "TEN_NAMA", "Pilih penghuni", "Choose a tenant")
    if sample: ws["C5"] = "Dewi Lestari"
    ws["Z5"] = '=IF($C$5="",1,IFERROR(MATCH($C$5,TEN_NAMA,0),1))'; name("KP_T", f"{q(SKP)}!$Z$5")
    T_ = lambda nm_: f"INDEX(TEN_{nm_},KP_T)"
    infos = [(7, 2, "kw_room", f'={T_("KAMAR")}&IF({T_("U")}>0," · "&INDEX(UNIT_TIPE,{T_("U")}),"")', "@"),
             (7, 5, "c_masuk", f'=IF(ISNUMBER({T_("IN")}),{T_("IN")},"")', datefmt),
             (7, 8, "kp_cycle", f'=IF({T_("CYC")}="",INDEX(CYC_LIST,1),{T_("CYC")})', "@"),
             (7, 10, "kp_status", f'={T_("STATUS")}', "@"),
             (10, 2, "kp_owed", f'={T_("OWED")}', mfmt),
             (10, 5, "kp_dep", f'=N({T_("DEP")})', mfmt),
             (10, 8, "kp_cut", f'={T_("DEPCUT")}', mfmt),
             (10, 10, "kp_ret", f'={T_("DEPRET")}', mfmt)]
    for r, c0, key, f_, fmt in infos:
        c1 = c0 + 1 if c0 != 10 else c0 + 2
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        ws.merge_cells(start_row=r + 1, start_column=c0, end_row=r + 1, end_column=c1)
        a = ws.cell(r, c0, L(key)); a.font = F(8, True, "FFFFFF"); a.fill = fill(PRI2 if r == 7 else ACC); a.alignment = CENTER
        for cc in range(c0, c1 + 1):
            ws.cell(r, cc).fill = fill(PRI2 if r == 7 else ACC); ws.cell(r + 1, cc).border = Border(bottom=thin, left=thin if cc == c0 else None, right=thin if cc == c1 else None)
        b = ws.cell(r + 1, c0, f_); b.font = F(12, True, NAVY); b.alignment = CENTER; b.number_format = fmt
        ws.row_dimensions[r + 1].height = 24
    ws.cell(11, 2).font = F(13, True, RED)
    hdr = ["c_bulan", "c_due", cu("c_sewa"), "c_kwh", cu("c_lis_rp"), cu("c_lain"), cu("c_denda"), cu("c_total_tag"), cu("c_dibayar"), cu("c_saldo"), "c_ket2"]
    header_row(ws, 13, list("BCDEFGHIJKL"), hdr, height=46, color=PRI)
    R0, R1 = 14, 14 + N_MON - 1
    style_range(ws, ["B"], R0, R1, "calc", None, LEFTC); style_range(ws, ["C"], R0, R1, "calc", datefmt, CENTER)
    style_range(ws, list("DFGHIJK"), R0, R1, "calc", mfmt, RIGHTC); style_range(ws, ["E"], R0, R1, "calc", qtyf, CENTER)
    style_range(ws, ["L"], R0, R1, "calc", None, LEFTC)
    for j in range(1, N_MON + 1):
        r = R0 + j - 1
        idx = f"(KP_T-1)*{N_MON}+{j}"
        ws[f"AA{r}"] = (f"=IF(INDEX(TEN_ON,KP_T)=0,0,IF(AND(INDEX(MON_START,{j})<=REF_D,OR(AND(INDEX(TEN_IN,KP_T)<=INDEX(MON_END,{j}),INDEX(TEN_OUTD,KP_T)>=INDEX(MON_START,{j})),"
                        f"INDEX(HT_TOT,{idx})<>0,INDEX(HT_PAY,{idx})<>0)),1,0))")
        ws[f"AB{r}"] = f'=IF($AA{r}=1,{j},"")'
        ws[f"AC{r}"] = f'=IFERROR(SMALL($AB${R0}:$AB${R1},{j}),"")'
        ws[f"AD{r}"] = f'=IF($AC{r}="","",(KP_T-1)*{N_MON}+$AC{r})'
        sh = f'$AD{r}=""'
        V = lambda kk: f"INDEX(HT_{kk.upper()},$AD{r})"
        ws[f"B{r}"] = f'=IF({sh},"",INDEX(MON_LABEL,$AC{r}))'
        ws[f"C{r}"] = f'=IF({sh},"",IF({V("bill")}=0,"",{V("due")}))'
        ws[f"D{r}"] = f'=IF({sh},"",{V("sewa")}+{V("pro")})'
        ws[f"E{r}"] = f'=IF({sh},"",{V("kwh")})'
        ws[f"F{r}"] = f'=IF({sh},"",{V("lis")})'
        ws[f"G{r}"] = f'=IF({sh},"",{V("lain")})'
        ws[f"H{r}"] = f'=IF({sh},"",{V("den")})'
        ws[f"I{r}"] = f'=IF({sh},"",{V("tot")})'
        ws[f"J{r}"] = f'=IF({sh},"",{V("pay")})'
        ws[f"K{r}"] = f'=IF({sh},"",{V("bal")})'
        ws[f"L{r}"] = (f'=IF({sh},"",IF({V("bal")}<=0.5,IF({V("bal")}<-0.5,{lab("st_lebih")},{lab("st_lunas")}),IF({V("due")}>REF_D,{lab("st_due")}&" "&DAY({V("due")})&" "&{MON(V("due"))},'
                       f'IF({V("den")}>0,{lab("st_telat")}&" + "&LOWER({lab("c_denda")}),{lab("st_belum")}))))')
        ws[f"K{r}"].font = F(10, True, NAVY); ws[f"B{r}"].font = F(10, True, PRI)
    rt = R1 + 1
    ws.merge_cells(f"B{rt}:C{rt}"); ws[f"B{rt}"] = L("c_total")
    for cc in range(2, 13):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX; x.font = F(10, True, "FFFFFF")
    for col in "DFGHIJ":
        x = ws[f"{col}{rt}"]; x.value = f"=SUM({col}{R0}:{col}{R1})"; x.number_format = mfmt; x.alignment = RIGHTC
    ws[f"E{rt}"] = f"=SUM(E{R0}:E{R1})"; ws[f"E{rt}"].number_format = qtyf; ws[f"E{rt}"].alignment = CENTER
    ws.conditional_formatting.add(f"L{R0}:L{R1}", FormulaRule(formula=[f'AND(ISNUMBER($K{R0}),$K{R0}<=0.5)'], font=Font(color=GRN, bold=True)))
    ws.conditional_formatting.add(f"L{R0}:L{R1}", FormulaRule(formula=[f'AND(ISNUMBER($K{R0}),$K{R0}>0.5)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"H{R0}:H{R1}", FormulaRule(formula=[f'AND(ISNUMBER($H{R0}),$H{R0}>0)'], font=Font(color=RED, bold=True)))
    ws.merge_cells(f"B{rt + 2}:L{rt + 3}"); ws[f"B{rt + 2}"] = L("kp_note"); ws[f"B{rt + 2}"].font = F(9, False, MUTED, True); ws[f"B{rt + 2}"].alignment = LEFTW
    for col in ("Z", "AA", "AB", "AC", "AD"): ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C14"
    protect(ws)

    # ======================= LAPORAN =======================
    ws = wsL
    band(ws, "lp_title", "lp_desc", 16)
    setw(ws, {"B": 26, **{CL(3 + j): 10.5 for j in range(12)}, "O": 12.5, "P": 3})
    ws["B5"] = L("lp_year"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    selbox(ws, 5, 3, 3, SD.REF.year if sample else None); ws["C5"].number_format = "0"; ws["C5"].alignment = CENTER
    add_dv(ws, "C5", "2000", "Tahun, contoh 2026. Kosong = tahun ini", "Year, e.g. 2026. Blank = this year", kind="whole", op="between", f2="2100")
    ws["Z5"] = "=IF(ISNUMBER($C$5),$C$5,YEAR(REF_D))"; name("LP_Y", f"{q(SLP)}!$Z$5")
    ws.merge_cells("D5:O5"); ws["D5"] = '=BIZNAME'; ws["D5"].font = F(11, True, PRI); ws["D5"].alignment = LEFTC
    ws.merge_cells("B7:O7"); ws["B7"] = L("lp_sec1"); ws["B7"].font = F(11, True, ACC)
    header_row(ws, 8, ["B"], ["c_ket"], height=26, color=PRI)
    for j in range(12):
        col = CL(3 + j)
        x = ws[f"{col}8"]; x.value = f'=VLOOKUP("m{j + 1}",KAMUS,LANG_COL,FALSE)'; x.font = F(9, True, "FFFFFF"); x.fill = fill(PRI); x.alignment = CENTER; x.border = BOX
        ws[f"{col}6"] = f"=LP_Y*100+{j + 1}"; ws[f"{col}6"].font = F(7, False, "FFFFFF")
    header_row(ws, 8, ["O"], ["c_total_th"], height=26, color=NAVY)
    rows = [("r_tag", "SUMIFS(HT_TOT,HT_KEY,{k})", "sum"), ("r_in", 'SUMIFS(PAY_AMT,PAY_MKEY,{k})', "sum"),
            ("r_owed", 'IF({k}>REFKEY,"",IF({k}=REFKEY,SUMIF(TEN_OWED,">"&0.5),SUMIFS(HT_BAL,HT_KEY,{k},HT_BAL,">0")))', "last")]
    def rowf(r, key, ftpl, agg, fmt=mfmt, bold=False, bg=None, fc=NAVY):
        ws[f"B{r}"] = L(key) if not key.startswith("=") else key; ws[f"B{r}"].font = F(10, bold, fc); ws[f"B{r}"].border = BOX
        for j in range(13):
            col = CL(3 + j); x = ws[f"{col}{r}"]
            if j < 12: x.value = "=" + ftpl.replace("{k}", f"{col}$6").replace("{col}", col)
            else:
                x.value = (f"=SUM(C{r}:N{r})" if agg == "sum" else (f'=IFERROR(LOOKUP(2,1/(C{r}:N{r}<>""),C{r}:N{r}),"")' if agg == "lastx" else
                           (f'=IF(COUNT(C{r}:N{r})=0,"",INDEX(C{r}:N{r},COUNT(C{r}:N{r})))' if agg == "last" else agg)))
            x.number_format = fmt; x.border = BOX; x.font = F(10, bold, fc); x.alignment = RIGHTC
            if bg: x.fill = fill(bg)
        if bg: ws[f"B{r}"].fill = fill(bg)
        ws.row_dimensions[r].height = 19
    r = 9
    for key, f_, agg in rows:
        rowf(r, key, f_, agg); r += 1
    ws.merge_cells(f"B{r}:O{r}"); ws[f"B{r}"] = L("r_ex_head"); ws[f"B{r}"].font = F(10, True, ACC); r += 1
    rex0 = r
    for i in range(12):
        lbl = f'=IF(INDEX(CAT_LIST,{i + 1})="","",INDEX(CAT_LIST,{i + 1}))'
        rowf(r, lbl, f'IF(INDEX(CAT_LIST,{i + 1})="",0,SUMIFS(EX_AMT,EX_MKEY,{{k}},EX_CAT,INDEX(CAT_LIST,{i + 1})))', "sum", fc="3A4A54")
        r += 1
    rex1 = r - 1
    rowf(r, "r_ex_tot", f"SUMIFS(EX_AMT,EX_MKEY,{{k}})", "sum", bold=True); rext = r; r += 1
    rowf(r, "r_net", f"{{col}}10-{{col}}{rext}", "sum", bold=True, bg="FFF3EC", fc=ACC); rnet = r; r += 1
    rowf(r, "r_margin", f'IF({{col}}10=0,"",{{col}}{rnet}/{{col}}10)', f'=IF(O10=0,"",O{rnet}/O10)', fmt=pct); r += 1
    rowf(r, "r_occ", f'IF({{k}}>REFKEY,"",SUMIFS(HT_OCCE,HT_KEY,{{k}}))', "last", fmt="0"); rocc = r; r += 1
    rowf(r, "r_occp", f'IF({{col}}{rocc}="","",IF(COUNTIF(UNIT_CODE,"?*")=0,0,{{col}}{rocc}/COUNTIF(UNIT_CODE,"?*")))', "last", fmt=pct); r += 1
    rowf(r, "r_depin", "SUMIFS(TEN_DEP,TEN_INKEY,{k})", "sum"); r += 1
    rowf(r, "r_depout", "SUMIFS(TEN_DEPRET,TEN_DBKEY,{k})", "sum"); r += 1
    ws.conditional_formatting.add(f"C{rnet}:O{rnet}", FormulaRule(formula=[f'AND(ISNUMBER(C{rnet}),C{rnet}<0)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"C11:O11", FormulaRule(formula=['AND(ISNUMBER(C11),C11>0)'], font=Font(color=RED, bold=True)))
    for rr in range(rex0, rex1 + 1):
        ws.conditional_formatting.add(f"B{rr}:O{rr}", FormulaRule(formula=[f'$B${rr}=""'], font=Font(color="FFFFFF")))
    # per kamar
    r += 1
    ws.merge_cells(f"B{r}:O{r}"); ws[f"B{r}"] = L("lp_sec2"); ws[f"B{r}"].font = F(11, True, ACC); r += 1
    hk = ["c_kamar", "c_lokasi", "c_tipe", "c_bln_isi", cu("c_tag_y"), cu("c_in_y"), cu("c_biaya_k"), cu("c_bersih_k")]
    spans = [("B", "B"), ("C", "D"), ("E", "F"), ("G", "G"), ("H", "I"), ("J", "K"), ("L", "M"), ("N", "O")]
    for (a_, b_), k_ in zip(spans, hk):
        if a_ != b_: ws.merge_cells(f"{a_}{r}:{b_}{r}")
        header_row(ws, r, [a_], [k_], height=40, color=PRI2)
        for cc in range(ord(a_) - 64, ord(b_) - 63): ws.cell(r, cc).fill = fill(PRI2)
    rk0 = r + 1
    for i in range(1, N_UNIT + 1):
        rr = rk0 + i - 1
        sh = f'INDEX(UNIT_CODE,{i})=""'
        vals = [f'=IF({sh},"",INDEX(UNIT_CODE,{i}))', f'=IF({sh},"",INDEX(UNIT_LOK,{i})&"")', f'=IF({sh},"",INDEX(UNIT_TIPE,{i})&"")',
                f'=IF({sh},"",SUMIFS(HT_OCCE,HT_UNIT,{i},HT_YEAR,LP_Y))', f'=IF({sh},"",SUMIFS(HT_TOT,HT_UNIT,{i},HT_YEAR,LP_Y))',
                f'=IF({sh},"",SUMIFS(PAY_AMT,PAY_UNIT,{i},PAY_YEAR,LP_Y))', f'=IF({sh},"",SUMIFS(EX_AMT,EX_UNIT,INDEX(UNIT_CODE,{i}),EX_YEAR,LP_Y))',
                f'=IF({sh},"",J{rr}-L{rr})']
        for (a_, b_), v in zip(spans, vals):
            if a_ != b_: ws.merge_cells(f"{a_}{rr}:{b_}{rr}")
            ws[f"{a_}{rr}"] = v
            for cc in range(ord(a_) - 64, ord(b_) - 63):
                x = ws.cell(rr, cc); x.border = BOX; x.font = F(10); x.fill = fill(GREY)
        for a_ in "HJLN": ws[f"{a_}{rr}"].number_format = mfmt; ws[f"{a_}{rr}"].alignment = RIGHTC
        ws[f"G{rr}"].alignment = CENTER; ws[f"G{rr}"].number_format = qtyf; ws[f"B{rr}"].font = F(10, True, NAVY); ws[f"N{rr}"].font = F(10, True, NAVY)
        ws.row_dimensions[rr].height = 18
    rk1 = rk0 + N_UNIT - 1
    ws.conditional_formatting.add(f"N{rk0}:O{rk1}", FormulaRule(formula=[f'AND(ISNUMBER($N{rk0}),$N{rk0}<0)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"H{rk0}:I{rk1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="8FB8C8"))
    ws.freeze_panes = "C9"
    protect(ws)
    LP_RNET, LP_RK0 = rnet, rk0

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
    ws["T5"] = "=IF(AND(ISNUMBER($C$5),$C$5>=1,$C$5<=12,ISNUMBER($F$5)),$F$5*100+$C$5,REFKEY)"
    name("SELKEY", f"{q(SDB)}!$T$5")
    ws.merge_cells("G5:P5"); ws["G5"] = L("dash_note"); ws["G5"].font = F(8, False, MUTED, True); ws["G5"].alignment = LEFTW
    ws.merge_cells("B6:P6")
    ws["B6"] = f'=BIZNAME&"  ·  "&VLOOKUP("M"&MOD(SELKEY,100),KAMUS,LANG_COL,FALSE)&" "&INT(SELKEY/100)&"  ·  "&{lab("st_today")}&" "&{DTXT("REF_D")}'
    ws["B6"].font = F(12, True, PRI); ws.row_dimensions[6].height = 24
    def dtile(r, c0, title_key, value_f, sub_f, fmt, accent=PRI):
        c1 = c0 + 2
        for rr in range(r, r + 4):
            for cc in range(c0, c1 + 1):
                ws.cell(rr, cc).fill = fill("FFFFFF" if rr > r else accent)
                ws.cell(rr, cc).border = Border(left=thin if cc == c0 else None, right=thin if cc == c1 else None,
                                                top=thin if rr == r else None, bottom=thin if rr == r + 3 else None)
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        ws.merge_cells(start_row=r + 1, start_column=c0, end_row=r + 2, end_column=c1)
        ws.merge_cells(start_row=r + 3, start_column=c0, end_row=r + 3, end_column=c1)
        t_ = ws.cell(r, c0, L(title_key)); t_.font = F(9, True, "FFFFFF"); t_.alignment = CENTER
        v = ws.cell(r + 1, c0, value_f); v.font = F(19, True, NAVY); v.alignment = CENTER; v.number_format = fmt
        s = ws.cell(r + 3, c0, sub_f); s.font = F(8, False, MUTED, True); s.alignment = CENTER
    kp = [("KP_UNITS", 'COUNTIF(UNIT_CODE,"?*")'), ("KP_OCC", "SUMIFS(HT_OCCE,HT_KEY,SELKEY)"), ("KP_TAG", "SUMIFS(HT_TOT,HT_KEY,SELKEY)"),
          ("KP_IN", "SUMIFS(PAY_AMT,PAY_MKEY,SELKEY)"), ("KP_OWED", 'SUMIF(TEN_OWED,">"&0.5)'), ("KP_NOWED", 'COUNTIF(TEN_OWED,">"&0.5)'),
          ("KP_EX", "SUMIFS(EX_AMT,EX_MKEY,SELKEY)"), ("KP_DEP", "SUM(TEN_DEPHELD)"),
          ("KP_EMPTY", 'COUNTIFS(UNIT_CODE,"?*",UNIT_Q,0)'), ("KP_POT", 'SUMIFS(UNIT_NOWP,UNIT_Q,0,UNIT_CODE,"?*")')]
    for i, (nm_, f_) in enumerate(kp):
        r = 8 + i
        ws[f"S{r}"] = nm_; ws[f"T{r}"] = "=" + f_
        name(nm_, f"{q(SDB)}!$T${r}")
    dtile(8, 2, "k_occ", "=IF(KP_UNITS=0,0,KP_OCC/KP_UNITS)", f'=KP_OCC&" / "&KP_UNITS&" "&{lab("ks_occ")}', pct, TEAL)
    dtile(8, 6, "k_tag", "=KP_TAG", "=CURSYM", mfmt, PRI)
    dtile(8, 10, "k_in", "=KP_IN", "=CURSYM", mfmt, GRN)
    dtile(8, 14, "k_owed", "=KP_OWED", f'=CURSYM&" · "&KP_NOWED&" "&{lab("ks_owed")}', mfmt, RED)
    dtile(13, 2, "k_ex", "=KP_EX", "=CURSYM", mfmt, ACC)
    dtile(13, 6, "k_net", "=KP_IN-KP_EX", f'=CURSYM&" · "&{lab("ks_net")}', mfmt, NAVY)
    dtile(13, 10, "k_dep", "=KP_DEP", f'=CURSYM&" · "&{lab("ks_dep")}', mfmt, PRI2)
    dtile(13, 14, "k_empty", "=KP_EMPTY", f'={RP("KP_POT")}&" "&{lab("ks_empty")}', "0", AMB)
    for rr in (9, 10, 14, 15): ws.row_dimensions[rr].height = 17
    ws.conditional_formatting.add("F14", FormulaRule(formula=["$T$11-$T$14<0"], font=Font(color=RED, bold=True, size=19)))
    # chart
    ws.merge_cells("B19:I19"); ws["B19"] = L("trend_title"); ws["B19"].font = F(11, True, PRI)
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = None
    ch.add_data(Reference(wsHT, min_col=10, min_row=4, max_row=16), titles_from_data=True)
    ch.add_data(Reference(wsHT, min_col=11, min_row=4, max_row=16), titles_from_data=True)
    ch.set_categories(Reference(wsHT, min_col=9, min_row=5, max_row=16))
    ch.series[0].graphicalProperties.solidFill = TEAL; ch.series[0].graphicalProperties.line.solidFill = TEAL
    ch.series[1].graphicalProperties.solidFill = ACC; ch.series[1].graphicalProperties.line.solidFill = ACC
    ch.legend.position = "b"; ch.height = 7.4; ch.width = 15.2; ch.gapWidth = 60
    ch.y_axis.numFmt = "#,##0"; ch.y_axis.majorGridlines = None; ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.add_chart(ch, "B20")
    # lists (K..P)
    def list_block(r_title, key, n, kind, color, bg):
        ws.merge_cells(f"K{r_title}:P{r_title}"); ws[f"K{r_title}"] = L(key); ws[f"K{r_title}"].font = F(11, True, color)
        for k in range(1, n + 1):
            rr = r_title + k
            if kind == "owed":
                ws[f"W{rr}"] = f'=IFERROR(MATCH(LARGE(TEN_OWEDKEY,{k}),TEN_OWEDKEY,0),"")'
                cols = [("K", "M", f'=IF($W{rr}="",IF({k}=1,{lab("att_none")},""),INDEX(TEN_NAMA,$W{rr})&" · "&INDEX(TEN_KAMAR,$W{rr}))'),
                        ("N", "N", f'=IF($W{rr}="","",INDEX(TEN_OWED,$W{rr}))'),
                        ("O", "P", f'=IF($W{rr}="","",INDEX(TEN_STATUS,$W{rr}))')]
            elif kind == "due7":
                ws[f"W{rr}"] = f'=IFERROR(MATCH(SMALL(TEN_DUE7KEY,{k}),TEN_DUE7KEY,0),"")'
                cols = [("K", "M", f'=IF($W{rr}="",IF({k}=1,{lab("att_none2")},""),INDEX(TEN_NAMA,$W{rr})&" · "&INDEX(TEN_KAMAR,$W{rr}))'),
                        ("N", "N", f'=IF($W{rr}="","",INDEX(TEN_NEXTAMT,$W{rr}))'),
                        ("O", "P", f'=IF($W{rr}="","",{DTXT(f"INDEX(TEN_NEXT,$W{rr})")})')]
            else:
                ws[f"W{rr}"] = f'=IFERROR(MATCH(SMALL(TEN_KONKEY,{k}),TEN_KONKEY,0),"")'
                cols = [("K", "M", f'=IF($W{rr}="",IF({k}=1,{lab("att_none2")},""),INDEX(TEN_NAMA,$W{rr})&" · "&INDEX(TEN_KAMAR,$W{rr}))'),
                        ("N", "P", f'=IF($W{rr}="","",{DTXT(f"INDEX(TEN_KONTRAK,$W{rr})")})')]
            for a_, b_, f_ in cols:
                if a_ != b_: ws.merge_cells(f"{a_}{rr}:{b_}{rr}")
                ws[f"{a_}{rr}"] = f_
            for cc in range(11, 17):
                x = ws.cell(rr, cc); x.border = BOX; x.font = F(9); x.fill = fill(bg)
            ws[f"K{rr}"].font = F(9, True, NAVY)
            if kind != "kontrak": ws[f"N{rr}"].number_format = mfmt; ws[f"N{rr}"].alignment = RIGHTC; ws[f"N{rr}"].font = F(9, True, color)
            ws[f"O{rr}"].alignment = LEFTC
    list_block(19, "att_owed", 8, "owed", RED, "FFF5F5")
    list_block(29, "att_due7", 5, "due7", BLU, "F2F7FF")
    list_block(36, "att_kontrak", 4, "kontrak", AMB, "FFF8EC")
    # vacant rooms (B..I rows 36..)
    ws.merge_cells("B36:H36"); ws["B36"] = L("att_empty"); ws["B36"].font = F(11, True, AMB)
    for k in range(1, 7):
        rr = 36 + k
        ws[f"V{rr}"] = f'=IFERROR(SMALL(UNIT_EMPK,{k}),"")'
        e_ = f'$V{rr}=""'
        ws.merge_cells(f"B{rr}:D{rr}"); ws.merge_cells(f"E{rr}:F{rr}")
        ws[f"B{rr}"] = f'=IF({e_},IF({k}=1,{lab("att_none2")},""),INDEX(UNIT_CODE,$V{rr})&" · "&INDEX(UNIT_TIPE,$V{rr}))'
        ws[f"E{rr}"] = f'=IF({e_},"",INDEX(UNIT_NOWP,$V{rr}))'
        KL = rng(SKR, "L", U0, U1)
        ws.merge_cells(f"G{rr}:H{rr}")
        ws[f"G{rr}"] = f'=IF({e_},"",IF(INDEX({KL},$V{rr})="","–",{DTXT(f"INDEX({KL},$V{rr})")}))'
        for cc in range(2, 9):
            x = ws.cell(rr, cc); x.border = BOX; x.font = F(9); x.fill = fill("FFF8EC")
        ws[f"B{rr}"].font = F(9, True, NAVY); ws[f"E{rr}"].number_format = mfmt; ws[f"E{rr}"].alignment = RIGHTC; ws[f"G{rr}"].alignment = CENTER
    for col in ("S", "T", "V", "W"): ws.column_dimensions[col].hidden = True
    ws.merge_cells("B44:P44"); ws["B44"] = L("footer"); ws["B44"].font = F(8, False, MUTED)
    ws.freeze_panes = "A7"
    protect(ws)

    # ======================= HOME =======================
    ws = wsH
    ws.sheet_view.showGridLines = False
    setw(ws, {"A": 3, "B": 12, "C": 12, "D": 12, "E": 2.5, "F": 12, "G": 12, "H": 12, "I": 2.5, "J": 12, "K": 12, "L": 12, "M": 3})
    for rr in range(1, 56):
        for cc in range(1, 14): ws.cell(rr, cc).fill = fill("FFFFFF")
    for cc in range(1, 14):
        for rr in (1, 2, 3, 4): ws.cell(rr, cc).fill = fill(PRI)
    for rr in (1, 2, 3, 4): ws.row_dimensions[rr].height = 16
    logo = XLImage(os.path.join(ASSETS, "readyku_logo_dark.png"))
    _w, _h = logo.width, logo.height; logo.height = 40; logo.width = int(40 * _w / _h)
    ws.add_image(logo, "B2")
    ws.merge_cells("H2:L3"); ws["H2"] = "Ready to use templates"; ws["H2"].font = F(10, False, "C8DDE6", True)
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
    ws["F11"] = ("Kos Putri Melati" if not en else "Melati Boarding House") if sample else None
    ws["F11"].font = F(12, True, NAVY); ws["F11"].alignment = LEFTC
    ws.row_dimensions[11].height = 24
    ws["B13"] = L("menu"); ws["B13"].font = F(10, True, MUTED)
    btns = [("btn_bill", "d_bill", SBL, TEAL), ("btn_pay", "d_pay", SPY, ACC), ("btn_dash", "d_dash", SDB, PRI),
            ("btn_ten", "d_ten", STN, ACC), ("btn_kamar", "d_kamar", SKR, ACC), ("btn_mtr", "d_mtr", SMT, ACC),
            ("btn_kw", "d_kw", SKW, TEAL), ("btn_kp", "d_kp", SKP, TEAL), ("btn_tl", "d_tl", STL, ACC),
            ("btn_ex", "d_ex", SEX, ACC), ("btn_lap", "d_lap", SLP, PRI2), ("btn_set", "d_set", SS, NAVY)]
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
        rr = 32 + i; ws.row_dimensions[rr].height = 36
        n = ws.cell(rr, 2, i + 1); n.font = F(12, True, NAVY); n.fill = fill(GOLD); n.alignment = CENTER
        ws.merge_cells(start_row=rr, start_column=3, end_row=rr, end_column=12)
        t_ = ws.cell(rr, 3, L(f"qs{i + 1}")); t_.font = F(10); t_.alignment = LEFTW
    ws.merge_cells("B37:L37"); ws["B37"] = L("legend"); ws["B37"].font = F(9, True, ACC); ws["B37"].fill = fill(CREAM)
    ws.merge_cells("B38:L39"); ws["B38"] = L("footer2"); ws["B38"].font = F(8, False, MUTED, True); ws["B38"].alignment = LEFTW
    ws.row_dimensions[38].height = 18; ws.row_dimensions[39].height = 18
    ws.merge_cells("B41:L41"); ws["B41"] = L("footer"); ws["B41"].font = F(9, True, NAVY)
    protect(ws)

    # ---------- print setup ----------
    portrait = (wsH, wsK)
    vis = (wsH, wsD, wsB, wsK, wsKP, wsR, wsN, wsM, wsP, wsT, wsE, wsL, wsS)
    for w in vis:
        w.page_setup.orientation = "portrait" if w in portrait else "landscape"
        w.page_setup.paperSize = w.PAPERSIZE_A4
        w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
        w.print_options.horizontalCentered = True
        w.page_margins.left = w.page_margins.right = 0.4
        w.oddFooter.center.text = "Readyku – readyku.id   &P / &N"
    for w in (wsR, wsN, wsP, wsT, wsE, wsB, wsKP): w.print_title_rows = "5:5" if w not in (wsB, wsKP) else "13:13"
    wsD.print_area = "A1:Q44"; wsK.print_area = "A1:H45"; wsB.print_area = f"A1:Q{B1 + 4}"; wsKP.print_area = f"A1:L{R1 + 3}"
    wsL.print_area = f"A1:O{rk0 + N_UNIT - 1}"; wsM.print_area = f"A1:{CL(6 + N_MON)}{U1 + 3}"
    if os.environ.get("RENDER") or os.environ.get("CROPS"):
        if sample:
            nu, nt = len(SD.UNITS), len(SD.TENANTS)
            for rr in range(B0 + nt - 4, B1 + 1): wsB.row_dimensions[rr].hidden = True
            for rr in range(U0 + nu, U1 + 1): wsR.row_dimensions[rr].hidden = True; wsM.row_dimensions[rr].hidden = True
            for rr in range(E0 + nt, E1 + 1): wsN.row_dimensions[rr].hidden = True
            for rr in range(LP_RK0 + nu, LP_RK0 + N_UNIT): wsL.row_dimensions[rr].hidden = True
            for rr in range(14 + 12, 14 + N_MON): wsKP.row_dimensions[rr].hidden = True
    if os.environ.get("RENDER"):
        areas = {wsH: "A1:M41", wsD: "A1:Q44", wsB: f"A1:Q{B1 + 4}", wsK: "A1:I45", wsKP: f"A1:L{14 + N_MON + 3}", wsR: f"A1:O{U1 + 3}",
                 wsN: f"A1:V{E1 + 4}", wsM: f"A1:{CL(6 + N_MON)}{U1 + 3}", wsP: "A1:K30", wsT: "A1:I20", wsE: "A1:I30", wsL: f"A1:O{LP_RK0 + N_UNIT - 1}", wsS: "A1:N34"}
        for w, a in areas.items():
            w.print_area = a; w.print_title_rows = None; w.page_setup.fitToHeight = 1
            w.oddFooter.center.text = ""
            w.page_margins.top = w.page_margins.bottom = 0.2; w.page_margins.left = w.page_margins.right = 0.2
            w.page_setup.orientation = "landscape"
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
                w.page_setup.orientation = "portrait" if w in (wsK,) else "landscape"
                first = first or w
            else:
                w.sheet_state = "hidden"; w.print_area = None
        wb.active = wb.worksheets.index(first)
        for w in wb.worksheets: w.sheet_view.tabSelected = (w is first)
    from openpyxl.workbook.properties import CalcProperties
    wb.calculation = CalcProperties(fullCalcOnLoad=True)
    wb.properties.creator = "Readyku (readyku.id)"
    wb.properties.title = "Readyku Kelola Kos & Kontrakan"
    wb.save(out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
    print("saved", sys.argv[2])
