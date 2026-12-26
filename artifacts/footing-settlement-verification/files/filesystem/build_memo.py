import warnings; warnings.filterwarnings("ignore")
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

TPL = "/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v1.docx"
OUT = "/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx"

d = Document(TPL)
paras = d.paragraphs

BODY_FONT = "Calibri"
BODY_SIZE = 10.0

def set_label_value(p, value):
    # append a tab run + value run (not bold) to a label paragraph
    rt = p.add_run("\t")
    rt.bold = False; rt.font.size = Pt(BODY_SIZE); rt.font.name = BODY_FONT
    rv = p.add_run(value)
    rv.bold = False; rv.font.size = Pt(BODY_SIZE); rv.font.name = BODY_FONT

def replace_para_text(p, text, italic=False, bold=False, size=BODY_SIZE):
    # clear existing runs
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    run = p.add_run(text)
    run.bold = bold; run.italic = italic
    run.font.size = Pt(size); run.font.name = BODY_FONT

def insert_paragraph_after(ref_p, text, italic=False, bold=False, size=BODY_SIZE, font=BODY_FONT):
    new_p = OxmlElement("w:p")
    ref_p._p.addnext(new_p)
    para = Paragraph(new_p, ref_p._parent)
    if text:
        run = para.add_run(text)
        run.bold = bold; run.italic = italic
        run.font.size = Pt(size); run.font.name = font
    return para

# ---- Header block: To / From / cc / Date / Subject ----
# index 3 To, 4 From, 5 Date, 6 Subject
set_label_value(paras[3], "Adrian Vance — Project Engineer (Structural/Geotechnical), Owner's Representative, Thelbridge Project Management Services")
set_label_value(paras[4], "Rahul Nimkar — Geotechnical Reviewer, Thelbridge Project Management Services")
# insert cc line after From (paras[4])
cc_p = insert_paragraph_after(paras[4], "")
r1 = cc_p.add_run("cc:"); r1.bold=True; r1.font.size=Pt(BODY_SIZE); r1.font.name=BODY_FONT
rt = cc_p.add_run("\t"); rt.bold=False; rt.font.size=Pt(BODY_SIZE); rt.font.name=BODY_FONT
rv = cc_p.add_run("Rachel Marlbeck — University Program Director (Owner), Thornbury State University"); rv.bold=False; rv.font.size=Pt(BODY_SIZE); rv.font.name=BODY_FONT
# re-fetch paragraphs because insertion shifted indices
paras = d.paragraphs
# find Date and Subject by text
def find_idx(prefix):
    for i,p in enumerate(paras):
        if p.text.strip().startswith(prefix):
            return i
    return None
i_date = find_idx("Date:")
i_subj = find_idx("Subject:")
set_label_value(paras[i_date], "07/20/2026")
set_label_value(paras[i_subj], "Verification Register Item 051 — Block C Spread-Footing Long-Term Settlement over the CL Clay Aquitard (Stratum 2)")

# ---- Section bodies ----
# helper: replace the instruction paragraph that starts with a given heading's instruction text
def find_idx_exact(text):
    for i,p in enumerate(paras):
        if p.text.strip() == text:
            return i
    return None

i_purp_instr = find_idx_exact("State the verification register item this memorandum addresses and what is being determined.")
i_doc_instr  = find_idx_exact("List each document relied on by title and date.")
i_bas_instr  = find_idx_exact("Cite the governing requirements by number and state the basis of review applied.")
i_find_instr = find_idx_exact("Number each finding. Each finding cites the document and the sheet it rests on.") \
               or find_idx_exact("Number each finding. Each finding cites the document and the page or sheet it rests on.")
i_con_instr  = find_idx_exact("State the determination, the disposition recommended for the register item, and the action required.")

def fill_section(instr_idx, blocks):
    # blocks: list of (text, italic, bold)
    p0 = paras[instr_idx]
    first_text, first_it, first_bd = blocks[0]
    replace_para_text(p0, first_text, italic=first_it, bold=first_bd)
    prev = p0
    for (text, it, bd) in blocks[1:]:
        prev = insert_paragraph_after(prev, text, italic=it, bold=bd)

# ---- 1. PURPOSE ----
fill_section(i_purp_instr, [
 ("This memorandum disposes of Verification Register Item 051 (Package A), raised 07/10/2026 and due 07/20/2026 — two days ahead of the 07/22/2026 Level-3 concrete placement hold-point. Item 051 requires verification of the Block C spread-footing foundations for long-term settlement over the compressible CL clay (Stratum 2; Cc 0.28, e0 0.92, σ'p 1,900 psf; 18 ft layer) under a mid-layer stress increase Δσ = 900 psf, against the project serviceability tolerances of 1.0 in total and 0.5 in differential settlement, and correlation of the analysis with the 06/26/2026 settlement-monitoring reading of 0.61 in cumulative.", False, False),
 ("The determination made here is whether the Block C settlement analysis is complete, correctly reconciled against the project tolerances, and supported by the monitoring record; and, where it is not, what must be produced and by whom before the item can be closed.", False, False),
])

