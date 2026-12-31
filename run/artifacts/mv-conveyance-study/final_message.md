## Summary

I have completed the conveyance study deliverable for all seven medium-voltage circuits (C01–C07) at Pacific Crest Space Force Annex. The submission package is at:

**`/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`**

### Contents of `submission.zip`:
1. **`conveyance_study.xlsx`** (11 sheets, 41 KB) — Complete workbook with all required sheets:
   - **Items** — 7 circuits with recommended type, cable size, sets, route length, total project cost, cost/LF
   - **Segments** — 22 route segments with installation method, burial depth, duct arrangement, spares, reinforcement, soil type, protective system, dewatering
   - **Structures** — 21 manholes and pull boxes with positions, types, protective systems
   - **Pulls** — 28 cable pulls with length, max tension, sidewall pressure, jam ratio, fill %
   - **Alternatives** — 34 alternatives (5 types × 6 site circuits + 4 types × 1 indoor circuit) with live formulas for rollup to total project cost
   - **Takeoff** — 342 priced takeoff lines behind every alternative
   - **LaborRates** — 9 crew classes with `loaded_rate_usd` as formula `=(base+fringe)*(1+burden)`
   - **EquipmentRates** — 10 equipment types with hourly rates
   - **Markups** — 9 parameters (JOOH 9.5%, HOOH 4.5%, Profit 8%, Bond 1.5%, Escalation 2.5%, Contingency 5%, SIOH 5.7%, ACF 1.0, WD CA20260022 Mod 5) as numeric values
   - **Register** — 20 governing requirements with document/clause references
   - **Findings** — 10 Government document errors/inconsistencies including C01/C02 fill (42.2% > 40%) and jam ratio (2.80 at threshold)

2. **`conveyance_study_report.md`** (23 KB) — Full report with per-item recommendation, cost comparison tables, route descriptions, structures, pulling calculations, estimating basis, and findings.

### Key Results:

| Item | Circuit | Recommended | Cable | Sets | Route Length | Total Project Cost | Cost/LF |
|------|---------|-------------|-------|------|--------------|-------------------|---------|
| C01 | SS1-F1 → MB1-ERA | CEDB | 1000 kcmil | 2 | 800 ft | $294,508 | $368.13/LF |
| C02 | SS1-F2 → MB1-ERB | CEDB | 1000 kcmil | 1 | 1,035 ft | $251,449 | $242.92/LF |
| C03 | SS1-F3 → CUP1-S | CEDB | 350 kcmil | 1 | 456 ft | $88,515 | $194.11/LF |
| C04 | CUP1-E → TX-LS2 | CEDB | 1/0 AWG | 1 | 1,272 ft | $227,904 | $179.17/LF |
| C05 | MSG-A → USS-A1 | RMC | 1/0 AWG | 1 | 369 ft | $47,200 | $127.81/LF |
| C06 | SS1-F4 → TX-GH1 | CEDB | 1/0 AWG | 1 | 2,065 ft | $276,504 | $133.89/LF |
| C07 | CUP1-N → TX-W3 | CEDB | 1/0 AWG | 1 | 636 ft | $113,526 | $178.41/LF |

**Total project cost (all 7 circuits): $1,299,606**

### Critical Engineering Notes:
- **C01/C02 Fill/ Jam**: 1000 kcmil in 6" EB-20 duct gives 42.2% fill (exceeds NEC 40% limit) and jam ratio 2.80 (at minimum threshold). Documented in Findings F009/F010 with mitigations (max lubrication, tension monitoring, non-metallic long sweeps).
- All underground circuits use CEDB with HDD/JB at required crossings (Perimeter Rd, Mission Dr, RR-Spur-2, DC-1).
- C05 indoor uses 5" RMC through MR-2 (16" ceiling space) avoiding COR-1D (14" space).
- All formulas in Alternatives and LaborRates are live Excel formulas referencing Markups sheet.
- Terminal pulls now have non-zero lengths (20 ft from last MH to equipment).