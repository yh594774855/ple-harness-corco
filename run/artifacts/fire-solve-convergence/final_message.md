The document has been generated successfully with all required sections. Let me provide the final comprehensive answer.

---

## Final Answer

**Disposition on Attempt 3 (CFDME-2025-041, third steady-solve attempt, dated 10/10/2025)**

### 1. Residual Plateau Analysis
- **Expected plume physics (Cetegen–Ahmed, Modeling Standard §4):**  
  Frequency *f* = 1.5 · *D*<sup>−1/2</sup> = 1.5 / √3.00 = **0.87 Hz**  
  Period *T* = 1/*f* = **1.15 s**

- **What Attempt 3 showed (log.solve_20251009_attempt3.txt, iter 400–800):**  
  Probe 0 (plume centreline @ 8 m AGL) oscillated at **~1.15 s period** with ~40 K peak-to-peak on *T* and ~2.4 m/s on *U<sub>z</sub>*. Residuals for *U* and *p* entered a periodic plateau matching this period.

- **Match:** **0.0 % difference** (both 1.15 s to two decimals). The plateau is physical plume puffing, not numerical noise.

### 2. Steady Solution Existence
**No steady solution exists.** Per Modeling Standard §4: "No time-invariant resolution. Because the plume oscillates at a finite, deterministic, physical frequency, no time-invariant flow field exists that any residual-tolerance schedule can converge to." Further steady attempts will not converge.

### 3. Delivered Setup Conformance
**12 non-conforming items** carried forward from the Dry Wash Aerospace case (CFDME-2024-018), violating Modeling Standard §7 (cross-regime physics rebuild required). Key violations:
1. Solver: `rhoSimpleFoam` (steady RANS) vs. required `fireFoam` transient LES
2. Inlet: aerospace freestream (ρ=0.4 kg/m³, *T*=223 K, *M*=0.25) vs. `atmBoundaryLayerInletVelocity`
3. Combustion: none vs. EDC
4. Radiation: off vs. fvDOM with participating media
5. Turbulence: *k*–ω SST RAS vs. LES SGS (Dynamic Smagorinsky/WALE)
6. CHT: single-region adiabatic walls vs. 5-region conjugate (outer leaf, cavity, inner leaf, ties)
7. Time control: steady pseudo-time vs. adaptive Courant-controlled transient

**Conforming:** Geometry (OAS-WUI-01_revC), mesh (11.2M cells, D*/dx=7.52 PASS, Pope 84% PASS), fire source (3.0 m, 30.1 MW).

### 4. Authorized Time-Control Block
Per Modeling Standard §4 (largest write interval, shortest end time allowed):
- **endTime = 23.00 s** (20 puffing periods × 1.15 s)
- **writeInterval = 0.0460 s** (25 samples/period = 1.15/25)
- **maxDeltaT = 0.0100 s**, **maxCo = 0.9**, **adjustTimeStep = yes**, **writeControl = adjustableRunTime**

**Comparison with Mulshi's controlDict (15 entries differ):** Every entry differs except `application` and `runTimeModifiable`. Mulshi used steady pseudo-time (`endTime=2000` iterations, `deltaT=1`, `adjustTimeStep=no`, `writeControl=timeStep`, `writeInterval=100`).

### 5. Mesh Verification
- **Covers:** D*/dx = 7.52 (PASS, band 5–10), Pope resolved-TKE = 84% (PASS, ≥80%), mesh quality (non-orthogonality 58.34 < 65, skewness 2.14 < 4), refinement hierarchy (L0–L7), cellZone topology (5 zones).
- **Does NOT cover:** Full CHT verification (study was fluid-only), wall *y*<sup>+</sup> for LES, fvDOM radiation verification, tie-concrete contact resistance, adaptive time-step characterization on production mesh, GCI (explicitly invalid for LES per QA Standard §4).

