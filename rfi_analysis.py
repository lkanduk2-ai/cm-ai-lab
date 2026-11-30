"""
rfi_analysis.py
Step 4 of the assignment: analyze the Canyon View MOB RFI log.

It answers three questions:
  1. How many days do RFIs take to get answered, by discipline and by
     who they are assigned to?
  2. Which open RFIs are past due as of the data export date?
  3. How many RFIs were submitted each month?

Judgment calls (stated here so anyone reading the code knows them):
  - Durations are CALENDAR days (weekends and holidays count).
  - VOID RFIs (withdrawn or duplicate) are left out of EVERY measure.
  - The "as of" date is the data export date in README.md: 2026-10-30,
    not today's date.
  - An open RFI is "past due" if its due date (date_required) is BEFORE
    the as-of date. One due ON 2026-10-30 is not late yet.

Outputs (all saved in the outputs/ folder; rfi_log.csv is never changed):
  - status_counts.csv
  - days_to_answer_by_discipline.csv
  - days_to_answer_by_assigned_to.csv
  - past_due_open_rfis.csv
  - rfis_submitted_by_month.csv
  - avg_days_by_discipline.png  (bar chart)
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw charts to files instead of opening a window
import matplotlib.pyplot as plt
import pandas as pd

# --- Settings -------------------------------------------------------------
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
AS_OF = pd.Timestamp("2026-10-30")  # data export date from README.md

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Load the data --------------------------------------------------------
# parse_dates turns these text columns into real dates so we can subtract them.
# A blank date_answered becomes "NaT" (Not a Time), pandas' word for "empty date".
date_cols = ["date_submitted", "date_required", "date_answered"]
all_rfis = pd.read_csv(DATA_FILE, parse_dates=date_cols)

# Count every status first (including Void) so the totals can be checked.
status_counts = all_rfis["status"].value_counts()
print(f"Total RFIs in the log: {len(all_rfis)}")
print(status_counts.to_string(), "\n")
status_counts.rename_axis("status").reset_index(name="rfis").to_csv(
    OUTPUT_DIR / "status_counts.csv", index=False)

# Leave Void RFIs out of everything from here on.
rfis = all_rfis[all_rfis["status"] != "Void"].copy()

# --- Question 1: days to answer ------------------------------------------
# Only Closed RFIs have an answer date, so only they have a "days to answer".
closed = rfis[rfis["status"] == "Closed"].copy()
# Answer date minus submitted date = calendar days to answer.
closed["days_to_answer"] = (closed["date_answered"] - closed["date_submitted"]).dt.days
# Was the answer late? (answered after the date it was required)
closed["answered_late"] = closed["date_answered"] > closed["date_required"]


def summarize(group_column):
    """Build a table of answer-time statistics for each value of one column."""
    table = closed.groupby(group_column).agg(
        rfis_answered=("days_to_answer", "count"),
        avg_days=("days_to_answer", "mean"),
        median_days=("days_to_answer", "median"),
        max_days=("days_to_answer", "max"),
        pct_answered_late=("answered_late", "mean"),
    )
    table["avg_days"] = table["avg_days"].round(2)
    table["pct_answered_late"] = (table["pct_answered_late"] * 100).round(0)
    return table.sort_values("avg_days", ascending=False).reset_index()


by_discipline = summarize("discipline")
by_assignee = summarize("assigned_to")
by_discipline.to_csv(OUTPUT_DIR / "days_to_answer_by_discipline.csv", index=False)
by_assignee.to_csv(OUTPUT_DIR / "days_to_answer_by_assigned_to.csv", index=False)

overall_avg = closed["days_to_answer"].mean()
print(f"Q1. Average calendar days to answer (all {len(closed)} closed RFIs): {overall_avg:.2f}")
print("\nBy discipline:")
print(by_discipline.to_string(index=False))
print("\nBy who it is assigned to:")
print(by_assignee.to_string(index=False), "\n")

# --- Question 2: open RFIs past due ---------------------------------------
open_rfis = rfis[rfis["status"] == "Open"].copy()
past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
past_due["days_past_due"] = (AS_OF - past_due["date_required"]).dt.days
past_due["days_open"] = (AS_OF - past_due["date_submitted"]).dt.days
past_due = past_due.sort_values("days_past_due", ascending=False)
past_due_cols = ["rfi_id", "subject", "discipline", "submitted_by", "assigned_to",
                 "priority", "date_submitted", "date_required", "days_past_due",
                 "days_open", "cost_impact"]
past_due[past_due_cols].to_csv(OUTPUT_DIR / "past_due_open_rfis.csv", index=False,
                               date_format="%Y-%m-%d")

print(f"Q2. Open RFIs: {len(open_rfis)}. Past due as of {AS_OF.date()}: {len(past_due)}")
print(past_due[["rfi_id", "subject", "assigned_to", "date_required",
                "days_past_due"]].to_string(index=False), "\n")

# --- Question 3: RFIs submitted per month ---------------------------------
# to_period("M") turns a date like 2026-03-17 into the month "2026-03".
rfis["month"] = rfis["date_submitted"].dt.to_period("M")
per_month = rfis.groupby("month").size().rename("rfis_submitted").reset_index()
per_month["month"] = per_month["month"].astype(str)
per_month.to_csv(OUTPUT_DIR / "rfis_submitted_by_month.csv", index=False)
print("Q3. RFIs submitted per month (Void excluded):")
print(per_month.to_string(index=False), "\n")

# --- Chart: average days to answer by discipline --------------------------
# Horizontal bars, sorted so the slowest discipline is on top.
chart_data = by_discipline.sort_values("avg_days")
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(chart_data["discipline"], chart_data["avg_days"], color="#2a6fb0",
               height=0.6)
# Write the value at the end of each bar so no one has to read the axis.
for bar, value in zip(bars, chart_data["avg_days"]):
    # Two decimals so Structural reads 5.17, the same as the Excel check.
    # The white box keeps the dashed average line from running through the text.
    ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2,
            f"{value:.2f}", va="center", fontsize=10, color="#333333",
            bbox=dict(facecolor="white", edgecolor="none", pad=1))
# Dashed line for the project-wide average, for comparison, labeled at the top.
ax.axvline(overall_avg, color="#888888", linestyle="--", linewidth=1, zorder=0)
ax.text(overall_avg + 0.1, len(chart_data) - 0.45,
        f"All disciplines: {overall_avg:.2f}", fontsize=9, color="#555555")
ax.set_xlabel("Average calendar days to answer (closed RFIs, Void excluded)")
ax.set_title("Canyon View MOB: average days to answer an RFI, by discipline",
             loc="left", fontsize=12, pad=14)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="x", color="#e5e5e5")
ax.set_axisbelow(True)
ax.set_xlim(0, chart_data["avg_days"].max() + 1.5)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "avg_days_by_discipline.png", dpi=150)
print(f"Saved the chart and tables to {OUTPUT_DIR}/")
