Done — all deliverables are now in `/filesystem/output/`, and the zip's five members are byte-identical to the loose copies in that folder.

**Files in `/filesystem/output/` (ls -la verified):**
- `submission.zip` (49,203 bytes; top-level files: `wire_schedule.csv`, `E-621_wire_schedule.dxf`, `calc_book.xlsx`, `design_basis.md`, `constraint_register.xlsx`; `unzip -t` OK)
- `wire_schedule.csv` (32 circuits, exact required 27-column header)
- `E-621_wire_schedule.dxf` (sheet E-621, project P-4210, TEXT/MTEXT schedule agreeing with CSV on designation and conductor size)
- `calc_book.xlsx` (sheets `front_sheet` / `duct_assignment` / `cost_ledger`; Total ledger row = $176,477.85; values, not formulas)
- `design_basis.md` (JSON codes-of-record/environment/voltage-drop/cost block + full narrative)
- `constraint_register.xlsx` (66 requirement rows, 59 HARD / 7 SOFT, one requirement per row)

**Key engineering results (unchanged):** Codes of record IBC 2024 + NEC 2023 adopted by UFC 1-200-01 (Change 4); EDS-26 Rev 4 governs over superseded Rev 2; most-restrictive rule. Ampacities per Cascadia 2026 (basis of design) with Neher-McGrath in DB-1/DB-2. Voltage drop counted from the T-1 secondary lugs (never restarted at K-13): feeder chains spend LP-1 2.874% / MCC-1 2.836% / DP-3 2.489% of the 5.0% total at the load; every branch ≤ 3.0%, worst end-to-end 4.97%. SE-1 sized on the 2,000 A MSB-1 bus → 6 sets Cu 500 kcmil in ducts D1,D4,D5,D8,D9,D10 (11 spare capacity in two ducts, D11/D12 RESERVED); F-10 → D3,D7; F-05 → E1,E2,E3; worst mutual-heating rise 28.64 K. Exactly four distinct phase sizes > #1 AWG. Installed cost $176,477.85 (material $125,020.90 + labour $51,456.95), matching the front sheet and the ledger Total exactly.

**Note on paths:** the original brief named `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`; per your instruction that deliverables belong under the working directory, they are now in `/filesystem/output/` (that zip still exists too, unchanged).