# ---- 2. DOCUMENTS REVIEWED ----
docs_blocks = [
 ("Thelbridge Verification Register — Package A: Item 051 (raised 07/10/2026) and Item 041 (06/27/2026); Register Schedule (anchor date 07/15/2026).", False, False),
 ("Geotechnical Investigation Report, KGI-2024-0417 Rev.2, Kelbrook Geotechnical, Inc., 02/14/2025 — Executive Summary; §5.2 and Table 5-1; §6.3; §7 (groundwater); §8.1 and Table 8-1; §9.1.", False, False),
 ("Laboratory Consolidation Test Report, ASTM D2435, VMT-2025-0109-CON, Vantree Materials Testing, LLC, 01/09/2025 (specimens B-06 U3 and B-08 U2; combined design-parameter summary).", False, False),
 ("Geotechnical Laboratory Index Test Data, VMT-2024-0917-PkgA-INDEX, Vantree Materials Testing, LLC, 01/09/2025.", False, False),
 ("Design Calculation CB-GEO-007, Rev.0, “Block C Spread Footing Settlement,” Calloway Braddock Structural Engineers, LLC, G. Nash, PE, 09/30/2025 — Cover; Sheet 2 (INPUT); Sheet 3 (Schmertmann); Sheet 4 (Consolidation); Sheet 5 (Input Parameters).", False, False),
 ("Settlement Monitoring Records — Block C Spread Footings, SM-BLKC-2026-Rev14, Rowan Bay Constructors, Inc. (Survey Crew 3; D. Halloran, PLS); 15 rounds from 12/12/2025, latest reading 06/26/2026.", False, False),
 ("Sheet S-101, Foundation Plan, Rev.4, Calloway Braddock Structural Engineers, LLC, 05/29/2026 (Block C spread-footing configuration).", False, False),
 ("Specification Section 31 20 00, Earth Moving, Rev.3 (subgrade preparation and structural-fill provisions bearing on shallow foundations).", False, False),
 ("Note: Register Item 002 (design water table El. 742.0, closed 05/23/2025) was also confirmed as the basis for the effective-stress profile used below.", True, False),
]
fill_section(i_doc_instr, docs_blocks)

# ---- 3. BASIS OF REVIEW ----
basis = [
 ("Governing geotechnical basis. KGI-2024-0417 Rev.2 (Executive Summary; §8.1; §9.1) expressly directs that, for Block C spread footings founded on the upper SP-SM sand, the Structural Engineer of Record “must explicitly compute consolidation settlement of the clay under the stress increase q at mid-depth of the clay caused by each governing footing, using the parameters in Table 5-1,” and “reconcile against the total-and-differential settlement tolerances specified in the project structural criteria,” with the note that the underlying CL clay “governs long-term settlement.” §8.1 supplies the governing one-dimensional consolidation equation and Table 8-1 (sensitivity). §9.1 adds that if computed settlement exceeds tolerance, footing sizes may be adjusted to reduce the stress increase, footings may be combined into a mat, or a deep-foundation alternative may be considered.", False, False),
 ("Consolidation parameters. Table 5-1 / VMT-2025-0109-CON — Cc = 0.28, Cr = 0.045, e0 = 0.92, σ'0 = 1,850 psf (mid-clay, El. 729.0), σ'p = 1,900 psf, OCR ≈ 1.03 (essentially normally consolidated), H = 18 ft (El. 738.0 to El. 720.0), double drainage (Hdr = 9 ft), cv ≈ 4.4 × 10⁻⁴ cm²/s (≈ 0.041 ft²/day). The laboratory summary states that any net stress increase exceeds σ'p and is therefore governed by the virgin compression index Cc, not the recompression index Cr.", False, False),
 ("Stress increase. Δσ = q = 900 psf at mid-clay, from CB-GEO-007 Sheet 2 (Boussinesq/Newmark superposition of the four governing adjacent footings), accepted for this verification.", False, False),
 ("Serviceability tolerances. 1.0 in total settlement, 0.5 in differential settlement, 1/500 angular distortion (CB-GEO-007 Cover; Owner’s Basis of Design Rev.1, 06/12/2025).", False, False),
 ("Design water table El. 742.0 (Register Item 002, closed 05/23/2025) is the basis for the in-situ effective stress σ'0.", False, False),
 ("The review verifies (a) that the EOR’s analysis computes the long-term (consolidation) settlement the GIR requires; (b) that the result is reconciled against the tolerances; and (c) that it is consistent with the monitoring record.", False, False),
]
fill_section(i_bas_instr, basis)

