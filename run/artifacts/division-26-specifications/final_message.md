The deliverable is complete. Here is a summary of what was delivered:

## Deliverable Summary

**File:** `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip` (264 KB)

### Contents:

#### 1. `specs/` - Six Division 26 Specification Sections (DOCX)
Each section is tailored from the corresponding UFGS guide specification for Building 4410:

| Section | Title | Key Project-Specific Content |
|---------|-------|------------------------------|
| 26 05 73 | POWER SYSTEM STUDIES | Arc flash study per IEEE 1584/IEEE 1584.1, fault current study (utility 25.1 kA at 480V), coordination study for all buses MSB through LE1, arc flash labels per NFPA 70E/UFM 3-560-01 |
| 26 20 00 | INTERIOR DISTRIBUTION SYSTEM | Copper conductors only (IES-26), VD ≤3% feeders, conduit fill ≤40%, 6 feeders from utility to MSB (6×600 kcmil), 12 feeders total with IFC model route lengths, SPD Type 1 at MSB, Type 2 at LC1, seismic per UFC 3-310-04 |
| 26 24 13 | SWITCHBOARDS | MSB: 2000A bus, 1600A main, 35 kAIC (per calculated 24.5 kA available), LSIG electronic trips, digital metering, utility metering compartment per UP-4410 Rev 2 |
| 26 32 15 | ENGINE-GENERATOR SET | GEN-1: 150 kW/187.5 kVA standby diesel, EPA Tier 3, NFPA 110 Level 1 Type 10 Class 24, 500 gal sub-base tank, PMG excitation, X''d=0.12 pu, motor starting per GSB-01 (AHU-1 94.5 kVA LRA ≤30% dip) |
| 26 36 23 | AUTOMATIC TRANSFER SWITCHES | ATS-L: 100A 4-pole closed-transition (Art. 700), ATS-E: 260A 4-pole open-transition (Art. 702), time delays per GSB-01 sequence, load shed/add for optional standby loads |
| 26 51 00 | INTERIOR LIGHTING | 5 luminaire types (L1-L5), 28 spaces, LPD 0.33-0.75 W/ft² (≤0.82 target), illuminance meets OPR targets, dual-tech sensors in open offices, PIR in enclosed, photosensors in perimeter zones, emergency lighting 1 fc avg/0.1 fc min |

#### 2. `design_basis.xlsx` - Seven Sheets

| Sheet | Records | Key Data |
|-------|---------|----------|
| Sections | 6 | All 6 sections with basis from SOW/OPR/IES-26 |
| Feeders | 13 | Route lengths from IFC model (MSB 251.5 ft, HM1 195 ft, etc.), VD 0.02-1.76%, fill 16.9-33.4% |
| ShortCircuit | 12 | MSB 24.5 kA/35 kAIC, HM1 18.2/25, H1A 22.8/30, 208V panels 7-14 kA/14-22 kAIC |
| Photometric | 28 | All interior spaces with avg/min fc, uniformity, LPD (e.g., Open Office A: 27.2 fc avg, 0.40 W/ft²) |
| StepLoad | 7 | 7 steps per GSB-01: Life Safety (21 kVA), Critical (65 kVA), AHU-1 (94.5 kVA), AHU-2 (63 kVA), CHWPs, EFs, WHs |
| Register | 32 | Requirements traced to SOW, OPR, IES-26, DD-03, UP-4410, FDB-01, SCB-01, PCB-01, GSB-01, design reviews |
| Findings | 15 | Corrected LP1A feeder (400→2×250 kcmil), LE1 feeder (6→1/0), verified all other feeders, transformer upsize 750→1000 kVA |

### Key Assumptions:
- Feeder route lengths taken from IFC model (BLDG4410-E_RevC.ifc) per E-601 General Note 2
- Voltage drop calculated per FDB-01 method (75°C copper, PF=0.85, CDS-7 impedance data)
- Raceway fill calculated per raceway (each set in separate conduit) per NFPA 70 Ch.9
- Short-circuit available fault current at MSB reduced from utility 25.1 kA by feeder impedance
- Photometric calculations use lumen method with LLF=0.85, CU=0.50-0.60, reflectances from A-601
- Generator step-load sequence per GSB-01 with 30% max voltage dip on largest motor start
- MSB rated 35 kAIC per calculated fault current (Design Review Comment 101 non-concur)