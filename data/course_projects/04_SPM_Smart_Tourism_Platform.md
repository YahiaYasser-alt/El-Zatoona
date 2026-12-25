# SPM — Smart Tourism Platform (Software Project Management)

El Zatoona — CSE432s SPM Discussion Cheat Sheet | Page 1
EL ZATOONA • CSE432S SOFTWARE PROJECT MANAGEMENT • ORAL DEFENSE CHEAT SHEET
Smart Tourism Platform — SPM Project Plan
Read this in 5 minutes before walking in. Everything you need to nail the 30% TA/Professor Q&A without memorizing a single textbook
paragraph.
1. The 30-Second Pitch ("Explain your project.")
Say this verbatim: “We applied Software Project Management to our senior graduation project, the Smart Tourism Platform
— a web app that builds personalized trips with an LLM and uses a trained Reinforcement Learning (PPO) model to decide
how much to replan a trip when disruptions like ﬂight delays or bad weather happen, without breaking locked bookings. We
modeled our full 9-month, 7-person capstone in Microsoft Project starting strictly on January 1, 2027 under a custom Egypt
2027 6-day calendar, totaling 208 working days and $108,108 across Work, Material, and Cost resources. Our schedule uses
all four dependency types (FS, SS, FF, SF), a biweekly supervisor review meeting, and a Lecture 5 COCOMO II labor estimate of
$92,000 (23 person-months) that matches our MS Project work plan within 3.9%.”
2. Big Picture Flow ("How everything connects")
1. GP Scope
Smart Tourism App
LLM + PPO RL
7-Person Team
2. WBS & Gates
6 Phases + WBS 7
5 Milestones (0d)
18 Biweekly Mtgs
3. Calendar
Start: Jan 1, 2027
Sat-Thu, 9-5 (8h)
+12 Egypt Holidays
4. Cost & Res.
COCOMO II: $92k
7 Work + 2 Mat + 3 Cost
Total: $108,108
5. CPM Schedule
FS, SS, FF, SF Links
Critical Path: 208d
0 Overallocations
6. Deliverables
.mpp + Baseline 0
Styled Gantt & Callouts
PDF Report + Q&A
Jan 2, 2027 (First Workday) → Apr 22, 2027 (M3 Mid-Term Demo) → Sep 16, 2027 (M5 Final Defense Ready)
How the 6 Phases ﬂow in plain English: Phase 1 (20d): Scope, PRD & Charter → M1 (Jan 26). Phase 2 (14d): DB, API Contracts, UI
Mockups & 7-Metric RL Design → M2 (Feb 11). Phase 3 (58d): Build FastAPI, External APIs, LLM Prompts, Gymnasium Simulator +
Rule-Based Stub & React UI → M3 Mid-Term Demo (Apr 22). Phase 4 (72d): Tune/train real PPO RL model, add LLM safety veriﬁer,
deploy PPO & retire the old Rule Stub. Phase 5 (20d): Run 1,000-trip RL vs. baselines benchmark + Backend & Frontend QA → M4
(Aug 19). Phase 6 (24d): Cloud deploy, oﬄine-safe demo mode, thesis & rehearsals → M5 Defense Ready (Sep 16).
3. Project Cheat Sheet ("What each piece does & why")
SPM Component What It Actually Is (1 Simple Line) Why We Did It This Way
Custom Calendar
Egypt 2027 (6-Day)
Sat–Thu working, 9 AM–5 PM (8 hrs/day, 48 hrs/wk),
Friday oﬀ + 12 oﬃcial Egypt 2027 holiday blocks.
Required strictly by Section 2 of the PDF. Each of the
7 engineers gets a derived calendar inheriting from it
so MS Project never falls back to Mon–Fri.
WBS (1–6) + 5 Milestones Breaks the GP into 6 phases, 28 real tasks, and 5
zero-day checkpoints ( 0d  diamonds).
Follows Appendix 1 & 2. Milestones mark phase sign-
oﬀs (Charter, Architecture, Mid-Term Demo, Testing,
Final Defense) so work doesn't move forward
unchecked.
All 4 Dependencies
FS, SS, FF, SF
36 FS  (normal order), 6 SS  (start together), 3
FF  (ﬁnish together), 1 SF  (switchover).
Appendix 3 warns no project is 100% FS. SS  lets
Frontend/APIs run in parallel; FF  syncs reports/QA;
SF  keeps the old Rule Stub live until PPO starts
deploying.
3 Resource Types
12 Resources Total
Work (7 engineers paid $/hr), Material (7 laptops + 7
licenses per unit), Cost (ﬂat APIs/cloud/logistics).
Required by Section 3.5 & Appendix 4 using realistic
USD market rates (not $0 student labor) with zero
task-level overallocations.
Recurring Task
WBS 7 (18 Mtgs)
Biweekly Team & Supervisor Review
Meeting  — 1 hr every 2 weeks on Thursdays (Jan 14
→ Sep 9).
Required by Section 3.6 across the full timeline. Auto-
shifts to the previous workday if a Thursday is an
Egypt holiday.
COCOMO II Model
Lecture 5 (Object
Pts)
Counts Screens, Reports, and 3GL code modules →
weights → subtracts reuse → divides by PROD .
Way cleaner than guessing Lines of Code (LOC) early
on, directly covered in Lecture 5, and matches our
MS Project labor within +3.9%.
Gantt, Critical Path &
Timeline Views
Distinct Summary vs. Subtask bars, Resource Names
on the left, red Critical Path, Timeline Callouts, WBS
& Actual Cost columns.
Directly hits Sections 3.5, 3.7, and 3.8 of the grading
rubric (30% of total grade).

