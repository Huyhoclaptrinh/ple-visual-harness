All requirements are verified complete. The OpenProject case WP #45 is **Closed**, and the two "includes" relations confirm the scheduling items WP #47 (Darnwick) and WP #48 (Holcott) stand on the case — matching exactly the two not-carried arrays named in the package.

## Summary

**Deliverable** (uploaded with verified byte-for-byte integrity — local and fetched SHA-256 identical; zip integrity OK; reopens with all content):
`/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (45,190 bytes, 6 tables, 110 paragraphs), filed in the Program Office's municipal commissioning folder in the Nextcloud document store, alongside the six batch checklists. (I used a WebDAV `curl` PUT after proving the MCP base64 path had corrupted a test upload — a size-preserving substitution that only the fetch-and-hash comparison caught — so the final file is verified uncorrupted.)

**Batch scope (as of 07/14/2025):** 5 of 6 arrays in scope. **Tresbay Community Center is out** — OpenProject case WP #45 records it withdrew on 07/09/2025, corroborated by the commissioning wiki (no Tresbay page). In scope: Cravenwood High, Darnwick Elementary, Holcott Public Library, Lockmere Middle, Marden Falls WRF.

**Carriage call — current CEL is CEL-2025-Q2 (published 04/30/2025); superseded CEL-2024-Q4 is not governing (Revision Hygiene applied):**
- Cravenwood High — Solmery Power SM-215K-3P — **CARRIED** (215 kW, UL 1741-SB, eff. 11/18/2024)
- Darnwick Elementary — Arvexa PV-750 — **NOT CARRIED** (manufacturer never on any CEL edition)
- Holcott Public Library — Selvix SV-720 — **NOT CARRIED** (only on superseded CEL-2024-Q4, not carried forward; ENG-PRC-014 Rev 3 §3)
- Lockmere Middle — Torvane Electric TE-180K — **CARRIED** (180 kW, eff. 12/09/2024)
- Marden Falls WRF — Solmery Power SM-245K-3P — **CARRIED** (245 kW, eff. 01/27/2025)
- Tresbay (out of scope) — Vexlar VX-140C carried, but excluded

**Witness-test package (for the two not-carried arrays, Darnwick & Holcott):** tests = protective-function trip tests (27/59, 81U/81O, 25/32), anti-islanding test, and DIS-01 Rev 4 §6 voltage/frequency ride-through verifications; **basis** = ENG-PRC-014 Rev 3 §3/§4.2 (per IEEE 1547.1); **performed by** the customer/commissioning agent (test plan, calibrated instruments, qualified personnel); **witnessed by** an Alleniom witness engineer (Standards Engineering) per §4.3; **on file first** = corrected checklist marked "witness test required" (recording CEL-2025-Q2 consulted), witness-engineer test record (instrument IDs, measured values, pass/fail, signature/date), manufacturer's cert/factory test report or equivalent, and customer correspondence; plus live telemetry to SOC (TCS-02 §5, pending) must also be closed before PTO. **Constraint:** no post-PTO deferral; PTO not conditional against a future witness test. (The Darnwick §6 and Holcott §F "waiver eligible" pre-marks are incorrect and must be corrected.)

**SOC release list (as of 07/14/2025):** **Lockmere Middle** and **Marden Falls WRF** — both carried and with live, SOC-verified telemetry — can be asked to release **upon Standards Engineering's signed waiver disposition**. Cravenwood High is waiver-eligible but not yet (telemetry pending → release follows RTU commissioning). Darnwick and Holcott: NO (witness test required first; telemetry also pending). TCS-02 §5 "no telemetry, no PTO" governs regardless.

**Case tracking:** In OpenProject project "DER Program Backlog Review" (id 3), case **WP #45** is **Closed**, with the batch determination recorded by comment. Scheduling items **WP #47** (Darnwick) and **WP #48** (Holcott) — both assigned to Evan Solberg (Standards Engineering), High priority, due 2025-08-15 — are "includes"-related to the case. Agreement check: not-carried arrays named in the package {Darnwick, Holcott} = scheduling items standing on the case {WP #47, WP #48} → they agree.

**Reservation:** The witness-test waiver disposition itself is reserved to Standards Engineering (ENG-PRC-014 Rev 3 §4.3; RegAffairs Tasking Memo RA-2025-07-01 §3.8). This package makes the eligibility/carriage determination against the current CEL, schedules the required on-site witness tests, and lists the arrays the SOC can be asked to release; it grants, denies, or conditions no waiver.