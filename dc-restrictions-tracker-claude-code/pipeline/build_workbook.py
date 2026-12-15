"""Build the editable workbook for the standalone project: states + Epoch AI data centers."""
import csv, sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

states_csv, sites_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
states = list(csv.DictReader(open(states_csv, encoding="utf-8")))
sites = list(csv.DictReader(open(sites_csv, encoding="utf-8")))
sites.sort(key=lambda r: (r["country"] != "United States", r["country"], r["site"].lower()))

ACTIONS = ["Statewide pause", "Statewide permit conditions", "Cost rules", "Incentive cutbacks", "No statewide restriction"]
INCENTIVES = ["Available", "Trimmed or conditioned", "Paused", "Repealed", "None"]
RATINGS = ["Unfriendly", "Neutral", "Friendly", "Not covered"]
STAGES = ["Operational", "Expanding", "Under construction", "Planned"]
SCOPES = ["Host", "Nearby"]
MAXROW = 300  # formulas, dropdowns and summary ranges cover rows 2..MAXROW so added rows count

F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF", size=10)
hdr_fill = PatternFill("solid", fgColor="1F3A5F")
calc_hdr_fill = PatternFill("solid", fgColor="667085")
calc_fill = PatternFill("solid", fgColor="EEF0F3")
body = Font(name=F, size=10)
bold = Font(name=F, bold=True, size=10)
title = Font(name=F, bold=True, size=12)
muted = Font(name=F, size=10, color="555555", italic=True)
border = Border(bottom=Side(style="thin", color="D0D5DD"))

wb = Workbook()


def header(ws, cols):
    for c, col in enumerate(cols, 1):
        h, w, kind = col[0], col[2], col[3]
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = hdr_font
        cell.fill = calc_hdr_fill if kind == "calc" else hdr_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[1].height = 32


def put(ws, r, c, v, kind, wrap=False):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = body
    cell.border = border
    cell.alignment = Alignment(vertical="top", wrap_text=wrap)
    if kind == "date":
        cell.number_format = "yyyy-mm-dd"
    elif kind in ("int", "mw"):
        cell.number_format = "#,##0"
    elif kind == "coord":
        cell.number_format = "0.00##"
    if kind == "calc":
        cell.fill = calc_fill
    return cell


def as_date(v):
    return datetime.datetime.strptime(v, "%Y-%m-%d").date() if v else None


def add_list(ws, letter, values, note):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True, showErrorMessage=True,
                        errorTitle="Not an allowed value", error=note)
    ws.add_data_validation(dv)
    dv.add(f"{letter}2:{letter}{MAXROW}")


# ---------------- States ----------------
ws = wb.active
ws.title = "States"
S_COLS = [
    ("State", "state", 20, "text"),
    ("Abbr", "abbr", 7, "text"),
    ("Statewide action", "tier_label", 26, "list"),
    ("In force statewide", "statewide_detail", 70, "long"),
    ("Tax incentive", "incentive_status", 22, "list"),
    ("Tax incentive note", "incentive_note", 50, "long"),
    ("Brownstein rating", "bhfs_rating", 16, "list"),
    ("Brownstein moratorium flag", "bhfs_moratorium", 14, "list"),
    ("Brownstein updated", "bhfs_updated", 14, "date"),
    ("Brownstein take", "bhfs_take", 50, "long"),
    ("Local restrictions", "local_count", 12, "int"),
    ("Notable local actions", "local_detail", 60, "long"),
    ("Sources", "sources", 60, "long"),
    ("AI capacity live now (MW)", None, 14, "calc"),
    ("AI capacity still to come (MW)", None, 16, "calc"),
    ("Epoch sites still building", None, 14, "calc"),
]
header(ws, S_COLS)
SL = {c[0]: get_column_letter(i) for i, c in enumerate(S_COLS, 1)}
for r, row in enumerate(states, 2):
    for c, (h, field, w, kind) in enumerate(S_COLS, 1):
        if kind == "calc":
            continue
        v = row[field]
        if kind == "date":
            v = as_date(v)
        elif kind == "int":
            v = int(v) if v != "" else None
        elif field == "sources":
            v = "\n".join(s.strip() for s in v.split("|") if s.strip())
        put(ws, r, c, v, kind, wrap=kind == "long")
# Calculated columns (filled to MAXROW so new rows work); site-sheet letters are fixed below
SITE = {"State": "F", "Country": "G", "Power now": "J", "Still": "N"}
def srng(col):
    return f"'AI data centers'!${col}$2:${col}${MAXROW}"
