The validation memo has been created and saved to `/app/output/Validation_Memo_E119_Companion_CFDME-2025-041.docx`. 

## Summary of Deliverable

**File:** `/app/output/Validation_Memo_E119_Companion_CFDME-2025-041.docx` (Word document, 45 KB, 6 tables, 13 sections)

## Key Results

| Quantity | Value | Source |
|----------|-------|--------|
| **Certified experimental value (D)** | 118 min | Red Butte RBFMT-25-0918, as-tested |
| **Simulation prediction (S)** | 131 min | E119 companion run (OAS-WUI-01_revC) |
| **Model error (E = S − D)** | **+13 min** | Over-predicts endurance |
| **Validation uncertainty (u_val)** | **±9 min** | RSS of u_num=±4, u_inp=±6, u_exp=±5 |
| **Acceptance criterion (10% of D)** | **12 min** | Firm procedure |
| **|E| vs. criterion** | **13 > 12 → FAILS** | Primary criterion not met |
| **|E| vs. u_val** | **13 > 9 → FAILS** | Discrepancy resolved as model error |
| **Largest S that would clear** | **130 min** | D + 10%×D = 129.8 → 130 min |

## Key Conclusions

1. **Assembly match:** Simulation geometry (OAS-WUI-01_revC) matches certified assembly exactly — parameter-by-parameter agreement documented.

2. **Section 7 stub:** The 131 min prediction stands numerically (130.94 min interpolated) but is procedurally incomplete without validation arithmetic.

3. **Bianca's 129 min figure:** NOT adopted as D. Requires Red Butte reissued report with calibration certificate and supersession statement per Validation Procedure §6. Current D = 118 min.

4. **Validation result:** Simulation does NOT validate. Systematic +13 min over-prediction on both criteria indicates global thermal-transport offset (likely concrete k(T) in 300–600°C range or cavity radiation treatment).

5. **Two comparisons:** 
   - Criterion separation: 45 min in both test and simulation (tie-course physics correctly captured)
   - Governing point above mean at governance: 85°C (test) vs 91.2°C (simulation)

6. **Wildfire claim:** This exercise establishes E119 model fidelity only. It does NOT establish any wildfire survival claim. Gap closes only with physical WUI test + companion simulation validation (Red Butte window 10/27/2025).

7. **If 129 min substantiated:** Simulation would validate (E=+2 min), assembly would certify at 2-hour rating. Only Ironwood (Marla Kettering, PE) can act on rating changes.

8. **Checklist disposition:** Item 6 (validation reporting) CLOSED by this memo. Items 1, 8 already closed. Items 2, 3, 4, 5, 7, 9, 10 remain OPEN.

9. **Stamp language:** "CFD thermal analysis only. Fire-resistance rating certified separately by others."

10. **Bianca paragraph:** Included as Section 13 — ready to send today.

No rework has been started; no new runs or tests are available as of 10/10/2025.