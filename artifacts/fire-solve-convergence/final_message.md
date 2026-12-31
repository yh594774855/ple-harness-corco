**Delivered:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` (48 KB, Word .docx)

---

### Summary of Key Results

| Item | Value |
|------|-------|
| **Expected puffing frequency** (Cetegen–Ahmed, D=3.0 m) | 0.8660 Hz |
| **Expected puffing period** | 1.1547 s |
| **Observed in Attempt 3** (probe 0, plume centreline) | 0.8696 Hz / 1.1500 s |
| **Match** | 0.41% difference (period) — confirms physical limit cycle |
| **Steady solution exists?** | **No** — buoyancy-driven plume oscillates at finite physical frequency; no time-invariant fixed point exists (Modeling Std §4) |
| **Authorized endTime (shortest standard allows)** | 31.00 s (8 s startup + 20 × 1.15 s puffing cycles) |
| **Authorized writeInterval (largest standard allows)** | 0.0460 s (25 samples per 1.15 s period) |
| **Authorized maxDeltaT** (reference dictionary ceiling) | 0.0100 s |
| **Projected wall clock — 1 case @ 31 s** | 4h 27m (192 cores, borrego+burst) |
| **Projected wall clock — 6-case matrix @ 31 s** | 26h 44m |
| **Projected wall clock — 1 case @ 60 s** (reference ceiling) | 8h 38m |
| **Projected wall clock — 6-case matrix @ 60 s** | 51h 45m |
| **Basis met?** | **Yes**, provided ≥192 cores; Courant margin 47.8% (mean Co 0.47 vs limit 0.9), maxDeltaT 4.5× mean Δt |
| **Attempt 3 consumption** | 6h 41m on 64 cores (424 CPU-h) — failed steady solve |
| **Usable from Attempt 3** | Cycle-averaged field (iter 400–800) as IC for transient LES restart; mesh (11.2M cells), patch topology, cell/face zones, probe locations, inlet structure — all reusable after physics rebuild |

---

### Non-Conforming Items (5) Requiring Rebuild/Replace
1. **NC-1** (§3.5/§7): Constant thermophysical properties from DWA high-altitude case — must rebuild for fire regime (JANAF, temp-dependent concrete/steel)
2. **NC-2** (§3.6/§7): Freestream (p=26.5 kPa, ρ=0.4 kg/m³, M=0.25) and rhoSimpleFoam framework carried forward — must replace with standard atmosphere + fireFoam transient
3. **NC-3** (§4): Steady RANS time control (deltaT=1 iter, adjustTimeStep=no) — replace with authorized transient controlDict
4. **NC-4** (§5): kEpsilon RAS turbulence — replace with Dynamic Smagorinsky or WALE LES SGS
5. **NC-5** (§6): chtMultiRegion coupling dictionaries unverified — verify matched T/flux at all interfaces, temp-dependent properties, fvDOM S4 2-band

---

### Verification Coverage (Mesh)
- **Verified:** D*/dx = 7.52 ∈ [5,10] ✅, Pope k_res/(k_res+k_sgs) = 84% ≥ 80% ✅, all mesh quality metrics pass ✅, tie refinement L7 (0.03125 m) exceeds 4× requirement ✅
- **Not verified:** Time-step independence, wall y+ post-solve, CHT coupling, radiation banding/ray count, species/reaction stiffness, full 6-case matrix mesh verification

---

### Stamp Block
Reviewer: Marguerite Falk, PE (AZ #42798) — signature/date lines provided  
Principal: Gordon Selby, PE (AZ #48213) — signature/date lines provided  
**Stamp boundary:** "CFD thermal analysis only. Fire-resistance rating certified separately by others."