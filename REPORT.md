# RFI Analysis: Canyon View Medical Office Building

Data: `rfi_log.csv`, exported **October 30, 2026**. All "as of" numbers use that date.
Scripts: `check_duplicates.py` (Step 3) and `rfi_analysis.py` (Step 4). Tables and the chart are in `outputs/`.

**Judgment calls**

- Durations are **calendar days**.
- **Void RFIs (12) are left out** of every measure, because they were withdrawn or were duplicates.
- An open RFI is **past due** if its required date is *before* October 30, 2026.

## The log at a glance

| Status | RFIs |
|---|---|
| Closed | 221 |
| Open | 17 |
| Void | 12 |
| **Total** | **250** |

## 1. How long do RFIs take to get answered?

On average, a closed RFI took **8.40 calendar days** to answer.

![Average days to answer by discipline](outputs/avg_days_by_discipline.png)

**By discipline** (`outputs/days_to_answer_by_discipline.csv`)

| Discipline | RFIs answered | Avg days | Median days | Longest | % answered late |
|---|---|---|---|---|---|
| Fire Protection | 19 | 11.26 | 9 | 26 | 68% |
| Mechanical | 37 | 10.73 | 10 | 25 | 73% |
| Electrical | 29 | 9.62 | 8 | 27 | 76% |
| Plumbing | 12 | 9.42 | 9.5 | 17 | 58% |
| Architectural | 68 | 7.84 | 5 | 42 | 43% |
| Civil | 21 | 6.62 | 5 | 22 | 29% |
| Structural | 35 | 5.17 | 4 | 11 | 40% |

**By who must answer** (`outputs/days_to_answer_by_assigned_to.csv`)

| Assigned to | RFIs answered | Avg days | % answered late |
|---|---|---|---|
| Owner | 8 | 17.25 | 88% |
| MEP Engineer | 93 | 10.24 | 71% |
| Architect | 66 | 7.02 | 41% |
| Civil Engineer | 21 | 6.62 | 29% |
| Structural Engineer | 33 | 4.97 | 36% |

**What this means**

- **MEP is the bottleneck.** All four MEP disciplines are slower than the project average. The MEP Engineer answered 93 RFIs, the most of anyone, and about 7 in 10 were late.
- **The Owner is the slowest responder**, at 17 days on average. Only 8 RFIs went to the Owner, but 7 of the 8 came back late.
- **Structural is the fastest**, at about 5 days.

"Answered late" means the answer came back after the RFI's required date.

## 2. Which open RFIs are past due?

**13 of the 17 open RFIs are past due** as of October 30, 2026. Full list: `outputs/past_due_open_rfis.csv`.

| RFI | Subject | Assigned to | Required | Days past due |
|---|---|---|---|---|
| RFI-079 | Light fixture type missing in Room 213 | MEP Engineer | 2026-04-02 | 211 |
| RFI-093 | RTU-2 curb dimension mismatch | MEP Engineer | 2026-04-23 | 190 |
| RFI-124 | Fire riser room clearance | MEP Engineer | 2026-05-20 | 163 |
| RFI-122 | Smoke damper access at corridor Level 2 | MEP Engineer | 2026-05-22 | 161 |
| RFI-139 | VAV box access clearance in Room 425 | MEP Engineer | 2026-06-03 | 149 |
| RFI-145 | Condensate drain routing at Level 2 | MEP Engineer | 2026-06-11 | 141 |
| RFI-155 | Exhaust fan EF-1 location | MEP Engineer | 2026-06-22 | 130 |
| RFI-158 | Sink rough-in height in Room 336 | MEP Engineer | 2026-07-02 | 120 |
| RFI-176 | RTU-12 curb dimension mismatch | MEP Engineer | 2026-07-22 | 100 |
| RFI-224 | Receptacle heights in Exam 312 | MEP Engineer | 2026-09-24 | 36 |
| RFI-233 | Receptacle heights in Exam 118 | MEP Engineer | 2026-10-09 | 21 |
| RFI-243 | Receptacle heights in Exam 104 | MEP Engineer | 2026-10-29 | 1 |
| RFI-248 | Window sill height in Room 334 | Architect | 2026-10-29 | 1 |

**What this means:** 12 of the 13 past-due RFIs are waiting on the **MEP Engineer**, and nine of them are more than 100 days late. These should be escalated at the next OAC meeting. The other 4 open RFIs are not due yet.

