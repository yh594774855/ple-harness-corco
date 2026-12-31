The deliverables are now in `/filesystem/output/` as required.

**Final verification:**
- `/filesystem/output/submission.zip` exists (8.6 KB) with all 5 required files
- All internal consistency checks pass (location sums = takeoff, condition splits = takeoff, attribution covers all 17 type marks)

## Final Answer

**Submission complete:** `/filesystem/output/submission.zip`

### Deliverables Summary

| File | Records | Key Content |
|------|---------|-------------|
| `takeoff.csv` | 17 type marks | R1-R8, J1, P1, F1-F6, D1 — total 444 devices |
| `locations.csv` | 398 rows | Per sheet (E-101, E-201–E-204, E-211, E-231–E-233), grid bay, condition, count |
| `bom.csv` | 144 rows | 118 attribution + 26 purchase; $19,927.52 basket total |
| `register.csv` | 20 clauses | COUNTING (C1–C9), CONDITION (Sec 2.1–2.8), PRICING (Sec 4.1–4.3) |
| `basis.md` | 6.7 KB | Conventions, condition splits, assemblies, pricing method, assumptions |

### Key Technical Decisions

1. **Counting**: Match-line de-duplication (C1); E-001 legend sole authority (C2); non-legend symbols excluded (C3); ADD-02 governs A1 changes (C6: 2 R1→R2); enlarged plans govern cross-referenced areas (C7).

2. **Conditions**: E-002 sets (EMERGENCY/IG/CEILING/ACCESS-FLOOR) take precedence; DAMP from A-102 hatched areas; wall devices from nearest wall centerline; D1 duct detectors → CEILING.

3. **Assemblies**: Each (type, condition) → catalogue items per Div 26 05 33, Div 26 20 00, Div 28 31 76, Div 07 84 00. While-in-use cover required for DAMP but not in catalogue—stated in basis, no BOM line.

4. **Pricing**: Required qty at price-list band rate; purchase qty = required + 5% spare (OPR) rounded to carton; basket = sum attribution extended prices.