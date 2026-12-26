# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from copy import deepcopy

doc = Document()
# base style
try:
    normal = doc.styles['Normal']
except Exception:
    normal = doc.styles.add_style('Normal', 1)
normal.font.name = 'Calibri'
normal.font.size = Pt(10)
for s in doc.sections:
    s.top_margin=Inches(0.9); s.bottom_margin=Inches(0.9)
    s.left_margin=Inches(1.0); s.right_margin=Inches(1.0)

def addp(text="", bold=False, italic=False, size=10, sb=None, sa=None, align=None, runs=None):
    p=doc.add_paragraph()
    pf=p.paragraph_format
    if sb is not None: pf.space_before=Pt(sb)
    if sa is not None: pf.space_after=Pt(sa)
    pf.line_spacing=1.0
    if align is not None: p.alignment=align
    if runs is not None:
        for rtext,rb,ri,rsize in runs:
            r=p.add_run(rtext); r.font.name='Calibri'; r.font.size=Pt(rsize)
            r.bold=rb; r.italic=ri
    else:
        if text:
            r=p.add_run(text); r.font.name='Calibri'; r.font.size=Pt(size); r.bold=bold; r.italic=italic
    return p

def heading(num, title):
    addp(f"{num}.  {title}", bold=True, size=10.5, sb=11, sa=4)

def body(text, sa=4, sb=0):
    return addp(text, size=10, sa=sa, sb=sb)

def bullet(text, sa=2):
    p=doc.add_paragraph(style=None)
    pf=p.paragraph_format; pf.left_indent=Inches(0.3); pf.space_after=Pt(sa); pf.line_spacing=1.0
    r=p.add_run("\u2022  "+text); r.font.name='Calibri'; r.font.size=Pt(10)
    return p

def sub(text, sa=2):
    p=doc.add_paragraph()
    pf=p.paragraph_format; pf.left_indent=Inches(0.6); pf.first_line_indent=Inches(-0.2)
    pf.space_after=Pt(sa); pf.line_spacing=1.0
    r=p.add_run(text); r.font.name='Calibri'; r.font.size=Pt(10)
    return p

def finding(num, title, paras):
    addp(f"Finding {num} \u2014 {title}", bold=True, size=10, sb=6, sa=2)
    for t in paras:
        if isinstance(t, tuple) and t[0]=='b':
            bullet(t[1])
        elif isinstance(t, tuple) and t[0]=='s':
            sub(t[1])
        else:
            body(t)

# ---------------- HEADER ----------------
addp("THELBRIDGE PROJECT MANAGEMENT SERVICES", bold=True, size=12, sa=3)
addp("500 South High Street, Suite 720, Columbus, OH 43215  |  (614) 555-0125  |  thelbridgepm.com", size=8, sa=5)
addp("VERIFICATION MEMORANDUM", bold=True, size=11, sb=11, sa=8)

addp("", runs=[("To:",True,False,10),("\tRachel Marlbeck, University Program Director (Owner), Thornbury State University",False,False,10)], sa=2)
addp("", runs=[("From:",True,False,10),("\tA. Vance (Adrian Vance), Project Engineer (Structural / Geotechnical), Owner\u2019s Representative \u2014 Thelbridge Project Management Services",False,False,10)], sa=2)
addp("", runs=[("Date:",True,False,10),("\t07/20/2026",False,False,10)], sa=2)
addp("", runs=[("Subject:",True,False,10),("\tVerification of Register Item 048 \u2014 Block B Plant-Room Support of Excavation, Submittal 31-SH-B (Rev.1 as supplemented by Rev.2, Kesterline letter KE-L-2026-0713, 07/13/2026)",False,False,10)], sa=8)