SCI = {c[0]: i for i, c in enumerate(S_COLS, 1)}
for r in range(2, MAXROW + 1):
    us = f'{srng(SITE["State"])},$B{r},{srng(SITE["Country"])},"United States"'
    put(ws, r, SCI["AI capacity live now (MW)"], f'=IF($B{r}="","",SUMIFS({srng(SITE["Power now"])},{us}))', "calc").number_format = "#,##0"
    put(ws, r, SCI["AI capacity still to come (MW)"], f'=IF($B{r}="","",SUMIFS({srng(SITE["Still"])},{us}))', "calc").number_format = "#,##0"
    put(ws, r, SCI["Epoch sites still building"], f'=IF($B{r}="","",COUNTIFS({us},{srng(SITE["Still"])},">0"))', "calc").number_format = "0"
ws.freeze_panes = "C2"
ws.auto_filter.ref = f"A1:{get_column_letter(len(S_COLS))}{len(states) + 1}"
add_list(ws, SL["Statewide action"], ACTIONS, "Pick one of the five groups (see the 'How to edit' sheet).")
add_list(ws, SL["Tax incentive"], INCENTIVES, "Pick one of the listed values (see the 'How to edit' sheet).")
add_list(ws, SL["Brownstein rating"], RATINGS, "Pick one of the listed values.")
add_list(ws, SL["Brownstein moratorium flag"], ["Yes", "No"], "Yes or No.")
dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True, showErrorMessage=True,
                    error="Enter a whole number of 0 or more.")
ws.add_data_validation(dv)
dv.add(f"{SL['Local restrictions']}2:{SL['Local restrictions']}{MAXROW}")
ws[f"{SL['AI capacity still to come (MW)']}1"].comment = Comment("Calculated from the 'AI data centers' sheet. Don't type here.", "Tracker")

# ---------------- AI data centers ----------------
ds = wb.create_sheet("AI data centers")
D_COLS = [
    ("Site", "site", 34, "text"),                         # A
    ("Owner", "owner", 18, "text"),                       # B
    ("Customers", "customers", 24, "text"),               # C
    ("Project", "project", 16, "text"),                   # D
    ("City", "city", 16, "text"),                         # E
    ("State", "state", 8, "text"),                        # F
    ("Country", "country", 16, "text"),                   # G
    ("Latitude", "lat", 10, "coord"),                     # H
    ("Longitude", "lon", 10, "coord"),                    # I
    ("Power now (MW)", "power_now_mw", 11, "mw"),                 # J
    ("Power by end of 2027 (MW)", "power_2027_mw", 12, "mw"),     # K
    ("Planned power (MW)", "power_planned_mw", 11, "mw"),         # L
    ("Planned by", "planned_by", 12, "date"),                     # M
    ("Still to come (MW)", None, 11, "calc"),                     # N
    ("Due by end of 2027 (MW)", None, 12, "calc"),                # O
    ("Due 2028 or later (MW)", None, 12, "calc"),                 # P
    ("Stage", "stage", 16, "list"),                               # Q
    ("Status now", "status_now", 40, "long"),                     # R
    ("Status at last milestone", "status_planned", 40, "long"),   # S
    ("Local action scope", "local_scope", 11, "list"),            # T
    ("Local action note", "local_note", 50, "long"),              # U
    ("Local action source", "local_source", 36, "text"),          # V
    ("Location note", "location_note", 32, "text"),               # W
    ("Host state's statewide action", None, 26, "calc"),          # X
]
header(ds, D_COLS)
DL = {c[0]: get_column_letter(i) for i, c in enumerate(D_COLS, 1)}
assert (DL["State"], DL["Country"], DL["Power now (MW)"], DL["Still to come (MW)"]) == (SITE["State"], SITE["Country"], SITE["Power now"], SITE["Still"])
J, K, L, M, N, O, P, X = (DL[h] for h in ("Power now (MW)", "Power by end of 2027 (MW)", "Planned power (MW)", "Planned by", "Still to come (MW)",
                                          "Due by end of 2027 (MW)", "Due 2028 or later (MW)", "Host state's statewide action"))
DCI = {c[0]: i for i, c in enumerate(D_COLS, 1)}
for r, row in enumerate(sites, 2):
    for c, (h, field, w, kind) in enumerate(D_COLS, 1):
        if kind == "calc":
            continue
        v = row[field]
        if kind == "date":
            v = as_date(v)
        elif kind == "mw":
            v = int(round(float(v))) if v != "" else None
        elif kind == "coord":
            v = float(v) if v != "" else None
        put(ds, r, c, v, kind, wrap=kind == "long")