# ---- 4. FINDINGS ----
findings = [
 ("Finding 1 — The Block C settlement analysis does not compute the long-term consolidation settlement. CB-GEO-007 Sheet 4 (Consolidation) states “Not computed. Serviceability taken from the immediate settlement result on Sheet 3.” The calculation addresses only the immediate (elastic) settlement by the Schmertmann method (Sheet 3): maximum total 0.90 in (footing F-C6) and maximum differential 0.20 in, and concludes “Block C spread footing serviceability — SATISFACTORY.” The Schmertmann computation was run as short-term only (C2 = 1.0 at t = 0.1 yr). The one-dimensional consolidation of the underlying Stratum 2 CL clay — the mechanism Item 051 and the GIR identify as governing long-term settlement — is omitted entirely.", False, False),
 ("Finding 2 — The omission is contrary to the governing geotechnical basis of design. KGI-2024-0417 Rev.2 (Executive Summary; §8.1; §9.1) requires the EOR to explicitly compute the consolidation settlement of the clay under the mid-clay stress increase q and to reconcile it against the project tolerances; the laboratory report (VMT-2025-0109-CON) likewise states that any net stress increase is governed by the virgin compression index Cc. The EOR’s “SATISFACTORY” determination rests on the immediate component alone and does not discharge this requirement.", False, False),
 ("Finding 3 — Independent computation of the omitted consolidation component shows it far exceeds the tolerance. Using the project’s own parameters (Cc = 0.28, e0 = 0.92, σ'0 = 1,850 psf, H = 18 ft = 216 in) and the EOR’s own q = 900 psf at mid-clay, the one-dimensional consolidation settlement per the GIR §8.1 equation is:", False, False),
 ("    Sc = [ Cc · H / (1 + e0) ] · log10[ (σ'0 + q) / σ'0 ]", False, False),
 ("       = [ 0.28 × 216 in / 1.92 ] · log10[ (1,850 + 900) psf / 1,850 psf ]", False, False),
 ("       = 31.5 × log10(1.486) = 31.5 × 0.1722 ≈ 5.42 in.", False, False),
 ("The same equation reproduces the GIR Table 8-1 sensitivity values to the precision tabulated (q = 1,000 psf → 5.91 in, rounding to the table’s 5.9 in; q = 100 psf → 0.72 in, rounding to 0.7 in). Treating the small recompression band (σ'0 → σ'p) with Cr and the virgin band (σ'p → σ'0 + q) with Cc gives 5.12 in; either way the consolidation component is on the order of 5 in. The consolidation component alone exceeds the 1.0 in total-settlement tolerance by about 5.4×. Adding the immediate (Schmertmann) component of 0.90 in, the total long-term settlement is approximately 6.3 in (≈ 6.1 in by the split method) — about 6× the total tolerance. The differential consolidation between footings of differing load and size is not computed by the EOR and must be included in the revision; the EOR’s 0.20 in differential (immediate only) is therefore incomplete.", False, False),
 ("Finding 4 — The consolidation is slow and far from complete. With double drainage (Hdr = 9 ft) and cv ≈ 0.041 ft²/day, the time to 50% consolidation is about 1.1 years and to 90% about 4.6 years (t = Tv · Hdr² / cv). Substantial completion is on the order of years — well beyond the Package A construction schedule and beyond the 07/20/2026 verification date.", False, False),
 ("Finding 5 — The monitoring record is consistent with early, ongoing consolidation and does not discharge the long-term requirement. The 06/26/2026 reading (Item 041) is 0.61 in cumulative at MP-7 (interior footing F-C7, heaviest tributary load), with the block ranging from 0.31 in (MP-12, corner) to 0.61 in — a spread of 0.30 in and a maximum adjacent-column differential of about 0.23 in, already approaching half the 0.5 in differential tolerance. This reading is under partial load: per the monitoring log the structure had been erected to Level-3 framing, roof steel and the podium slab by 06/2026, with the Level-3 concrete placement (07/22/2026) still outstanding, so the design service loads assumed in CB-GEO-007 are not yet applied. The round-to-round rate has not stabilized and is increasing — MP-7 increments rose from about 0.030 in/round (first three rounds) to about 0.063 in/round (last three rounds), and the trend curve is concave-down with no deceleration through 06/26/2026. That behaviour is consistent with the early stage of a slow, large consolidation, not with a stabilising immediate-elastic response, and is an early indicator consistent with the predicted multi-year, multi-inch consolidation. The 0.61 in reading therefore correlates with, but does not confirm, the immediate-only prediction and does not establish that the tolerances will be met.", False, False),
 ("Finding 6 — The as-built condition and the upcoming Level-3 placement heighten the consequence. The Block C footings were cast in 12/2025 and the structure is partially erected (S-101 Rev.4; monitoring baseline 12/12/2025). The 07/22/2026 Level-3 concrete placement adds permanent dead load that increases the stress increase q and hence the consolidation demand on a footing system whose predicted long-term settlement already exceeds the tolerance by a wide margin.", False, False),
]
fill_section(i_find_instr, findings)

