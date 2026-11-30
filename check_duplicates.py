"""
check_duplicates.py
Step 3 of the assignment: check rfi_log.csv for duplicates.

It looks for three kinds of duplicates:
  1. An RFI number (rfi_id) that appears more than once.
  2. Rows that are exact copies of another row (every column the same).
  3. Possible duplicate questions: two RFIs with the same subject
     submitted within 14 calendar days of each other.

Results are printed on screen and saved to outputs/possible_duplicates.csv.
The original rfi_log.csv is only read, never changed.
"""

from pathlib import Path

import pandas as pd

# --- Settings -------------------------------------------------------------
DATA_FILE = Path("rfi_log.csv")        # the RFI log (read only)
OUTPUT_DIR = Path("outputs")           # where results are saved
WINDOW_DAYS = 14                       # "within 14 days" = calendar days

# Make the outputs folder if it does not exist yet.
OUTPUT_DIR.mkdir(exist_ok=True)

# --- Load the data --------------------------------------------------------
# read_csv turns the CSV file into a table (a pandas "DataFrame").
# parse_dates tells pandas to treat the submitted date as a real date,
# so we can subtract one date from another.
rfis = pd.read_csv(DATA_FILE, parse_dates=["date_submitted"])
print(f"Loaded {len(rfis)} RFIs from {DATA_FILE}\n")

# --- Check 1: repeated RFI numbers ----------------------------------------
# duplicated(keep=False) marks every row whose rfi_id shows up more than once.
repeated_ids = rfis[rfis["rfi_id"].duplicated(keep=False)]
print("1) RFI numbers that appear more than once:", len(repeated_ids))
if not repeated_ids.empty:
    print(repeated_ids[["rfi_id", "subject"]].to_string(index=False))

# --- Check 2: exact copy rows ---------------------------------------------
# With no column named, duplicated() compares every column at once.
exact_copies = rfis[rfis.duplicated(keep=False)]
print("2) Rows that are exact copies of another row:", len(exact_copies))
if not exact_copies.empty:
    print(exact_copies.to_string(index=False))

# --- Check 3: same subject within 14 days ---------------------------------
# Sort so that RFIs with the same subject sit together, oldest first.
rfis_sorted = rfis.sort_values(["subject", "date_submitted"])

pairs = []  # we will collect each suspicious pair here
for subject, group in rfis_sorted.groupby("subject"):
    # Look at every pair of RFIs that share this subject.
    rows = group.to_dict("records")
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            first, second = rows[i], rows[j]
            gap = (second["date_submitted"] - first["date_submitted"]).days
            if gap <= WINDOW_DAYS:
                pairs.append({
                    "subject": subject,
                    "first_rfi": first["rfi_id"],
                    "first_submitted": first["date_submitted"].date(),
                    "first_by": first["submitted_by"],
                    "first_status": first["status"],
                    "second_rfi": second["rfi_id"],
                    "second_submitted": second["date_submitted"].date(),
                    "second_by": second["submitted_by"],
                    "second_status": second["status"],
                    "days_apart": gap,
                    # Same company asking twice is more likely a true duplicate.
                    "same_submitter": first["submitted_by"] == second["submitted_by"],
                })

possible = pd.DataFrame(pairs)
print(f"3) Pairs with the same subject submitted within {WINDOW_DAYS} days:", len(possible))
if not possible.empty:
    possible = possible.sort_values("first_submitted")
    print(possible[["first_rfi", "second_rfi", "days_apart", "same_submitter",
                    "first_status", "second_status", "subject"]].to_string(index=False))

# --- Save -----------------------------------------------------------------
out_file = OUTPUT_DIR / "possible_duplicates.csv"
possible.to_csv(out_file, index=False)
print(f"\nSaved the possible duplicate pairs to {out_file}")