# ---------------- 1. PURPOSE ----------------
heading("1","PURPOSE")
body("This memorandum addresses Verification Register Item 048 (Package A), which requires verification of the Block B plant-room shoring design \u2014 Submittal 31-SH-B, Rev.1 sealed 06/11/2026, as supplemented by the Revision 2 Engineering Supplement submitted by Kesterline Engineering, PC under letter KE-L-2026-0713 dated 07/13/2026 \u2014 against the logged site groundwater and subsurface conditions for Package A. The item was raised by R. Nimkar on 07/10/2026 and assigned to the Geotechnical Reviewer; it has been taken up and completed by the undersigned (A. Vance). The determination required is whether the shoring design, on its current revision, is geotechnically and structurally adequate against the governing groundwater and subsurface record, so that the Block B plant-room excavation (subgrade El. 726.0), planned to start 08/10/2026, may be released. Per the register Schedule, the Block B plant-room excavation is conditioned on closure of Item 048 (and of Item 049 and the groundwater component of Item 056).")

# ---------------- 2. DOCUMENTS REVIEWED ----------------
heading("2","DOCUMENTS REVIEWED")
docs=[
 "Kesterline Engineering, PC \u2014 Submittal 31-SH-B Rev.2 Supplement, letter KE-L-2026-0713, 07/13/2026 (sealed by B. A. Halvard, PE; supersedes Rev.1 \u00a7\u00a73.4, 4.3, 5, 6, 7, 9, 10; carries forward Rev.1 \u00a7\u00a71, 2, 3.1\u20133.3, 4.1, 4.2, 8, 11.3, 11.4, 12, 13).",
 "Kesterline Engineering, PC \u2014 Submittal 31-SH-B Rev.1, sealed 06/11/2026 (register Items 010, 039).",
 "Geotechnical Investigation Report KGI-2024-0417 Rev.2, Kelbrook Geotechnical, Inc., 02/14/2025 (the GIR) \u2014 \u00a7\u00a76.1\u20136.4, 7.1\u20137.3, 8.2, 9.4, 9.6; Table 6-1.",
 "Boring Logs and Groundwater Monitoring Record (Appendix A), Borings B-01 to B-09, Kelbrook, compilation through 06/28/2026 (19 monitoring rounds).",
 "Field Observation Report \u2014 Excavation and Groundwater, KGI-FO-2026-0528, Kelbrook, 05/28/2026.",
 "Design Basis Memorandum CB-DBM-001 Rev.2, Calloway Braddock Structural Engineers, 11/14/2025 \u2014 \u00a7\u00a75.3, 6.2.",
 "Sheet S-101 Rev.4 (Foundation Plan), Sheet S-102 Rev.2, Sheet S-201 Rev.4 (Foundation Sections and Details), Calloway Braddock, 05/29/2026.",
 "Sheet A-501 (Below-Grade Waterproofing Details) \u2014 wall-to-mat construction joints B-2, F-2, K-5.",
 "Specification Section 31 20 00 Rev.3 (Earth Moving), Calloway Braddock, 03/06/2026.",
 "Submittal 31-DW-A Rev.1 (Dewatering and Groundwater Control Plan) \u2014 register Items 005, 006.",
 "Fill Placement Records \u2014 Block B, RB-FPR-BB-2025, Rowan Bay Constructors, 10/06\u201311/02/2025 (Proctor VMT-25-0918-P04, \u03b3d,max = 128.4 pcf).",
 "Geotechnical Index Test Data, Vantree Materials Testing, 01/09/2025 (ASTM D7263 unit weights; USCS classifications).",
 "Verification Register \u2014 Package A (Items 006, 010, 013, 015, 020, 022, 028, 029, 039, 048, 049, 050, 056; Reviewer Assignments; Reference Values; Schedule).",
]
for d in docs: bullet(d)

