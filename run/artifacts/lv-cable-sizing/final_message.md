All five issues have been fixed and verified. The updated deliverables are in `/filesystem/output/submission.zip`.

### Summary of Fixes

| Issue | Fix Applied |
|-------|-------------|
| 1. `ampacity_basis` cited NEC 310.16 | Changed to: "Cascadia Wire XHHW-2 engineering data heat-balance method for raceway and cable tray; Neher-McGrath per EDS-26 Rev4 §5.3 for duct banks (NFPA 70 tables not basis of design)" |
| 2. `tray_sum_od_in` = 0 | Computed: 9.486 in (F-04/F-12: 500 kcmil ×3 cond ×2 = 5.094 in; F-08/F-13: 350 kcmil ×3 cond ×2 = 4.392 in) |
| 3. DXF SE-1 showed 5 ducts vs CSV 6 | Fixed DXF column width (16→24) and truncation (14→22 chars); both now show "D1,D2,D3,D4,D5,D6" |
| 4. Earth ambient source cited GEO report | Changed to: NOAA annual mean (24.4°C) + 3K per EDS-26 Rev4 §5.3.2 = 27.4°C |
| 5. F-03 missing fire pump VD rule | Added "Fire pump VD rule (EDS-26 §4.6.3 / NFPA 70 695.7)" to governing constraint |

### Verification Results
- **32 circuits** all pass ampacity, VD, standardization (4 large sizes ≤5), parallel conductor rules
- **Max cumulative VD**: 4.72% (≤5% limit)
- **SE-1 duct_ids**: 6 ducts in both CSV and DXF
- **Front sheet**: Correct ampacity_basis, tray_sum_od_in=9.486 in, earth_ambient source, total_usd=$222,943.39
- **Constraint register**: CR-012 (NOAA+EDS-26), CR-020 (Cascadia raceway), CR-024 (Cascadia tray) all corrected

**Final deliverable:** `/filesystem/output/submission.zip` (5 files, 39 KB)