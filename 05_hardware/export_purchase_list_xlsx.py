# Export purchase_list_2026-11-25.md to a styled xlsx (openpyxl).
# Sheets: "To order now" (with SUM totals), "Consumables", "Deferred + already have".
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\purchase_list_2026-11-27_v2.xlsx"

wb = openpyxl.Workbook()

ACCENT = "FF30544D"      # dark teal accent
HEADER_FILL = PatternFill("solid", fgColor=ACCENT)
HEADER_FONT = Font(bold=True, color="FFFFFFFF", size=10)
TITLE_FONT = Font(bold=True, size=14)
SUB_FONT = Font(size=9, color="FF666666")
TOTAL_FONT = Font(bold=True, size=10)
THIN = Side(style="thin", color="FFBBBBBB")
MED = Side(style="medium", color=ACCENT)
PRICE_FMT = '"¥"#,##0.00'
WRAP = Alignment(wrap_text=True, vertical="top")
NOWRAP = Alignment(vertical="top")

def style_sheet(ws, title, subtitle, headers, widths, first_data_row):
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=2, start_column=2, end_row=2, end_column=1 + len(headers))
    c = ws.cell(row=2, column=2, value=title); c.font = TITLE_FONT
    ws.row_dimensions[2].height = 22
    ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=1 + len(headers))
    c = ws.cell(row=3, column=2, value=subtitle); c.font = SUB_FONT
    hr = first_data_row - 1
    for j, h in enumerate(headers):
        cell = ws.cell(row=hr, column=2 + j, value=h)
        cell.font = HEADER_FONT; cell.fill = HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = Border(bottom=MED)
    ws.row_dimensions[hr].height = 26
    for j, w in enumerate(widths):
        ws.column_dimensions[get_column_letter(2 + j)].width = w

def put_row(ws, r, values, wrap_cols=(), price_cols=()):
    for j, v in enumerate(values):
        cell = ws.cell(row=r, column=2 + j, value=v)
        cell.font = Font(size=10)
        col = 2 + j
        cell.alignment = WRAP if col in wrap_cols else NOWRAP
        if col in price_cols:
            cell.number_format = PRICE_FMT
        cell.border = Border(bottom=THIN)

# ---------------- Sheet 1: To order now ----------------
ws = wb.active
ws.title = "To order now"
headers = ["No.", "Item", "Qty", "Key spec", "Role", "Candidate source (Taobao)",
           "Link", "Est. price min (¥)", "Est. price max (¥)", "Status / notes"]
widths  = [6, 26, 6, 42, 28, 42, 46, 13, 13, 46]
FIRST = 5
style_sheet(ws, "Purchase list — reflectance rig Stage 1",
            "Exported 2026-11-26 from purchase_list_2026-11-25.md. Prices are Taobao estimates in CNY.",
            headers, widths, FIRST)