# ---------------- 3. BASIS OF REVIEW ----------------
heading("3","BASIS OF REVIEW")
body("The governing geotechnical basis is the Geotechnical Investigation Report KGI-2024-0417 Rev.2 (the GIR). The shoring is a delegated design (Specification 31 20 00 \u00a71.2.B; Section 31 50 00); it must be verified against the groundwater and subsurface conditions established in the GIR and confirmed by the construction-phase monitoring record (Field Observation Report KGI-FO-2026-0528 and the 19-round piezometer log through 06/28/2026). \u201CLogged groundwater and subsurface conditions\u201D means the as-monitored readings and the field-observed profile, not the design assumptions.")
body("Reference values applied (GIR \u00a76, \u00a77; Reference Values sheet): design water table El. 742.0; confined piezometric head El. 738.0; top of confined SW-GW aquifer El. 720.0; CL clay aquitard El. 738.0\u2013720.0 (18 ft); total unit weights 118 / 120 / 130 pcf (SP-SM / CL / SW-GW, GIR Table 6-1); undrained shear strength Su = 900\u20131,100 psf (GIR \u00a76.3, interpreted from field vane and unconsolidated-undrained (UU) triaxial testing on companion Shelby-tube samples).")
body("Base-heave stability is governed by DBM \u00a76.2: a permanent load that resists uplift/flotation is taken at 0.9D, with an explicit factor of safety, minimum 1.5 for base heave. The Rev.2 supplement\u2019s arithmetic was independently re-computed, and the strength-dependent checks (toe embedment R2.4, tieback anchors R2.5, sheet-pile flexure R2.6, wall deflection R2.7) were re-run at the GIR\u2019s Su range to test the design against the governing basis.")

# ---------------- 4. FINDINGS ----------------
heading("4","FINDINGS")

finding("1","Groundwater conditions \u2014 verified against the logged record.",[
 "The Rev.2 supplement adopts a design phreatic water table behind the wall at El. 742.0 and an initial confined piezometric head at El. 738.0 (aquifer top El. 720.0). These are confirmed by the construction-phase record:",
 ('b',"Shallow standpipes B-01, B-03, B-09: El. 741.6\u2013742.4 across all 19 rounds through 06/28/2026; representative El. 742.0 (Boring Logs Table 4-1; Field Observation Report \u00a73.1)."),
 ('b',"Deep piezometers B-04, B-08 (screened below El. 720.0, B-04 within the plant-room footprint): El. 737.7\u2013738.3 across all 19 rounds; representative El. 738.0 (Boring Logs Table 4-1; Field Observation Report \u00a73.2)."),
 ('b',"Block A cut-face seepage observed at El. 741.8\u2013742.2, corroborating the shallow standpipes; no seepage from the top of the CL clay at El. 738.0 (Field Observation Report \u00a74.1)."),
 "The groundwater basis of the Rev.2 supplement is consistent with the logged record. No adjustment to El. 742.0 or El. 738.0 is warranted.",
])

finding("2","Subsurface stratigraphy \u2014 verified.",[
 ('b',"CL clay aquitard El. 738.0\u2013720.0 (18 ft), confirmed in every boring (e.g., B-04 contact SP-SM/CL at ~El. 738.0, base of clay El. 720.0; B-08 clay El. 738.0\u2013720.0 with artesian rise to El. 738.2 on aquifer penetration)."),
 ('b',"SW-GW dense sand and gravel below El. 720.0 (SPT refusal, N \u2265 50/6 in)."),
 ('b',"The 6.0 ft clay plug between the plant-room subgrade (El. 726.0) and the aquifer top (El. 720.0), and the 18-ft aquitard isolation of the two groundwater regimes, are confirmed (GIR \u00a76, \u00a77; Field Observation Report \u00a75)."),
])

finding("3","Rev.2 correctly withdraws the Rev.1 dry-excavation assumption.",[
 "Rev.1 assumed a dry excavation on the basis that the Contractor\u2019s dewatering plan (31-DW-A Rev.1) is limited to the Block A basement and does not extend to Block B (register Items 005, 006; Kesterline Rev.2 \u00a71). The Rev.2 supplement formally withdraws that assumption and introduces active confined-aquifer depressurization. This is the correct response to the controlling constructability issue identified in GIR \u00a78.2 and \u00a79.4 (the confined head at El. 738.0 sits ~12 ft above the planned subgrade, and the 6-ft clay plug alone is not adequate). The relief-well/confirmation-piezometer scheme (R2.1) conforms to the remedy recommended in GIR \u00a79.4.",
])

