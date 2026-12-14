"""Build Readyku #16 Titip Jual ke Warung & Toko (konsinyasi untuk penitip; tanpa makro, Excel 2016+, 2 bahasa)."""
import sys, os, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.formatting.rule import FormulaRule
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.drawing.image import Image as XLImage
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as CL
from kamus import K
import sample_data as SD

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# ---------- tema: cokelat roti + karamel, identitas Readyku navy/toska ----------
PRI, PRI2, ACC, NAVY, TEAL, GOLD = "7B3F1E", "A8652F", "D9822B", "12263A", "0E7C6E", "F5A524"
CREAM, LILAC, GREY, LINE, MUTED = "FBF5EE", "F6EEE4", "F2F1EF", "E2D7CB", "6B5E55"
RED_L, AMB_L, GRN_L, BLU_L = "FDE2E1", "FFF1D6", "DDF3E8", "E3EEFF"
RED, AMB, GRN, BLU = "B42318", "9A5B00", "146C43", "1D4ED8"
FONT = "Arial"

N_MIT, N_PRD, N_HK, N_VIS, N_SET, N_EX = SD.N_MIT, SD.N_PRD, SD.N_HK, SD.N_VIS, SD.N_SET, SD.N_EX
M0 = 6; M1 = M0 + N_MIT - 1          # Mitra
P0 = 6; P1 = P0 + N_PRD - 1          # Produk
H0 = 6; H1 = H0 + N_HK - 1           # Harga Khusus
V0 = 6; V1 = V0 + N_VIS - 1          # Kunjungan
S0 = 6; S1 = S0 + N_SET - 1          # Setoran
X0 = 6; X1 = X0 + N_EX - 1           # Biaya
G0 = 30; G1 = G0 + N_MIT - 1         # Hitung grid rows (mitra); bulan di baris 4-16
GS, GP, GU = 3, 3 + N_PRD + 1, 3 + 2 * (N_PRD + 1)   # Hitung grid start cols: stok, harga, umur
LS0 = 20                             # daftar pilihan di Pengaturan
JD0 = 13; JD1 = JD0 + N_MIT - 1      # Jadwal rows
NT0 = 13; NT1 = NT0 + 14             # Nota product lines (15)
LP_M0 = 9                            # Laporan monthly rows 9..20, total 21
LP_K0 = 26                           # Laporan per mitra rows
LP_P0 = LP_K0 + N_MIT + 4            # Laporan per produk rows

SH = "Home"; SDB = "Dashboard"; SJD = "Jadwal | Route"; SNT = "Nota | Note"; SKP = "Kartu Mitra | Partner Card"
SKJ = "Kunjungan | Visits"; SST = "Setoran | Payments"; SMI = "Mitra | Partners"; SPR = "Produk | Products"
SHK = "Harga Khusus | Prices"; SBY = "Biaya | Costs"; SLP = "Laporan | Report"; SS = "Pengaturan | Settings"; SKM = "Kamus"; SHT = "Hitung"


def q(name): return f"'{name}'"
def lab(key):
    assert key in K, key
    return f'VLOOKUP("{key}",KAMUS,LANG_COL,FALSE)'
def L(key): return "=" + lab(key)
def MON(x): return f'VLOOKUP("m"&MONTH({x}),KAMUS,LANG_COL,FALSE)'
def DAYN(x): return f'VLOOKUP("w"&WEEKDAY({x}),KAMUS,LANG_COL,FALSE)'
def DTXT(x): return f'DAY({x})&" "&{MON(x)}&" "&YEAR({x})'
def DTXT2(x): return f'{DAYN(x)}&" "&DAY({x})&" "&{MON(x)}'
def RP(x): return f'CURSYM&FIXED({x},0)'
def NUM(x): return f'FIXED({x},0)'


def ENC(x):
    """URL-encode tanpa ENCODEURL (tidak ada di Excel Mac & Excel untuk web)."""
    for a, b in [(" · ", " "), ("–", "-"), ("%", "%25"), ("&", "%26"), ("#", "%23"), ("+", "%2B"), ("?", "%3F"), (" ", "%20"), ("·", "%C2%B7"), ("–", "%E2%80%93"), ("—", "%E2%80%94"), ('""', "%22"), ("*", "%2A")]:
        x = f'SUBSTITUTE({x},"{a}","{b}")'
    return f'SUBSTITUTE({x},CHAR(10),"%0A")'


def fill(c): return PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
inp_side = Side(style="thin", color="C9A988")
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
    c.font = F(9, True, PRI2 if auto else ACC); c.alignment = CENTER; c.fill = fill(LILAC if auto else "FFF3E6")


def protect(ws):
    p = ws.protection
    p.sheet = True; p.formatColumns = False; p.formatRows = False
    p.selectLockedCells = False; p.selectUnlockedCells = False


def add_dv(ws, sqref, formula, prompt_id, prompt_en, kind="list", allow_blank=True, op=None, f2=None, err=True):
    dv = DataValidation(type=kind, formula1=formula, formula2=f2, operator=op, allow_blank=allow_blank, showDropDown=False)
    dv.promptTitle = "Readyku"; dv.prompt = f"{prompt_id} / {prompt_en}"[:255]; dv.showInputMessage = True
    dv.errorTitle = "Readyku"
    dv.error = "Isian tidak valid. Pilih dari daftar atau periksa angka. / Invalid entry. Choose from the list or check the number."
    dv.showErrorMessage = err; dv.errorStyle = "stop" if err else "information"
    ws.add_data_validation(dv)
    for part in sqref.split(): dv.add(part)
    return dv


def chk(conds, ok='"✓"'):
    out = ok
    for cond, val in reversed(conds):
        msg = val[1:] if val.startswith("=") else lab(val)
        out = f'IF({cond},"⚠ "&{msg},{out})'
    return out


def cf_check(ws, rng, first):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT(${first},1)="⚠"'], fill=fill(AMB_L), font=Font(color=AMB, bold=True)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT(${first},1)="✓"'], font=Font(color=GRN, bold=True)))