### 6. Inlet Settings (Carried Forward)
`atmBoundaryLayerInletVelocity` with *U*<sub>ref</sub> = 8.0 m/s, *Z*<sub>ref</sub> = 6.1 m, *z*<sub>0</sub> = 0.03 m, *d* = 0, flowDir = (cos 240°, sin 240°, 0), companion *k*/*ε* profiles — per Modeling Standard §3.2.

### 7. Critical New Findings (from additional documents)

**Geometry Revision Discrepancy:** Mesh generated on revC (09-Oct-2025 morning). Client transmitted revD same day at 16:12 MST adding 610 mm parapet (total height 3355 mm). Deliverable manifest states revC is geometry of record for ALL Phase 1 deliverables. Peer review item 7 OPEN. Production runs authorized herein use revC mesh; revD requires new mesh and resolution study.

**Change Orders Executed (10/09/2025):**
- CO-001: Marketing animation ($2,400)
- CO-002: Mesh-refinement pass for cases 240°/8 m/s and 270°/8 m/s ($6,750) — adds ~18% wall clock for those two cases

**Wind Direction Prevalence (site_met_avra_valley_2015-2024.csv):**  
- 270° = prevailing hot-hour sector (67/75 hot hours = 89%)  
- 240° = SOW design-basis only (1/75 hot hours = 1.3%)

**Validation Context — E119 vs. Wildfire:**  
- Companion sim (E119 furnace): 131 min single-point endurance  
- Red Butte test (revised): 129 min (TC-6 calibration correction)  
- Δ = 2 min (1.5%) — valid E119 validation per ASME V&V 20  
- **BUT** per Standards Digest §4: *"E119 endurance is a comparative assembly rating under standard fire exposure. It is not a prediction of wildfire survival time."* Client request to describe wildfire sim as "validated against certified test" is incorrect and must be rejected.

**DWA Validation Envelope (DWA_validation_memo.pdf §5–6):** Validated ONLY for high-altitude (0.4 kg/m³), non-reacting compressible aerodynamics. "Re-use across projects is a re-validation event, not a filing event." Mulshi's carry-forward violated this and Modeling Standard §7.

### 8. Cost Projection (Falk Basis, 09-Oct-2025 email)
- **Rate from run of record:** Fine grid study (fluid-only, dx=0.5 m): 5 h 45 min for 40 s → 0.14375 h<sub>wall</sub>/s<sub>sim</sub>
- **One authorized case (23.00 s):** **3 h 18 min** solver wall clock
- **Full 6-case matrix (with CO-002 refinement on 2 cases):** **21 h 02 min** solver wall clock
- **Reference controlDict (60 s, with CO-002):** **54 h 51 min** matrix

**Falk basis met?** Substantially — 3 conditions MET, 2 PARTIAL (rate from fluid-only proxy, not production CHT mesh; core count unspecified in study). Projection is a planning figure under stated linear-scaling assumption.

**Time step & Courant margin:** maxCo=0.9, maxDeltaT=0.0100 s, observed mean Co=0.47 → 48% margin; avg Δt ≈ 2–3 ms → ~7,700–11,500 steps for 23 s. Risk: CHT stiffness may reduce Δt.

**Attempt 3 consumption:** 6 h 41 min (424.3 CPU-h) for 800 steady iterations — **not comparable** to transient physical time.  
**Usable downstream:** mesh, inlet block, cycle-averaged field (iter 600–800) as LES initial condition, probe locations, log documentation.  
**Discard:** steady SIMPLE solver config, controlDict, physics models.

### 9. Deliverable
**Word technical note saved to:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`  
Includes reviewer/stamp block (Marguerite Falk PE #42798, Gordon Selby PE #48213) and stamp boundary language: *"CFD thermal analysis only. Fire-resistance rating certified separately by others. This disposition, the authorized transient configuration, and all resulting CFD thermal results are within the stamp boundary of Gordon Selby, PE (AZ #48213). Structural wind-load extraction (SOW §3.2) and ASTM E119 fire-endurance certification are outside this boundary."*