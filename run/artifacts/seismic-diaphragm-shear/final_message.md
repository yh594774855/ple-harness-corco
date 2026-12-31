The submission is now at `/filesystem/output/submission.zip` with all 5 deliverables.

## Final Answer

**Design completed and submitted.** Building B uses **Intermediate Precast Concrete Shear Walls** (R=4, Ω₀=2.5, Cd=4) as the seismic force-resisting system — the only system that satisfies all hard requirements within the $395,000 budget.

### Key Findings

| Item | Value | Source |
|------|-------|--------|
| **Seismic basis** | ASCE 7-22, Risk Cat III, Site Class D, SDS=0.44g, SD1=0.24g | SDC-02 Rev2, GEO-2026-071, USGS |
| **Base shear** | 393 kips (base), 395 kips (future), 197 kips (erection) | ASCE 7-22 12.8.1 |
| **Wall forces (envelope)** | S(X)=197.6, N(X)=291.9, W(Y)=197.7, E(Y)=238.4 kips | DAP-2 envelope of 3 idealizations × 12 cases |
| **Diaphragm shear** | 1,216 plf (E-W), 365 plf (N-S) | Envelope analysis |
| **w_px** | 2,195 plf (E-W), 659 plf (N-S) | ASCE 7-22 12.10.1 |
| **Max deflection** | 0.412 in (Cdδ/Ie = 1.32 in < 4.0 in limit) | ASCE 7-22 12.12.1 |
| **Max drift ratio** | 0.00123 (limit 0.020) | ASCE 7-22 Table 12.12-1 |
| **Deck zones** | 7 zones: P5 at high-shear edges, P4 at openings, P3 center | BDS-2026-DT Rev6 capacities |
| **Chords** | C1 (L4×4×3/8) continuous on perimeter & openings | ASCE 7-22 12.10.2.1 |
| **Collectors/Drag struts** | C2 (L6×4×1/2), Ω₀=2.0 (reduced) | ASCE 7-22 12.10.2.1/2.2 |
| **Joint connectors** | 108× JC2 (RPC-40) | RPC-CAT-2026 Rev3 |
| **Base anchors** | 81× BA1 (2-#8 dowel + sleeve) | RPC-CAT-2026 Rev3 |
| **Wall/Parapet anchors** | 210× WA1 at 4 ft o.c. | ASCE 7-22 12.11.2.1 |
| **Total installed cost** | **$394,770** (under $395,000 cap by $230) | PROC-114 Rev2 rates |

### Conflicts Resolved
1. **As-built vs. detailed:** Used ERL-2026-08/RFI-041 dimensions (D-3 widened to 15.5', D-4 shifted 1.5', L-2 widened to 16', EY-1 widened to 44')
2. **Risk Category:** OBD-CDDC-B Rev4 (Cat III) governs over A-101 Rev3 (Cat II) — later, more conservative
3. **Site Class:** GEO-2026-071 (Building B, Site Class D) governs over superseded GEO-2019-118

### Deliverables
`/filesystem/output/submission.zip` containing:
1. `design_record.json` — machine-readable design data
2. `diaphragm_plan.dxf` — E-W and N-S loading plans (layers: DIAPHRAGM_SHEAR, WALL_FORCE, CHORD, COLLECTOR, DECK_ZONE, GRID, TITLE)
3. `seismic_calculations.xlsx` — 6 sheets (WEIGHTS, BASE_SHEAR, DIAPHRAGM_FORCES, WALL_FORCES, PARAPET_ANCHORAGE, CHORD_FORCES)
4. `constraint_register.xlsx` — 30 governing requirements with document/clause/value
5. `design_basis.md` — full narrative with system selection, conflict resolution, governing checks, rejected alternatives, cost breakdown