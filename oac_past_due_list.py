"""
oac_past_due_list.py
Step 5 (my own question): make an Excel list of past-due RFIs, oldest first,
that can be handed out at the weekly OAC (Owner-Architect-Contractor) meeting.

Why it matters: an RFI that sits unanswered can hold up work in the field.
A one-page list showing who owes each answer and how late it is gives the
team a clear agenda for chasing answers.

Judgment calls:
  - "As of" date = data export date in README.md: 2026-10-30 (not today).
  - Past due = status is Open AND date_required is BEFORE 2026-10-30.
  - "Oldest first" = most days past due at the top.
  - Calendar days. Void RFIs are left out.

Output: outputs/OAC_past_due_RFIs.xlsx with three tabs:
  1. Past Due              - the handout, with a blank Action / Notes column
  2. By Responsible Party  - how many past-due RFIs each party owes
  3. Not Yet Due           - open RFIs that are not late yet (watch list)
rfi_log.csv is only read, never changed.
"""

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# --- Settings -------------------------------------------------------------
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
OUT_FILE = OUTPUT_DIR / "OAC_past_due_RFIs.xlsx"
AS_OF = pd.Timestamp("2026-10-30")
TABLE_START_ROW = 4  # rows 1-2 hold a title, row 3 is blank, table starts row 4

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Load and filter ------------------------------------------------------
rfis = pd.read_csv(DATA_FILE,
                   parse_dates=["date_submitted", "date_required", "date_answered"])
open_rfis = rfis[rfis["status"] == "Open"].copy()   # Void and Closed drop out here

# Calendar days, counted to the as-of date.
open_rfis["days_past_due"] = (AS_OF - open_rfis["date_required"]).dt.days
open_rfis["days_open"] = (AS_OF - open_rfis["date_submitted"]).dt.days

past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
not_yet_due = open_rfis[open_rfis["date_required"] >= AS_OF].copy()


def aging_band(days):
    """Put each RFI in an aging bucket so the worst ones stand out in print."""
    if days >= 90:
        return "90+ days"
    if days >= 30:
        return "30-89 days"
    return "Under 30 days"


past_due["aging"] = past_due["days_past_due"].apply(aging_band)
# Oldest first: most days past due at the top. Ties broken by RFI number.
past_due = past_due.sort_values(["days_past_due", "rfi_id"], ascending=[False, True])

# --- Tab 1: the handout table ---------------------------------------------
handout = pd.DataFrame({
    "RFI": past_due["rfi_id"],
    "Subject": past_due["subject"],
    "Ball in court": past_due["assigned_to"],
    "Discipline": past_due["discipline"],
    "Submitted by": past_due["submitted_by"],
    "Priority": past_due["priority"],
    "Submitted": past_due["date_submitted"].dt.date,
    "Required": past_due["date_required"].dt.date,
    "Days past due": past_due["days_past_due"],
    "Days open": past_due["days_open"],
    "Aging": past_due["aging"],
    "Cost impact": past_due["cost_impact"],
    "Action / Notes": "",   # left blank to write on during the meeting
})

# --- Tab 2: summary by who owes the answer --------------------------------
by_party = (past_due.groupby("assigned_to")
            .agg(past_due_rfis=("rfi_id", "count"),
                 oldest_days_past_due=("days_past_due", "max"),
                 avg_days_past_due=("days_past_due", "mean"))
            .sort_values("past_due_rfis", ascending=False)
            .reset_index())
by_party["avg_days_past_due"] = by_party["avg_days_past_due"].round(1)
by_party.columns = ["Ball in court", "Past-due RFIs", "Oldest (days past due)",
                    "Average days past due"]

# --- Tab 3: open but not yet due ------------------------------------------
watch = not_yet_due.sort_values("date_required")
watch_list = pd.DataFrame({
    "RFI": watch["rfi_id"],
    "Subject": watch["subject"],
    "Ball in court": watch["assigned_to"],
    "Priority": watch["priority"],
    "Submitted": watch["date_submitted"].dt.date,
    "Required": watch["date_required"].dt.date,
    "Days until due": (watch["date_required"] - AS_OF).dt.days,
})

