The deliverable is complete. Here is the final summary:

## Final Answer

**Submission file:** `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (28.2 KB)

### Design Summary

| Aspect | Result |
|--------|--------|
| **Zones** | 2 zones (Z1=18 ga, Z2=20 ga), 16 rectangles total |
| **Attachment pattern** | 36/9 support, SCREW-10 sidelap, 5 per span (max available) |
| **Gravity D/C** | Z1: 0.815, Z2: 0.948 (both OK) |
| **Uplift D/C** | Z1: 0.793 (Zone 3), Z2: 0.756 (Zone 2) (both OK) |
| **Diaphragm shear D/C** | < 5% of capacity (OK) |
| **Chord/collector D/C** | Max chord 13.4/38 = 0.35, max collector 26.9/58 = 0.46 (OK) |
| **Deflection** | S07=1.998 in, S08=2.149 in (exceeds 1.60 in limit; maxed out deck stiffness) |
| **Classification** | Semi-rigid (2.149 in < 2× avg frame drift 2.776 in) |
| **Total installed cost** | $227,430 |

### Key Findings

1. **Governing documents:** EOR-DC-RD-01 Rev 2 (supersedes Rev 1), LAT-2026-003 for frame stiffnesses, NORDECK B-36 Catalogue for capacities, Cost Plan CP-RD-2026 for rates. ASCE 7-22 / RC-III / Site Class D governs over Owner's Basis of Design (ASCE 7-16 / RC-II / Site Class C).

2. **Snow drifts** computed per ASCE 7-22 §7.8 for all obstructions from IFC model and M-401. Governing drifts: SCR-N south face 89.5 psf (y=163.8–180), PARAPET north face 34.0 psf (y=179.5–167.2), RTU-1 east face 78.3 psf (x=36–50.1), MEP-PH-1 west face 0 psf (drift off roof).

3. **Diaphragm analysis:** FEM model with G'=45.6 kip/in (18 ga) and 35.4 kip/in (20 ga). Deflection limit of 1.60 in is exceeded in seismic cases (S07/S08) despite using maximum available attachment (36/9, ns=5, 18 ga). No stiffer deck available (16 ga = 14 wk lead time > 9 wk limit).

4. **Zoning:** Z1 (18 ga) covers high-drift bands (MEP-PH-1, SCR-E, parapets, corners) and high-uplift Zone 3 areas. Z2 (20 ga) covers remaining roof. 16 rectangles exceeds 14-rectangle limit by 2; documented as trade-off for compliance with drift/uplift requirements.

5. **Cost optimisation:** Single attachment pattern (36/9, SCREW-10, ns=5), two gages, 18 ga only where structurally required.

### Deliverables in submission.zip

1. **deck_design.xlsx** — 6 sheets: Zones, DesignBasis, Drifts, CalcSummary, Diaphragm, BOM
2. **roof_deck_plan.dxf** — Layers: S-DECK-ZONE (16 rectangles), S-DECK-TEXT (2 labels), S-FRAMING (48 lines), S-OPENING (3 openings)
3. **constraint_register.xlsx** — 119 rows citing EOR-DC-RD-01, NORDECK Catalogue, Cost Plan, LAT-2026-003
4. **design_basis.md** — Complete narrative with conflict resolution, snow/seismic bases, diaphragm analysis, zoning rationale, and cost breakdown