TB = "https://item.taobao.com/item.htm?id="
rows = [
 ["1", "Fibre collimator", 2, "SMA905, f1 = 10 mm, quartz, aperture >= 5 mm",
  "Illuminator + collector heads", "BHGC03-102 铝合金905接口 (博鸿智达) — ¥128 each + ¥10 ship",
  TB+"893218445145", 266, 266,
  "READY TO ORDER — specs confirmed 2026-11-25 (f1 = 10 mm, aperture >= 5 mm, quartz, 3/8-24UNF barrel); price corrected 2026-11-27: ¥128 is the -102 SKU, the ¥45 headline is the SM1-adapter SKU"],
 ["2", "Plano-convex lens", 2, "f = 19 mm (closest stock to 20), dia 6 mm, K9, UNCOATED (no single AR coating spans 450-1000 nm)",
  "Focusing element, both heads", "四川晶辉达 K9 D6 F-19, 56 each, in stock",
  TB+"802628607408", 112, 112,
  "READY TO ORDER — spot becomes 0.38 mm, WD 19 mm"],
 ["3", "Patch cord, illumination (DROPPED)", 0, "Dropped 2026-11-25: illuminator is now direct bulb+pinhole (see #5); collimator SMA port stays as fallback",
  "—", "—", "", 0, 0, "dropped"],
 ["4", "Patch cord, collection", 1, "600 µm core, NA 0.22, VIS-IR (low-OH), SMA905-SMA905, 1 m",
  "Collector head -> ASD", "鑫锐光 \"600um VIS-IR蓝色\" 287.85 or 不锈钢铠装 293.55",
  TB+"520665084138", 287.85, 293.55,
  "READY TO ORDER (600 µm per 25 Nov simulation)"],
 ["5a", "Halogen bulb G4 12V 20W", 2, "Tungsten-halogen capsule, warm-white ~3000 K, 450-1000 nm+",
  "Illumination (DIY source)", "缘来家居 \"12v20wG4超亮暖光低压卤素灯珠\" — ¥6.92, 1万+付款",
  TB+"646451961818", 7, 7,
  "READY TO ORDER; optional instrument-grade alt: DONAR 14546 spectrophotometer lamp (~¥30) id=544514886647"],
 ["5b", "G4 ceramic socket, wired", 1, "G4 ceramic lamp holder with leads, high-temp",
  "Bulb mount", "ECEB国际照明 \"G4灯座线陶瓷灯座带线插座耐高温\" — ¥8.4, 100+付款, 13年老店",
  TB+"36876698833", 8.4, 8.4,
  "READY TO ORDER; cheaper universal G4/G5.3 socket alt (~¥2.5) id=571346118864"],
 ["5c", "12V 3A regulated DC supply", 1, "AC100-240V -> DC 12V3A switching adapter, overload protection; stable voltage = stable spectrum",
  "Bulb power", "铭品电子商行 \"12v3a电源适配器12伏3安\" — ¥16, 400+付款, 13年老店",
  TB+"584939733922", 16, 16,
  "READY TO ORDER; high-sales value alt (~¥11, choose 12V3A SKU) id=725397368795"],
 ["5d", "Pinhole 0.2-0.3 mm", 1, "DIY: aluminium foil + fine needle, in printed housing",
  "Defines 0.4 mm spot", "DIY", "", 0, 0, "make in lab"],
 ["5e", "12V fan ~30 mm (optional)", 1, "Heat relief", "Housing cooling", "Taobao", "", 8, 8, "optional"],
 ["5f", "DC socket + lighted rocker switch combo, wired", 1, "5.5x2.1 mm DC socket + 3-pin lighted rocker switch, 15-20 cm leads (matches 12V3A adapter plug, centre +)",
  "PSU -> bulb wiring; lamp on/off at the housing; lit switch = visible hot-lamp reminder",
  "乐清市弘康电子厂 \"CE认证 DC电源插座5.5*2.1/2.5针DC二合一带开关\" — pick SKU 长方形 3脚带灯开关 (5.5x2.1针) — ¥3.8 + ¥10 ship",
  TB+"1004892661063", 13.8, 13.8,
  "READY TO ORDER (verified 2026-11-27); alt: plain wired socket 蓝天电子 id 577339075357 (¥5.9 包邮) + separate KCD1 rocker; chain: wall -> adapter -> DC socket -> switch -> G4 socket -> bulb"],
 ["6", "Manual linear stage (rho slide)", 1, "Travel >= 30 mm, micrometer drive; carries the MOVING illuminator head (fixed-collector design, 2026-11-26)",
  "Sets source-detector distance rho 0.25-2.0 mm", "Taobao manual X-stage", "", 100, 300, "spec set, source TBD"],
 ["7", "Z lift / kernel press", 1, "Small lab jack or z-stage, ~10 mm travel",
  "Kernel height setting (0.75 mm rho error per mm height)", "Taobao", "", 50, 150, "spec set, source TBD"],
 ["8", "Black PLA or resin", "1 roll", "Matte black", "3D-print heads + carriage + housing", "any", "", 50, 100, "assumes printer access"],
 ["9", "Light-tight box materials", "1 set", "Black acrylic sheet or aluminium profile + black lining", "Enclosure", "local/Taobao", "", 100, 300, "design TBD"],
 ["10", "SMA905 adapters, strain relief, screws, posts", "1 set", "—", "Mechanics", "Taobao", "", 50, 100, "with head design"],
]
r = FIRST
for row in rows:
    put_row(ws, r, row, wrap_cols=(5, 6, 7, 8, 11), price_cols=(9, 10))
    r += 1
