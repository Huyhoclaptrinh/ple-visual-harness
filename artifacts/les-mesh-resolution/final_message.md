Done. The note is saved and verified at **/filesystem/CFDME-2025-041_resolution_note_revA.docx** (40 KB, re-opens valid, 34 paragraphs + header table).

## What the note settles (all from existing file-server artifacts — no new run)

**1. Where the plume resolution index lands — for the result the report rests on**
The report rests on the fine grid (reporting grid, §6.3), background **dx = 0.5 m**. Plume length scale **D\* = 3.76 m** (recomputed 3.74 m; from Q̇ = 30.1 MW with standard reference atmosphere ρ∞=1.204, cp=1005, T∞=293.15 K, g=9.81). **D\*/dx = 3.76/0.5 = 7.5 — inside the firm band 5–10. Band met.**

**2. What resolution acceptance rests on / does it need a decision**
Acceptance rests on QA Verification Standard rev 3 §5: D\*/dx in band 5–10 (7.5 ✓) **and** Pope resolved-TKE ≥ 80% (84% ✓) — both met, the preferred outcome. The basis is fixed by the standard and the existing run, so **no decision from Marguerite is required to confirm adequacy**. The one embedded judgment — which "representative dx" to quote (0.5 m background vs ≈0.125 m refined-zone cells) — is taken conservatively (coarsest = in band); the refined-zone reading gives D\*/dx ≈ 30 (over-resolution, "wasteful," not insufficient), and Pope carries §5 either way. It's a one-line transparency disclosure, not a decision.

**3. Was the resolved-energy figure taken inside the region the index describes**
Yes. Pope resolved-TKE = 84% is measured on the plume axis at 0.75·D\* (≈2.8 m) above the source — inside the buoyancy-dominated plume (the region the index describes) and inside the plume refinement box (mesh-log z = 0–3.05 m), not on the domain periphery, per §5.2.

**4. Do the ambient values represent the site / what the site would do**
No — D\* uses standard reference atmosphere (20 °C, ρ=1.204), not the site's fire-season ambient (≈41 °C, 95th-pct from the site met record; 20 °C is not representative). But D\* depends on ρ∞·T∞, which is **constant at constant pressure** (ρ∞·T∞ = P/R), so substituting 41 °C leaves D\* unchanged (Δ = 0.0%). The only residual lever is pressure (site elevation ≈920 hPa, estimated — file carries no pressure record), which raises D\* ≈4% to ≈3.89 m → **D\*/dx ≈ 7.8, still in band**. The index is robust to the ambient basis; no decision needed.

**5. Can the item close — what settles it**
**Not on rev B.** §6 requires Q̇, D\*, dx, D\*/dx and the Pope fraction (with probe location + averaging window) in the **Verification body itself**; rev B puts them in Appendix C with only a pointer in §6.3, and the body carries the three-grid table (not acceptable as the LES verification basis per §6). **What settles it, no new run:** a rev C that moves the five values into §6 stated against §5 and relabels the three-grid table as a sensitivity-study appendix (no GCI). The resolution physics and figures on file already meet §5; the sole blocker is the §6 placement.