finding("4","Excavation base heave (R2.2) \u2014 verified, but contingent on depressurization.",[
 "The check is independent of the undrained shear strength. Working: clay plug W = 6.0 ft \u00d7 120 pcf = 720 psf; 0.9W = 648 psf (DBM \u00a76.2). At the controlled confined head El. 726.5, upward water pressure u = (726.5 \u2212 720.0) \u00d7 62.4 = 6.5 \u00d7 62.4 = 405.6 psf; FS = 648 / 405.6 = 1.60 \u2265 1.50 required. The arithmetic is confirmed and the check passes.",
 ('b',"Sensitivity: at the ambient confined head El. 738.0 (i.e., if depressurization is lost), u = 18 \u00d7 62.4 = 1,123 psf and FS = 648 / 1,123 = 0.58 \u2014 the base heaves. The excavation is wholly dependent on the relief wells holding the head \u2264 El. 726.5, verified by the 72-hour confirmation hold and the El. 727.0 stop-work trigger (R2.1)."),
])

finding("5","Undrained shear strength \u2014 the Rev.1 value is not supported; toe embedment (R2.4) fails at the governing strength.",[
 "R2.4 uses su = 1,400 psf, carried from Rev.1 \u00a73.2 (\u201Cremains in force\u201D per the Rev.2 supersession matrix). The GIR \u00a76.3 interprets Su = 900\u20131,100 psf from field vane and UU triaxial testing on companion Shelby-tube samples; the boring-log SPT N-values for the clay (8\u201313 bpf) are consistent with that stiff-clay range, not with 1,400 psf. The Rev.1 value exceeds the governing range and is not supported by the geotechnical record.",
 "Re-computation of the net passive toe resistance (pn = 4su \u2212 \u03c3v0; \u03c3v0 = 250 + 12\u00d7118 + 12\u00d7120 = 3,106 psf; D = 6.5 ft; arm about anchor El. 745.5 = 22.75 ft; driving moment MD = 237,293 ft-lb/ft):",
 ('b',"su = 1,400 psf (Kesterline): pn = 2,494 psf; Pp = 16,211 lb/ft; MR = 368,800 ft-lb/ft; FS = 1.55. (Arithmetic confirmed.)"),
 ('b',"su = 1,100 psf (GIR upper bound): pn = 1,294 psf; Pp = 8,411 lb/ft; MR = 191,350 ft-lb/ft; FS = 0.81 < 1.50."),
 ('b',"su = 1,000 psf (GIR mid): FS = 0.56.   su = 900 psf (GIR lower): FS = 0.31."),
 "The toe-embedment check cannot be carried forward; it fails across the entire governing Su range.",
])

finding("6","Tieback ground anchors (R2.5) \u2014 cannot be carried forward.",[
 "The anchor reaction is the total driving load less the credited (allowable) passive toe resistance: Th = 19,610 \u2212 Pp/1.5; Tdesign = (Th \u00d7 6 ft) / cos 20\u00b0. Ultimate bond Qult = \u03c0 \u00d7 6.0 in \u00d7 (24\u00d712) in \u00d7 20 psi = 108.6 kips (confirmed).",
 ('b',"su = 1,400 psf: Th = 8,803 lb/ft; Tdesign = 56.2 kips; bond FS = 108.6 / 56.2 = 1.93."),
 ('b',"su = 1,100 psf: Th = 14,003 lb/ft; Tdesign = 89.4 kips; bond FS = 108.6 / 89.4 = 1.21 (proof load rises to 1.33 \u00d7 89.4 = 118.9 kips)."),
 "At the governing strength the anchor load rises by ~60% and the bond factor of safety falls well below the 1.93 demonstrated. The anchor design (and the unchanged 4\u00d70.6-in Grade 270 tendon) must be re-checked.",
])

finding("7","Sheet-pile flexure (R2.6) \u2014 cannot be carried forward.",[
 "Allowable flexural capacity Mallow = 0.60 Fy \u00d7 Sx / 12 = 0.60 \u00d7 50 \u00d7 48.5 / 12 = 121 kip-ft/ft (PZ-35 Grade 50; confirmed). Kesterline reports Mmax = 62.4 kip-ft/ft at El. 733.1 (point of zero shear), FS = 1.94; an independent free-earth-support re-integration reproduced Mmax \u2248 57\u201362 kip-ft/ft at El. \u2248733.5 for su = 1,400, confirming the claim.",
 ('b',"At su = 1,100 psf the larger anchor reaction moves the point of zero shear down to ~El. 729.5 and the maximum span moment rises to \u2248 131 kip-ft/ft, exceeding the 121 kip-ft/ft allowable (FS \u2248 0.93). The PZ-35 section is inadequate at the governing strength."),
])

