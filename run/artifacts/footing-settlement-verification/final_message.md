---

## Final Answer

**Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` — Verification memorandum for Package A Register Item 051, from Rahul Nimkar (Geotechnical Reviewer) to Adrian Vance (Project Engineer), copied to Rachel Marlbeck, dated 07/20/2026.

### Direct Determination
**Item 051 is NOT VERIFIED.** The register item shall remain OPEN. The Block C spread footing serviceability verification cannot be closed.

### Summary of Review
I reviewed all 56 project documents in `/tmp/corpus`, including the verification register, geotechnical investigation report (Kelbrook GIR Rev.2), consolidation test data (Vantree VMT-2025-0109-CON), EOR settlement calculation (CB-GEO-007), field settlement monitoring records (SM-BLKC-2026-Rev14), foundation drawings (S-101, S-201), specifications (Spec 31 20 00), design basis memorandum (CB-DBM-001 Rev.2), pile design (CB-GEO-004), basement mat design (CB-STR-011), boring logs, groundwater monitoring records, field observation reports, and project correspondence.

### Key Findings with Sources

| # | Finding | Source Document(s) | Quantitative Result |
|---|---------|-------------------|---------------------|
| 1 | **EOR calculation CB-GEO-007 omits consolidation settlement** — Sheet 4 explicitly states: "Not computed. Serviceability taken from the immediate settlement result on Sheet 3." | CB-GEO-007 Sheet 4; Kelbrook GIR Rev.2 §9.1 (requires explicit computation) | — |
| 2 | **Clay aquitard is essentially normally consolidated** — OCR = 1.03; applied stress Δσ = 900 psf exceeds σ′p = 1,900 psf by 850 psf → full virgin compression (Cc = 0.28). | Vantree VMT-2025-0109-CON (B-06 U3, B-08 U2); CB-GEO-007 Sheet 5; Kelbrook GIR Executive Summary | OCR = 1.03; σ′p = 1,900 psf; σ′₀ = 1,850 psf |
| 3 | **Ultimate consolidation settlement far exceeds 1.0 in tolerance** — Using 1D consolidation formula: 5.42 in at interior footings (Δσ = 900 psf), 2.7–3.8 in at corners. Even with S-201 Rev.4 footing elevation (El. 746.0 vs. CB-GEO-007's El. 740.5), settlement computes to 3.3–3.8 in (interior) — still 3.3–3.8× the 1.0 in limit. | CB-GEO-007 Sheets 2, 5; S-201 Rev.4 Detail 3; Vantree consolidation parameters | Sc_ultimate = 5.42 in (CB-GEO-007 Δσ); 3.3–3.8 in (S-201 elevation) |
| 4 | **Field monitoring shows accelerating settlement rate** — 15 rounds (12/12/2025–06/26/2026); MP-7 (interior) cumulative = 0.61 in. Rate increased from 0.0021 in/day to 0.0050 in/day; curve concave downward, not stabilized. | Settlement Monitoring SM-BLKC-2026-Rev14 Sheets 3–5; Monthly Progress Report No. 14 §5.5 | 0.61 in at 06/26/2026 (61% of tolerance) |
| 5 | **Time-rate analysis: consolidation far from complete** — Lab cᵥ predicts U ≈ 36% at 196 days (1.95 in expected), but observed U_obs ≈ 11% (0.61 in). Suggests in-situ cᵥ ~10× lower → consolidation timeline of years. | Terzaghi theory; H_dr = 9 ft; cᵥ = 0.041 ft²/day (lab); back-calculated cᵥ ≈ 0.0041 ft²/day | U_obs = 11% |
| 6 | **Differential settlement will exceed 0.5 in tolerance** — Ultimate differential ≈ 1.5–2.0 in over 24–26 ft spacing; current monitored differential = 0.30 in (60% of tolerance). | CB-GEO-007 differential check; SM-BLKC-2026-Rev14 | ΔS_max = 0.30 in observed; ΔS_ult ≈ 1.5–2.0 in |
| 7 | **Coordination discrepancy: CB-GEO-007 uses El. 740.5 vs. S-201 Rev.4 El. 746.0 for footing underside** — 5.5 ft difference; S-201 Rev.4 (05/29/2026) governs as issued-for-construction drawing. Does not change fundamental conclusion. | CB-GEO-007 Sheet 2; S-201 Rev.4 Detail 3/S-201 | Δσ reduction from 900 to ~400–500 psf |

### Actions Required Before Item 051 Can Be Closed

| # | Required Product | Responsible Party | Due |
|---|------------------|-------------------|-----|
| 1 | **EOR Consolidation Settlement Calculation** — Ultimate 1D consolidation per footing, time-rate curves, differential settlements, comparison to Spec 31 20 00 Art. 3.6 (1.0 in total, 0.5 in differential over 30 ft). | Gregory Nash, PE (Calloway Braddock, EOR) | 07/20/2026 or ASAP with schedule impact |
| 2 | **Mitigation Plan** (if tolerances confirmed exceeded) — Options: deep foundations to Stratum 3 (like Block B), ground improvement, structural accommodation, or preloading. Must be reviewed by Kelbrook and accepted by Thelbridge. | Gregory Nash, PE (EOR) | Following confirmation of exceedance |
| 3 | **Continued Settlement Monitoring** — 14-day intervals (or shorter if rate accelerates) until curve shows clear deceleration and projected ultimate within tolerance. Data to Thelbridge within 24 hrs. | Marcus Whitfield, Superintendent (Rowan Bay); survey by Dennis Halloran, PLS | Ongoing |
| 4 | **Hold-Point Decision for Level-3 Pour (07/22/2026)** — May proceed only with EOR interim written assessment that Level-3 loads do not materially worsen exceedance and monitoring through 07/20/2026 shows no sudden rate change. Fundamental exceedance remains unresolved for Project closeout. | Adrian Vance (Thelbridge) with EOR input | 07/20/2026 |

### Governing Codes & Standards
- **Spec 31 20 00 Rev.3, Article 3.6**: Total settlement ≤ 1.0 in; differential ≤ 0.5 in over 30 ft.
- **Kelbrook GIR Rev.2 (02/14/2025), Section 9.1**: Explicitly requires EOR to compute clay consolidation settlement.
- **Thelbridge Verification Register conventions**: NOT VERIFIED where governing analysis is incomplete or data indicate likely exceedance.

### Assumptions
- CB-GEO-007 Δσ = 900 psf at mid-clay (interior) is representative for governing footings.
- Double drainage (Stratum 1 sand above, Stratum 3 sand/gravel below) per Kelbrook GIR §4.3.
- Monitoring baseline (12/12/2025) established after footing construction but before most superstructure loads.
- S-201 Rev.4 (05/29/2026) governs footing elevation over earlier CB-GEO-007 (09/30/2025).

The memo follows the Thelbridge template structure exactly (Purpose, Documents Reviewed, Basis of Review, Findings, Conclusion and Recommendation) and is saved as a valid .docx file at the required path.