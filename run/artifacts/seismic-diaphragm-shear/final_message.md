All defects have been fixed and verified. The final submission is ready.

**Fixed issues:**

1. ✅ **`design_record.json` — `as_built_piers` schema**: Changed from `x_start`/`x_end`/`height` to template's `start`/`length`/`kind` (e.g., `{'id': 'S1', 'start': 0.0, 'length': 18.0, 'kind': 'pier'}`)

2. ✅ **`design_record.json` — Extra top-level keys**: Removed `erection_bracing` and `conflicts_resolved`

3. ✅ **`design_basis.md` — South wall envelope max**: Corrected from 166.6 kips to **131.9 kips** (was incorrectly copying North wall max)

4. ✅ **`design_basis.md` — Diaphragm unit shear max**: Corrected narrative from 637 plf to **478 plf** (the governing DAP-2 envelope value used for deck design; 637 plf was theoretical rigid-diaphragm wall shear)

5. ✅ **`seismic_calculations.xlsx` — Column headers**: All 6 sheets now match template exactly:
   - WEIGHTS: `COMPONENT, BASIS, WEIGHT (kips)` (3 cols)
   - BASE_SHEAR: `PARAMETER, VALUE, SOURCE` (3 cols)
   - DIAPHRAGM_FORCES: `DIRECTION, w_px (kips), F_px/w_px, F_px (kips), span (ft), w_px (plf), NOTE` (7 cols)
   - WALL_FORCES: `CASE, DIR, S, N, W, E, A_x` (7 cols)
   - PARAPET_ANCHORAGE: `WALL, k_a, F_p (plf), PARAPET TRANSFER (plf), ANCHOR, SPACING (ft), DEMAND / ANCHOR (kips), CAPACITY (kips)` (8 cols)
   - CHORD_FORCES: `LINE, MEMBER, AXIAL DEMAND (kips), AMPLIFIED?, CAPACITY (kips)` (5 cols)

**Final deliverable:** `/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip` (38.8 KB) containing all 5 files with zero schema/template violations.