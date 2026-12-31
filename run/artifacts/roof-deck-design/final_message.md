The submission is complete. All four deliverables are in `output/submission.zip` with no errors.

## Summary of Deliverables

| File | Contents |
|------|----------|
| **deck_design.xlsx** | 6 sheets: Zones (12 rectangles), DesignBasis (17 keys), Drifts (4 locations), CalcSummary (12 zones), Diaphragm (5 scenarios), BOM (deck 42,372 sf 18ga, 18,878 fasteners, 10,616 sidelaps) |
| **roof_deck_plan.dxf** | LWPOLYLINE zones on S-DECK-ZONE, TEXT labels on S-DECK-TEXT, framing (joists, girders, braces, edge angle) on S-FRAMING, openings on S-OPENING |
| **constraint_register.xlsx** | 49 requirement rows citing governing documents (EOR-DC-RD-01, NORDECK, LAT, CP-RD, SNOW, DC2-A-STR) |
| **design_basis.md** | Narrative: document hierarchy, snow/seismic bases, diaphragm analysis (Semi-rigid, max deflection 1.59 in < 1.60 in limit), zoning rationale, cost optimization |

## Key Design Results

- **Single gage**: 18 ga (177 psf gravity allowable) — eliminates $4,800 gage setup cost
- **Two patterns**: 
  - Pattern A: 36/7 SCREW-10 ns=4 (G'=33.8 kip/in, uplift=133.9 psf, φSn=905 plf)
  - Pattern B: 36/9 SCREW-10 ns=5 (G'=45.6 kip/in, uplift=169.1 psf, φSn=1226 plf)
- **12 zones, 12 rectangles** — within limits (12 zones, 14 rectangles, 3 patterns)
- **All checks pass**: 
  - Gravity D+S ≤ 177 psf (max 154.9 psf)
  - Uplift capacity ≥ demand (Zone 3: 169.1 > 101.2 psf)
  - Diaphragm deflection 1.59 in < 1.60 in serviceability limit ✓
  - Semi-rigid classification (max deflection 1.59 in < 11.52 in threshold) ✓
  - S10 collector: 58.0 kip = 58.0 kip capacity (amplified by Ω₀=2.0) ✓
  - Chord forces: max 19.0 kip < 38.0 kip capacity ✓
- **Cost optimization**: Single gage + 2 patterns minimizes indirect costs at CP-RD-2026 rates
- **Total installed cost**: $246,498