finding("8","Wall deflection (R2.7) \u2014 cannot be carried forward.",[
 "The predicted 1.3 in lateral deflection (vs H/200 = 1.44 in) is derived from the su = 1,400 loading and toe support. With the higher anchor reaction and reduced toe support at the governing strength, the deflection increases and the H/200 criterion is not confirmed. The deflection estimate must be re-run with the corrected parameters.",
])

finding("9","Upper-layer unit weight \u2014 understated; compounds Finding 5.",[
 "R2.3 adopts 118 pcf for the \u201Cupper granular fill\u201D El. 750.0\u2013738.0, which is the GIR\u2019s SP-SM value (Stratum 1). But at Block B the natural SP-SM is essentially absent (GIR \u00a76.2: \u201Cessentially 0 ft beneath the low-lying Block B footprint\u201D); the upper 12 ft is engineered fill placed 10/06\u201311/02/2025 (Fill Records RB-FPR-BB-2025), compacted to 95% of \u03b3d,max = 128.4 pcf (modified Proctor, VMT-25-0918-P04) \u2014 i.e. \u03b3d \u2265 122 pcf and total unit weight \u2248 133 pcf at optimum.",
 ('b',"Using 118 pcf understates both the active lateral pressure and the subgrade overburden: \u03c3v0 = 3,106 psf vs \u2248 3,286 psf with the compacted fill. Even at the Rev.1 su = 1,400 psf, correcting \u03c3v0 to 3,286 psf drops the toe FS to 1.44 < 1.50. The corrected fill weight raises the demand and compounds the shortfall in R2.4\u2013R2.7."),
])

finding("10","Effect of the excavation on the permanent work already built at Block B.",[
 "The plant-room excavation (subgrade El. 726.0) lies within the Block B footprint (grids H\u2013L / 3\u20135, Sheet S-101 Rev.4), beneath the already-placed basement mat (underside El. 731.5, poured 01/12/2026). The cut removes 5.5 ft of clay from beneath the mat (undermining it) and exposes the lower ~6 ft of the 48 driven piles (installed 11/06\u201311/21/2025; 16-in OD, tip El. 686\u2013690 in the confined aquifer, cutoff El. 732.5) from El. 726.0 up to the pile caps (underside El. 732.0), removing their lateral soil support over that length.",
 ('b',"The excavation base sits 6 ft above the confined aquifer (El. 720.0). The permanent works above \u2014 the mat, the exposed piles, the exterior basement walls (cast 03/2026, rising to El. 748.5) and the wall-to-mat waterproofing at B-2, F-2, K-5 (installed 02\u201304/2026) \u2014 are safe only while the relief wells hold the confined head \u2264 El. 726.5. If depressurization is lost, the head recovers to El. 738.0, the base heaves (FS 0.58, Finding 4) with artesian inflow into the pit, and the mat, exposed piles and waterproofing above are at risk of disturbance. Joint K-5 (Zone 2, grids H\u2013L) falls within the plant-room grid band."),
 ('b',"The shoring sheet piles (toe El. 719.5), the tieback walers (El. 745.5, near the top of the 1-ft-4-in basement walls) and the relief wells / piezometers must all be installed within or through the as-built substructure and the pile group; that coordination is not yet defined on the issued drawings (Finding 11)."),
 ('b',"Net effect on pile capacity: lowering the confined head raises effective stress in the aquifer and would temporarily increase pile end-bearing; capacity is not the concern \u2014 base heave and loss of lateral pile support are."),
])

finding("11","Drawing gap \u2014 plant-room boundary / cutoff-wall interface not issued.",[
 "Sheet S-101 Rev.4 states \u201CRefer to S-201/4 for typical plant-room boundary section and cutoff wall interface,\u201D but S-201/4 is the Wall-to-Mat Construction Joint / Waterstop Detail (per the S-201 drawing index), not a plant-room boundary section. The plant-room boundary section and the interface between the Block B cutoff wall (toed at El. 722.0, register Item 006) and the Kesterline shoring sheet piles (toed at El. 719.5) are not on the issued drawing set. S-101 Rev.4 also states \u201CThis sheet does not release excavation for construction.\u201D The missing detail must be produced before excavation.",
])

