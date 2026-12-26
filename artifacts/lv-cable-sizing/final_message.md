All deliverables are complete, verified, and consistent. The submission is finalized on disk.

## Final Summary

**Deliverable:** `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (36,995 bytes, 5 files)

### Five files delivered:

1. **`wire_schedule.csv`** — 32 rows (one per circuit in the connected-load schedule), 27 exact columns. Each circuit's conductor type, material, size, parallel sets, EGC, raceway/duct, design current, corrected ampacity, voltage-drop values, ambient/CCC, governing constraint, and OCPD are all computed from the project documents.

2. **`E-621_wire_schedule.dxf`** — Title block (Project P-4210, Sheet E-621) plus a pipe-delimited wire schedule with 32 circuit rows (27 fields each), abbreviations list, and basis notes. All circuit designations and conductor sizes agree with the CSV.

3. **`calc_book.xlsx`** — Three sheets: `front_sheet` (18 design parameters with sources/clauses), `duct_assignment` (11 rows mapping parallel sets to ducts), `cost_ledger` (conductor, terminations, raceway, volume discount, and Total = $154,802.98). Material + labor = amount on every row.

4. **`design_basis.md`** — JSON block (codes_of_record, environment, sources, voltage_drop, cost, duct_assignment, mutual_heating_rise_k) followed by engineering prose covering codes/precedence, environmental provenance, VD budget allocation, service-entrance sizing, duct-bank assignment, material/standardization decisions, and the cost ledger.

5. **`constraint_register.xlsx`** — 62 requirement rows (56 HARD, 6 SOFT) traced to 15 source documents, one requirement per row, with resolution notes.

### Key engineering results:
- **Installed cost: $154,802.98** — optimized via coordinate descent + greedy sweep (no further improvement found)
- **0 constraint violations** across all 32 circuits
- **5 distinct large conductor sizes** (≤5 required): 4/0, 300 kcmil, 350 kcmil, 500 kcmil, 600 kcmil
- **All EGC pass NEC Table 250.122** with 250.122(B) proportional upsize where phase conductors were increased for voltage drop
- **Voltage drop**: cumulative from T-1 secondary lugs (government ownership per WRPU letter), restart at transformer, feeders ≤3% cumulative, branches own ≤3% + total ≤5%, fire pump 15% LRA / 5% running
- **Duct banks**: DB-1 has 10 available ducts (D11/D12 reserved) — SE-1 (6×500 kcmil CU) in 6 ducts + F-10 (2×350 kcmil CU) in 2, no overlap; DB-2 has 3 available (E4 reserved) — F-05 (3×600 kcmil AL) in 3 ducts; mutual-heating rise 30.33 K drives SE-1 ampacity
- **6% volume discount** applied (39,228 ft conductor ≥ 38,000 ft threshold per vendor price list)