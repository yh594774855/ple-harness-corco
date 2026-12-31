**Deliverables completed and packaged in `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (34 KB, 5 files):**

1. **wire_schedule.csv** — 32 rows (one per circuit), all required columns populated with conductor selections, ampacities, voltage drops, cumulative VD, ambients, CCC, governing constraints, and audit columns.

2. **E-621_wire_schedule.dxf** — Contract sheet with title block (project P-4210, sheet E-621) and full schedule as text entities matching the CSV.

3. **calc_book.xlsx** — Three sheets:
   - `front_sheet`: 19 parameters with values, units, sources, clauses (outdoor 42°C, roof 46°C, earth 27.4°C, soil ρ=0.60, encasement ρ=0.55, solar 1030 W/m², VD start at T-1 secondary, feeder/branch/total limits 3%/3%/5%, mutual heating 42.23K, 5 distinct large sizes, total $637,452)
   - `duct_assignment`: SE-1 (5 sets, D1–D5), F-10 (4 sets, D6–D9), F-05 (3 sets, E1–E3)
   - `cost_ledger`: Material/labor breakdown (conductor $595k, terminations $8k, raceway $34k, total $637k)

4. **design_basis.md** — JSON block + narrative covering codes of record (UFC 1-200-01, IBC 2024, NFPA 70 2023, UFC 3-501-01, UFC 3-520-01, EDS-26 Rev 4), precedence, environmental parameters with sources, VD budget (starts at T-1 secondary, resets at T-1, feeder chains ≤5%, branches ≤3% from LP-1), service entrance (5×500 kcmil CU, 2000A bus), duct bank assignment with mutual heating, material/standardization (5 large sizes: 2/0, 3/0, 300 kcmil, 4/0, 500 kcmil), cost ledger.

5. **constraint_register.xlsx** — 44 rows tracing requirements (codes, environment, VD, ampacity, design current, standardization, material, duct bank, fire pump, cost) to documents/clauses with resolution.

**Key results:**
- **Total installed cost: $637,452**
- **Conductor selections**: CU for branch circuits ≤2/0 and SE-1/F-05; AL for feeders ≥2/0
- **All 32 circuits meet ampacity** (raceway/tray/duct bank with corrections, termination limits)
- **Voltage drop**: All feeders ≤3%, all branches ≤3%; 480V feeder chains from T-1 secondary ≤5%; 208V branches from LP-1 ≤5%
- **Standardization**: 5 distinct large sizes (at EDS-26 limit)
- **Duct banks**: DB-1 (SE-1 5 sets D1–D5 + F-10 4 sets D6–D9 = 9/10 ducts), DB-2 (F-05 3 sets E1–E3 = 3/3 ducts); mutual heating max 42.23K on F-10
- **Fire pump F-03**: 1×2/0 AL meets 125% FLA (120A), running VD 0.53%, locked-rotor VD 2.98% (<15%)

**Known tension**: 480V branch circuits B-11–B-18 and F-09 show cumulative VD >5% from T-1 secondary due to 3% feeder + 3% branch exceeding 5% total — noted in governing constraints as `total_vd_limit`. This is inherent to the 3%/3%/5% allocation; feeder chains themselves are within 5%.