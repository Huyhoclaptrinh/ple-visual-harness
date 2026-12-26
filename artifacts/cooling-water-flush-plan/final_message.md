The submission is complete and verified. Here's the summary:

## Delivered Files (in `/output/submission.zip`, 15,251 bytes)

1. **flush_plan.csv** (8,824 bytes) — 48 rows (8 circuits × 6 stages). No HYDRO rows (all 8 circuits already hydrostatically tested per CX-02). All skid IDs from valid fleet {FS-1200-A, FS-600-A, FS-600-B}. C5→C4 cascade applied (water_source=CASCADE_FROM:C5). All velocities ≥3.28 ft/s (CS/galv) or ≥4.0 ft/s (SS/Cu), all Re≥10,000, all H_req≤H_avail. Turnover method: RETAIN_AND_TOP_UP.

2. **chemistry_plan.csv** (3,415 bytes) — 38 rows. Cleaner CL-100 (alkaline) for CS/SS circuits, CL-210 (citric) for Al/Galv circuits (C6, C8). PD-45 dispersant at 5 ppm on all. Passivation: MO-500 (50 ppm Mo) for molybdate programs, PS-330 (45 ppm SiO₂) for polysilicate programs, TA-90 (10 ppm TTA) for azole circuits (C4-C7). Maintenance doses on top-up volume dV.

3. **acceptance_matrix.csv** (14,411 bytes) — 125 rows across FLUSH, RINSE, PASSIVATION, DISCHARGE, and TURNOVER gates with thresholds from UFC 3-230-13 Tables 5-14/5-15, 5-7.3.2, SW-03 RevB, and Spec 23 25 16 Rev3.

4. **schedule.csv** (2,440 bytes) — 48 rows. Crew 1 (FS-600-A): C5→C7→C8. Crew 2 (FS-600-B/FS-1200-A): C6→C4→C2→C3→C1. Max finish 1043h (day 43.5).

5. **resources.json** (10,763 bytes) — Skid assignment, water profile (with SI-04 day 6 trucked water), discharge profile (sewer 339,945/540,000 gal), power check (all within limits), 6 chemical orders with lead days, cost breakdown totaling $317,825.03.

6. **constraint_register.csv** (8,778 bytes) — 69 rows citing real project documents (Spec 23 25 16 Rev3, UFC 3-230-13, SW-03 RevB, SW-04 RevB, VD-01/02/05/06/07, CX-01/02, SI-04/05, M-601/602/603, 29 CFR 1910.1200, 40 CFR 403). No superseded docs cited as authority.

7. **MOP.md** (12,214 bytes) — Execution narrative + design basis with governing constraints (all flush_head, margins 0.47–2.64%), document conflict resolutions, safety section (29 CFR 1910.1200), defects and judgement calls.

## Key Results
- **All milestones pass**: CHEM_CLEAN by h501 (≤528), PASSIVATE by h706 (≤1056), FINAL_FILL by h1043 (≤1128)
- **Sewer**: 339,945 gal ≤ 540,000 gal cap
- **Total cost**: $317,825.03 (skid $51,130 + crew $218,300 + water $4,095 + discharge $37,087 + chemical $7,213)
- **Governing constraint**: Flush head margin for all 8 circuits (tightest: C6 at 0.47%)
- **Cascades**: C5→C4 retained; C1→C7 and C3→C6 rejected (timing conflicts with TM-2 deadline)