for r in range(2, MAXROW + 1):
    put(ds, r, DCI["Still to come (MW)"], f'=IF($A{r}="","",MAX(0,N(${L}{r})-N(${J}{r})))', "calc").number_format = "#,##0"
    # Blank "Power by end of 2027": all still-to-come counts as due by end of 2027 if Planned by is in 2027 or earlier, otherwise none
    put(ds, r, DCI["Due by end of 2027 (MW)"],
        f'=IF($A{r}="","",IF(${K}{r}="",IF(AND(ISNUMBER(${M}{r}),${M}{r}<=DATE(2027,12,31)),${N}{r},0),MAX(0,MIN(N(${L}{r}),N(${K}{r}))-N(${J}{r}))))', "calc").number_format = "#,##0"
    put(ds, r, DCI["Due 2028 or later (MW)"], f'=IF($A{r}="","",${N}{r}-${O}{r})', "calc").number_format = "#,##0"
    put(ds, r, DCI["Host state's statewide action"], f'=IF($A{r}="","",IF($G{r}<>"United States","Outside the US",IFERROR(INDEX(States!$C$2:$C${MAXROW},MATCH($F{r},States!$B$2:$B${MAXROW},0)),"State code not on States sheet")))', "calc")
ds.freeze_panes = "B2"
ds.auto_filter.ref = f"A1:{get_column_letter(len(D_COLS))}{len(sites) + 1}"
add_list(ds, DL["Stage"], STAGES, "Pick one of the listed stages.")
add_list(ds, DL["Local action scope"], SCOPES, "Host = the action covers the site's own town or county; Nearby = a neighbor. Leave blank if none.")
for col in ("Power now (MW)", "Power by end of 2027 (MW)", "Planned power (MW)"):
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True, showErrorMessage=True,
                        error="Enter a number of megawatts (0 or more).")
    ds.add_data_validation(dv)
    dv.add(f"{DL[col]}2:{DL[col]}{MAXROW}")
ds[f"{N}1"].comment = Comment("Planned power minus power now. Calculated; don't type here.", "Tracker")
ds[f"{O}1"].comment = Comment("Power by end of 2027 minus power now. Calculated; don't type here.", "Tracker")
ds[f"{P}1"].comment = Comment("Still to come minus due by end of 2027. Calculated; don't type here.", "Tracker")
ds[f"{K}1"].comment = Comment("Facility power Epoch's dated milestones expect by Dec 31, 2027. Leave blank to fall back on Planned by.", "Tracker")
ds[f"{X}1"].comment = Comment("Looked up from the States sheet by the State code. Calculated; don't type here.", "Tracker")

# ---------------- Summary ----------------
sm = wb.create_sheet("Summary")
for col, w in zip("ABCDE", (40, 12, 14, 12, 12)):
    sm.column_dimensions[col].width = w
sm["A1"] = "Live counts: these update as you edit the States and AI data centers sheets"
sm["A1"].font = title
r = 3


def block(heading, letter, values):
    global r
    sm.cell(row=r, column=1, value=heading).font = bold
    sm.cell(row=r, column=2, value="States").font = bold
    r += 1
    first = r
    for v in values:
        sm.cell(row=r, column=1, value=v).font = body
        sm.cell(row=r, column=2, value=f"=COUNTIF(States!${letter}$2:${letter}${MAXROW},A{r})").font = body
        r += 1
    sm.cell(row=r, column=1, value="Total").font = bold
    sm.cell(row=r, column=2, value=f"=SUM(B{first}:B{r - 1})").font = bold
    r += 2


block("Statewide action", SL["Statewide action"], ACTIONS)
block("Tax incentive", SL["Tax incentive"], INCENTIVES)
block("Brownstein rating", SL["Brownstein rating"], RATINGS)
sm.cell(row=r, column=1, value="Local restrictions tracked (sum of counts)").font = bold
sm.cell(row=r, column=2, value=f"=SUM(States!${SL['Local restrictions']}$2:${SL['Local restrictions']}${MAXROW})").font = bold
r += 3

sm.cell(row=r, column=1, value="AI capacity still to come at US sites, by host state's action").font = bold
for c, h in enumerate(("MW", "GW", "Share", "Sites"), 2):
    sm.cell(row=r, column=c, value=h).font = bold
