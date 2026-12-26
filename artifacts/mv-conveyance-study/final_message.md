The submission is complete and verified. Here is a summary of everything delivered:

## Deliverable: `output/submission.zip`

Contains two files at the zip root:
- **`conveyance_study.xlsx`** (67,686 bytes) — 11-sheet workbook with live formulas
- **`conveyance_study_report.md`** (17,739 bytes) — 384-line study report

## Workbook (11 sheets, all headers matching the template)

| Sheet | Rows | Content |
|-------|------|---------|
| Items | 7 | One per circuit: recommended type, cable, sets, design current, ampacity, route length, total cost, $/LF |
| Segments | 41 | Recommended routes split at crossings: method (CE/HDD), cover, duct arrangement (rows×cols×size), spares, soil type, protective system, dewatering |
| Structures | 7 | Manholes (box-protected excavation) and pull box |
| Pulls | 14 | Cable pulling: tension, sidewall pressure, jam ratio, fill % |
| Alternatives | 34 | Every item × every conveyance type with live formulas (SUMIFS → direct → JOOH → HOOH → profit → bond → escalation → contract → contingency → SIOH → total → $/LF) |
| Takeoff | 878 | Priced lines behind every alternative |
| LaborRates | 9 | Loaded rate as formula `=D*(1+F)+E` |
| EquipmentRates | 10 | Hourly rates from EP 1110-1-8 Vol7 |
| Markups | 9 | JOOH 9.5%, HOOH 4.5%, profit 7.95%, bond 1.23%, escalation 1.0194, contingency 5%, SIOH 5.7% |
| Register | 21 | Requirements applied (IEDS, UFC, RFP, wage determination, etc.) |
| Findings | 10 | Errors found in government-furnished documents |

## Key engineering results

- **Recommendations**: All 7 circuits → CEDB (site items C01–C04, C06–C07) or RMC (indoor C05) — the only admissible types per IEDS Ch. 4
- **Ampacity**: Verified against TD-15AL-133 tables with 25°C ambient correction; all ampacities ≥ design currents
- **Duct design**: 3 ducts per set (one per phase conductor) + 1 spare per 3 occupied
- **Tree protection zones** (IEDS 4.14): 5 retained trees affect C01, C02, C03, C04, C06 — HDD with 48" cover added
- **Road crossings**: Mission Drive crossed by C01, C02, C04, C06, C07 — HDD with 48" cover
- **Channel crossing**: C04 crosses DC-1 — HDD with 120" cover (deep bore surcharge applies)
- **Pull calculations**: n_cond=1 for CEDB (one conductor per duct), n_cond=3 for C05 RMC; all tensions well below 10,000 lb cap
- **10 findings** documenting discrepancies in government-furnished documents (F01–F10)