# --- Write the three tabs -------------------------------------------------
titles = {
    "Past Due": f"Canyon View MOB - Past-Due RFIs ({len(handout)} open RFIs past their required date)",
    "By Responsible Party": "Past-due RFIs by who must answer",
    "Not Yet Due": f"Open RFIs not yet due ({len(watch_list)}) - watch list",
}
subtitle = (f"As of {AS_OF:%B %d, %Y} (data export date). Calendar days. "
            "Void RFIs excluded. Sorted oldest (most days past due) first.")

with pd.ExcelWriter(OUT_FILE, engine="openpyxl") as writer:
    handout.to_excel(writer, sheet_name="Past Due", index=False, startrow=TABLE_START_ROW - 1)
    by_party.to_excel(writer, sheet_name="By Responsible Party", index=False, startrow=TABLE_START_ROW - 1)
    watch_list.to_excel(writer, sheet_name="Not Yet Due", index=False, startrow=TABLE_START_ROW - 1)

# --- Make it look like a handout (formatting with openpyxl) ----------------
wb = load_workbook(OUT_FILE)
header_fill = PatternFill("solid", fgColor="1F4E78")    # dark blue header row
overdue_fill = PatternFill("solid", fgColor="FCE4E4")   # light red for 90+ days

for ws in wb.worksheets:
    # Title and subtitle at the top.
    ws["A1"] = titles[ws.title]
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = subtitle
    ws["A2"].font = Font(italic=True, size=10, color="555555")

    # Header row: white bold text on dark blue, wrapped.
    for cell in ws[TABLE_START_ROW]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")

    # Column widths: fit the longest value, within limits.
    for col_cells in ws.iter_cols(min_row=TABLE_START_ROW):
        longest = max(len(str(c.value)) if c.value is not None else 0 for c in col_cells)
        ws.column_dimensions[get_column_letter(col_cells[0].column)].width = min(max(longest + 2, 10), 45)

    # Show dates as dates (e.g. 2026-04-02), not numbers.
    for row in ws.iter_rows(min_row=TABLE_START_ROW + 1):
        for cell in row:
            if hasattr(cell.value, "year"):
                cell.number_format = "yyyy-mm-dd"

    # Keep the header visible when scrolling, and add filter buttons.
    ws.freeze_panes = ws.cell(row=TABLE_START_ROW + 1, column=1)
    ws.auto_filter.ref = f"A{TABLE_START_ROW}:{get_column_letter(ws.max_column)}{ws.max_row}"

    # Print setup: landscape, fit to one page wide, repeat header on each page.
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{TABLE_START_ROW}:{TABLE_START_ROW}"

# On the handout, shade the 90+ day rows and leave room to write notes.
ws = wb["Past Due"]
aging_col = list(handout.columns).index("Aging") + 1
for row in ws.iter_rows(min_row=TABLE_START_ROW + 1):
    if row[aging_col - 1].value == "90+ days":
        for cell in row:
            cell.fill = overdue_fill
ws.column_dimensions[get_column_letter(len(handout.columns))].width = 40  # Action / Notes

wb.save(OUT_FILE)

# --- Show the results -----------------------------------------------------
print(f"Open RFIs: {len(open_rfis)}  |  Past due: {len(handout)}  |  Not yet due: {len(watch_list)}\n")
print(handout[["RFI", "Subject", "Ball in court", "Required", "Days past due",
               "Aging"]].to_string(index=False))
print("\nBy responsible party:")
print(by_party.to_string(index=False))
print("\nAging bands:")
print(handout["Aging"].value_counts().to_string())
print("\nNot yet due:")
print(watch_list.to_string(index=False))
print(f"\nSaved {OUT_FILE}")
