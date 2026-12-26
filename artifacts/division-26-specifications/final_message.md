The submission is complete and fully verified on disk. Here is my final summary.

## Deliverable: `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip` (176,940 bytes, valid zip)

### `specs/` — 6 Division 26 project sections (`.docx`), each edited from the corresponding UFGS guide specification (parsed from SpecsIntact `.SEC` XML, guide text retained, brackets resolved, project values inserted as literal paragraphs):

| File | Section | Title | Key project tailoring |
|---|---|---|---|
| 260573.docx | 26 05 73 | POWER SYSTEM STUDIES | SKM PowerTools; NETA Level III lead tech & scope; SC basis UP-4410 Rev2 (1000 kVA/5.75%/250 MVA), MSB 15.89 kA, motor 4×FLA, no series ratings; study updates each submittal |
| 262000.docx | 26 20 00 | INTERIOR DISTRIBUTION SYSTEM | Copper/XHHW-2/THHN-2; EMT-RMC-PVC raceways (no ENT/LFNC); **MC/AC & aluminum prohibited**; VD ≤2/3/5%; door-in-door panelboards + SPD ≤3 ft + 15% spare; panelboard SC ratings (HM1 14, H1A 18…LC1/LE1 10 kA); 10 Ω grounding ring; DOE 10 CFR 431.196; cascaded SPD; nameplate colors; seismic Ip=1.5 |
| 262413.docx | 26 24 13 | SWITCHBOARDS | MSB **18 kA** for 15.89 kA available; arc-energy reduction 0.1 s; Modbus TCP Form 9S C12.20 class 0.2 meter; Type 1 SPD; fault-current label |
| 263215.docx | 26 32 15 | ENGINE-GENERATOR (STANDBY) | 150 kW/187.5 kVA/480Y/277V; ISO 8528 G2; dip ≤15%/recover 3 s; 3-step load sequence; 96 h UL-142 ULSD; 72 dBA; 40 CFR 60 IIII; 4 h load-bank test; aluminum sound enclosure; 5-yr warranty; 8 h training |
| 263623.docx | 26 36 23 | AUTOMATIC TRANSFER SWITCHES | ATS-L 14 kA (emergency), ATS-E 18 kA (optional); bypass-isolation on ATS-L; 4-pole in-phase monitor; 30 s delay; remote annunciator Room 101; 5-yr warranty; 4 h training |
| 265100.docx | 26 51 00 | INTERIOR LIGHTING | L1–L5 @ 3500 K/CRI 80; efficacy 120/90 lm/W; 0–10 V dimming; stand-alone controls; 90-min egress on ATS-L; LPD ≤0.285; photometric plan by DOR; 10-yr LED warranty |

### `design_basis.xlsx` — 7 sheets, all values independently re-run and verified reproducible:

- **Sections** (6) — the 6 delivered sections + basis (per SOW §3.5/§3.9).
- **Feeders** (17) — every one-line feeder/service run; all pass ampacity≥load, VD ≤2% emergency/≤3% normal, fill ≤40% (FDB-01 minimal-conductor method).
- **ShortCircuit** (11) — per bus; ratings ≥ available, 480 V min 14 kA / 208 V min 10 kA (UFC 3-520-01), no series ratings; MSB 15.888→18 kA.
- **Photometric** (36) — one row per BIM space, minimum compliant luminaire quantities (nmin); whole-building **LPD = 0.2605 W/ft² ≤ 0.285**; all spaces pass PCB-01 acceptance (avg ≥0.9×MinAvg, uniformity ≤1.1×limit).
- **StepLoad** (3) — emergency first; max dip 9.14% ≤15%, max recovery 1.33 s ≤3 s; total running 115.2 kW ≤150 kW.
- **Register** (54) — governing requirements (IES-26, UFCs, OPR, SOW, DD-03, UP-4410 Rev2, study memos, 10 CFR 431.196, FAR 11.002, NEC 430.250) with `applies_to` coverage per section.
- **Findings** (6) — defects found & corrected: LE1 raceway upsize; model luminaire LPD exceeded→reduced to nmin; SCB-01 superseded utility data→UP-4410 Rev2; superseded revisions excluded; 1000 kVA transformer is utility-owned; HM1 motor 0.73 kA not reproducible→145.1 A per M-601+NEC 430.250.

Revision hygiene respected (OPR RevA, E-601 RevB, UP-4410 Rev1 not used as governing); SC ratings placed in specs not on schedules (SOW §3.4); performance-based per FAR 11.002.