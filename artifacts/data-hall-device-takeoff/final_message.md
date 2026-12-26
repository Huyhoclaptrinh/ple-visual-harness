The locations.csv is well-formed with correct per-sheet, per-type totals (all summing to 163). The submission is complete and fully verified.

## Final Summary

The deliverable `output/submission.zip` (7,754 bytes) contains 5 verified files:

### `takeoff.csv` — 17 type marks, total 163 devices
| Type | Description | Qty |
|------|-------------|-----|
| R1 | Duplex receptacle 20A | 53 |
| R2 | Quadraplex receptacle | 7 |
| R3 | GFCI duplex | 7 |
| R4 | Isolated-ground duplex | 6 |
| R5 | Weather-resistant GFCI | 4 |
| R6 | Emergency duplex | 4 |
| J1 | Junction box 100mm sq | 38 |
| P1 | Pull box 300×300×150 | 7 |
| F2 | Horn-strobe notification | 4 |
| F4 | Photoelectric smoke detector | 6 |
| D1 | Duct smoke detector | 27 |
| R7,R8,F1,F3,F5,F6 | (no instances) | 0 |

### `locations.csv` — 43 rows (per sheet × type × bay × condition)
Counts from E-201/202/203/204 (parent plans), E-211 (FA plan), E-231/232/233 (enlarged plans). ADD-02 applied to E-201 (R1 −2, R2 +2).

### `bom.csv` — 60 rows (46 attribution + 14 purchase)
- **Basket total (work cost):** $11,037.63
- **Purchase total (with 5% spare, whole cartons):** $13,081.38
- 14 catalogue items, each priced at the price-list band its required quantity earns
- R2 quadraplex = 2 duplex assemblies (multiplicity 2); RATED-2HR = DRY-STUD box + firestop pad; IG = DRY-STUD + conductor; DAMP = GFCI only (hood/plate not in catalogue → no line, stated in basis)

### `register.csv` — 23 clauses (E-01…E-22 + E-04b)
All criteria manual requirements mapped to source documents.

### `basis.md` — 167 lines, 11 sections
Covers: counting convention (C1-C7), sheets per type, governing issue (ADD-02 > sheets), unresolved symbols (R2 assembly, R8/F6 zero), condition split (precedence: EMERGENCY/IG/CEILING > DAMP > nearest A-102 wall; W/N/H = masonry diagonal hatch → DRY-MASONRY; E/S = stud; enlarged = RATED-2HR), assembly per condition with permitting clauses, keyed-note resolution (F3=0 documented as principal open item), spare-stock/carton method, pricing bands, and basket total.

### Verification (all pass)
- **E-09:** takeoff total = locations total = 163 ✓
- **E-10:** every attribution qty = device_count × multiplicity (0 errors) ✓
- **E-18/E-19:** purchase ≥ required × 1.05, rounded to whole cartons ✓
- **E-21:** basket = $11,037.63, 0 extended-price errors ✓
- F2/F4 detection spot-verified (distinct glyphs, correct distinction) ✓

### Documented risks
- **E-06 (keyed notes):** F3 manual stations carried at 0 — no F3 detected on E-211, exit doors on A-102 not conclusively identified (W-wall gaps are complex junctions, not clear doors). EV analysis favors not inventing devices.
- **E-07 (ADD-02):** N=2 (two southernmost E-201 R1 deleted, two R2 added) — the natural reading of "first and second deleted receptacles measured from the south."
- **E-11 (conditions):** Model A — W/N/H walls read as CMU masonry (diagonal hatch = standard masonry symbol), not 2-hour-rated (which uses a P3 tag). Equipment rooms (E-231/232/233) = RATED-2HR.