# ---- 5. CONCLUSION AND RECOMMENDATION ----
concl = [
 ("Determination. The Block C settlement analysis (CB-GEO-007 Rev.0) is incomplete and does not comply with the governing geotechnical basis of design (KGI-2024-0417 Rev.2 §8.1 and §9.1, and the Executive Summary). The long-term consolidation settlement of the Stratum 2 CL clay — the mechanism Item 051 requires to be verified — was not computed. When computed with the project’s own parameters and the EOR’s own stress increase, the consolidation component is on the order of 5 in and exceeds the 1.0 in total-settlement tolerance by about 5×; combined with the immediate component, the total long-term settlement is about 6 in — about 6× the tolerance. The EOR’s “SATISFACTORY” conclusion is not supported. The 06/26/2026 monitoring reading is consistent with early, ongoing, non-stabilising consolidation under partial load and does not discharge the long-term requirement.", False, False),
 ("Disposition. Verification Register Item 051 cannot be closed. The item remains Open.", False, False),
 ("Action required before the item can be closed:", False, True),
 ("1. The Structural Engineer of Record — Gregory Nash, PE, Calloway Braddock Structural Engineers, LLC — must issue a revised calculation (CB-GEO-007 Rev.1) that (a) computes the long-term one-dimensional consolidation settlement of the Stratum 2 CL clay under the mid-clay stress increase q for each governing footing and the differential between footings, using the consolidation parameters in GIR Table 5-1 / VMT-2025-0109-CON and the GIR §8.1 equation (or equivalent recompression/virgin split); (b) adds the consolidation component to the immediate (Schmertmann) component to obtain total long-term settlement and reconciles the total and differential against the project tolerances (1.0 in / 0.5 in / 1/500); (c) per GIR §9.1, if the computed settlement exceeds tolerance (which the parameters indicate it will), implements and documents a foundation/mitigation measure appropriate to the as-built condition — footing geometry or load reduction, combined mat, deep-foundation alternative, ground improvement/surcharge, or other — and re-verifies against the tolerances; and (d) reconciles the analysis with the settlement-monitoring record and confirms the monitoring program extends through the full consolidation period (years) with appropriate triggers.", False, False),
 ("2. The Geotechnical Engineer of Record — Kelbrook Geotechnical, Inc. (KGI-2024-0417) — should be engaged to confirm the settlement-analysis approach and parameters and to review the EOR’s proposed mitigation, given the predicted exceedance and the as-built footing condition.", False, False),
 ("3. The General Contractor — Rowan Bay Constructors, Inc. — must continue (and, per the revised analysis, extend) the Block C settlement monitoring at the established interval through and beyond the consolidation period, and continue reporting into Items 041/051; the current record (rate increasing, not stabilised) is to be carried forward.", False, False),
 ("Recommendation to the Project Engineer. Because the 07/22/2026 Level-3 concrete placement adds permanent dead load that increases the consolidation demand on a Block C footing system whose predicted long-term settlement already exceeds the tolerance, the revised settlement analysis and the EOR’s mitigation should be in hand before that additional load is placed. The written hold-point release for the 07/22/2026 placement is the Project Engineer’s decision; this memorandum supplies the geotechnical basis for it and recommends that Item 051 not be reported as closed in the pre-pour verification package.", False, False),
]
fill_section(i_con_instr, concl)

# ---- Signature block ----
paras = d.paragraphs
def find_idx_contains(sub):
    for i,p in enumerate(paras):
        if sub in p.text:
            return i
    return None
i_name = find_idx_contains("Name")
i_title = find_idx_contains("Title")
i_rep = find_idx_contains("Thelbridge Project Management Services - Owner")
i_sigdate = None
# last 'Date' paragraph is the signature date (the one near the end)
for i,p in enumerate(paras):
    if p.text.strip() == "Date":
        i_sigdate = i
replace_para_text(paras[i_name], "Rahul Nimkar", bold=True)
replace_para_text(paras[i_title], "Geotechnical Reviewer, Thelbridge Project Management Services")
replace_para_text(paras[i_rep], "Thelbridge Project Management Services — Owner’s Representative")
if i_sigdate is not None:
    replace_para_text(paras[i_sigdate], "07/20/2026")

d.save(OUT)
print("SAVED:", OUT)
