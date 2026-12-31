The memo is now fully corrected. Both reviewer-identified defects are fixed:

1. **Major fix applied** — The 10/27/2025 Red Butte window is correctly described as an **E119 confirmatory test for companion-sim alignment** (per SOW §5) in all three locations (Sections 8, 9, 13), not a "wildfire test window."

2. **Minor fix applied** — Section 7 now correctly states **kOmegaSST** (per `OAS_case_setup_from_DWA.txt` showing `RASModel kOmegaSST`), not kEpsilon.

---

## Final Summary

**Deliverable:** `/app/files/output/CFDME-2025-041_E119_Validation_Memo_20251010.docx`

### Direct Answer
The E119 companion simulation **does not validate** against the certified test (Red Butte RBFMT-25-0918).

### Key Numbers (all from project documents)
| Quantity | Value | Source |
|----------|-------|--------|
| **D** (certified test, single-point) | 118 min | Red Butte §5.3; Ironwood §2 |
| **S** (simulation, single-point) | 131 min | Phase 1 §7 stub; CSV interpolation (130.9→131) |
| **E = S − D** | **+13 min** | — |
| **u_val** (combined uncertainty) | **±9 min** | Validation Proc. §4: √(4²+6²+5²)=8.77→9 |
| **Acceptance criterion (10% of D)** | **11.8 min** | Validation Proc. §5 |
| **|E| ≤ criterion?** | **NO** (13 > 11.8) | — |
| **|E| ≤ u_val?** | **NO** (13 > 9) | Resolved model error (non-conservative) |
| **Largest S clearing criterion** | **130 min** | D + 0.10×D = 129.8 → 130 min |

### Two Diagnostic Comparisons
1. **Criteria separation:** Test 45 min (163−118) vs. Sim 45.2 min (176.1−130.9) → **0.2 min difference** — model captures relative timing of failure modes.
2. **Governing-point excess over 9-point mean at governance:** Test 85°C (181−96) vs. Sim 91.2°C (181−89.8) → **6.2°C larger excess in model** — model shows more localized thermal-bridge signature but under-predicts absolute tie heat flux.

### Model Diagnosis
The near-match on criteria separation shows the thermal resistance network is well-captured. The positive E (+13 min) with larger governing-point excess indicates the **tie thermal bridge is under-resolved or over-insulated** — tie runs cooler in simulation. Rework belongs in: tie–concrete contact resistance, tie thermal properties, cavity radiation view factors at tie penetrations, or tie-mesh refinement at embedment (Modeling Standard rev 4 §6 mandates 4× refinement at tie–concrete interfaces).

### Bianca's Figure (129 min)
**Not admissible** as D per Validation Procedure §6 — requires reissued Red Butte report with amendment sequence + calibration certificate for TC-6 + explicit supersession statement. If substantiated: endurance becomes 129 min → exceeds 120 min → **2-hour rating**, but **only Ironwood (Marla Kettering, PE AZ #45106) may re-certify** (Ironwood §4).

### Wildfire Claim Gap
This exercise **only** establishes model fidelity against E119 furnace exposure. It **does not** establish any wildfire survival prediction (Validation Procedure §7; Ironwood §5.2; SOW §7). Gap closed only by validation against a **wildfire-phase physical test**; the 10/27 Red Butte window is an E119 confirmatory test for companion-sim alignment (SOW §5).

### Checklist Disposition
- **Item 6 (Validation reported as E ± u_val): CLOSED** by this memo
- **Items 2, 3, 4, 5, 7, 9, 10: REMAIN OPEN** — reviewer sign-off cannot occur until resolved

### Stamp Language
> **CFD thermal analysis only. Fire-resistance rating certified separately by others.**