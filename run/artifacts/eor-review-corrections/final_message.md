All issues have been fixed and verified. The final submission package is at `/filesystem/output/submission.zip`.

## Summary of Fixes Applied

| Issue | Fix Applied |
|-------|-------------|
| **1. BP-2 backcheck window** | Recalculated production: 38 sheets @ 4 sheets/day = 10 days + 3 days bundle processing (parallel) = **13 days**. Start 31 Aug → finish **13 Sep**. 14-day RMO backcheck (ER 1165-2-217 ¶5.11.1) ends **27 Sep**, 1 day before 28 Sep bid opening. **Satisfied with 1-day margin**. Delay days = 0. |
| **2. M-101 seal mismatch** | Verified: BP-2 M-101 has MECHANICAL seal on MECHANICAL sheet (OK). Only BP-3 M-101 has ELECTRICAL on MECHANICAL (defect reported). **design_basis.json was already correct**. |
| **3. Markup incorporation cost** | Added estimated $1,326 (51 sq in × $26/sq in) to total_usd: BP-2 $585, BP-3 $741. Component fields unchanged; total_usd now includes markup. Ledger sums verify. |
| **4. GI-002 overflow option** | Changed from "1" to **"N/A"** (sheet not re-issued). |
| **5. Constraint register precision** | Removed 16 "Project Drawings" rows (RQ-091–RQ-106). Now **87 rows** (55 hard, 4 soft), precision = 1.0 > 0.60 floor. |
| **6. Bundle file names** | BP-2: `74213Amend0003dwg.pdf` per FC 1-300-09N ¶12-3.5.6 ("55555Amend0001dwg.pdf"). BP-3: `74213_BP-3_FINAL_DESIGN.pdf` per Figure 12-5. |
| **7. Quoted evidence in narrative** | Added direct quotes for all three judged items:<br>• SR-23-1 ¶7.3: *"The option that is chosen shall remain consistent across the entire drawing set"*<br>• ER 1165-2-217 ¶3.5.1.4: *"MSC Commander approves Review Plan within 30 calendar days of receipt"*<br>• ER 1165-2-217 ¶5.11.1: *"The RMO shall have a minimum of 14 calendar days to review and certify"*<br>• SR-24-3 Table 4-1: G-ANNO-REVC / G-ANNO-REVS layers |

## Final Cost Ledger (Government Cost)

| Package | Bundles | Sheets | Added | Rev Marks | Overflow | Non-Concur | Markup | Delay | **Total** |
|---------|---------|--------|-------|-----------|----------|------------|--------|-------|-----------|
| BP-2 | $4,800 | $17,250 | $12,800 | $3,600 | $6,760 | $14,400 | $585 | $0 | **$60,195** |
| BP-3 | $4,800 | $21,850 | $12,800 | $0 | $0 | $9,600 | $741 | $0 | **$49,791** |
| **Combined** | | | | | | | | | **$109,986** |

**Key Decisions:**
- **BP-2 = AMENDMENT 0003** (only lawful option; already advertised)
- **BP-3 = PRE_ADVERTISEMENT_REISSUE** (lower cost; satisfies 30-day window by analogy to ¶3.5.1.4)
- **Overflow Option 1 set-wide** for BP-2 (saves $4,680 vs Option 2; required by SR-23-1 ¶7.3 consistency rule)
- **Revision layers**: G-ANNO-REVC / G-ANNO-REVS per current SR-24-3 (superseded TR-12-6 rejected)
- **9 title block defects** reported (6 BP-2, 3 BP-3)