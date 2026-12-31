The submission.zip has been created successfully. Here's a summary of the deliverable:

## Summary

**Output file:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (13.6 KB)

### Contents (7 files):

1. **flush_plan.csv** (54 rows) — Circuit×stage plan for 8 circuits (C1–C8) across stages: INITIAL_FLUSH, CHEM_CLEAN, DRAIN_RINSE, PASSIVATE, HOLD, FINAL_FILL. No HYDRO rows needed (all circuits passed per CX-02). Includes skid assignments, flow rates, head calculations, durations, water sources, cascade routes, discharge routes, protection, and turnover methods.

2. **chemistry_plan.csv** (42 rows) — Chemical doses per circuit/stage/product: cleaners (CL-100, CL-210, PD-45), passivation inhibitors (MO-500, PS-330), azole (TA-90), with target ppm, package counts, pH bands, 14-day hold, and source clauses.

3. **acceptance_matrix.csv** (128 rows) — Gates (INITIAL_FLUSH, CHEM_CLEAN, DRAIN_RINSE, PASSIVATE, HOLD, FINAL_FILL, TURNOVER) with parameters, methods, thresholds, and basis documents/clauses per spec requirements.

4. **schedule.csv** (54 rows) — Activity-level schedule with predecessors, start/finish hours (0–639 for completion, TM-4 at hour 1128), skid assignments, crew IDs, and water draw per activity.

5. **resources.json** — Skid assignments (FS-600-A, FS-600-B, FS-1200-A), water profile (metered + trucked daily), discharge profile (540k gal sewer cap, 25,765 gal hauled), power checks per location, chemical orders (lead times, order-by day), cost breakdown totaling **$69,907**.

6. **constraint_register.csv** (35 rows) — Applied requirements from project documents with document/clause, value, and items bound (no superseded documents cited).

7. **MOP.md** — Full Method of Procedure with design basis (circuit summary, governing constraints & margins table, chemical program selection, rinse displacement math, cascade logic, water/effluent accounting), execution narrative (hour-by-hour per circuit), safety section (NFPA 704, PPE, handling, emergency response, waste), and conflict resolutions.

### Key Results:
- **Skid assignments:** C1: FS-600-A+FS-600-B (60 kW); C2–C6,C8: FS-1200-A (75 kW, sequential); C7: FS-600-B (30 kW)
- **Min flush flows:** C1 720 gpm, C2 624 gpm, C3 720 gpm, C4 360 gpm, C5 476 gpm, C6 360 gpm, C7 180 gpm, C8 92 gpm
- **Rinse:** 7 displacements all circuits (η=0.45 for C4–C7, 0.62 others; target ≤330 µS/cm)
- **Cascade:** C8→C6 only
- **Water:** Total 650,273 gal (540,482 metered + 109,791 trucked), daily limits respected
- **Effluent:** 565,765 gal total (540,000 gal sewer + 25,765 gal hauled at $168/kgal)
- **Schedule:** All HOLD complete by hour 639 (before TM-3 at 1056); TM-4 at hour 1128
- **Cost:** $69,907 total (skid rental $14,760, crew $32,256, water $7,686, effluent $8,679, chemicals $6,526)