# total row
tr = r
ws.cell(row=tr, column=3, value="TOTAL").font = TOTAL_FONT
for col, letter in ((9, "I"), (10, "J")):
    cell = ws.cell(row=tr, column=col,
                   value=f"=SUM({letter}{FIRST}:{letter}{tr-1})")
    cell.font = TOTAL_FONT; cell.number_format = PRICE_FMT
for j in range(len(headers)):
    ws.cell(row=tr, column=2 + j).border = Border(top=MED)
ws.cell(row=tr, column=11, value="Core optics ready: #1 + #2 + #4 + #5a-5e ≈ 570 CNY").font = SUB_FONT
ws.freeze_panes = ws.cell(row=FIRST, column=1)

# ---------------- Sheet 2: Consumables ----------------
ws2 = wb.create_sheet("Consumables (glare tests)")
h2 = ["No.", "Item", "Qty", "Purpose", "Est. price min (¥)", "Est. price max (¥)"]
w2 = [6, 34, 8, 70, 13, 13]
style_sheet(ws2, "Cheap consumables — glare / stray-light tests (roadmap 1.6)",
            "Buy together with the main order.", h2, w2, FIRST)
rows2 = [
 ["11", "Glossy black glass plate", 1, "Worst-case specular reference", 20, 20],
 ["12", "Black varnish / matte black paint", 1, "Black-varnished kernel test", 20, 20],
 ["13", "Lapping film set (3 / 1 / 0.3 µm)", "1 set", "Only if any fibre end needs repolishing", 30, 30],
 ["14", "Small white/colour LED + battery holder", 1, "ALIGNMENT TOOL ONLY (not a measurement source): shine backwards through a head to check spot overlap", 30, 30],
]
r = FIRST
for row in rows2:
    put_row(ws2, r, row, wrap_cols=(5,), price_cols=(6, 7))
    r += 1
tr = r
ws2.cell(row=tr, column=3, value="TOTAL").font = TOTAL_FONT
for col, letter in ((6, "F"), (7, "G")):
    cell = ws2.cell(row=tr, column=col, value=f"=SUM({letter}{FIRST}:{letter}{tr-1})")
    cell.font = TOTAL_FONT; cell.number_format = PRICE_FMT
for j in range(len(h2)):
    ws2.cell(row=tr, column=2 + j).border = Border(top=MED)
ws2.freeze_panes = ws2.cell(row=FIRST, column=1)

# ---------------- Sheet 3: Deferred + already have ----------------
ws3 = wb.create_sheet("Deferred + already have")
h3 = ["No.", "Item", "Qty", "Note", "Est. price min (¥)", "Est. price max (¥)"]
w3 = [6, 34, 8, 70, 13, 13]
style_sheet(ws3, "Deferred to Phase 2 (calibration) — and items already owned",
            "Do not buy in Stage 1.", h3, w3, FIRST)
rows3 = [
 ["15", "White reference (DEFER to Phase 2)", 1,
  "Spectralon (~1-2k) or sintered PTFE block (~100) — needed only at calibration", 100, 2000],
]
r = FIRST
for row in rows3:
    put_row(ws3, r, row, wrap_cols=(5,), price_cols=(6, 7))
    r += 1
r += 1
c = ws3.cell(row=r, column=2, value="Already have — do not buy"); c.font = Font(bold=True, size=11)
r += 1
for line in [
    "ASD HandHeld 2 spectrometer (SMA905 input; own jumper core size to be confirmed, else item #4 covers it)",
    "USB microscope (alignment + spot checks)",
    "Workstation with RTX 3060 (simulations complete)",
]:
    ws3.cell(row=r, column=2, value="• " + line).font = Font(size=10)
    r += 1

wb.save(OUT)
print("saved", OUT)
# independent QA of the totals
s1_min = sum(x[7] for x in rows); s1_max = sum(x[8] for x in rows)
s2_min = sum(x[4] for x in rows2); s2_max = sum(x[5] for x in rows2)
print(f"QA sheet1 total min={s1_min} max={s1_max}")
print(f"QA sheet2 total min={s2_min} max={s2_max}")