r += 1
first = r
cap_rows = ACTIONS
total_row = first + len(cap_rows)
for v in cap_rows:
    sm.cell(row=r, column=1, value=v).font = body
    sm.cell(row=r, column=2, value=f"=SUMIFS('AI data centers'!${N}$2:${N}${MAXROW},'AI data centers'!${X}$2:${X}${MAXROW},A{r})").number_format = "#,##0"
    sm.cell(row=r, column=3, value=f"=B{r}/1000").number_format = "0.0"
    sm.cell(row=r, column=4, value=f"=IF($B${total_row}=0,0,B{r}/$B${total_row})").number_format = "0%"
    sm.cell(row=r, column=5, value=f"=COUNTIFS('AI data centers'!${X}$2:${X}${MAXROW},A{r},'AI data centers'!${N}$2:${N}${MAXROW},\">0\")")
    for c in range(2, 6):
        sm.cell(row=r, column=c).font = body
    r += 1
sm.cell(row=r, column=1, value="All US sites").font = bold
sm.cell(row=r, column=2, value=f"=SUM(B{first}:B{r - 1})").number_format = "#,##0"
sm.cell(row=r, column=3, value=f"=B{r}/1000").number_format = "0.0"
sm.cell(row=r, column=4, value=f"=IF(B{r}=0,0,1)").number_format = "0%"
sm.cell(row=r, column=5, value=f"=SUM(E{first}:E{r - 1})")
for c in range(1, 6):
    sm.cell(row=r, column=c).font = bold
r += 1
sm.cell(row=r, column=1, value="Check: US capacity on the AI data centers sheet").font = muted
sm.cell(row=r, column=2, value=f"=SUMIFS('AI data centers'!${N}$2:${N}${MAXROW},'AI data centers'!$G$2:$G${MAXROW},\"United States\")").number_format = "#,##0"
sm.cell(row=r, column=2).font = muted
sm.cell(row=r, column=3, value=f'=IF(B{r}=B{r - 1},"Matches","A US site has a state code not on the States sheet")').font = muted
r += 3
sm.cell(row=r, column=1, value="AI capacity at US sites, by phase").font = bold
for c, h in enumerate(("MW", "GW"), 2):
    sm.cell(row=r, column=c, value=h).font = bold
r += 1
first = r
for label, col in (("Live now", J), ("Due by end of 2027", O), ("Due 2028 or later", P)):
    sm.cell(row=r, column=1, value=label).font = body
    sm.cell(row=r, column=2, value=f"=SUMIFS('AI data centers'!${col}$2:${col}${MAXROW},'AI data centers'!$G$2:$G${MAXROW},\"United States\")").number_format = "#,##0"
    sm.cell(row=r, column=3, value=f"=B{r}/1000").number_format = "0.0"
    for c in (2, 3):
        sm.cell(row=r, column=c).font = body
    r += 1
sm.cell(row=r, column=1, value="Planned total").font = bold
sm.cell(row=r, column=2, value=f"=SUM(B{first}:B{r - 1})").number_format = "#,##0"
sm.cell(row=r, column=3, value=f"=B{r}/1000").number_format = "0.0"
for c in (2, 3):
    sm.cell(row=r, column=c).font = bold

# ---------------- Settings ----------------
st = wb.create_sheet("Settings")
st.column_dimensions["A"].width = 18
st.column_dimensions["B"].width = 14
st.column_dimensions["C"].width = 80
for c, h in enumerate(("Setting", "Value", "What it does"), 1):
    cell = st.cell(row=1, column=c, value=h)
    cell.font = hdr_font
    cell.fill = hdr_fill
st["A2"] = "Data as of"
st["B2"] = datetime.date(2026, 11, 9)
st["B2"].number_format = "yyyy-mm-dd"
st["C2"] = "Shown at the top of the page (\"As of ...\"). Change it whenever you refresh the data."
for c in ("A2", "B2", "C2"):
    st[c].font = body
st["C2"].alignment = Alignment(wrap_text=True, vertical="top")