## 3. How many RFIs were submitted each month?

Void RFIs are excluded. Table: `outputs/rfis_submitted_by_month.csv`.

| Month | RFIs | | Month | RFIs |
|---|---|---|---|---|
| Nov 2025 | 5 | | May 2026 | 32 |
| Dec 2025 | 17 | | Jun 2026 | 24 |
| Jan 2026 | 18 | | Jul 2026 | 19 |
| Feb 2026 | 13 | | Aug 2026 | 25 |
| Mar 2026 | 24 | | Sep 2026 | 18 |
| Apr 2026 | 24 | | Oct 2026 | 19 |

**What this means:**

- RFI volume peaked in **May 2026 (32)**. That's when MEP rough-in questions start to dominate the log.
- Volume has stayed around 20 per month since, so the design team still has a steady workload.

## Duplicate check (Step 3)

- **No RFI number appears twice**, and **no row is an exact copy** of another.
- **19 pairs of RFIs share a subject and were submitted within 14 days** of each other. Full list: `outputs/possible_duplicates.csv`.

Some examples:

- **Slab on grade joint layout:** RFI-007 (Redstone Concrete) and RFI-008 (Apex Steel Erectors), same day, different subcontractors. RFI-012 followed a week later.
- **Water service tie-in location:** RFI-034 and RFI-035, same subcontractor, same day.
- **Fire riser room clearance:** four RFIs from Sentinel Fire Protection in three weeks (RFI-104, 110, 118, 124). The last one is still open.

A matching subject alone doesn't prove a duplicate. Some of these may be follow-ups asked after an earlier answer didn't settle the issue.

## 4. My question (Step 5): which RFIs should we chase at this week's OAC meeting?

**Question:** I want a list of past-due RFIs, oldest first, in Excel, that I can hand out at the weekly Owner-Architect-Contractor (OAC) meeting.

**Why it matters:** an unanswered RFI can stop work in the field. A short printed list gets the meeting to the point quickly:

- which RFIs are late
- who owes the answer (the "ball in court")
- how long each one has been waiting

**Output:** [`outputs/OAC_past_due_RFIs.xlsx`](outputs/OAC_past_due_RFIs.xlsx), made by `oac_past_due_list.py`. It has three tabs:

| Tab | What it shows |
|---|---|
| Past Due | 13 RFIs, most days past due first. Rows 90+ days late are shaded. There's a blank Action / Notes column for the meeting. Prints landscape on one page width. |
| By Responsible Party | Past-due count, oldest, and average days past due for each party |
| Not Yet Due | The 4 open RFIs that aren't late yet, as a watch list |

Same rules as above: as of October 30, 2026, calendar days, Void excluded. "Past due" means Open with a required date before October 30.

**Answer**

| Ball in court | Past-due RFIs | Oldest (days past due) | Average days past due |
|---|---|---|---|
| MEP Engineer | 12 | 211 | 118.6 |
| Architect | 1 | 1 | 1.0 |

How late they are:

| How late | RFIs |
|---|---|
| 90+ days | 9 |
| 30–89 days | 1 |
| Under 30 days | 3 |

- **The MEP Engineer owes 12 of the 13 past-due answers**, and 9 of them are over 90 days late.
- The oldest is **RFI-079, Light fixture type missing in Room 213**, at 211 days past due.
- Several open RFIs are mechanical rooftop and access items: RTU curbs, smoke dampers, VAV access, condensate drains, and exhaust fans. These can hold up ceiling close-in and rooftop work.
- **Recommendation:** put the MEP Engineer's 9 oldest RFIs at the top of the OAC agenda. Ask for answer dates and record them in the Action / Notes column.
- **Watch list:** the 4 RFIs not yet due are also with the MEP Engineer. RFI-245 is due on the export date itself, October 30.

**How to check it in Excel:** open `rfi_log.csv` and type the formula below into an empty cell. It counts Open RFIs whose required date is before October 30, 2026, and should return **13**, the number of rows on the Past Due tab.

```
=COUNTIFS(J:J,"Open",H:H,"<"&DATE(2026,10,30))
```

To check one row: RFI-079 was required on April 2, 2026. Typing `=DATE(2026,10,30)-DATE(2026,4,2)` gives **211**, which matches its Days past due.