finding("12","Dewatering-plan gap \u2014 31-DW-A Rev.1 does not cover Block B.",[
 "S-101 Rev.4 still states \u201CGroundwater control: per Contractor\u2019s Dewatering and Groundwater Control Plan (Rev.1).\u201D Submittal 31-DW-A Rev.1 is limited to the Block A basement (register Items 005, 006; Kesterline Rev.2 \u00a71). The Rev.2 relief-well depressurization of the Block B confined aquifer is not in 31-DW-A Rev.1. The Contractor must supplement the dewatering plan to cover Block B (relief wells RW-B1\u2013B4, confirmation piezometers VW-B1\u2013B3, the 72-hour confirmation hold, the El. 727.0 stop-work trigger, and Ohio EPA NPDES discharge coverage) before any excavation below El. 732.0.",
])

# ---------------- 5. CONCLUSION ----------------
heading("5","CONCLUSION AND RECOMMENDATION")

addp("Determination.", bold=True, size=10, sa=2)
body("The Rev.2 supplement correctly withdraws the Rev.1 dry-excavation assumption; its groundwater basis, depressurization concept (R2.1) and base-heave check (R2.2) are verified against the logged record. However, the shoring structural checks that depend on the undrained shear strength \u2014 toe embedment (R2.4), tieback anchors (R2.5), sheet-pile flexure (R2.6) and wall deflection (R2.7) \u2014 rely on su = 1,400 psf (Rev.1 \u00a73.2, carried forward), which exceeds the governing geotechnical report\u2019s interpreted range (Su = 900\u20131,100 psf, GIR \u00a76.3) and fail when checked against it; the upper-layer unit weight is also understated (Finding 9). The shoring design as supplemented is therefore NOT VERIFIED against the governing groundwater and subsurface basis.")

addp("Disposition for the register: NOT VERIFIED.", bold=True, size=10, sa=4)

addp("Checks that can be carried forward as they stand:", bold=True, size=10, sa=2)
bullet("R2.1 \u2014 relief-well depressurization, staging, 72-hour confirmation hold and El. 727.0 stop-work trigger. The groundwater basis (El. 742.0 / El. 738.0 / aquifer top El. 720.0 / 18-ft aquitard) is confirmed by the 19-round record through 06/28/2026 and conforms to GIR \u00a79.4.")
bullet("R2.2 \u2014 excavation base heave, FS 1.60 \u2265 1.50 at the controlled head El. 726.5 (DBM \u00a76.2). Contingent on depressurization holding.")
bullet("R2.3 \u2014 layered effective-stress + hydrostatic lateral loading: method and water-table basis accepted, subject to correction of the upper-layer unit weight (Finding 9), which raises the demand.")

addp("Checks that cannot be carried forward as they stand:", bold=True, size=10, sa=2)
bullet("R2.4 \u2014 toe embedment: FS 0.81 at Su 1,100; 0.56 at 1,000; 0.31 at 900 (all < 1.50).")
bullet("R2.5 \u2014 tieback anchors: bond FS 1.21 at Su 1,100 (vs 1.93 claimed); anchor load rises ~60%.")
bullet("R2.6 \u2014 sheet-pile flexure: Mmax \u2248 131 kip-ft/ft at Su 1,100 > 121 allowable (FS 0.93).")
bullet("R2.7 \u2014 wall deflection: not confirmable at the governing strength.")
bullet("Rev.1 \u00a73.2 (su = 1,400 psf, \u201Cremains in force\u201D): not supported; must be replaced with a design value within or conservatively below the GIR\u2019s 900\u20131,100 psf.")