# ---------------- How to edit ----------------
he = wb.create_sheet("How to edit")
he.column_dimensions["A"].width = 30
he.column_dimensions["B"].width = 110
he["A1"] = "How to edit this spreadsheet"
he["A1"].font = title
notes = [
    ("The basics", "The web page reads the States, AI data centers and Settings sheets every time it opens. Edit, save in place as .xlsx with the same name, then refresh the page."),
    ("Which cells to edit", "White cells under the dark blue headers are yours to edit. Gray columns (gray headers) are calculated; leave them alone, they update by themselves."),
    ("Column headers", "Don't rename the headers on the States or AI data centers sheets; the page finds columns by header name. You can add rows anywhere (up to row 300)."),
    ("", ""),
    ("STATES SHEET", "One row per state and DC. See Texas for a fully filled-in example row."),
    ("Abbr", "Two-letter postal code. It places the state on the map and links AI data centers to their state, so don't change it."),
    ("Statewide action", "Dropdown: " + ", ".join(ACTIONS) + ". Use the strongest one in force (pause > permit conditions > cost rules > incentive cutbacks). It colors the map and the capacity charts."),
    ("In force statewide", "What is actually in force at the state level, with its threshold, scope and end date. Put pending or failed bills here too, labeled as such."),
    ("Tax incentive", "Whether a new project can still get a dedicated data center tax break today: " + ", ".join(INCENTIVES) + "."),
    ("Brownstein columns", "From Brownstein's Data Center Friendliness Tracker (bhfs.com/data-center-tracker). Rating: " + ", ".join(RATINGS) + ". Update the date when you re-check a state."),
    ("Local restrictions", "Whole number: ElectricChoice's count of local moratoriums, bans and zoning limits in the state (electricchoice.com/datacenters/moratoriums). A floor, not a census."),
    ("Sources", "One web address per line, starting with https://. Each becomes a link on the page."),
    ("", ""),
    ("AI DATA CENTERS SHEET", "One row per site, from Epoch AI's Frontier Data Centers hub (epoch.ai/data/ai-data-centers, CC BY 4.0). See OpenAI Stargate Abilene for a fully filled-in example row."),
    ("Owner, Customers", "As Epoch lists them. Separate several customers with commas; the company chart counts a site in full for each customer."),
    ("State, Country", "For US sites, State must be a two-letter code that appears in the Abbr column of the States sheet. Only US sites appear on the map and in the capacity charts."),
    ("Latitude, Longitude", "Decimal degrees (e.g. 32.45 and -99.73). City-level is fine. A US site without both is left off the map but still counts in the charts."),
    ("Power now (MW)", "Facility power operating today, in megawatts."),
    ("Power by end of 2027 (MW)", "Facility power Epoch's dated milestones expect by Dec 31, 2027 (each building or phase has its own date in Epoch's timelines). If the site is built out, set it equal to Power now. Leave blank if unknown: the site's capacity then counts as due by end of 2027 only if Planned by is in 2027 or earlier."),
    ("Planned power (MW)", "Facility power at the site's last planned milestone. If the site is built out, set it equal to Power now."),
    ("Planned by", "Date of that last planned milestone (yyyy-mm-dd)."),
    ("Still to come (MW)", "Calculated: Planned power minus Power now. This is what the page counts as capacity still to come."),
    ("Due by end of 2027 / Due 2028 or later", "Calculated: still-to-come split by Power by end of 2027. Drives the page's by-state chart (live now, due by end of 2027, due 2028 or later)."),
    ("Stage", "Dropdown: " + ", ".join(STAGES) + "."),
    ("Local action scope, note, source", "If a local moratorium or ban covers the site's own town or county, pick Host; if it is next door, pick Nearby. Describe it in one sentence and give one source link. Leave all three blank if none."),
    ("Host state's statewide action", "Calculated: looked up from the States sheet. If it says 'State code not on States sheet', fix the State code."),
    ("", ""),
    ("SETTINGS SHEET", "Data as of: the date shown at the top of the page."),
    ("Compiled", "November 9, 2026, from Brownstein (Oct 27 edition), ElectricChoice (Nov 4), Epoch AI (Nov 6 release) and news and law-firm alerts on governor orders and tax incentives."),
]
for i, (k, v) in enumerate(notes, 3):
    a = he.cell(row=i, column=1, value=k)
    a.font = bold
    a.alignment = Alignment(vertical="top")
    b = he.cell(row=i, column=2, value=v)
    b.font = body
    b.alignment = Alignment(vertical="top", wrap_text=True)

wb.move_sheet("How to edit", offset=-4)  # put the instructions first
wb.active = 1  # open on States
for w in wb.worksheets:
    w.sheet_view.tabSelected = w is wb.active
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True)  # Excel/LibreOffice recompute formulas on open
wb.save(out)
print("saved", out, len(states), "states", len(sites), "sites")