El Zatoona — CSE432s SPM Discussion Cheat Sheet | Page 2
Magic Numbers & Formulas Decoder ("Where did this number come from?")
Number / Constant Exact Origin (1-Line Explanation for the TA)
Jan 1  vs Jan 2, 2027 Start date is set to Jan 1, 2027 (mandatory PDF rule), but Jan 1 is a Friday (weekend oﬀ), so active work
starts Sat, Jan 2.
208 working days Exact length of the Critical Path ( TS = 0d ) from Jan 2 to Sep 16, 2027 (~9 months, matching our real 2-
semester GP cycle).
164 OP  (Object Points) 12 Screens  (4×1 + 4×2 + 4×3 = 24) + 6 Reports  (2×2 + 2×5 + 2×8 = 30) + 11 3GL Modules  (×10 =
110) = 164.
5% Reuse → 155.8 NOP NOP = 164 × (100 - 5) / 100 = 155.8 . Only 5% reuse because our Gymnasium env, state vector,
and scoped replanner are custom.
PROD = 7  (Low) From Lecture 5's COCOMO II table: Very Low=4, Low=7, Normal=13, High=25 . Senior undergrads
building RL for the ﬁrst time = 7 .
22.26 → 23 PM Effort = 155.8 / 7 = 22.26 PM . Course rule (Lectures 4 & 5): always round fractional person-
months UP → 23 PM.
$4,000 / PM 6-day week gives ~25 workdays/mo × 8 hrs/day = 200 hrs/PM . Blended junior/mid market rate $20/hr
× 200 = $4,000/PM .
$92,000  vs $95,608 COCOMO II = 23 × $4,000 = $92,000 . MS Project Work = $95,608  (+3.9%). The $3,608 extra is the
18 biweekly meetings ($2,520) + rehearsals.
$108,108  Total $95,608  Work (7 engineers, 4,638 hrs) + $10,500  Material (7 laptops $8,400 + 7 licenses $2,100) +
$2,000  Cost (APIs $600 + Cloud $900 + Logistics $500).
Actual Cost = $0.00 Baseline starts Jan 1, 2027 (in the future), so 0% of tasks are done yet. Planned cost is in the Cost  column
($108,108).
1,234 hrs  on AI/RL Highest load of the 7 seats because the Gymnasium simulator, PPO reward tuning, multi-seed training &
1,000-trip eval are the core thesis.
4. Rapid-Fire TA Discussion Q&A ("10 Questions They WILL Ask")
Q1. Why does your schedule start January 1, 2027 if your actual graduation project started in September 2026?
Section 2 of the course proposal strictly mandates January 1, 2027 as the Project Start Date with Egypt 2027 national holidays. To follow
the rubric 100% without losing
