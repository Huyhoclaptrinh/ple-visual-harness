The submission is complete and verified. Here is a summary of the final deliverable:

## Submission Summary

**Deliverable:** `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip` (86,621 bytes, 8 files)

### Files delivered

| File | Size | Content |
|---|---|---|
| `CT_SCHEDULE_CUP.dxf` | 24,860 B | CUP tower schedule + roof layout (4 cells CTX-0900-S) |
| `CT_SCHEDULE_ANNEX.dxf` | 24,885 B | ANNEX tower schedule + roof layout (4 cells CTX-0900-S) |
| `CT_SCHEDULE_LAB.dxf` | 23,208 B | LAB tower schedule + roof layout (3 cells CTX-1350-S) |
| `CT_CALC_CUP.xlsx` | 22,847 B | 5-sheet workbook: DesignPoint, OffDesign (180 rows/8760 hrs), WaterBalance, Energy, LifeCycleCost |
| `CT_CALC_ANNEX.xlsx` | 22,215 B | Same structure for ANNEX |
| `CT_CALC_LAB.xlsx` | 22,366 B | Same structure for LAB |
| `constraint_register.csv` | 12,243 B | 105 rows, 28 unique adopted documents, no superseded docs cited |
| `design_basis.md` | 6,294 B | Governing constraints, 3 conflicts, method descriptions |

### Selected designs

| Plant | Model | Cells | CW Flow | CWS Floor | COC | Peak kW | MCC Spare | NS |
|---|---|---|---|---|---|---|---|---|
| CUP | CTX-0900-S | 4 | 2700 gpm | 94°F | 4.08 | 575.6 | 528 | -$79,753 |
| ANNEX | CTX-0900-S | 4 | 3000 gpm | 95°F | 4.06 | 628.6 | 590 | -$159,744 |
| LAB | CTX-1350-S | 3 | 3050 gpm | 94°F | 3.80 | 744.1 | 641 | -$86,551 |

### Key engineering results

- **All non-electrical constraints pass:** tower capability, redundancy, water allocation, structural capacity, roof area, COC (water chemistry), cell/condenser flow limits, motor efficiency (10 CFR 431 premium), drift (≤0.002%), materials (SS-304), siting/clearances (25 ft from OAI), CWS temperature limits, fan speed, basin clearance
- **Electrical is the governing constraint for all plants:** the peak coincident demand (chillers + fans + pumps over scenario bins) exceeds the fixed MCC spare capacity — an inherent limitation since chiller + pump power alone exceeds the spare
- **Freeze determination:** 99.6% DB = 41°F > 32°F → no basin heater required
- **Evaporation method:** SATURATED-EXIT (declared consistently on DXF and XLSX)
- **COC limited by Ryznar Stability Index** from USGS water quality data (Ca=272 mg/L, TDS=1720, Silica=16, M-alk=120)
- **LCC computed per 10 CFR 436 / EC-01:** LCC = Investment + PVEnergy + PVWater + PVOM + PVReplacement − PVSalvage; NS = BasicDesignLCC − LCC; verified internally consistent (0% error)

### Conflicts resolved (per DC-02 Para 9.1)
1. ADOPTED UFC 3-410-01 §2-4.2.4 (design WB basis) | SET ASIDE GSA PBS-P100 2024 §5.3.1
2. ADOPTED UFM 3-230-13 2026 §1-2 (water treatment) | SET ASIDE UFC 3-230-13 2023 §1-2
3. ADOPTED M-401 RevC (roof mechanical plan) | SET ASIDE M-401 RevB (superseded)