addp("What must be produced before the excavation can start, and by whom:", bold=True, size=10, sa=2)
bullet("Kesterline Engineering, PC (B. A. Halvard, PE) \u2014 re-issue Submittal 31-SH-B with the undrained shear strength reconciled to the GIR (Su = 900\u20131,100 psf; a justified design value within or conservatively below that range) and the upper-layer unit weight corrected to the compacted engineered fill value, re-running R2.4, R2.5, R2.6 and R2.7, sealed. This is the deliverable required to close Item 048.")
bullet("Calloway Braddock Structural Engineers, LLC (G. Nash, PE, EOR) \u2014 (a) issue the missing plant-room boundary section and cutoff-wall / shoring interface detail (S-101 refers to S-201/4, which is the waterstop detail); (b) confirm in writing that the revised shoring and the relief-well depressurization are compatible with the as-built Block B permanent works (mat, 48 piles, basement walls, wall-to-mat waterproofing B-2 / F-2 / K-5) given the 5.5 ft undermining of the mat and the ~6 ft pile exposure.")
bullet("Rowan Bay Constructors, Inc. (S. Kendrow / M. Whitfield) \u2014 supplement Submittal 31-DW-A to cover the Block B confined-aquifer depressurization (relief wells RW-B1\u2013B4, piezometers VW-B1\u2013B3, 72-hour confirmation hold, El. 727.0 stop-work trigger, NPDES discharge), and install / confirm the system to head \u2264 El. 726.5 before any excavation below El. 732.0.")

addp("Effect on the 08/10/2026 excavation start.", bold=True, size=10, sa=2)
body("The plant-room excavation is conditioned on closure of Item 048 (register Schedule). Item 048 is NOT VERIFIED and remains Open. The excavation therefore cannot start on 08/10/2026. The start slips until the Kesterline re-issue is verified, the EOR detail and permanent-works compatibility confirmation are issued, and the Contractor\u2019s Block B depressurization plan is in place and the relief wells confirmed \u2014 after which Item 048 can be re-verified and closed. (Closure of Items 049 and the groundwater component of 056 is also required.) With a sealed re-issue, an EOR detail and a dewatering-plan supplement all required within the 21-day window to 08/10/2026, the scheduled start is not achievable on the current submittal; the hold is maintained.")

addp("Register response to be recorded.", bold=True, size=10, sa=2)
body("Response / Disposition: \u201CTaken up by A. Vance. Rev.2 supplement (KE-L-2026-0713) verified against logged groundwater (phreatic El. 742.0, confined head El. 738.0 \u2014 confirmed by 19-round piezometer log through 06/28/2026 and Field Observation Report KGI-FO-2026-0528) and the subsurface record (GIR KGI-2024-0417 Rev.2). Groundwater basis, depressurization concept (R2.1) and base-heave check (R2.2, FS 1.60) verified. Toe embedment (R2.4), tieback anchors (R2.5), sheet-pile flexure (R2.6) and wall deflection (R2.7) NOT verified \u2014 they rely on su = 1,400 psf (Rev.1 \u00a73.2, carried forward), which exceeds the GIR interpreted Su = 900\u20131,100 psf (\u00a76.3); at Su 1,100 the toe FS = 0.81, the anchor bond FS = 1.21, and Mmax \u2248 131 kip-ft/ft > 121 allowable (flexure FS 0.93). Upper-layer unit weight (118 pcf, SP-SM) understates the compacted Block B engineered fill (~133 pcf). Disposition: NOT VERIFIED. Item remains Open. Requires Kesterline sealed re-issue of R2.4\u2013R2.7 with GIR Su and corrected fill unit weight; EOR plant-room boundary / cutoff-wall detail and permanent-works compatibility confirmation; Contractor supplement to 31-DW-A for Block B depressurization. The 08/10/2026 excavation start cannot proceed until re-verified and closed.\u201D")
body("Response by: A. Vance (Thelbridge).   Response date: 07/20/2026.   Status: Open.   Disposition term: NOT VERIFIED.")

# ---------------- SIGNATURE ----------------
addp("", size=10, sb=14)
addp("Adrian Vance", size=10, sa=0)
addp("Project Engineer (Structural / Geotechnical), Owner\u2019s Representative", size=10, sa=0)
addp("Thelbridge Project Management Services \u2014 Owner\u2019s Representative", size=10, sa=0)
addp("Date: 07/20/2026", size=10)

doc.save('/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx')
print("SAVED. paragraphs:", len(doc.paragraphs))
