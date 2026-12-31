The submission is complete. Here's a summary of what was delivered:

## Deliverables in `/filesystem/field_eng__constructability_4d__blind/output/submission.zip`

| File | Description |
|------|-------------|
| `construction_sequence.csv` | 294 activities (all issued activities), scheduled with dependencies, resource constraints (crane ≤10 hrs/day, gangs ≤8/day, yard stock, laydown ≤16), and stair-core egress limit (1/day). Programme finishes day 78 (deadline 250). |
| `stability_check.csv` | 42 zone-lifts, all with `temporary_bracing` lateral system, all verdicts `pass`. Demand = max(12 psf wind, 2% vertical), capacity from XB-1 cross-braces (4,000 lb each). |
| `occupancy_report.csv` | 42 zone-lifts with occupied/shored days matching the sequence, crane hours totals matching issued activity list (within 0.02 hrs), laydown units from zone work schedule. |
| `temporary_works.json` | 42 zone-lifts with shoring (SP-16 posts at 3.5–4.0 ft spacing), reshoring (RS-16 at 8 ft centers, installed at strike, removed at day 28), scaffold (SF-3/SF-5/SF-7 per duty class, 19" platform, 42" guardrails, ties at 4:1 height + 20/26 ft vertical + 30 ft horizontal, mudsized for ≤2000 psf), bracing (XB-1, capacity ≥ demand), crane (position/radius/capacity from chart, Option 3 power line clearance). |
| `constraint_register.csv` | 69 requirements from TWP-09 Rev C, CFR 1926.451, 1926.703, 1926.34, 1926.1408, 1926.250, scaffold catalogues, concrete mixes, with document, clause, value, unit, items bound. |
| `method_note.md` | 528 words covering governing documents, striking/reshoring method, zone constraints (bands A-D vs E-G, stair cores, power line), and applied margins. |

## Key Results
- **Programme duration**: 78 days (well within 250-day deadline)
- **Peak crane usage**: 9.93 hrs/day (limit 10)
- **Peak gangs**: 7 (limit 8)
- **All stability checks**: PASS
- **All 294 issued activities**: Scheduled with exact durations and `finish_day = start_day + duration_days`
- **Scaffold bearing pressure**: ≤2,000 psf for all zone-lifts (mudsills sized accordingly)
- **Scaffold height-to-base ratio**: Up to 17.36:1 (tied per 1926.451(c)(1))
- **Shoring posts**: SP-16 (not RS-16) with capacity ≥ design load × spacing²

## Assumptions
- Mudsill area sized per leg to meet 2,000 psf bearing limit (up to 4×4 ft practical max)
- Height-to-base ratio >4:1 permitted with ties at 4:1 height, 20 ft (narrow) / 26 ft (wide) vertical, 30 ft horizontal
- Reshoring required for all early strikes (7 days M40-PUMP, 4 days M50-HE), removed at 28 days
- Zone-lifts in same zone sequential L2→L3→L4; stair-core shoring staggered (max 1/day)
- Crane position selected for max capacity at working radius; demarcated radius respects 10 ft power line clearance (Option 3)