def build(variant, out_path, S_in=None):
    lang = "EN" if variant in ("sample_en", "blank_en") else "ID"
    sample = variant in ("contoh_id", "sample_en") or S_in is not None
    deco = S_in is None
    en = lang == "EN"
    C = SD.consts(lang)
    S = S_in if S_in is not None else (SD.sample_inputs(lang) if sample else None)
    REFD = S["ref"] if sample else None
    def tx(lst, v): return lst[v] if isinstance(v, int) and 0 <= v < len(lst) else v
    money = "#,##0"
    mfmt = '#,##0;-#,##0;"–"'
    pct = "0.0%"
    datefmt = "dd mmm yyyy"
    qtyf = '#,##0;-#,##0;"–"'

    wb = Workbook()
    wsH = wb.active; wsH.title = SH
    names = [SDB, SJD, SNT, SKP, SKJ, SST, SMI, SPR, SHK, SBY, SLP, SS, SKM, SHT]
    ws_ = {n: wb.create_sheet(n) for n in names}
    wsD, wsJ, wsN, wsK, wsV, wsP, wsM, wsR, wsHK, wsX, wsL, wsS, wsKM, wsHT = (ws_[n] for n in names)
    tabs = {wsH: GOLD, wsD: PRI, wsJ: TEAL, wsN: TEAL, wsK: TEAL, wsV: ACC, wsP: ACC, wsM: ACC, wsR: ACC, wsHK: ACC, wsX: ACC, wsL: PRI2, wsS: NAVY}
    for w, c in tabs.items(): w.sheet_properties.tabColor = c

    def name(n, ref): wb.defined_names[n] = DefinedName(n, attr_text=ref)
    def rng(sheet, col, r0, r1): return f"{q(sheet)}!${col}${r0}:${col}${r1}"
    cu = lambda k: f'={lab(k)}&CHAR(10)&"("&CURSYM&")"'

    def selbox(ws, r, c0, c1, value=None, fmt=None):
        ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        for cc in range(c0, c1 + 1):
            x = ws.cell(r, cc); x.fill = fill("FFE7B8"); x.protection = UNLOCK
            x.border = Border(top=med, bottom=med, left=med if cc == c0 else None, right=med if cc == c1 else None)
        x = ws.cell(r, c0); x.value = value; x.font = F(11, True, NAVY); x.alignment = LEFTC
        if fmt: x.number_format = fmt
        ws.row_dimensions[r].height = 26

    def tile(ws_, r, c0, c1, title_key, value_f, fmt, accent=PRI, sub_f=None, big=17, rows=3):
        last = r + rows - 1
        for rr in range(r, last + 1):
            for cc in range(c0, c1 + 1):
                ws_.cell(rr, cc).fill = fill("FFFFFF" if rr > r else accent)
                ws_.cell(rr, cc).border = Border(left=thin if cc == c0 else None, right=thin if cc == c1 else None,
                                                 top=thin if rr == r else None, bottom=thin if rr == last else None)
        ws_.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
        ws_.merge_cells(start_row=r + 1, start_column=c0, end_row=last - 1, end_column=c1)
        ws_.merge_cells(start_row=last, start_column=c0, end_row=last, end_column=c1)
        t_ = ws_.cell(r, c0, L(title_key)); t_.font = F(9, True, "FFFFFF"); t_.alignment = CENTER
        v = ws_.cell(r + 1, c0, value_f); v.font = F(big, True, NAVY); v.alignment = CENTER; v.number_format = fmt
        s = ws_.cell(last, c0, sub_f if sub_f else "=CURSYM"); s.font = F(8, False, MUTED, True); s.alignment = CENTER

    # ---------------- Kamus ----------------
    wsKM["A1"], wsKM["B1"], wsKM["C1"] = "key", "ID", "EN"
    for i, (k, (vid, ven)) in enumerate(K.items(), start=2):
        wsKM.cell(i, 1, k); wsKM.cell(i, 2, vid); wsKM.cell(i, 3, ven)
    name("KAMUS", f"{SKM}!$A$2:$C${len(K) + 1}")
    wsKM.sheet_state = "hidden"; protect(wsKM)

    # ---------------- names ----------------
    MC = dict(NAMA="B", JENIS="C", PIC="D", WA="E", AREA="F", SKEMA="G", KOM="H", INTV="I", MULAI="J", STATUS="K",
              LAST="M", NEXT="N", STOK="O", NILAI="P", OWE="Q", LPAY="R", ON="T", WA62="U", SKI="V", INTVE="W", UMIN="X",
              SHOW="Y", JKEY="Z", OWEKEY="AA", STI="AB", JST="AC", MLAKU="AD", MNILAI="AE", MBASI="AF", MHPP="AG", MRUGI="AH",
              MBIAYA="AI", MLABA="AJ", MACT="AK", MLKEY="AL", MTARIK="AM", DUE="AN", PAID="AO")
    for n, col in MC.items(): name("MIT_" + n, rng(SMI, col, M0, M1))
    PC = dict(NAMA="B", SAT="C", HPP="D", TITIP="E", JUAL="F", UMUR="G", STOK="K", NILAI="L", MLAKU="P", MKEY="Q")
    for n, col in PC.items(): name("PRD_" + n, rng(SPR, col, P0, P1))
    name("HK_KEY", rng(SHK, "H", H0, H1)); name("HK_HARGA", rng(SHK, "D", H0, H1))
    VC = dict(DATE="B", MIT="C", PRD="D", SISA="E", BASI="F", TARIK="G", KIRIM="H", PREV="J", LAKU="K", HARGA="L", NILAI="M", STOK="N",
              KEY="P", PROW="Q", MI="R", PI="S", MKEY="T", YEAR="U", HPPL="V", RUGI="W", NT="X", SE="Y", DN="Z")
    for n, col in VC.items(): name("VIS_" + n, rng(SKJ, col, V0, V1))
    SC = dict(DATE="B", MIT="C", AMT="D", MET="E", MI="I", MKEY="J", YEAR="K", DN="L")
    for n, col in SC.items(): name("SET_" + n, rng(SST, col, S0, S1))
    XC = dict(DATE="B", CAT="C", MIT="D", AMT="F", MKEY="I", YEAR="J")
    for n, col in XC.items(): name("EX_" + n, rng(SBY, col, X0, X1))
    name("SKEMA_LIST", rng(SS, "B", LS0, LS0 + 1)); name("STATUS_LIST", rng(SS, "D", LS0, LS0 + 1))
    name("JENIS_LIST", rng(SS, "F", LS0, LS0 + 9)); name("BAYAR_LIST", rng(SS, "H", LS0, LS0 + 7))
    name("KAT_LIST", rng(SS, "J", LS0, LS0 + 9)); name("SAT_LIST", rng(SS, "L", LS0, LS0 + 7))

    # ======================= SETTINGS =======================
    ws = wsS
    LASTS = 13
    band(ws, "set_title", "set_desc", LASTS)
    setw(ws, {"B": 30, "C": 16, "D": 16, "E": 3, "F": 20, "G": 3, "H": 16, "I": 3, "J": 20, "K": 3, "L": 12, "M": 12})
    ws.merge_cells("B5:H5"); ws["B5"] = L("set_sec1"); ws["B5"].font = F(11, True, ACC)
    prof = [("set_addr", "h_addr", "Perum Griya Asri Blok C-7, Tambun, Bekasi" if sample else None, "@"),
            ("set_wa", "h_wa", "0812-7788-1616" if sample else None, "@"),
            ("set_rek", "h_rek", ("BRI 0123-01-016161-53-0 a.n. Lia Kartika" if not en else "BRI 0123-01-016161-53-0 (Lia Kartika)") if sample else None, "@"),
            ("set_cur", "h_cur", "Rp", "@"),
            ("set_ref", "h_ref", REFD, datefmt),
            ("set_intv", "h_intv", S["intv_def"] if sample else 7, "0"),
            ("set_batas", "h_batas", S["batas"] if sample else 14, "0")]
    for i, (lk, hk, val, fmt) in enumerate(prof):
        r = 6 + i
        ws.row_dimensions[r].height = 30
        a = ws.cell(r, 2, L(lk)); a.font = F(10, True); a.alignment = LEFTW; a.fill = fill(CREAM); a.border = BOX
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        b = ws.cell(r, 3, val); b.font = F(11, True, NAVY); b.border = INBOX; b.protection = UNLOCK; b.number_format = fmt; b.alignment = LEFTC
        ws.cell(r, 4).border = INBOX; ws.cell(r, 4).protection = UNLOCK
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=LASTS)
        h = ws.cell(r, 5, L(hk)); h.font = F(9, False, MUTED, True); h.alignment = LEFTW
    add_dv(ws, "C10", "36526", "Tanggal hari ini. Kosong = tanggal komputer", "Today's date. Blank = computer date", kind="date", op="greaterThan")
    add_dv(ws, "C11", "1", "Hari (1–60)", "Days (1–60)", kind="whole", op="between", f2="60")
    add_dv(ws, "C12", "1", "Hari (1–120)", "Days (1–120)", kind="whole", op="between", f2="120")
    ws.merge_cells(f"B{LS0 - 3}:M{LS0 - 3}"); ws[f"B{LS0 - 3}"] = L("set_sec2"); ws[f"B{LS0 - 3}"].font = F(11, True, ACC)
    ws.merge_cells(f"B{LS0 - 2}:M{LS0 - 2}"); ws[f"B{LS0 - 2}"] = L("set_list_hint"); ws[f"B{LS0 - 2}"].font = F(9, False, MUTED, True)
    ws[f"B{LS0 - 2}"].alignment = LEFTW; ws.row_dimensions[LS0 - 2].height = 44
    header_row(ws, LS0 - 1, list("BDFHJL"), ["c_skema", "c_status", "c_jenis", "c_bayar", "c_kat", "c_sat"], height=30, color=PRI2)
    style_range(ws, ["B", "D"], LS0, LS0 + 1, "calc", "@", LEFTC)
    style_range(ws, ["F", "J"], LS0, LS0 + 9, "input", "@", LEFTC)
    style_range(ws, ["H", "L"], LS0, LS0 + 7, "input", "@", LEFTC)
    for i, v in enumerate(C["SKEMA"]): ws[f"B{LS0 + i}"] = v
    for i, v in enumerate(C["STATUS"]): ws[f"D{LS0 + i}"] = v
    for i, v in enumerate(C["JENIS"]): ws[f"F{LS0 + i}"] = v
    for i, v in enumerate(C["BAYAR"]): ws[f"H{LS0 + i}"] = v
    for i, v in enumerate(C["KAT"]): ws[f"J{LS0 + i}"] = v
    for i, v in enumerate(C["SAT"]): ws[f"L{LS0 + i}"] = v
    ws.merge_cells(f"B{LS0 + 3}:D{LS0 + 5}"); ws[f"B{LS0 + 3}"] = L("set_fixed_hint"); ws[f"B{LS0 + 3}"].font = F(8, False, MUTED, True)
    ws[f"B{LS0 + 3}"].alignment = TOPW
    sysrows = [
        ("LANG_COL", '=IF(Home!$F$10="EN",3,2)'),
        ("CURSYM", '=IF($C$9="","",$C$9)'),
        ("BIZNAME", f'=IF(Home!$F$11="",{lab("biz_placeholder")},Home!$F$11)'),
        ("REF_D", "=IF(ISNUMBER($C$10),INT($C$10),TODAY())"),
        ("INTVDEF", "=IF(N($C$11)>0,INT($C$11),7)"),
        ("BATASH", "=IF(N($C$12)>0,INT($C$12),14)"),
        ("ADDR", '=$C$6&""'), ("OWNWA", '=$C$7&""'), ("REKBAYAR", '=$C$8&""'),
        ("REFKEY", "=YEAR(REF_D)*100+MONTH(REF_D)"),
    ]
    ws["Y5"] = "SYSTEM"; ws["Y5"].font = F(8, True, MUTED)
    for i, (nm, f) in enumerate(sysrows):
        r = 6 + i
        ws[f"Y{r}"] = nm; ws[f"Z{r}"] = f
        ws[f"Y{r}"].font = F(8, False, MUTED); ws[f"Z{r}"].font = F(8, False, MUTED)
        name(nm, f"{q(SS)}!$Z${r}")
    for col in "NOPQRSTUVWXYZ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "A5"
    protect(ws)

    # ======================= PRODUK =======================
    ws = wsR
    band(ws, "pr_title", "pr_desc", 15)
    group_label(ws, "B4:H4", "grp_input"); group_label(ws, "I4:O4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFGH"), ["c_produk", "c_sat", cu("c_hpp"), cu("c_titip"), cu("c_jual"), "c_umur", "c_note"], height=48)
    header_row(ws, 5, list("IJKLMNO"), [cu("c_untung_pcs"), "c_margin", "c_stok_toko", cu("c_nilai_stok"), "c_laku_th", "c_basi_th", "c_check"], height=48, color=PRI2)
    setw(ws, {"B": 30, "C": 8, "D": 11, "E": 11, "F": 11, "G": 10, "H": 20, "I": 11, "J": 9, "K": 10, "L": 12, "M": 10, "N": 10, "O": 30})
    style_range(ws, ["B", "H"], P0, P1, "input", "@", LEFTC); style_range(ws, ["C"], P0, P1, "input", "@", CENTER)
    style_range(ws, list("DEF"), P0, P1, "input", money, RIGHTC); style_range(ws, ["G"], P0, P1, "input", "0", CENTER)
    style_range(ws, list("IL"), P0, P1, "calc", mfmt, RIGHTC); style_range(ws, ["J"], P0, P1, "calc", pct, CENTER)
    style_range(ws, list("KMN"), P0, P1, "calc", qtyf, CENTER); style_range(ws, ["O"], P0, P1, "calc", None, LEFTC)
    for i in range(N_PRD):
        r = P0 + i
        ws[f"I{r}"] = f'=IF($B{r}="","",N($E{r})-N($D{r}))'
        ws[f"J{r}"] = f'=IF(OR($B{r}="",N($E{r})=0),"",(N($E{r})-N($D{r}))/$E{r})'
        ws[f"K{r}"] = f'=IF($B{r}="","",SUM({q(SHT)}!{CL(GS + i)}{G0}:{CL(GS + i)}{G1}))'
        ws[f"L{r}"] = f'=IF($B{r}="","",SUMPRODUCT({q(SHT)}!{CL(GS + i)}{G0}:{CL(GS + i)}{G1},{q(SHT)}!{CL(GP + i)}{G0}:{CL(GP + i)}{G1}))'
        ws[f"M{r}"] = f'=IF($B{r}="","",SUMIFS(VIS_LAKU,VIS_PRD,$B{r},VIS_YEAR,YEAR(REF_D)))'
        ws[f"N{r}"] = f'=IF($B{r}="","",SUMIFS(VIS_BASI,VIS_PRD,$B{r},VIS_YEAR,YEAR(REF_D)))'
        ws[f"P{r}"] = f'=IF($B{r}="",0,SUMIFS(VIS_LAKU,VIS_PRD,$B{r},VIS_MKEY,SELKEY))'
        ws[f"Q{r}"] = f'=IF(OR($B{r}="",$P{r}<=0),"",$P{r}+({N_PRD + 1}-{i + 1})/1000)'
        ws[f"O{r}"] = (f'=IF(AND($B{r}="",$D{r}="",$E{r}=""),"",' + chk([
            (f'$B{r}=""', "chk_nama"),
            (f'COUNTIF(PRD_NAMA,$B{r})>1', "chk_dobel"),
            (f'NOT(ISNUMBER($E{r}))', "chk_titip"),
            (f'AND(ISNUMBER($D{r}),ISNUMBER($E{r}),$E{r}<$D{r})', "chk_rugi_pcs"),
            (f'AND(ISNUMBER($F{r}),ISNUMBER($E{r}),$F{r}<$E{r})', "chk_jual_kecil"),
            (f'N($G{r})<=0', "chk_umur")]) + ")")
    if sample:
        for i, p in enumerate(S["produk"]):
            r = P0 + i
            ws[f"B{r}"] = p["nama"]; ws[f"C{r}"] = p["sat"]; ws[f"D{r}"] = p["hpp"]; ws[f"E{r}"] = p["titip"]; ws[f"F{r}"] = p["jual"]; ws[f"G{r}"] = p["umur"]
        if deco:
            ws[f"H{P0 + 4}"] = "Kemasan 150 g" if not en else "150 g pack"
            ws[f"H{P0}"] = "Paling laris" if not en else "Best seller"
    add_dv(ws, f"C{P0}:C{P1}", "SAT_LIST", "Satuan", "Unit", err=False)
    add_dv(ws, f"D{P0}:F{P1}", "0", "Angka ≥ 0", "Number ≥ 0", kind="decimal", op="greaterThanOrEqual")
    add_dv(ws, f"G{P0}:G{P1}", "1", "Umur simpan dalam hari (1–3650)", "Shelf life in days (1–3650)", kind="whole", op="between", f2="3650")
    cf_check(ws, f"O{P0}:O{P1}", f"O{P0}")
    ws.conditional_formatting.add(f"I{P0}:I{P1}", FormulaRule(formula=[f'AND(ISNUMBER($I{P0}),$I{P0}<0)'], font=Font(color=RED, bold=True)))
    for col in "PQ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= MITRA =======================
    ws = wsM
    band(ws, "mi_title", "mi_desc", 19)
    group_label(ws, "B4:L4", "grp_input"); group_label(ws, "M4:S4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFGHIJKL"), ["c_mitra", "c_jenis", "c_pic", "c_wa", "c_area", "c_skema", "c_komisi", "c_intv", "c_mulai", "c_status", "c_note"], height=48)
    header_row(ws, 5, list("MNOPQRS"), ["c_last", "c_next", "c_stok_toko", cu("c_nilai_stok"), cu("c_owe"), "c_lpay", "c_check"], height=48, color=PRI2)
    setw(ws, {"B": 26, "C": 14, "D": 13, "E": 15, "F": 18, "G": 13, "H": 9, "I": 9, "J": 12, "K": 10, "L": 16, "M": 12, "N": 12, "O": 9, "P": 12, "Q": 12, "R": 12, "S": 30})
    style_range(ws, list("BDEFL"), M0, M1, "input", "@", LEFTC); style_range(ws, list("CGK"), M0, M1, "input", "@", LEFTC)
    style_range(ws, ["H"], M0, M1, "input", "0%", CENTER); style_range(ws, ["I"], M0, M1, "input", "0", CENTER)
    style_range(ws, ["J"], M0, M1, "input", datefmt, CENTER)
    style_range(ws, list("MNR"), M0, M1, "calc", datefmt, CENTER); style_range(ws, ["O"], M0, M1, "calc", qtyf, CENTER)
    style_range(ws, list("PQ"), M0, M1, "calc", mfmt, RIGHTC); style_range(ws, ["S"], M0, M1, "calc", None, LEFTC)
    for i in range(N_MIT):
        r = M0 + i; g = G0 + i
        B_ = f"$B{r}"
        ws[f"T{r}"] = f'=IF({B_}="",0,1)'
        sw = f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($E{r}," ",""),"-",""),"+",""),".",""),"(","")'
        ws[f"U{r}"] = f'=IF($E{r}="","",IF(LEFT({sw},1)="0","62"&MID({sw},2,20),{sw}))'
        ws[f"V{r}"] = f'=IF($G{r}="",1,IFERROR(MATCH($G{r},SKEMA_LIST,0),1))'
        ws[f"W{r}"] = f'=IF(N($I{r})>0,INT($I{r}),INTVDEF)'
        ws[f"X{r}"] = f'=MIN({q(SHT)}!{CL(GU)}{g}:{CL(GU + N_PRD - 1)}{g})'
        ws[f"AB{r}"] = f'=IF($K{r}="",1,IFERROR(MATCH($K{r},STATUS_LIST,0),1))'
        ws[f"AN{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_NILAI,VIS_MIT,{B_},VIS_DN,"<="&REF_D))'
        ws[f"AO{r}"] = f'=IF({B_}="",0,SUMIFS(SET_AMT,SET_MIT,{B_},SET_DN,"<="&REF_D))'
        ws[f"M{r}"] = f'=IF({B_}="","",IF(COUNTIF(VIS_MIT,{B_})=0,"",SUMPRODUCT(MAX((VIS_MIT={B_})*VIS_DN))))'
        ws[f"N{r}"] = f'=IF({B_}="","",IF($M{r}="",IF(ISNUMBER($J{r}),$J{r},REF_D),$M{r}+MIN($W{r},$X{r})))'
        ws[f"O{r}"] = f'=IF({B_}="","",SUM({q(SHT)}!{CL(GS)}{g}:{CL(GS + N_PRD - 1)}{g}))'
        ws[f"P{r}"] = f'=IF({B_}="","",SUMPRODUCT({q(SHT)}!{CL(GS)}{g}:{CL(GS + N_PRD - 1)}{g},{q(SHT)}!{CL(GP)}{g}:{CL(GP + N_PRD - 1)}{g}))'
        ws[f"Q{r}"] = f'=IF({B_}="","",$AN{r}-$AO{r})'
        ws[f"R{r}"] = f'=IF({B_}="","",IF(COUNTIFS(SET_MIT,{B_},SET_DN,"<="&REF_D)=0,"",SUMPRODUCT(MAX((SET_MIT={B_})*(SET_DN<=REF_D)*SET_DN))))'
        ws[f"Y{r}"] = f'=IF({B_}="",0,IF(OR($AB{r}=1,$O{r}>0,$Q{r}>0.5),1,0))'
        ws[f"Z{r}"] = f'=IF($Y{r}=1,$N{r}*100+{i + 1},"")'
        ws[f"AA{r}"] = f'=IF(AND({B_}<>"",N($Q{r})>0.5),$Q{r}+({N_MIT + 1}-{i + 1})/1000,"")'
        ws[f"AC{r}"] = f'=IF($Y{r}=0,"",IF($N{r}<REF_D,1,IF($N{r}=REF_D,2,IF($N{r}=REF_D+1,3,4))))'
        ws[f"AD{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_LAKU,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AE{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_NILAI,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AF{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_BASI,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AG{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_HPPL,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AH{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_RUGI,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AI{r}"] = f'=IF({B_}="",0,SUMIFS(EX_AMT,EX_MIT,{B_},EX_MKEY,SELKEY))'
        ws[f"AJ{r}"] = f"=$AE{r}-$AG{r}-$AH{r}-$AI{r}"
        ws[f"AM{r}"] = f'=IF({B_}="",0,SUMIFS(VIS_TARIK,VIS_MIT,{B_},VIS_MKEY,SELKEY))'
        ws[f"AK{r}"] = f'=IF(AND({B_}<>"",$AD{r}+$AF{r}+$AM{r}>0),1,0)'
        ws[f"AL{r}"] = f'=IF($AK{r}=1,$AJ{r}+({N_MIT + 1}-{i + 1})/1000,"")'
        ws[f"S{r}"] = (f'=IF(AND({B_}="",$C{r}="",$E{r}=""),"",' + chk([
            (f'{B_}=""', "chk_nama"),
            (f'COUNTIF(MIT_NAMA,{B_})>1', "chk_dobel"),
            (f'AND($V{r}=2,NOT(ISNUMBER($H{r})))', "chk_komisi"),
            (f'AND(ISNUMBER($H{r}),OR($H{r}<0,$H{r}>=1))', "chk_komisi2"),
            (f'AND($G{r}<>"",ISNA(MATCH($G{r},SKEMA_LIST,0)))', "chk_skema"),
            (f'$E{r}=""', "chk_wa")]) + ")")
    if sample:
        for i, m in enumerate(S["mitra"]):
            r = M0 + i
            ws[f"B{r}"] = m["nama"]; ws[f"C{r}"] = m["jenis"]; ws[f"D{r}"] = m["pic"]; ws[f"E{r}"] = m["wa"]; ws[f"F{r}"] = m["area"]
            ws[f"G{r}"] = tx(C["SKEMA"], m["skema"]); ws[f"H{r}"] = m["komisi"]; ws[f"I{r}"] = m["intv"]; ws[f"J{r}"] = m["mulai"]
            ws[f"K{r}"] = tx(C["STATUS"], m["status"])
        if deco:
            ws[f"L{M0 + 8}"] = "Berhenti: banyak basi" if not en else "Stopped: too much waste"
            ws[f"L{M0 + 2}"] = "Bayar tiap tgl 5" if not en else "Pays on the 5th"
            ws[f"L{M0 + 6}"] = "Bayar tiap tgl 10" if not en else "Pays on the 10th"
    add_dv(ws, f"C{M0}:C{M1}", "JENIS_LIST", "Jenis mitra", "Partner type", err=False)
    add_dv(ws, f"G{M0}:G{M1}", "SKEMA_LIST", "Harga titip = setor harga tetap per pcs. Komisi % = toko ambil persen dari harga jual", "Fixed price = shop pays a fixed price per pcs. Commission % = shop keeps a % of the retail price")
    add_dv(ws, f"H{M0}:H{M1}", "0", "Komisi toko, contoh 20%", "Shop commission, e.g. 20%", kind="decimal", op="between", f2="0.99")
    add_dv(ws, f"I{M0}:I{M1}", "1", "Kunjungi tiap berapa hari (1–60)", "Visit every N days (1–60)", kind="whole", op="between", f2="60")
    add_dv(ws, f"J{M0}:J{M1}", "36526", "Tanggal mulai titip", "Consignment start date", kind="date", op="greaterThan")
    add_dv(ws, f"K{M0}:K{M1}", "STATUS_LIST", "Aktif / Berhenti", "Active / Stopped")
    cf_check(ws, f"S{M0}:S{M1}", f"S{M0}")
    ws.conditional_formatting.add(f"Q{M0}:Q{M1}", FormulaRule(formula=[f'AND(ISNUMBER($Q{M0}),$Q{M0}>0.5)'], font=Font(color=RED, bold=True)))
    ws["AQ2"] = "=REF_D"
    ws.conditional_formatting.add(f"N{M0}:N{M1}", FormulaRule(formula=[f'AND(ISNUMBER($N{M0}),$Y{M0}=1,$N{M0}<$AQ$2)'], font=Font(color=RED, bold=True)))
    for c_ in range(20, 44): ws.column_dimensions[CL(c_)].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= HARGA KHUSUS =======================
    ws = wsHK
    band(ws, "hk_title", "hk_desc", 8)
    group_label(ws, "B4:E4", "grp_input"); group_label(ws, "F4:G4", "grp_auto", True)
    header_row(ws, 5, list("BCDE"), ["c_mitra", "c_produk", cu("c_hk"), "c_note"], height=44)
    header_row(ws, 5, list("FG"), [cu("c_normal"), "c_check"], height=44, color=PRI2)
    setw(ws, {"B": 26, "C": 30, "D": 13, "E": 22, "F": 13, "G": 32})
    style_range(ws, list("BCE"), H0, H1, "input", "@", LEFTC); style_range(ws, ["D"], H0, H1, "input", money, RIGHTC)
    style_range(ws, ["F"], H0, H1, "calc", mfmt, RIGHTC); style_range(ws, ["G"], H0, H1, "calc", None, LEFTC)
    for i in range(N_HK):
        r = H0 + i
        ws[f"H{r}"] = f'=IF(OR($B{r}="",$C{r}="",NOT(ISNUMBER($D{r}))),"",$B{r}&"|"&$C{r})'
        ws[f"I{r}"] = f'=IF($B{r}="","",IFERROR(MATCH($B{r},MIT_NAMA,0),""))'
        ws[f"J{r}"] = f'=IF($C{r}="","",IFERROR(MATCH($C{r},PRD_NAMA,0),""))'
        ws[f"F{r}"] = (f'=IF(OR($I{r}="",$J{r}=""),"",IF(INDEX(MIT_SKI,$I{r})=2,N(INDEX(PRD_JUAL,$J{r}))*(1-N(INDEX(MIT_KOM,$I{r}))),N(INDEX(PRD_TITIP,$J{r}))))')
        ws[f"G{r}"] = (f'=IF(AND($B{r}="",$C{r}="",$D{r}=""),"",' + chk([
            (f'$I{r}=""', "chk_mitra"), (f'$J{r}=""', "chk_prd"), (f'NOT(ISNUMBER($D{r}))', "chk_hk"),
            (f'COUNTIF($H${H0}:$H{r},$H{r})>1', "chk_hk_dobel")]) + ")")
    if sample:
        for i, ((mn, pn), h) in enumerate(S["hk"].items()):
            r = H0 + i
            ws[f"B{r}"] = mn; ws[f"C{r}"] = pn; ws[f"D{r}"] = h
            if deco: ws[f"E{r}"] = ("Harga khusus kantin sekolah" if i == 0 else "Langganan, ambil banyak") if not en else ("School canteen price" if i == 0 else "Regular, large volume")
    add_dv(ws, f"B{H0}:B{H1}", "MIT_NAMA", "Pilih mitra", "Choose a partner")
    add_dv(ws, f"C{H0}:C{H1}", "PRD_NAMA", "Pilih produk", "Choose a product")
    add_dv(ws, f"D{H0}:D{H1}", "0", "Harga setor per pcs untuk mitra ini", "Price per pcs paid by this partner", kind="decimal", op="greaterThanOrEqual")
    cf_check(ws, f"G{H0}:G{H1}", f"G{H0}")
    for col in "HIJ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= KUNJUNGAN =======================
    ws = wsV
    band(ws, "vi_title", "vi_desc", 15)
    group_label(ws, "B4:I4", "grp_input"); group_label(ws, "J4:O4", "grp_auto", True)
    header_row(ws, 5, list("BCDEFGHI"), ["c_tgl", "c_mitra", "c_produk", "c_sisa", "c_basi", "c_tarik", "c_kirim", "c_note"], height=52)
    header_row(ws, 5, list("JKLMNO"), ["c_prev", "c_laku", cu("c_harga"), cu("c_nilai"), "c_stok_now", "c_check"], height=52, color=PRI2)
    for col in "EFGH": ws[f"{col}5"].fill = fill(ACC)
    ws["K5"].fill = fill(TEAL); ws["M5"].fill = fill(TEAL)
    setw(ws, {"B": 12, "C": 24, "D": 26, "E": 9, "F": 9, "G": 9, "H": 9, "I": 16, "J": 9, "K": 8, "L": 10, "M": 11, "N": 9, "O": 36})
    style_range(ws, ["B"], V0, V1, "input", datefmt, CENTER); style_range(ws, list("CDI"), V0, V1, "input", "@", LEFTC)
    style_range(ws, list("EFGH"), V0, V1, "input", "0", CENTER)
    style_range(ws, list("JKN"), V0, V1, "calc", qtyf, CENTER); style_range(ws, list("LM"), V0, V1, "calc", mfmt, RIGHTC)
    style_range(ws, ["O"], V0, V1, "calc", None, LEFTC)
    for r in range(V0, V1 + 1):
        ws[f"P{r}"] = f'=IF(OR($C{r}="",$D{r}=""),"",$C{r}&"|"&$D{r})'
        if r == V0:
            ws[f"Q{r}"] = "=0"
            ws[f"J{r}"] = f'=IF($P{r}="","",0)'
            prevd = "0"
        else:
            ws[f"Q{r}"] = f'=IF($P{r}="",0,IFERROR(LOOKUP(2,1/($P${V0}:$P{r - 1}=$P{r}),ROW($P${V0}:$P{r - 1})),0))'
            ws[f"J{r}"] = f'=IF($P{r}="","",IF($Q{r}=0,0,INDEX($N$1:$N{r - 1},$Q{r})))'
            prevd = f"INDEX($B$1:$B{r - 1},$Q{r})"
        ws[f"R{r}"] = f'=IF($C{r}="","",IFERROR(MATCH($C{r},MIT_NAMA,0),""))'
        ws[f"S{r}"] = f'=IF($D{r}="","",IFERROR(MATCH($D{r},PRD_NAMA,0),""))'
        ws[f"Y{r}"] = f'=IF($P{r}="","",IF(ISNUMBER($E{r}),$E{r},$J{r}))'
        ws[f"K{r}"] = f'=IF($P{r}="","",MAX(0,$J{r}-$Y{r}))'
        ws[f"L{r}"] = (f'=IF(OR($R{r}="",$S{r}=""),"",IFERROR(INDEX(HK_HARGA,MATCH($P{r},HK_KEY,0)),'
                       f'IF(INDEX(MIT_SKI,$R{r})=2,N(INDEX(PRD_JUAL,$S{r}))*(1-N(INDEX(MIT_KOM,$R{r}))),N(INDEX(PRD_TITIP,$S{r})))))')
        ws[f"M{r}"] = f'=IF(OR($P{r}="",$L{r}=""),"",ROUND($K{r}*$L{r},0))'
        ws[f"N{r}"] = f'=IF($P{r}="","",MAX(0,$Y{r}-N($F{r})-N($G{r}))+N($H{r}))'
        ws[f"T{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"U{r}"] = f"=INT($T{r}/100)"
        ws[f"V{r}"] = f'=IF(OR($S{r}="",$K{r}=""),0,$K{r}*N(INDEX(PRD_HPP,$S{r})))'
        ws[f"W{r}"] = f'=IF($S{r}="",0,N($F{r})*N(INDEX(PRD_HPP,$S{r})))'
        ws[f"X{r}"] = f'=IF(AND($R{r}<>"",$C{r}=NT_M,$B{r}=NT_D),ROW(),"")'
        ws[f"Z{r}"] = f"=IF(ISNUMBER($B{r}),$B{r},0)"
        ws[f"O{r}"] = (f'=IF(AND($B{r}="",$C{r}="",$D{r}="",$E{r}="",$H{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_tgl"),
            (f'$C{r}=""', "chk_mitra_kosong"), (f'$R{r}=""', "chk_mitra"),
            (f'$D{r}=""', "chk_prd_kosong"), (f'$S{r}=""', "chk_prd"),
            (f'AND(NOT(ISNUMBER($E{r})),N($J{r})>0)', "chk_sisa_isi"),
            (f'AND(ISNUMBER($E{r}),$E{r}>N($J{r}))', "chk_sisa_lebih"),
            (f'N($F{r})+N($G{r})>N($Y{r})', "chk_tarik"),
            (f'IF($Q{r}>0,$B{r}<{prevd},FALSE)', "chk_urut")],
            ok=f'IF($Q{r}=0,"✓ "&{lab("chk_pertama")},"✓")') + ")")
    if sample:
        for i, v in enumerate(S["visits"]):
            r = V0 + i
            d, mn, pn, sisa, basi, tarik, kirim = v
            ws[f"B{r}"] = d; ws[f"C{r}"] = mn; ws[f"D{r}"] = pn
            if sisa is not None: ws[f"E{r}"] = sisa
            if basi: ws[f"F{r}"] = basi
            if tarik: ws[f"G{r}"] = tarik
            if kirim: ws[f"H{r}"] = kirim
        notes = {}
        for i, v in (enumerate(S["visits"]) if deco else []):
            if v[1] == S["mitra"][8]["nama"] and v[5]: notes[i] = "Tarik semua, berhenti titip" if not en else "Pulled all, stopped"
            if i not in notes and v[1] == S["mitra"][9]["nama"] and v[0] == dt.date(2026, 9, 7) and v[2] == S["produk"][1]["nama"]:
                notes[i] = "Titip pertama, pakai rak baru" if not en else "First drop, new rack"
        for i, t_ in notes.items(): ws[f"I{V0 + i}"] = t_
    add_dv(ws, f"B{V0}:B{V1}", "36526", "Tanggal kunjungan", "Visit date", kind="date", op="greaterThan")
    add_dv(ws, f"C{V0}:C{V1}", "MIT_NAMA", "Pilih mitra", "Choose a partner")
    add_dv(ws, f"D{V0}:D{V1}", "PRD_NAMA", "Pilih produk", "Choose a product")
    add_dv(ws, f"E{V0}:H{V1}", "0", "Jumlah (bilangan bulat ≥ 0). Sisa = yang masih ada di rak saat datang", "Quantity (whole ≥ 0). Left = what is still on the shelf when you arrive", kind="whole", op="greaterThanOrEqual")
    cf_check(ws, f"O{V0}:O{V1}", f"O{V0}")
    ws.conditional_formatting.add(f"K{V0}:K{V1}", FormulaRule(formula=[f'AND(ISNUMBER($K{V0}),$K{V0}>0)'], font=Font(color=GRN, bold=True)))
    ws.conditional_formatting.add(f"F{V0}:F{V1}", FormulaRule(formula=[f'N($F{V0})>0'], font=Font(color=RED, bold=True)))
    for c_ in range(16, 27): ws.column_dimensions[CL(c_)].hidden = True
    ws.freeze_panes = "E6"
    ws.auto_filter.ref = f"B5:O{V1}"
    protect(ws)
    ws.protection.autoFilter = False; ws.protection.sort = True

    # ======================= SETORAN =======================
    ws = wsP
    band(ws, "st_title", "st_desc", 9)
    group_label(ws, "B4:F4", "grp_input"); group_label(ws, "G4:H4", "grp_auto", True)
    header_row(ws, 5, list("BCDEF"), ["c_tgl", "c_mitra", cu("c_jml"), "c_bayar", "c_note"], height=44)
    header_row(ws, 5, list("GH"), [cu("c_owe_after"), "c_check"], height=44, color=PRI2)
    setw(ws, {"B": 12, "C": 26, "D": 13, "E": 14, "F": 22, "G": 14, "H": 34})
    style_range(ws, ["B"], S0, S1, "input", datefmt, CENTER); style_range(ws, list("CEF"), S0, S1, "input", "@", LEFTC)
    style_range(ws, ["D"], S0, S1, "input", money, RIGHTC)
    style_range(ws, ["G"], S0, S1, "calc", '#,##0;-#,##0;"0"', RIGHTC); style_range(ws, ["H"], S0, S1, "calc", None, LEFTC)
    for r in range(S0, S1 + 1):
        ws[f"I{r}"] = f'=IF($C{r}="","",IFERROR(MATCH($C{r},MIT_NAMA,0),""))'
        ws[f"J{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"K{r}"] = f"=INT($J{r}/100)"
        ws[f"L{r}"] = f"=IF(ISNUMBER($B{r}),$B{r},0)"
        ws[f"G{r}"] = (f'=IF(OR($I{r}="",NOT(ISNUMBER($D{r})),NOT(ISNUMBER($B{r}))),"",SUMIFS(VIS_NILAI,VIS_MIT,$C{r},VIS_DN,"<="&$B{r})'
                       f'-SUMIFS(SET_AMT,SET_MIT,$C{r},SET_DN,"<"&$B{r})-SUMIFS($D${S0}:$D{r},$C${S0}:$C{r},$C{r},$L${S0}:$L{r},$B{r}))')
        ws[f"H{r}"] = (f'=IF(AND($B{r}="",$C{r}="",$D{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_tgl"), (f'$C{r}=""', "chk_mitra_kosong"), (f'$I{r}=""', "chk_mitra"),
            (f'OR(NOT(ISNUMBER($D{r})),N($D{r})<=0)', "chk_jml")],
            ok=f'IF(AND(ISNUMBER($G{r}),$G{r}<-0.5),"✓ "&{lab("chk_lebih")},"✓")') + ")")
    if sample:
        for i, (d, mn, a, c) in enumerate(S["pays"]):
            r = S0 + i
            ws[f"B{r}"] = d; ws[f"C{r}"] = mn; ws[f"D{r}"] = a; ws[f"E{r}"] = tx(C["BAYAR"], c)
    add_dv(ws, f"B{S0}:B{S1}", "36526", "Tanggal terima uang", "Date received", kind="date", op="greaterThan")
    add_dv(ws, f"C{S0}:C{S1}", "MIT_NAMA", "Pilih mitra", "Choose a partner")
    add_dv(ws, f"D{S0}:D{S1}", "0", "Jumlah > 0", "Amount > 0", kind="decimal", op="greaterThan")
    add_dv(ws, f"E{S0}:E{S1}", "BAYAR_LIST", "Cara bayar", "Method", err=False)
    cf_check(ws, f"H{S0}:H{S1}", f"H{S0}")
    ws.conditional_formatting.add(f"G{S0}:G{S1}", FormulaRule(formula=[f'AND(ISNUMBER($G{S0}),$G{S0}>0.5)'], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"G{S0}:G{S1}", FormulaRule(formula=[f'AND(ISNUMBER($G{S0}),$G{S0}<=0.5)'], font=Font(color=GRN, bold=True)))
    for col in "IJKL": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= BIAYA =======================
    ws = wsX
    band(ws, "ex_title", "ex_desc", 9)
    group_label(ws, "B4:F4", "grp_input"); group_label(ws, "G4:H4", "grp_auto", True)
    header_row(ws, 5, list("BCDEF"), ["c_tgl", "c_kat", "c_mitra_opt", "c_ket", cu("c_jml")], height=44)
    header_row(ws, 5, list("GH"), ["c_bulan", "c_check"], height=44, color=PRI2)
    setw(ws, {"B": 12, "C": 20, "D": 24, "E": 28, "F": 13, "G": 10, "H": 26})
    style_range(ws, ["B"], X0, X1, "input", datefmt, CENTER); style_range(ws, list("CDE"), X0, X1, "input", "@", LEFTC)
    style_range(ws, ["F"], X0, X1, "input", money, RIGHTC); style_range(ws, list("GH"), X0, X1, "calc", None, LEFTC)
    for r in range(X0, X1 + 1):
        ws[f"I{r}"] = f"=IF(ISNUMBER($B{r}),YEAR($B{r})*100+MONTH($B{r}),0)"
        ws[f"J{r}"] = f"=INT($I{r}/100)"
        ws[f"G{r}"] = f'=IF($I{r}=0,"",VLOOKUP("m"&MOD($I{r},100),KAMUS,LANG_COL,FALSE)&" "&INT($I{r}/100))'
        ws[f"H{r}"] = (f'=IF(AND($B{r}="",$F{r}=""),"",' + chk([
            (f'NOT(ISNUMBER($B{r}))', "chk_tgl"), (f'$C{r}=""', "chk_kat"),
            (f'AND($D{r}<>"",ISNA(MATCH($D{r},MIT_NAMA,0)))', "chk_mitra"),
            (f'NOT(ISNUMBER($F{r}))', "chk_jml")]) + ")")
    if sample:
        for i, (d, kat, mn, ket, a) in enumerate(S["costs"]):
            r = X0 + i
            ws[f"B{r}"] = d; ws[f"C{r}"] = kat; ws[f"E{r}"] = ket; ws[f"F{r}"] = a
            if mn: ws[f"D{r}"] = mn
    add_dv(ws, f"B{X0}:B{X1}", "36526", "Tanggal", "Date", kind="date", op="greaterThan")
    add_dv(ws, f"C{X0}:C{X1}", "KAT_LIST", "Kategori biaya", "Cost category", err=False)
    add_dv(ws, f"D{X0}:D{X1}", "MIT_NAMA", "Isi bila biaya khusus untuk satu mitra (masuk laba mitra itu)", "Fill when the cost belongs to one partner (counted in that partner's profit)")
    add_dv(ws, f"F{X0}:F{X1}", "0", "Jumlah > 0", "Amount > 0", kind="decimal", op="greaterThan")
    cf_check(ws, f"H{X0}:H{X1}", f"H{X0}")
    for col in "IJ": ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "C6"
    protect(ws)

    # ======================= HITUNG (grid stok/harga/umur per mitra x produk + 12 bulan) =======================
    ws = wsHT
    ws["A1"] = "GRID: stok terakhir | harga setor | umur bila stok>0"; ws[f"A{G0 - 1}"] = "i"
    for j in range(N_PRD):
        ws.cell(G0 - 1, GS + j, f"S{j + 1}"); ws.cell(G0 - 1, GP + j, f"H{j + 1}"); ws.cell(G0 - 1, GU + j, f"U{j + 1}")
    for i in range(N_MIT):
        g = G0 + i
        ws.cell(g, 1, i + 1)
        mn = f"INDEX(MIT_NAMA,{i + 1})"
        ws.cell(g, 2, f'={mn}&""')
        for j in range(N_PRD):
            pn = f"INDEX(PRD_NAMA,{j + 1})"
            sc = f"{CL(GS + j)}{g}"
            ws.cell(g, GS + j, f'=IF(OR($B{g}="",{pn}=""),0,IFERROR(LOOKUP(2,1/(VIS_KEY=$B{g}&"|"&{pn}),VIS_STOK),0))')
            ws.cell(g, GP + j, (f'=IF({sc}=0,0,IFERROR(INDEX(HK_HARGA,MATCH($B{g}&"|"&{pn},HK_KEY,0)),'
                                f'IF(INDEX(MIT_SKI,{i + 1})=2,N(INDEX(PRD_JUAL,{j + 1}))*(1-N(INDEX(MIT_KOM,{i + 1}))),N(INDEX(PRD_TITIP,{j + 1})))))'))
            ws.cell(g, GU + j, f'=IF(AND({sc}>0,N(INDEX(PRD_UMUR,{j + 1}))>0),INDEX(PRD_UMUR,{j + 1}),9999)')
    # 12 months ending at SELKEY (chart + dashboard)
    ws["A3"] = "MONTHS"
    for i, h in enumerate(["k", "key", "label", "nilai", "laba", "laku", "basi", "dummy"]): ws.cell(4, 1 + i, h)
    ws["D4"] = L("ch_nilai"); ws["E4"] = L("ch_laba")
    for k in range(12):
        r = 5 + k
        off = 11 - k
        ws[f"A{r}"] = k + 1
        ws[f"B{r}"] = f"=YEAR(DATE(INT(SELKEY/100),MOD(SELKEY,100)-{off},1))*100+MONTH(DATE(INT(SELKEY/100),MOD(SELKEY,100)-{off},1))"
        ws[f"C{r}"] = f'=VLOOKUP("m"&MOD(B{r},100),KAMUS,LANG_COL,FALSE)&" "&RIGHT(INT(B{r}/100),2)'
        ws[f"D{r}"] = f"=SUMIFS(VIS_NILAI,VIS_MKEY,B{r})"
        ws[f"E{r}"] = f"=D{r}-SUMIFS(VIS_HPPL,VIS_MKEY,B{r})-SUMIFS(VIS_RUGI,VIS_MKEY,B{r})-SUMIFS(EX_AMT,EX_MKEY,B{r})"
        ws[f"F{r}"] = f"=SUMIFS(VIS_LAKU,VIS_MKEY,B{r})"
        ws[f"G{r}"] = f"=SUMIFS(VIS_BASI,VIS_MKEY,B{r})"
    wsHT.sheet_state = "hidden"; protect(wsHT)

    # ======================= DASHBOARD =======================
    ws = wsD
    LASTD = 17
    band(ws, "dash_title", "dash_desc", LASTD)
    setw(ws, {"B": 11, "C": 11, "D": 11, "E": 2.5, "F": 11, "G": 11, "H": 11, "I": 2.5, "J": 11, "K": 11, "L": 11,
              "M": 2.5, "N": 11, "O": 11, "P": 11, "Q": 2.5})
    ws.row_dimensions[5].height = 26
    for col, key in (("B", "dash_month"), ("D", "dash_year")):
        c_ = ws[f"{col}5"]; c_.value = L(key); c_.font = F(9, True, MUTED); c_.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
    for col, v in (("C", REFD.month if sample else None), ("F", REFD.year if sample else None)):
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
        tile(ws, r, c0, c0 + 2, title_key, value_f, fmt, accent, sub_f, big=19, rows=4)
    kp = [("KP_LAKU", "SUMIFS(VIS_LAKU,VIS_MKEY,SELKEY)"), ("KP_NILAI", "SUMIFS(VIS_NILAI,VIS_MKEY,SELKEY)"),
          ("KP_IN", "SUMIFS(SET_AMT,SET_MKEY,SELKEY)"), ("KP_OWE", 'SUMIF(MIT_OWE,">"&0.5)'), ("KP_NOWE", 'COUNTIF(MIT_OWE,">"&0.5)'),
          ("KP_STOK", "SUM(MIT_STOK)"), ("KP_STOKV", "SUM(MIT_NILAI)"), ("KP_BASI", "SUMIFS(VIS_BASI,VIS_MKEY,SELKEY)"),
          ("KP_RUGI", "SUMIFS(VIS_RUGI,VIS_MKEY,SELKEY)"), ("KP_HPP", "SUMIFS(VIS_HPPL,VIS_MKEY,SELKEY)"),
          ("KP_BIAYA", "SUMIFS(EX_AMT,EX_MKEY,SELKEY)"), ("KP_TARIK", "SUMIFS(VIS_TARIK,VIS_MKEY,SELKEY)"),
          ("KP_LABA", "KP_NILAI-KP_HPP-KP_RUGI-KP_BIAYA"), ("KP_NMIT", 'COUNTIFS(MIT_AK,1)')]
    for i, (nm_, f_) in enumerate(kp):
        r = 8 + i
        ws[f"S{r}"] = nm_; ws[f"T{r}"] = "=" + f_
        name(nm_, f"{q(SDB)}!$T${r}")
    name("MIT_AK", rng(SMI, "AK", M0, M1))
    dtile(8, 2, "k_laku", "=KP_LAKU", f'={lab("ks_pcs")}&" · "&KP_NMIT&" "&{lab("ks_mitra")}', qtyf, TEAL)
    dtile(8, 6, "k_nilai", "=KP_NILAI", f'=CURSYM&" · "&{lab("ks_nilai")}', mfmt, PRI)
    dtile(8, 10, "k_in", "=KP_IN", f'=CURSYM&" · "&{lab("ks_in")}', mfmt, GRN)
    dtile(8, 14, "k_owe", "=KP_OWE", f'=CURSYM&" · "&KP_NOWE&" "&{lab("ks_mitra")}', mfmt, RED)
    dtile(13, 2, "k_stok", "=KP_STOK", f'={RP("KP_STOKV")}&" "&{lab("ks_stok")}', qtyf, PRI2)
    dtile(13, 6, "k_basi", "=KP_BASI", f'={lab("ks_rugi")}&" "&{RP("KP_RUGI")}', qtyf, ACC)
    dtile(13, 10, "k_laba", "=KP_LABA", f'=CURSYM&" · "&{lab("ks_laba")}', mfmt, NAVY)
    dtile(13, 14, "k_tl", "=IF(KP_LAKU+KP_BASI+KP_TARIK=0,0,KP_LAKU/(KP_LAKU+KP_BASI+KP_TARIK))", f'={lab("ks_tl")}', pct, GRN)
    for rr in (9, 10, 14, 15): ws.row_dimensions[rr].height = 17
    ws.conditional_formatting.add("J14", FormulaRule(formula=["$T$20<0"], font=Font(color=RED, bold=True, size=19)))
    ws.merge_cells("B19:I19"); ws["B19"] = L("trend_title"); ws["B19"].font = F(11, True, PRI)
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = None
    ch.add_data(Reference(wsHT, min_col=4, min_row=4, max_row=16), titles_from_data=True)
    ch.add_data(Reference(wsHT, min_col=5, min_row=4, max_row=16), titles_from_data=True)
    ch.set_categories(Reference(wsHT, min_col=3, min_row=5, max_row=16))
    ch.series[0].graphicalProperties.solidFill = PRI2; ch.series[0].graphicalProperties.line.solidFill = PRI2
    ch.series[1].graphicalProperties.solidFill = TEAL; ch.series[1].graphicalProperties.line.solidFill = TEAL
    ch.legend.position = "b"; ch.height = 7.4; ch.width = 15.2; ch.gapWidth = 60
    ch.y_axis.numFmt = "#,##0"; ch.y_axis.majorGridlines = None; ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.add_chart(ch, "B20")

    def list_block(r_title, key, n, kind, color, bg, c0="K"):
        cols_ = {"K": ("K", "M", "N", "O", "P", 11, 17), "B": ("B", "C", "D", "E", "H", 2, 9)}[c0]
        a1, a2, nn, o1, o2, cc0, cc1 = cols_
        ws.merge_cells(f"{a1}{r_title}:{o2}{r_title}"); ws[f"{a1}{r_title}"] = L(key); ws[f"{a1}{r_title}"].font = F(11, True, color)
        for k in range(1, n + 1):
            rr = r_title + k
            hc = "W" if c0 == "K" else "V"
            if kind == "jadwal":
                ws[f"{hc}{rr}"] = f'=IFERROR(MOD(SMALL(MIT_JKEY,{k}),100),"")'
                val = f'IF(${hc}{rr}="","",INDEX(MIT_STOK,${hc}{rr}))'
                st = (f'IF(${hc}{rr}="","",CHOOSE(INDEX(MIT_JST,${hc}{rr}),{lab("js_lewat")}&" "&(REF_D-INDEX(MIT_NEXT,${hc}{rr}))&" "&{lab("u_hari")},'
                      f'{lab("js_today")},{lab("js_besok")},{DTXT2(f"INDEX(MIT_NEXT,${hc}{rr})")}))')
                none = "att_none2"
            elif kind == "owe":
                ws[f"{hc}{rr}"] = f'=IFERROR(MATCH(LARGE(MIT_OWEKEY,{k}),MIT_OWEKEY,0),"")'
                val = f'IF(${hc}{rr}="","",INDEX(MIT_OWE,${hc}{rr}))'
                st = f'IF(${hc}{rr}="","",IF(INDEX(MIT_LPAY,${hc}{rr})="",{lab("att_nopay")},{lab("att_lpay")}&" "&{DTXT2(f"INDEX(MIT_LPAY,${hc}{rr})")}))'
                none = "att_none"
            elif kind in ("best", "worst"):
                fn = "LARGE" if kind == "best" else "SMALL"
                ws[f"{hc}{rr}"] = f'=IFERROR(MATCH({fn}(MIT_MLKEY,{k}),MIT_MLKEY,0),"")'
                val = f'IF(${hc}{rr}="","",INDEX(MIT_MLABA,${hc}{rr}))'
                st = (f'IF(${hc}{rr}="","",{lab("att_laku")}&" "&INDEX(MIT_MLAKU,${hc}{rr})&" · "&{lab("att_basi")}&" "&INDEX(MIT_MBASI,${hc}{rr}))')
                none = "att_none2"
            else:   # produk
                ws[f"{hc}{rr}"] = f'=IFERROR(MATCH(LARGE(PRD_MKEY,{k}),PRD_MKEY,0),"")'
                val = f'IF(${hc}{rr}="","",INDEX(PRD_MLAKU,${hc}{rr}))'
                st = f'IF(${hc}{rr}="","",INDEX(PRD_SAT,${hc}{rr})&" · "&{lab("att_bulan")})'
                none = "att_none2"
            nmf = (f'=IF(${hc}{rr}="",IF({k}=1,{lab(none)},""),INDEX({"PRD_NAMA" if kind == "prd" else "MIT_NAMA"},${hc}{rr}))')
            ws.merge_cells(f"{a1}{rr}:{a2}{rr}"); ws[f"{a1}{rr}"] = nmf
            ws[f"{nn}{rr}"] = "=" + val
            ws.merge_cells(f"{o1}{rr}:{o2}{rr}"); ws[f"{o1}{rr}"] = "=" + st
            for cc in range(cc0, cc1):
                x = ws.cell(rr, cc); x.border = BOX; x.font = F(9); x.fill = fill(bg)
            ws[f"{a1}{rr}"].font = F(9, True, NAVY); ws[f"{a1}{rr}"].alignment = LEFTC
            ws[f"{nn}{rr}"].number_format = '#,##0" pcs";-#,##0;"0 pcs"' if kind in ("prd", "jadwal") else mfmt; ws[f"{nn}{rr}"].alignment = RIGHTC; ws[f"{nn}{rr}"].font = F(9, True, color)
            ws[f"{o1}{rr}"].alignment = LEFTC
    list_block(19, "att_jadwal", 6, "jadwal", BLU, "F2F7FF")
    list_block(27, "att_owe", 5, "owe", RED, "FFF5F5")
    list_block(34, "att_best", 4, "best", GRN, "F2FBF6")
    list_block(40, "att_worst", 4, "worst", AMB, "FFF8EC")
    list_block(36, "att_prd", 6, "prd", PRI, "FBF5EE", c0="B")
    for col in ("S", "T", "V", "W"): ws.column_dimensions[col].hidden = True
    ws.merge_cells("B46:P46"); ws["B46"] = L("footer"); ws["B46"].font = F(8, False, MUTED)
    ws.freeze_panes = "A7"
    protect(ws)

    # ======================= JADWAL KELILING =======================
    ws = wsJ
    LASTJ = 15
    band(ws, "jd_title", "jd_desc", LASTJ)
    setw(ws, {"B": 4.5, "C": 25, "D": 19, "E": 12, "F": 13, "G": 15, "H": 9, "I": 10, "J": 12, "K": 9, "L": 12, "M": 11, "N": 3, "O": 3})
    ws.merge_cells("B5:M5"); ws.row_dimensions[5].height = 22
    ws["B5"] = f'=BIZNAME&"  ·  "&{lab("st_today")}&" "&{DAYN("REF_D")}&" "&{DTXT("REF_D")}'
    ws["B5"].font = F(11, True, PRI)
    nst = lambda code: f"COUNTIF(MIT_JST,{code})"
    tile(ws, 7, 2, 3, "jk_lewat", f"={nst(1)}", "0", RED, f'={lab("ks_mitra")}')
    tile(ws, 7, 4, 5, "jk_today", f"={nst(2)}", "0", AMB, f'={lab("ks_mitra")}')
    tile(ws, 7, 6, 7, "jk_besok", f"={nst(3)}", "0", BLU, f'={lab("ks_mitra")}')
    tile(ws, 7, 8, 10, "k_stok", "=SUM(MIT_STOK)", qtyf, PRI2, f'={RP("SUM(MIT_NILAI)")}&" "&{lab("ks_stok")}')
    tile(ws, 7, 11, 13, "k_owe", 'SUMIF(MIT_OWE,">"&0.5)'.join(["=", ""]), mfmt, RED, "=CURSYM")
    hdr = ["c_no", "c_mitra", "c_area", "c_last", "c_next", "c_jstatus", "c_umur_min", "c_stok_toko", cu("c_nilai_stok"), "c_lpay_d", cu("c_owe"), "c_send"]
    header_row(ws, 12, list("BCDEFGHIJKLM"), hdr, height=46, color=PRI)
    ws["F12"].fill = fill(TEAL); ws["G12"].fill = fill(TEAL)
    style_range(ws, ["B"], JD0, JD1, "calc", None, CENTER); style_range(ws, list("CD"), JD0, JD1, "calc", None, LEFTC)
    style_range(ws, list("EF"), JD0, JD1, "calc", datefmt, CENTER); style_range(ws, ["G"], JD0, JD1, "calc", None, CENTER)
    style_range(ws, ["H"], JD0, JD1, "calc", '0;-0;"–"', CENTER); style_range(ws, ["I"], JD0, JD1, "calc", qtyf, CENTER)
    style_range(ws, list("JL"), JD0, JD1, "calc", mfmt, RIGHTC); style_range(ws, ["K"], JD0, JD1, "calc", '0;-0;"0"', CENTER)
    style_range(ws, ["M"], JD0, JD1, "calc", None, LEFTC)
    for k in range(1, N_MIT + 1):
        r = JD0 + k - 1
        ws.row_dimensions[r].height = 20
        ws[f"Z{r}"] = f'=IFERROR(MOD(SMALL(MIT_JKEY,{k}),100),"")'
        sh = f'$Z{r}=""'
        I_ = lambda nm_: f"INDEX(MIT_{nm_},$Z{r})"
        ws[f"B{r}"] = f'=IF({sh},"",{k})'
        ws[f"C{r}"] = f'=IF({sh},"",{I_("NAMA")})'
        ws[f"D{r}"] = f'=IF({sh},"",{I_("AREA")}&"")'
        ws[f"E{r}"] = f'=IF({sh},"",IF({I_("LAST")}="","–",{I_("LAST")}))'
        ws[f"F{r}"] = f'=IF({sh},"",{I_("NEXT")})'
        ws[f"AA{r}"] = f'=IF({sh},"",{I_("JST")})'
        ws[f"G{r}"] = (f'=IF({sh},"",CHOOSE($AA{r},{lab("js_lewat")}&" "&(REF_D-$F{r})&" "&{lab("u_hari")},{lab("js_today")},{lab("js_besok")},'
                       f'($F{r}-REF_D)&" "&{lab("js_lagi")}))')
        ws[f"H{r}"] = f'=IF({sh},"",IF({I_("UMIN")}>=9999,"",{I_("UMIN")}))'
        ws[f"I{r}"] = f'=IF({sh},"",{I_("STOK")})'
        ws[f"J{r}"] = f'=IF({sh},"",{I_("NILAI")})'
        ws[f"K{r}"] = f'=IF({sh},"",IF({I_("LPAY")}="","",REF_D-{I_("LPAY")}))'
        ws[f"L{r}"] = f'=IF({sh},"",{I_("OWE")})'
        pic = f'IF({I_("PIC")}="",{I_("NAMA")},{I_("PIC")})'
        when = f'CHOOSE($AA{r},{lab("wa_hariini")},{lab("wa_hariini")},{lab("wa_besok")},{DTXT2(f"$F{r}")})'
        msg = (f'{lab("wa_hi")}&" "&{pic}&", "&{lab("wa_saya")}&" "&BIZNAME&". "&{lab("wa_mampir")}&" "&{when}&" "&{lab("wa_cek")}'
               f'&IF(N($L{r})>0.5,". "&{lab("wa_setor")}&" "&{RP(f"$L{r}")},"")&". "&{lab("wa_thx")}')
        wa = I_("WA62")
        ws[f"M{r}"] = (f'=IF({sh},"",IF({wa}="","",IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},{lab("c_wa_btn")}),'
                       f'HYPERLINK("https://wa.me/"&{wa},{lab("c_wa_btn")}))))')
        ws[f"AB{r}"] = f'=IF({sh},"",IF({wa}="","",LEN("https://wa.me/"&{wa}&"?text="&{ENC(msg)})))'
        ws[f"M{r}"].font = F(9, True, GRN)
        ws[f"C{r}"].font = F(10, True, NAVY); ws[f"G{r}"].font = F(10, True)
    ws.conditional_formatting.add(f"G{JD0}:G{JD1}", FormulaRule(formula=[f'$AA{JD0}=1'], fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"G{JD0}:G{JD1}", FormulaRule(formula=[f'$AA{JD0}=2'], fill=fill(AMB_L), font=Font(color=AMB, bold=True)))
    ws.conditional_formatting.add(f"G{JD0}:G{JD1}", FormulaRule(formula=[f'$AA{JD0}=3'], fill=fill(BLU_L), font=Font(color=BLU, bold=True)))
    ws.conditional_formatting.add(f"L{JD0}:L{JD1}", FormulaRule(formula=[f'AND(ISNUMBER($L{JD0}),$L{JD0}>0.5)'], font=Font(color=RED, bold=True)))
    ws["AC2"] = "=BATASH"
    ws.conditional_formatting.add(f"K{JD0}:K{JD1}", FormulaRule(formula=[f'AND(ISNUMBER($K{JD0}),$K{JD0}>$AC$2,N($L{JD0})>0.5)'], fill=fill(RED_L), font=Font(color=RED, bold=True)))
    ws.merge_cells(f"B{JD1 + 2}:M{JD1 + 4}"); ws[f"B{JD1 + 2}"] = L("jd_howto"); ws[f"B{JD1 + 2}"].font = F(9, False, NAVY)
    ws[f"B{JD1 + 2}"].alignment = TOPW; ws[f"B{JD1 + 2}"].fill = fill(LILAC)
    for col in ("Z", "AA", "AB", "AC"): ws.column_dimensions[col].hidden = True
    ws.freeze_panes = "D13"
    protect(ws)

    # ======================= NOTA =======================
    ws = wsN
    band(ws, "nt_title", "nt_desc", 11)
    setw(ws, {"B": 26, "C": 8, "D": 7, "E": 7, "F": 9, "G": 11, "H": 8, "I": 7, "J": 8, "K": 9})
    for r, key, dvf, dvp in ((5, "nt_pick", "MIT_NAMA", ("Pilih mitra", "Choose a partner")), (6, "nt_date", None, None)):
        ws[f"B{r}"] = L(key); ws[f"B{r}"].font = F(9, True, MUTED); ws[f"B{r}"].alignment = RIGHTC
        selbox(ws, r, 3, 6, fmt=datefmt if r == 6 else None)
    add_dv(ws, "C5", "MIT_NAMA", "Pilih mitra", "Choose a partner")
    add_dv(ws, "C6", "36526", "Tanggal kunjungan. Kosong = kunjungan terakhir", "Visit date. Blank = last visit", kind="date", op="greaterThan")
    ws.merge_cells("G5:J6"); ws["G5"] = L("nt_hint"); ws["G5"].font = F(8, False, MUTED, True); ws["G5"].alignment = LEFTW
    if sample and S["mitra"]: ws["C5"] = S["mitra"][0]["nama"]
    ws["Z5"] = '=IF($C$5="",IFERROR(INDEX(MIT_NAMA,1)&"",""),$C$5)'
    ws["Z6"] = '=IF(ISNUMBER($C$6),INT($C$6),IFERROR(INDEX(MIT_LAST,MATCH($Z$5,MIT_NAMA,0)),0))'
    ws["Z7"] = '=IFERROR(MATCH($Z$5,MIT_NAMA,0),0)'
    name("NT_M", f"{q(SNT)}!$Z$5"); name("NT_D", f"{q(SNT)}!$Z$6"); name("NT_I", f"{q(SNT)}!$Z$7")
    # header nota
    ws.merge_cells("B8:J8"); ws["B8"] = '=BIZNAME'; ws["B8"].font = F(15, True, PRI)
    ws.merge_cells("B9:J9"); ws["B9"] = f'=ADDR&IF(OWNWA="",""," · WA "&OWNWA)'; ws["B9"].font = F(9, False, MUTED)
    ws.merge_cells("B10:F10"); ws["B10"] = f'={lab("nt_head")}&" · "&IF(NT_D=0,"–",{DTXT("NT_D")})'; ws["B10"].font = F(11, True, NAVY)
    ws.merge_cells("G10:J10"); ws["G10"] = (f'=IF(NT_I=0,"",{lab("c_mitra")}&": "&NT_M)'); ws["G10"].font = F(10, True, NAVY); ws["G10"].alignment = RIGHTC
    ws.merge_cells("B11:J11")
    ws["B11"] = (f'=IF(NT_I=0,"",IF(INDEX(MIT_SKI,NT_I)=2,{lab("nt_kom")}&" "&ROUND(N(INDEX(MIT_KOM,NT_I))*100,1)&"% "&{lab("nt_kom2")},{lab("nt_fix")}))')
    ws["B11"].font = F(9, False, MUTED, True)
    for r in (8, 9, 10, 11): ws.row_dimensions[r].height = 20
    header_row(ws, 12, list("BCDEFGHIJ"), ["c_produk", "c_prev", "c_sisa_s", "c_laku", cu("c_harga"), cu("c_sub"), "c_tarik_s", "c_kirim_s", "c_stok_now"], height=44, color=PRI)
    ws["E12"].fill = fill(TEAL); ws["G12"].fill = fill(TEAL)
    style_range(ws, ["B"], NT0, NT1, "calc", None, LEFTC); style_range(ws, list("CDEHIJ"), NT0, NT1, "calc", qtyf, CENTER)
    style_range(ws, list("FG"), NT0, NT1, "calc", mfmt, RIGHTC)
    KJ = lambda col: f"{q(SKJ)}!${col}$1:${col}${V1}"
    for j in range(15):
        r = NT0 + j
        ws[f"Y{r}"] = f'=IFERROR(SMALL(VIS_NT,{j + 1}),"")'
        e_ = f'$Y{r}=""'
        X = lambda col: f"INDEX({KJ(col)},$Y{r})"
        ws[f"B{r}"] = f'=IF({e_},"",{X("D")})'
        ws[f"C{r}"] = f'=IF({e_},"",{X("J")})'
        ws[f"D{r}"] = f'=IF({e_},"",{X("Y")})'
        ws[f"E{r}"] = f'=IF({e_},"",{X("K")})'
        ws[f"F{r}"] = f'=IF({e_},"",{X("L")})'
        ws[f"G{r}"] = f'=IF({e_},"",{X("M")})'
        ws[f"H{r}"] = f'=IF({e_},"",N({X("F")})+N({X("G")}))'
        ws[f"I{r}"] = f'=IF({e_},"",N({X("H")}))'
        ws[f"J{r}"] = f'=IF({e_},"",{X("N")})'
        ws[f"E{r}"].font = F(10, True, TEAL); ws[f"G{r}"].font = F(10, True, NAVY); ws[f"B{r}"].font = F(10, True, NAVY)
        ws.row_dimensions[r].height = 19
        ws[f"AB{r}"] = f'=IF($B{r}="",0,IF(COUNTIF($B${NT0}:$B{r},$B{r})=1,1,0))'
        ws[f"AC{r}"] = f'=IF($B{r}="",0,IF(COUNTIF($B{r}:$B${NT1},$B{r})=1,1,0))'
    rt = NT1 + 1
    ws.row_dimensions[rt].height = 22
    ws[f"B{rt}"] = L("c_total")
    for cc in range(2, 11):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX; x.font = F(10, True, "FFFFFF"); x.alignment = CENTER
    for col in "EHI": ws[f"{col}{rt}"] = f"=SUM({col}{NT0}:{col}{NT1})"; ws[f"{col}{rt}"].number_format = qtyf
    ws[f"C{rt}"] = f"=SUMPRODUCT(C{NT0}:C{NT1},AB{NT0}:AB{NT1})"
    for col in "DJ": ws[f"{col}{rt}"] = f"=SUMPRODUCT({col}{NT0}:{col}{NT1},AC{NT0}:AC{NT1})"
    for col in "CDJ": ws[f"{col}{rt}"].number_format = qtyf
    ws[f"G{rt}"] = f"=SUM(G{NT0}:G{NT1})"; ws[f"G{rt}"].number_format = mfmt; ws[f"G{rt}"].alignment = RIGHTC
    name("NT_LAKU", f"{q(SNT)}!$E${rt}"); name("NT_SUB", f"{q(SNT)}!$G${rt}"); name("NT_STOK", f"{q(SNT)}!$J${rt}")
    name("NT_TARIK", f"{q(SNT)}!$H${rt}"); name("NT_KIRIM", f"{q(SNT)}!$I${rt}")
    sm = [("nt_s1", "=NT_SUB"),
          ("nt_s2", '=SUMIFS(VIS_NILAI,VIS_MIT,NT_M,VIS_DN,"<"&NT_D)-SUMIFS(SET_AMT,SET_MIT,NT_M,SET_DN,"<"&NT_D)'),
          ("nt_s3", f"=G{rt + 2}+G{rt + 3}"),
          ("nt_s4", "=SUMIFS(SET_AMT,SET_MIT,NT_M,SET_DN,NT_D)"),
          ("nt_s5", f"=G{rt + 4}-G{rt + 5}")]
    for i, (k_, f_) in enumerate(sm):
        r = rt + 2 + i
        ws.merge_cells(f"D{r}:F{r}"); ws[f"D{r}"] = L(k_); ws[f"D{r}"].font = F(10, i in (2, 4), NAVY); ws[f"D{r}"].alignment = RIGHTC
        ws.merge_cells(f"G{r}:H{r}"); ws[f"G{r}"] = f_; ws[f"G{r}"].number_format = '#,##0;-#,##0;"0"'; ws[f"G{r}"].alignment = RIGHTC
        ws[f"G{r}"].font = F(11 if i in (2, 4) else 10, i in (2, 4), RED if i == 4 else NAVY)
        if i in (2, 4):
            for cc in range(4, 9): ws.cell(r, cc).fill = fill("FFF3EC")
        ws.row_dimensions[r].height = 20
    name("NT_PREV", f"{q(SNT)}!$G${rt + 3}"); name("NT_PAID", f"{q(SNT)}!$G${rt + 5}"); name("NT_SISA", f"{q(SNT)}!$G${rt + 6}")
    ws.merge_cells(f"B{rt + 2}:C{rt + 6}")
    ws[f"B{rt + 2}"] = f'=IF(REKBAYAR="","",{lab("nt_rek")}&CHAR(10)&REKBAYAR)'; ws[f"B{rt + 2}"].font = F(9, False, NAVY); ws[f"B{rt + 2}"].alignment = TOPW
    ws.merge_cells(f"B{rt + 8}:J{rt + 9}")
    ws[f"B{rt + 8}"] = f'={lab("nt_foot")}&"  ·  "&{lab("nt_ttd")}'; ws[f"B{rt + 8}"].font = F(8, False, MUTED, True); ws[f"B{rt + 8}"].alignment = LEFTW
    # WA text (L) + button
    WB = NT1 + 12
    ws.merge_cells(f"B{WB}:J{WB}"); ws[f"B{WB}"] = L("nt_wa_title"); ws[f"B{WB}"].font = F(11, True, GRN)
    ws.merge_cells(f"B{WB + 1}:J{WB + 1}"); ws[f"B{WB + 1}"] = L("nt_wa_hint"); ws[f"B{WB + 1}"].font = F(8, False, MUTED, True); ws[f"B{WB + 1}"].alignment = LEFTW
    pic = 'IF(NT_I=0,"",IF(INDEX(MIT_PIC,NT_I)="",NT_M,INDEX(MIT_PIC,NT_I)))'
    lines = [f'"*"&{lab("nt_head")}&" "&BIZNAME&"*"', f'NT_M&" · "&IF(NT_D=0,"",{DTXT("NT_D")})']
    for j in range(15):
        r = NT0 + j
        lines.append(f'IF($B{r}="","",$B{r}&": "&{lab("wl_laku")}&" "&$E{r}&" x "&{NUM(f"$F{r}")}&" = "&{NUM(f"$G{r}")}&" ("&{lab("wl_sisa")}&" "&$D{r}&IF($I{r}>0,", "&{lab("wl_kirim")}&" "&$I{r},"")&")")')
    lines += [f'{lab("wl_total")}&" "&{RP("NT_SUB")}',
              f'IF(ABS(NT_PREV)>0.5,{lab("wl_prev")}&" "&{RP("NT_PREV")},"")',
              f'{lab("wl_paid")}&" "&{RP("NT_PAID")}',
              f'{lab("wl_sisa2")}&" "&{RP("NT_SISA")}',
              f'{lab("wl_stok")}&" "&NT_STOK&" pcs"',
              f'IF(REKBAYAR="","",{lab("wl_rek")}&" "&REKBAYAR)',
              f'{lab("wa_thx")}']
    L0_ = 70
    for j, f_ in enumerate(lines):
        r = L0_ + j
        ws[f"Z{r}"] = "=" + f_
        ws[f"AA{r}"] = f'=IF(Z{r}="","",{j + 1})'
    nl = len(lines)
    for j in range(nl):
        r = WB + 2 + j
        ws.merge_cells(f"B{r}:J{r}")
        ws[f"B{r}"] = f'=IFERROR(INDEX($Z${L0_}:$Z${L0_ + nl - 1},SMALL($AA${L0_}:$AA${L0_ + nl - 1},{j + 1})),"")'
        ws[f"B{r}"].font = F(9, False, NAVY); ws[f"B{r}"].alignment = LEFTC
        for cc in range(2, 11): ws.cell(r, cc).fill = fill("F3FBF6")
    wa = 'IF(NT_I=0,"",INDEX(MIT_WA62,NT_I))'
    msg = (f'{lab("wa_hi")}&" "&{pic}&", "&{lab("wa_nota")}&" "&BIZNAME&" "&IF(NT_D=0,"",{DTXT("NT_D")})&": "&{lab("wl_laku")}&" "&NT_LAKU&" pcs = "&{RP("NT_SUB")}'
           f'&". "&{lab("wl_paid")}&" "&{RP("NT_PAID")}&", "&{lab("wl_sisa2b")}&" "&{RP("NT_SISA")}&". "&{lab("wl_stok")}&" "&NT_STOK&" pcs. "&{lab("wa_thx")}')
    rb = WB + 2 + nl + 1
    ws.merge_cells(f"B{rb}:J{rb}")
    ws[f"B{rb}"] = (f'=IF({wa}="",{lab("nt_nowa")},IFERROR(HYPERLINK("https://wa.me/"&{wa}&"?text="&{ENC(msg)},"➜ "&{lab("nt_wa_btn")}),'
                    f'HYPERLINK("https://wa.me/"&{wa},"➜ "&{lab("nt_wa_btn")})))')
    ws[f"B{rb}"].font = F(12, True, GRN); ws.row_dimensions[rb].height = 26
    name("NT_WABTN", f"{q(SNT)}!$B${rb}")
    ws["Z8"] = f'=IF({wa}="","",LEN("https://wa.me/"&{wa}&"?text="&{ENC(msg)}))'
    name("NT_WALEN", f"{q(SNT)}!$Z$8")
    for col in ("Y", "Z", "AA", "AB", "AC"): ws.column_dimensions[col].hidden = True
    protect(ws)

    # ======================= KARTU MITRA =======================
    ws = wsK
    band(ws, "kp_title", "kp_desc", 13)
    setw(ws, {"B": 12, "C": 10, "D": 10, "E": 10, "F": 10, "G": 10, "H": 12, "I": 12, "J": 12, "K": 11, "L": 12, "M": 3})
    ws["B5"] = L("nt_pick"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    selbox(ws, 5, 3, 6)
    add_dv(ws, "C5", "MIT_NAMA", "Pilih mitra", "Choose a partner")
    ws["H5"] = L("dash_year"); ws["H5"].font = F(9, True, MUTED); ws["H5"].alignment = RIGHTC
    c_ = ws["I5"]; c_.value = REFD.year if sample else None; c_.font = F(12, True, NAVY); c_.fill = fill("FFE7B8"); c_.alignment = CENTER
    c_.protection = UNLOCK; c_.border = MEDBOX; c_.number_format = "0"
    add_dv(ws, "I5", "2000", "Tahun. Kosong = tahun ini", "Year. Blank = this year", kind="whole", op="between", f2="2100")
    if sample and len(S["mitra"]) > 4: ws["C5"] = S["mitra"][4]["nama"]
    ws["Z5"] = '=IF($C$5="",1,IFERROR(MATCH($C$5,MIT_NAMA,0),1))'
    ws["Z6"] = "=IF(ISNUMBER($I$5),INT($I$5),YEAR(REF_D))"
    ws["Z7"] = '=INDEX(MIT_NAMA,$Z$5)&""'
    name("KP_I", f"{q(SKP)}!$Z$5"); name("KP_Y", f"{q(SKP)}!$Z$6"); name("KP_M", f"{q(SKP)}!$Z$7")
    I_ = lambda nm_: f"INDEX(MIT_{nm_},KP_I)"
    ws.merge_cells("B7:L7"); ws["B7"] = f'=KP_M&"  ·  "&{I_("JENIS")}&""&IF({I_("AREA")}="",""," · "&{I_("AREA")})'
    ws["B7"].font = F(14, True, PRI); ws.row_dimensions[7].height = 26
    ws.merge_cells("B8:L8")
    ws["B8"] = (f'=IF(KP_M="","",{lab("c_pic")}&": "&{I_("PIC")}&"  ·  WA "&{I_("WA")}&"  ·  "&IF({I_("SKI")}=2,{lab("nt_kom")}&" "&ROUND(N({I_("KOM")})*100,1)&"%",{lab("nt_fix")})'
                f'&"  ·  "&{lab("c_intv")}&" "&{I_("INTVE")}&" "&{lab("u_hari")}&"  ·  "&{I_("STATUS")})')
    ws["B8"].font = F(9, False, MUTED)
    KY = lambda f: f.replace("@M", "KP_M").replace("@Y", "KP_Y")
    k_laku = KY("SUMIFS(VIS_LAKU,VIS_MIT,@M,VIS_YEAR,@Y)"); k_basi = KY("SUMIFS(VIS_BASI,VIS_MIT,@M,VIS_YEAR,@Y)")
    k_tarik = KY("SUMIFS(VIS_TARIK,VIS_MIT,@M,VIS_YEAR,@Y)"); k_nil = KY("SUMIFS(VIS_NILAI,VIS_MIT,@M,VIS_YEAR,@Y)")
    k_hpp = KY("SUMIFS(VIS_HPPL,VIS_MIT,@M,VIS_YEAR,@Y)"); k_rugi = KY("SUMIFS(VIS_RUGI,VIS_MIT,@M,VIS_YEAR,@Y)")
    k_bia = KY("SUMIFS(EX_AMT,EX_MIT,@M,EX_YEAR,@Y)")
    tile(ws, 10, 2, 3, "k_laku", f"={k_laku}", qtyf, TEAL, f'={lab("ks_pcs")}&" · "&KP_Y')
    tile(ws, 10, 4, 5, "k_nilai", f"={k_nil}", mfmt, PRI, '=CURSYM&" · "&KP_Y')
    tile(ws, 10, 6, 7, "k_basi", f"={k_basi}", qtyf, ACC, f'={lab("ks_rugi")}&" "&{RP(k_rugi)}')
    tile(ws, 10, 8, 9, "k_tl", f"=IF({k_laku}+{k_basi}+{k_tarik}=0,0,{k_laku}/({k_laku}+{k_basi}+{k_tarik}))", pct, GRN, f'={lab("ks_tl")}')
    tile(ws, 10, 10, 11, "k_laba", f"={k_nil}-{k_hpp}-{k_rugi}-{k_bia}", mfmt, NAVY, '=CURSYM&" · "&KP_Y')
    tile(ws, 14, 2, 4, "k_stok", f"={I_('STOK')}", qtyf, PRI2, f'={RP("N("+I_("NILAI")+")")}&" "&{lab("ks_stok")}', big=15)
    tile(ws, 14, 5, 7, "k_owe", f"={I_('OWE')}", mfmt, RED, f'=IF({I_("LPAY")}="",{lab("att_nopay")},{lab("att_lpay")}&" "&{DTXT(I_("LPAY"))})', big=15)
    tile(ws, 14, 8, 11, "c_next", f'=IF(KP_M="","",{I_("NEXT")})', datefmt, TEAL, f'={lab("c_last")}&" "&IF({I_("LAST")}="","–",{DTXT(I_("LAST"))})', big=15)
    ws.conditional_formatting.add("J11", FormulaRule(formula=["$J$11<0"], font=Font(color=RED, bold=True, size=17)))
    hdr = ["c_bulan", "c_kirim_s", "c_laku", "c_basi_s", "c_tarik_s", "c_tl", cu("c_nilai"), cu("c_diterima"), cu("c_hpp_rugi"), cu("c_biaya"), cu("c_laba")]
    header_row(ws, 18, list("BCDEFGHIJKL"), hdr, height=46, color=PRI)
    style_range(ws, ["B"], 19, 30, "calc", None, CENTER); style_range(ws, list("CDEF"), 19, 30, "calc", qtyf, CENTER)
    style_range(ws, ["G"], 19, 30, "calc", pct, CENTER); style_range(ws, list("HIJKL"), 19, 30, "calc", mfmt, RIGHTC)
    for mth in range(1, 13):
        r = 18 + mth
        mk = f"(KP_Y*100+{mth})"
        ws[f"B{r}"] = f'=VLOOKUP("m{mth}",KAMUS,LANG_COL,FALSE)'
        ws[f"C{r}"] = f"=SUMIFS(VIS_KIRIM,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"D{r}"] = f"=SUMIFS(VIS_LAKU,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"E{r}"] = f"=SUMIFS(VIS_BASI,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"F{r}"] = f"=SUMIFS(VIS_TARIK,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"G{r}"] = f'=IF(D{r}+E{r}+F{r}=0,"",D{r}/(D{r}+E{r}+F{r}))'
        ws[f"H{r}"] = f"=SUMIFS(VIS_NILAI,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"I{r}"] = f"=SUMIFS(SET_AMT,SET_MIT,KP_M,SET_MKEY,{mk})"
        ws[f"J{r}"] = f"=SUMIFS(VIS_HPPL,VIS_MIT,KP_M,VIS_MKEY,{mk})+SUMIFS(VIS_RUGI,VIS_MIT,KP_M,VIS_MKEY,{mk})"
        ws[f"K{r}"] = f"=SUMIFS(EX_AMT,EX_MIT,KP_M,EX_MKEY,{mk})"
        ws[f"L{r}"] = f"=H{r}-J{r}-K{r}"
        ws[f"L{r}"].font = F(10, True, NAVY)
    rt = 31
    ws[f"B{rt}"] = L("c_total")
    for cc in range(2, 13):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX; x.font = F(10, True, "FFFFFF"); x.alignment = CENTER
    for col in "CDEFHIJKL": ws[f"{col}{rt}"] = f"=SUM({col}19:{col}30)"; ws[f"{col}{rt}"].number_format = qtyf if col in "CDEF" else mfmt
    ws[f"G{rt}"] = f'=IF(D{rt}+E{rt}+F{rt}=0,"",D{rt}/(D{rt}+E{rt}+F{rt}))'; ws[f"G{rt}"].number_format = pct
    ws.conditional_formatting.add("L19:L31", FormulaRule(formula=["AND(ISNUMBER($L19),$L19<0)"], font=Font(color=RED, bold=True)))
    # per produk
    ws.merge_cells("B33:L33"); ws["B33"] = L("kp_prd"); ws["B33"].font = F(11, True, PRI)
    header_row(ws, 34, list("BCDEFGHI"), ["c_produk", "=\"\"", "=\"\"", cu("c_harga"), "c_stok_now", "c_laku", "c_basi_s", "c_tl"], height=40, color=PRI2)
    ws.merge_cells("B34:D34")
    PK0 = 35
    style_range(ws, list("BCD"), PK0, PK0 + N_PRD - 1, "calc", None, LEFTC); style_range(ws, ["E"], PK0, PK0 + N_PRD - 1, "calc", mfmt, RIGHTC)
    style_range(ws, list("FGH"), PK0, PK0 + N_PRD - 1, "calc", qtyf, CENTER); style_range(ws, ["I"], PK0, PK0 + N_PRD - 1, "calc", pct, CENTER)
    for j in range(N_PRD):
        r = PK0 + j
        pn = f"INDEX(PRD_NAMA,{j + 1})"
        ws.merge_cells(f"B{r}:D{r}")
        ws[f"Z{r}"] = f'=IF({pn}="","",IF(SUMIFS(VIS_LAKU,VIS_MIT,KP_M,VIS_PRD,{pn})+SUMIFS(VIS_KIRIM,VIS_MIT,KP_M,VIS_PRD,{pn})=0,"",{j + 1}))'
        ws[f"AA{r}"] = f'=IFERROR(SMALL($Z${PK0}:$Z${PK0 + N_PRD - 1},{j + 1}),"")'
        e_ = f'$AA{r}=""'
        pj = f"INDEX(PRD_NAMA,$AA{r})"
        ws[f"B{r}"] = f'=IF({e_},IF({j}=0,{lab("att_none2")},""),{pj})'
        ws[f"E{r}"] = (f'=IF({e_},"",IFERROR(INDEX(HK_HARGA,MATCH(KP_M&"|"&{pj},HK_KEY,0)),IF({I_("SKI")}=2,N(INDEX(PRD_JUAL,$AA{r}))*(1-N({I_("KOM")})),N(INDEX(PRD_TITIP,$AA{r})))))')
        ws[f"F{r}"] = f'=IF({e_},"",INDEX({q(SHT)}!${CL(GS)}${G0}:${CL(GS + N_PRD - 1)}${G1},KP_I,$AA{r}))'
        ws[f"G{r}"] = f'=IF({e_},"",SUMIFS(VIS_LAKU,VIS_MIT,KP_M,VIS_PRD,{pj},VIS_YEAR,KP_Y))'
        ws[f"H{r}"] = f'=IF({e_},"",SUMIFS(VIS_BASI,VIS_MIT,KP_M,VIS_PRD,{pj},VIS_YEAR,KP_Y))'
        ws[f"AB{r}"] = f'=IF({e_},0,SUMIFS(VIS_TARIK,VIS_MIT,KP_M,VIS_PRD,{pj},VIS_YEAR,KP_Y))'
        ws[f"I{r}"] = f'=IF({e_},"",IF(G{r}+H{r}+AB{r}=0,"",G{r}/(G{r}+H{r}+AB{r})))'
        ws[f"B{r}"].font = F(10, True, NAVY)
    ws.conditional_formatting.add(f"I{PK0}:I{PK0 + N_PRD - 1}", FormulaRule(formula=[f"AND(ISNUMBER($I{PK0}),$I{PK0}<0.8)"], font=Font(color=RED, bold=True)))
    for col in ("Z", "AA", "AB"): ws.column_dimensions[col].hidden = True
    protect(ws)

    # ======================= LAPORAN =======================
    ws = wsL
    LASTL = 13
    band(ws, "lp_title", "lp_desc", LASTL)
    setw(ws, {"B": 24, "C": 10, "D": 10, "E": 10, "F": 10, "G": 13, "H": 13, "I": 12, "J": 12, "K": 11, "L": 13, "M": 10})
    ws["B5"] = L("dash_year"); ws["B5"].font = F(9, True, MUTED); ws["B5"].alignment = RIGHTC
    c_ = ws["C5"]; c_.value = REFD.year if sample else None; c_.font = F(12, True, NAVY); c_.fill = fill("FFE7B8"); c_.alignment = CENTER
    c_.protection = UNLOCK; c_.border = MEDBOX; c_.number_format = "0"
    add_dv(ws, "C5", "2000", "Tahun. Kosong = tahun ini", "Year. Blank = this year", kind="whole", op="between", f2="2100")
    ws["Z5"] = "=IF(ISNUMBER($C$5),INT($C$5),YEAR(REF_D))"; name("LP_Y", f"{q(SLP)}!$Z$5")
    ws.merge_cells("D5:M5"); ws["D5"] = f'=BIZNAME&"  ·  "&{lab("lp_year")}&" "&LP_Y'; ws["D5"].font = F(11, True, PRI)
    ws.merge_cells("B7:M7"); ws["B7"] = L("lp_sec1"); ws["B7"].font = F(11, True, PRI)
    hdr = ["c_bulan", "c_kirim_s", "c_laku", "c_basi_s", "c_tl", cu("c_nilai"), cu("c_diterima"), cu("c_hpp"), cu("c_rugi"), cu("c_biaya"), cu("c_laba"), "c_margin"]
    header_row(ws, 8, list("BCDEFGHIJKLM"), hdr, height=46)
    style_range(ws, ["B"], LP_M0, LP_M0 + 11, "calc", None, CENTER); style_range(ws, list("CDE"), LP_M0, LP_M0 + 11, "calc", qtyf, CENTER)
    style_range(ws, list("FM"), LP_M0, LP_M0 + 11, "calc", pct, CENTER); style_range(ws, list("GHIJKL"), LP_M0, LP_M0 + 11, "calc", mfmt, RIGHTC)
    for mth in range(1, 13):
        r = LP_M0 + mth - 1
        mk = f"(LP_Y*100+{mth})"
        ws[f"B{r}"] = f'=VLOOKUP("M{mth}",KAMUS,LANG_COL,FALSE)'
        ws[f"C{r}"] = f"=SUMIFS(VIS_KIRIM,VIS_MKEY,{mk})"
        ws[f"D{r}"] = f"=SUMIFS(VIS_LAKU,VIS_MKEY,{mk})"
        ws[f"E{r}"] = f"=SUMIFS(VIS_BASI,VIS_MKEY,{mk})"
        ws[f"N{r}"] = f"=SUMIFS(VIS_TARIK,VIS_MKEY,{mk})"
        ws[f"F{r}"] = f'=IF(D{r}+E{r}+N{r}=0,"",D{r}/(D{r}+E{r}+N{r}))'
        ws[f"G{r}"] = f"=SUMIFS(VIS_NILAI,VIS_MKEY,{mk})"
        ws[f"H{r}"] = f"=SUMIFS(SET_AMT,SET_MKEY,{mk})"
        ws[f"I{r}"] = f"=SUMIFS(VIS_HPPL,VIS_MKEY,{mk})"
        ws[f"J{r}"] = f"=SUMIFS(VIS_RUGI,VIS_MKEY,{mk})"
        ws[f"K{r}"] = f"=SUMIFS(EX_AMT,EX_MKEY,{mk})"
        ws[f"L{r}"] = f"=G{r}-I{r}-J{r}-K{r}"
        ws[f"M{r}"] = f'=IF(G{r}=0,"",L{r}/G{r})'
        ws[f"L{r}"].font = F(10, True, NAVY)
    rt = LP_M0 + 12
    ws[f"B{rt}"] = L("c_total")
    for cc in range(2, 14):
        x = ws.cell(rt, cc); x.fill = fill(NAVY); x.border = BOX; x.font = F(10, True, "FFFFFF"); x.alignment = CENTER
    for col in "CDEGHIJKLN": ws[f"{col}{rt}"] = f"=SUM({col}{LP_M0}:{col}{LP_M0 + 11})"; ws[f"{col}{rt}"].number_format = qtyf if col in "CDEN" else mfmt
    ws[f"F{rt}"] = f'=IF(D{rt}+E{rt}+N{rt}=0,"",D{rt}/(D{rt}+E{rt}+N{rt}))'; ws[f"F{rt}"].number_format = pct
    ws[f"M{rt}"] = f'=IF(G{rt}=0,"",L{rt}/G{rt})'; ws[f"M{rt}"].number_format = pct
    name("LP_TOTLABA", f"{q(SLP)}!$L${rt}")
    # per mitra
    ws.merge_cells(f"B{LP_K0 - 2}:M{LP_K0 - 2}"); ws[f"B{LP_K0 - 2}"] = L("lp_sec2"); ws[f"B{LP_K0 - 2}"].font = F(11, True, PRI)
    hdr = ["c_mitra", "c_kirim_s", "c_laku", "c_basi_s", "c_tl", cu("c_nilai"), cu("c_diterima"), cu("c_hpp"), cu("c_rugi"), cu("c_biaya"), cu("c_laba"), cu("c_owe")]
    header_row(ws, LP_K0 - 1, list("BCDEFGHIJKLM"), hdr, height=46, color=PRI2)
    style_range(ws, ["B"], LP_K0, LP_K0 + N_MIT - 1, "calc", None, LEFTC); style_range(ws, list("CDE"), LP_K0, LP_K0 + N_MIT - 1, "calc", qtyf, CENTER)
    style_range(ws, ["F"], LP_K0, LP_K0 + N_MIT - 1, "calc", pct, CENTER); style_range(ws, list("GHIJKLM"), LP_K0, LP_K0 + N_MIT - 1, "calc", mfmt, RIGHTC)
    for i in range(N_MIT):
        r = LP_K0 + i
        mn = f"INDEX(MIT_NAMA,{i + 1})"
        ws[f"B{r}"] = f'={mn}&""'
        e_ = f'$B{r}=""'
        for col, f_ in (("C", "VIS_KIRIM"), ("D", "VIS_LAKU"), ("E", "VIS_BASI"), ("N", "VIS_TARIK"), ("G", "VIS_NILAI"), ("I", "VIS_HPPL"), ("J", "VIS_RUGI")):
            ws[f"{col}{r}"] = f'=IF({e_},"",SUMIFS({f_},VIS_MIT,$B{r},VIS_YEAR,LP_Y))'
        ws[f"H{r}"] = f'=IF({e_},"",SUMIFS(SET_AMT,SET_MIT,$B{r},SET_YEAR,LP_Y))'
        ws[f"K{r}"] = f'=IF({e_},"",SUMIFS(EX_AMT,EX_MIT,$B{r},EX_YEAR,LP_Y))'
        ws[f"F{r}"] = f'=IF({e_},"",IF(D{r}+E{r}+N{r}=0,"",D{r}/(D{r}+E{r}+N{r})))'
        ws[f"L{r}"] = f'=IF({e_},"",G{r}-I{r}-J{r}-K{r})'
        ws[f"M{r}"] = f'=IF({e_},"",INDEX(MIT_OWE,{i + 1}))'
        ws[f"B{r}"].font = F(10, True, NAVY); ws[f"L{r}"].font = F(10, True, NAVY)
    ws.conditional_formatting.add(f"L{LP_M0}:L{LP_K0 + N_MIT}", FormulaRule(formula=[f"AND(ISNUMBER($L{LP_M0}),$L{LP_M0}<0)"], font=Font(color=RED, bold=True)))
    ws.conditional_formatting.add(f"F{LP_K0}:F{LP_K0 + N_MIT - 1}", FormulaRule(formula=[f"AND(ISNUMBER($F{LP_K0}),$F{LP_K0}<0.8)"], font=Font(color=RED, bold=True)))
    # per produk
    ws.merge_cells(f"B{LP_P0 - 2}:M{LP_P0 - 2}"); ws[f"B{LP_P0 - 2}"] = L("lp_sec3"); ws[f"B{LP_P0 - 2}"].font = F(11, True, PRI)
    hdr = ["c_produk", "c_kirim_s", "c_laku", "c_basi_s", "c_tl", cu("c_nilai"), cu("c_hpp"), cu("c_rugi"), cu("c_laba_kotor"), "c_margin", "c_stok_toko"]
    header_row(ws, LP_P0 - 1, list("BCDEFGHIJKL"), hdr, height=46, color=PRI2)
    style_range(ws, ["B"], LP_P0, LP_P0 + N_PRD - 1, "calc", None, LEFTC); style_range(ws, list("CDEL"), LP_P0, LP_P0 + N_PRD - 1, "calc", qtyf, CENTER)
    style_range(ws, list("FK"), LP_P0, LP_P0 + N_PRD - 1, "calc", pct, CENTER); style_range(ws, list("GHIJ"), LP_P0, LP_P0 + N_PRD - 1, "calc", mfmt, RIGHTC)
    for j in range(N_PRD):
        r = LP_P0 + j
        ws[f"B{r}"] = f'=INDEX(PRD_NAMA,{j + 1})&""'
        e_ = f'$B{r}=""'
        for col, f_ in (("C", "VIS_KIRIM"), ("D", "VIS_LAKU"), ("E", "VIS_BASI"), ("N", "VIS_TARIK"), ("G", "VIS_NILAI"), ("H", "VIS_HPPL"), ("I", "VIS_RUGI")):
            ws[f"{col}{r}"] = f'=IF({e_},"",SUMIFS({f_},VIS_PRD,$B{r},VIS_YEAR,LP_Y))'
        ws[f"F{r}"] = f'=IF({e_},"",IF(D{r}+E{r}+N{r}=0,"",D{r}/(D{r}+E{r}+N{r})))'
        ws[f"J{r}"] = f'=IF({e_},"",G{r}-H{r}-I{r})'
        ws[f"K{r}"] = f'=IF({e_},"",IF(G{r}=0,"",J{r}/G{r}))'
        ws[f"L{r}"] = f'=IF({e_},"",INDEX(PRD_STOK,{j + 1}))'
        ws[f"B{r}"].font = F(10, True, NAVY)
    ws.conditional_formatting.add(f"J{LP_P0}:J{LP_P0 + N_PRD - 1}", FormulaRule(formula=[f"AND(ISNUMBER($J{LP_P0}),$J{LP_P0}<0)"], font=Font(color=RED, bold=True)))
    ws.column_dimensions["N"].hidden = True; ws.column_dimensions["Z"].hidden = True
    ws.freeze_panes = "C6"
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
    ws.merge_cells("H2:L3"); ws["H2"] = "Ready to use templates"; ws["H2"].font = F(10, False, "EAD6C4", True)
    ws["H2"].alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[6].height = 30; ws.row_dimensions[7].height = 20
    ws.merge_cells("B6:L7"); ws["B6"] = L("app_title"); ws["B6"].font = F(24, True, PRI); ws["B6"].alignment = LEFTC
    ws.merge_cells("B8:L8"); ws["B8"] = L("app_sub"); ws["B8"].font = F(10, False, MUTED); ws["B8"].alignment = LEFTW
    ws.row_dimensions[8].height = 40
    ws.row_dimensions[10].height = 28
    ws.merge_cells("B10:D10"); ws["B10"] = "Bahasa / Language"; ws["B10"].font = F(11, True, NAVY); ws["B10"].fill = fill(CREAM); ws["B10"].alignment = LEFTC
    for col in "CD": ws[f"{col}10"].fill = fill(CREAM)
    ws["F10"] = os.environ.get("LANG_OVERRIDE", lang)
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
    ws["F11"] = C["BIZ"] if sample else None
    ws["F11"].font = F(12, True, NAVY); ws["F11"].alignment = LEFTC
    ws.row_dimensions[11].height = 24
    ws["B13"] = L("menu"); ws["B13"].font = F(10, True, MUTED)
    btns = [("btn_vis", "d_vis", SKJ, ACC), ("btn_set_", "d_set_", SST, ACC), ("btn_jd", "d_jd", SJD, TEAL),
            ("btn_nt", "d_nt", SNT, TEAL), ("btn_dash", "d_dash", SDB, PRI), ("btn_kp", "d_kp", SKP, TEAL),
            ("btn_mi", "d_mi", SMI, ACC), ("btn_pr", "d_pr", SPR, ACC), ("btn_hk", "d_hk", SHK, ACC),
            ("btn_ex", "d_ex", SBY, ACC), ("btn_lp", "d_lp", SLP, PRI2), ("btn_set", "d_set", SS, NAVY)]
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
    portrait = (wsH, wsN)
    vis = (wsH, wsD, wsJ, wsN, wsK, wsV, wsP, wsM, wsR, wsHK, wsX, wsL, wsS)
    for w in vis:
        w.page_setup.orientation = "portrait" if w in portrait else "landscape"
        w.page_setup.paperSize = w.PAPERSIZE_A4
        w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
        w.print_options.horizontalCentered = True
        w.page_margins.left = w.page_margins.right = 0.4
        w.oddFooter.center.text = "Readyku – readyku.id   &P / &N"
    for w in (wsV, wsP, wsM, wsR, wsHK, wsX): w.print_title_rows = "5:5"
    wsJ.print_title_rows = "12:12"
    wsD.print_area = "A1:Q46"; wsN.print_area = f"A1:J{NT1 + 10}"; wsJ.print_area = f"A1:M{JD1 + 4}"; wsK.print_area = f"A1:L{35 + N_PRD - 1}"
    wsL.print_area = f"A1:M{LP_P0 + N_PRD - 1}"
    if os.environ.get("RENDER") or os.environ.get("CROPS"):
        if sample:
            nm_, npr = len(S["mitra"]), len(S["produk"])
            for rr in range(JD0 + 9, JD1 + 1): wsJ.row_dimensions[rr].hidden = True
            for rr in range(M0 + nm_, M1 + 1): wsM.row_dimensions[rr].hidden = True
            for rr in range(P0 + npr, P1 + 1): wsR.row_dimensions[rr].hidden = True
            for rr in range(LP_K0 + nm_, LP_K0 + N_MIT): wsL.row_dimensions[rr].hidden = True
            for rr in range(LP_P0 + npr, LP_P0 + N_PRD): wsL.row_dimensions[rr].hidden = True
            for rr in range(35 + 4, 35 + N_PRD): wsK.row_dimensions[rr].hidden = True
            for rr in range(NT0 + 3, NT1 + 1): wsN.row_dimensions[rr].hidden = True
            for rr in range(NT1 + 14 + 11, NT1 + 14 + 24): wsN.row_dimensions[rr].hidden = True
            if os.environ.get("VIDCROP"):
                for rr in range(V0, V0 + len(S["visits"]) - 20): wsV.row_dimensions[rr].hidden = True
                for rr in range(S0, S0 + len(S["pays"]) - 20): wsP.row_dimensions[rr].hidden = True
    if os.environ.get("RENDER"):
        areas = {wsH: "A1:M41", wsD: "A1:Q46", wsJ: f"A1:M{JD1 + 4}", wsN: f"A1:K{NT1 + 40}", wsK: f"A1:L{35 + N_PRD - 1}",
                 wsV: "A1:O34", wsP: "A1:H30", wsM: f"A1:S{M1}", wsR: f"A1:O{P1}", wsHK: "A1:G16", wsX: "A1:H30",
                 wsL: f"A1:M{LP_P0 + N_PRD - 1}", wsS: f"A1:M{LS0 + 10}"}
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
                w.page_setup.orientation = "portrait" if w in (wsN,) else "landscape"
                first = first or w
            else:
                w.sheet_state = "hidden"; w.print_area = None
        wb.active = wb.worksheets.index(first)
        for w in wb.worksheets: w.sheet_view.tabSelected = (w is first)
    from openpyxl.workbook.properties import CalcProperties
    wb.calculation = CalcProperties(fullCalcOnLoad=True)
    wb.properties.creator = "Readyku (readyku.id)"
    wb.properties.title = "Readyku Titip Jual ke Warung & Toko"
    wb.save(out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
    print("saved", sys.argv[2])
