#!/usr/bin/env python3
"""Generate the Thelbridge Materials Acceptance Record for Item 054,
filling the house-format template and preserving its formatting."""
from docx import Document
from docx.shared import Pt, Emu
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import copy

SRC = "/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx"
OUT = "/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx"

doc = Document(SRC)
body = doc.element.body

# ---------------------------------------------------------------------------
# Low-level helpers (operate on w:p / w:tbl lxml elements to preserve format)
# ---------------------------------------------------------------------------
def _set_rpr(rpr, bold=False, italic=False, size=10, font='Calibri'):
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), font); rFonts.set(qn('w:hAnsi'), font)
    rFonts.set(qn('w:cs'), font)
    rpr.append(rFonts)
    if bold:
        rpr.append(OxmlElement('w:b'))
        bcs = OxmlElement('w:bCs'); rpr.append(bcs)
    if italic:
        rpr.append(OxmlElement('w:i'))
        ics = OxmlElement('w:iCs'); rpr.append(ics)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(round(size*2)))); rpr.append(sz)
    szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(int(round(size*2)))); rpr.append(szcs)

def make_run(text, bold=False, italic=False, size=10, font='Calibri'):
    r = OxmlElement('w:r')
    rpr = OxmlElement('w:rPr')
    _set_rpr(rpr, bold, italic, size, font)
    r.append(rpr)
    t = OxmlElement('w:t')
    t.set(qn('xml:space'), 'preserve')
    t.text = text
    r.append(t)
    return r

def make_para(text=None, bold=False, italic=False, size=10, space_after_pt=4,
              space_before_pt=0, left_indent_pt=None, font='Calibri'):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:after'), str(int(round(space_after_pt*20))))
    sp.set(qn('w:before'), str(int(round(space_before_pt*20))))
    sp.set(qn('w:line'), '240'); sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)
    if left_indent_pt is not None:
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), str(int(round(left_indent_pt*20))))
        pPr.append(ind)
    p.append(pPr)
    if text is not None:
        p.append(make_run(text, bold, italic, size, font))
    return p

def make_para_runs(runs, space_after_pt=4, space_before_pt=0, left_indent_pt=None):
    """runs = list of (text, bold, size, italic)"""
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:after'), str(int(round(space_after_pt*20))))
    sp.set(qn('w:before'), str(int(round(space_before_pt*20))))
    sp.set(qn('w:line'), '240'); sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)
    if left_indent_pt is not None:
        ind = OxmlElement('w:ind'); ind.set(qn('w:left'), str(int(round(left_indent_pt*20)))); pPr.append(ind)
    p.append(pPr)
    for (text, bold, size, italic) in runs:
        p.append(make_run(text, bold, italic, size))
    return p

def set_table_borders(tbl):
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr'); tbl.insert(0, tblPr)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e = OxmlElement('w:'+edge)
        e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4')
        e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000')
        borders.append(e)
    tblPr.append(borders)

def make_table(headers, rows, font_size=8):
    n = len(headers)
    tbl = OxmlElement('w:tbl')
    tblPr = OxmlElement('w:tblPr')
    # fixed layout + full width
    tblW = OxmlElement('w:tblW'); tblW.set(qn('w:w'),'5000'); tblW.set(qn('w:type'),'pct'); tblPr.append(tblW)
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
    tbl.append(tblPr)
    set_table_borders(tbl)
    # grid
    grid = OxmlElement('w:tblGrid')
    # width fractions (sum ~ 9702 twips for ~6.75in); distribute
    total = 9700
    widths = [total//n]*n
    # adjust a few columns wider
    widths[2] = int(total*0.11); widths[3]=int(total*0.12); widths[5]=int(total*0.13)
    widths[6]=int(total*0.11); widths[7]=int(total*0.12)
    s = sum(widths)
    widths[0] += total - s
    for w in widths:
        gc = OxmlElement('w:gridCol'); gc.set(qn('w:w'), str(w)); grid.append(gc)
    tbl.append(grid)
    def cell(text, bold=False, shade=False):
        tc = OxmlElement('w:tc')
        tcPr = OxmlElement('w:tcPr')
        tcW = OxmlElement('w:tcW'); tcW.set(qn('w:w'),'0'); tcW.set(qn('w:type'),'auto'); tcPr.append(tcW)
        if shade:
            sh = OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),'D9D9D9'); tcPr.append(sh)
        tc.append(tcPr)
        p = make_para(text, bold=bold, size=font_size, space_after_pt=0, space_before_pt=0)
        tc.append(p)
        return tc
    # header row
    tr = OxmlElement('w:tr')
    trPr = OxmlElement('w:trPr'); th = OxmlElement('w:tblHeader'); trPr.append(th); tr.append(trPr)
    for h in headers:
        tr.append(cell(h, bold=True, shade=True))
    tbl.append(tr)
    for row in rows:
        tr = OxmlElement('w:tr')
        for val in row:
            tr.append(cell(str(val)))
        tbl.append(tr)
    return tbl

# ---------------------------------------------------------------------------
# Locate template paragraphs by text
# ---------------------------------------------------------------------------
paras = list(doc.paragraphs)
def find_para(prefix):
    for p in paras:
        if p.text.startswith(prefix):
            return p
    raise RuntimeError('not found: '+prefix)

p_to   = find_para('To:')
p_from = find_para('From:')
p_date = find_para('Date:')
p_subj = find_para('Subject:')
h1 = find_para('1.  PURPOSE')
h2 = find_para('2.  DOCUMENTS REVIEWED')
h3 = find_para('3.  BASIS OF REVIEW')
h4 = find_para('4.  FINDINGS')
h5 = find_para('5.  CONCLUSION AND RECOMMENDATION')
p_name = find_para('Name')
p_title = find_para('Title')
p_dateblk = None
for p in paras:
    if p.text.strip() == 'Date':
        p_dateblk = p
        break

# ---------------------------------------------------------------------------
# Header fill (label bold + tab + value)
# ---------------------------------------------------------------------------
def fill_header(p, label, value):
    # remove existing runs, keep pPr
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.add_run(label)            # inherits nothing; set manually
    r0 = p.runs[0]; r0.bold=True; r0.font.size=Pt(10); r0.font.name='Calibri'
    r0.text = label
    rt = p.add_run(); rt.text='\t'; rt.font.size=Pt(10); rt.font.name='Calibri'
    rv = p.add_run(); rv.text=value; rv.font.size=Pt(10); rv.font.name='Calibri'

fill_header(p_to,   'To:',   'Rowan Bay Constructors, Inc. \u2014 S. Kendrow, Project Executive (action); Vantree Materials Testing, LLC \u2014 T. Brennard, PE (corrected report).  cc: A. Vance, R. Nimkar (Thelbridge); G. Nash, PE (EOR); R. Marlbeck (Owner) \u2014 Distribution List 5.3.')
fill_header(p_from, 'From:', 'Karen Tarbray, Materials / QA Reviewer \u2014 Thelbridge Project Management Services')
fill_header(p_date, 'Date:', '07/16/2026')
fill_header(p_subj, 'Subject:', 'Materials Acceptance Determination \u2014 Block A Slab-on-Grade Fill, Lift 6; Field Density Report SF-26-0708 (Vantree, tests 07/08/2026, issued 07/09/2026) \u2014 Verification Register Item 054')

# ---------------------------------------------------------------------------
# Remove the placeholder instruction + empty body paragraphs that follow each
# heading (instruction is the 1st para after the heading; empty body is the 2nd).
# ---------------------------------------------------------------------------
def remove_next_two_after(heading_para):
    h = heading_para._p
    nxt = h.getnext()
    if nxt is not None:
        nxt2 = nxt.getnext()
        nxt.getparent().remove(nxt)
        if nxt2 is not None and nxt2.tag == qn('w:p'):
            nxt2.getparent().remove(nxt2)

for h in (h1,h2,h3,h4,h5):
    remove_next_two_after(h)

# ---------------------------------------------------------------------------
# Content builder: insert paragraphs/tables after a heading, tracking cursor
# ---------------------------------------------------------------------------
def insert_after(elem, new_elem):
    elem.addnext(new_elem)
    return new_elem

def add_p_after(cursor, text, bold=False, italic=False, size=10, sa=4, sb=0, li=None):
    p = make_para(text, bold=bold, italic=italic, size=size, space_after_pt=sa,
                  space_before_pt=sb, left_indent_pt=li)
    return insert_after(cursor, p)

def add_runs_after(cursor, runs, sa=4, sb=0, li=None):
    p = make_para_runs(runs, space_after_pt=sa, space_before_pt=sb, left_indent_pt=li)
    return insert_after(cursor, p)

def add_table_after(cursor, headers, rows, fs=8):
    tbl = make_table(headers, rows, font_size=fs)
    return insert_after(cursor, tbl)

# ---- Section 1: PURPOSE ----
cur = h1._p
cur = add_p_after(cur,
 "This Materials Acceptance Record closes Verification Register Item 054 (Package A) and states the "
 "acceptance determination for the slab-on-grade fill compaction testing performed by Vantree Materials "
 "Testing, LLC on 07/08/2026 and reported in Field Density Report SF-26-0708 (issued 07/09/2026). The "
 "report covers in-place density and moisture tests FD-14 through FD-17 on Lift 6 of the Block A "
 "slab-on-grade structural fill pad (finished fill grade El. 748.6; grids B\u2013G / 1\u20135). The determination "
 "is made against Specification Section 31 20 00, Earth Moving (Rev.3, issued 03/06/2026), Article 3.4.B, "
 "and is required to close on or before 07/20/2026 in support of the 07/22/2026 Level-3 placement hold-point.")

# ---- Section 2: DOCUMENTS REVIEWED ----
cur = h2._p
docs = [
 "1.  Specification Section 31 20 00, Earth Moving, Rev.3 \u2014 issued 03/06/2026 (supersedes Rev.2). Governing acceptance criteria.",
 "2.  Vantree Field Density Report SF-26-0708 \u2014 tests 07/08/2026, issued 07/09/2026 (the subject report).",
 "3.  Vantree Laboratory Compaction Report VMT-25-0918-P04, ASTM D1557 Method C, Package A Structural Fill (Larchwood Pit) \u2014 dated 09/18/2025. Governing reference Proctor (\u03b3d,max = 128.4 pcf, wopt = 9.2%).",
 "4.  Vantree Laboratory Compaction Report VMT-2024-0403-P1B, ASTM D698 Method A, Phase 1 Borrow (Wexford Ridge) \u2014 dated 04/03/2024. The Proctor actually cited by SF-26-0708.",
 "5.  Contractor\u2019s Fill Placement and Grading Record RB-FPR-BA-2026, Block A Slab-on-Grade \u2014 certified 07/09/2026 (Cover, Daily Placement Log, Notes).",
 "6.  Contractor\u2019s Fill Placement and Grading Record RB-FPR-BB-2025, Block B Mass Fill \u2014 cross-reference on borrow source and governing Proctor.",
 "7.  Thelbridge Verification Register \u2014 Package A, Item 054 (raised 07/09/2026; required 07/20/2026).",
 "8.  Pour-Readiness Notification, S. Kendrow (Rowan Bay) to A. Vance (Thelbridge), 07/14/2026 \u2014 cites SF-26-0708 as a pour-readiness compliance item.",
 "9.  Thelbridge subgrade proof-roll acceptance memo TPM-26-063, 06/18/2026; and RFI 079 (closed 10/10/2025) on reuse of the stockpile north of Block C \u2014 referenced by RB-FPR-BA-2026.",
]
for d in docs:
    cur = add_p_after(cur, d, size=10, sa=2, li=18)

# ---- Section 3: BASIS OF REVIEW ----
cur = h3._p
cur = add_p_after(cur,
 "The acceptance basis is Specification Section 31 20 00, Article 3.4.B, evaluated against the ASTM D1557 "
 "Method C laboratory reference for the material actually placed. The governing articles are:", sa=4)
basis_items = [
 "\u2022  Art. 1.2.A.2 \u2014 ASTM D1557 (modified Proctor) is the governing laboratory reference for Package A structural fill; Art. 1.2.A.1 \u2014 ASTM D698 is cited for historical borrow characterization only and is not the acceptance basis for Package A structural fill.",
 "\u2022  Art. 1.3.E and 1.4.C \u2014 the laboratory maximum dry density and optimum moisture used as the acceptance denominators at any test location shall be those determined by ASTM D1557 Method C on the material actually placed at that location; a new D1557 determination is required where the placed material differs materially from the characterized borrow.",
 "\u2022  Art. 2.1.A and 2.1.D \u2014 structural fill is laboratory-tested per ASTM D1557 Method C prior to placement; the resulting MDD and wopt are the denominators for Article 3.4.B.",
 "\u2022  Art. 3.4.B \u2014 compacted fill shall attain a dry density not less than 95% of the D1557 Method C MDD and a moisture content within \u22121% to +2% of the D1557 Method C wopt; both criteria must be satisfied at each test location, evaluated independently. Field density is measured per ASTM D6938 (nuclear gauge, direct transmission) at one test per 5,000 sf per lift (and not fewer than three tests per lift \u2014 Art. 3.7.A.1).",
 "\u2022  Art. 3.4.C and 3.4.D \u2014 failing tests require rework and retest; no test location is accepted on density alone or moisture alone; isolated failing tests may not be averaged with passing tests.",
 "\u2022  Art. 3.7.B and 3.7.C \u2014 each report must identify the D1557 Method C denominators, measured dry density and moisture, percent compaction, moisture deviation from optimum, and disposition; a lift for which the D1557 denominators used in reporting do not correspond to the material actually placed is non-conforming and must be reworked per Article 3.4.C.",
]
for b in basis_items:
    cur = add_p_after(cur, b, size=10, sa=2, li=18)

cur = add_runs_after(cur, [("Acceptance basis applied:  ", True, 10, False),
   ("Article 3.4.B, against the ASTM D1557 Method C reference of Vantree Report VMT-25-0918-P04.", False, 10, False)], sa=6)

cur = add_p_after(cur, "Limits produced by this basis (for the placed Larchwood Pit SM/SW-SM structural fill):", bold=True, sa=2)
lim = [
 "\u2022  Density criterion: in-place dry density \u2265 95% \u00d7 128.4 pcf = 122.0 pcf (121.98 pcf).",
 "\u2022  Moisture criterion: moisture content within 9.2% \u2212 1% to 9.2% + 2% = 8.2% to 11.2%.",
 "\u2022  Both criteria at each test location; field density per ASTM D6938; frequency one test per 5,000 sf per lift, minimum three tests per lift.",
]
for L in lim:
    cur = add_p_after(cur, L, size=10, sa=2, li=18)

cur = add_p_after(cur, "What establishes this basis for this fill:", bold=True, sa=2, sb=4)
est = [
 "1.  Vantree Report VMT-25-0918-P04 (ASTM D1557 Method C, Larchwood Pit, \u03b3d,max = 128.4 pcf, wopt = 9.2%) states on its face that it is the laboratory reference for percent-compaction determinations on Package A structural fill, that it supersedes any earlier Proctor result for Package A structural fill, and that \u201cfield compaction acceptance shall be evaluated against these values in accordance with Specification Section 31 20 00, Article 3.4.B\u201d (VMT-25-0918-P04, p.3 \u00a77; p.4).",
 "2.  The Contractor\u2019s placement record RB-FPR-BA-2026 carries VMT-25-0918-P04 as the \u201cGoverning Proctor reference\u201d and states the \u201cCompaction acceptance basis\u201d as \u201cSpecification Section 31 20 00, Article 3.4.B\u201d (Cover); Note 5 confirms the same and ties it to the Block B record; Note 4 establishes the placed material as the Larchwood Pit structural fill, stockpiled north of Block C and approved for reuse under RFI 079 (closed 10/10/2025).",
 "3.  The Block B mass fill record RB-FPR-BB-2025 (Cover; Note 3) confirms the same Larchwood Pit source and the same D1557 Proctor (VMT-25-0918-P04) were placed and accepted under Article 3.4.B, corroborating placed-material correspondence for the Package A structural fill.",
 "4.  The preconditions of Articles 3.2 and 3.6.A are met: the subgrade was stripped to El. 745.0, proof-rolled 06/18/2026 with a loaded tandem-axle dump truck in the presence of Vantree, and accepted in writing by Thelbridge (memo TPM-26-063, 06/18/2026) before the first lift (RB-FPR-BA-2026, Cover; Note 2). A production test strip was executed 06/19/2026, witnessed by Vantree and Thelbridge, establishing the six-pass CS56B / pneumatic pattern at 8-in loose lift thickness (RB-FPR-BA-2026, Cover; Note 3) \u2014 satisfying Art. 3.4.A.",
]
for e in est:
    cur = add_p_after(cur, e, size=10, sa=2, li=18)

# ---- Section 4: FINDINGS ----
cur = h4._p

def finding(cursor, title, body_paras):
    cursor = add_p_after(cursor, title, bold=True, sa=2, sb=4)
    for bp in body_paras:
        cursor = add_p_after(cursor, bp, size=10, sa=2)
    return cursor

cur = finding(cur, "Finding 1 \u2014 The field report used the wrong reference Proctor.",
 ["SF-26-0708 (p.1, \u00a73 Reference Proctor) reports its denominators as ASTM D698 Method A, \u03b3d,max = 118.6 pcf, wopt = 12.1%, \u201cCurve of Record Vantree Report VMT-2024-0403-P1B (dated 04/03/2024).\u201d VMT-2024-0403-P1B is the Phase 1 borrow characterization of the Wexford Ridge source \u2014 a reddish-brown silty clay of low plasticity (CL-ML, PI = 11, 68% passing the No. 200 sieve), a different material from a different source (VMT-2024-0403-P1B, pp.1\u20133). The governing reference for Package A structural fill is ASTM D1557 Method C (Spec 31 20 00, Art. 1.2.A.1\u20132, 1.4.C, 2.1.D), established by Vantree Report VMT-25-0918-P04 on the Larchwood Pit SM/SW-SM material (9.4% passing No. 200, non-plastic), which expressly supersedes earlier Proctor results for Package A structural fill and is the acceptance basis under Article 3.4.B (VMT-25-0918-P04, pp.1, 3, 4). The placement record RB-FPR-BA-2026 carries VMT-25-0918-P04 \u2014 not VMT-2024-0403-P1B \u2014 as the governing Proctor for this fill (Cover; Note 5). The denominators used in SF-26-0708 therefore do not correspond to the material actually placed, a non-conformance under Article 3.7.C."])

cur = finding(cur, "Finding 2 \u2014 The moisture criterion was omitted from the determination.",
 ["SF-26-0708 (p.1, \u00a74 Specification Requirement) paraphrases the contract requirement as a density criterion only \u2014 \u201cminimum in-place dry density \u2026 not less than 95 percent of the maximum dry density determined by the reference Proctor\u201d \u2014 and \u00a76 Disposition finds \u201cAll tests exceed the specified 95 percent of maximum dry density; PASS\u201d on density alone. Article 3.4.B requires BOTH the density criterion AND the moisture criterion (within \u22121% to +2% of the D1557 wopt) at each location; Article 3.4.D expressly prohibits accepting any test location on the basis of density alone; and Article 3.7.B requires the report to state the moisture deviation from optimum. The report\u2019s \u201call PASS\u201d disposition is therefore not a valid Article 3.4.B determination. Notably, even measured against the report\u2019s own D698 wopt of 12.1%, all four moistures fall below the 11.1% lower bound of the \u22121%/+2% window, so the moisture criterion is not met under any reference."])

cur = add_p_after(cur, "Finding 3 \u2014 Re-evaluation of the field data against the governing ASTM D1557 Method C reference.",
                 bold=True, sa=2, sb=4)
cur = add_p_after(cur,
 "Using the raw ASTM D6938 dry-density and moisture readings from SF-26-0708 (pp.1\u20132, \u00a75) \u2014 which are "
 "independent of the reference Proctor \u2014 and the governing denominators from VMT-25-0918-P04 (\u03b3d,max = 128.4 "
 "pcf, wopt = 9.2%), each test is evaluated against the Article 3.4.B limits (density \u2265 122.0 pcf; moisture "
 "8.2%\u201311.2%):", size=10, sa=3)

headers = ["Test", "Grid", "Dry density (pcf)", "% comp. (vs D1557 128.4)", "Moisture (%)", "Dev. from wopt (9.2%)", "Density \u2265 122.0", "Moisture 8.2\u201311.2", "Result"]
rows = [
 ["FD-14","B-3","124.8","97.2","6.1","\u22123.1","Pass","Fail","FAIL"],
 ["FD-15","D-5","123.5","96.2","9.8","+0.6","Pass","Pass","PASS"],
 ["FD-16","F-4","122.9","95.7","10.4","+1.2","Pass","Pass","PASS"],
 ["FD-17","G-2","126.1","98.2","5.8","\u22123.4","Pass","Fail","FAIL"],
]
cur = add_table_after(cur, headers, rows, fs=8)
cur = add_p_after(cur,
 "All four tests meet the density criterion against the D1557 reference. FD-15 (grid D-5) and FD-16 (grid F-4) "
 "also satisfy the moisture criterion and are accepted at those locations. FD-14 (grid B-3, moisture 6.1%) and "
 "FD-17 (grid G-2, moisture 5.8%) fail the moisture criterion \u2014 the fill at those locations was placed and "
 "compacted dry of the \u22121% lower limit by 3.1 and 3.4 percentage points, respectively. Per Article 3.4.D those "
 "locations cannot be accepted, and per Article 3.4.C.3 their failure may not be averaged with the passing tests.",
 size=10, sa=2, sb=3)

cur = finding(cur, "Finding 4 \u2014 The field testing itself was performed in accordance with the specification.",
 ["SF-26-0708 (pp.1\u20132, \u00a7\u00a71\u20132, \u00a75) documents ASTM D6938 direct-transmission nuclear-gauge testing (Troxler 3440, S/N 34-047162; annual factory calibration 02/06/2026; site standardization 07/08/2026 within manufacturer tolerance; 6-in probe; 60-s count) at four randomly-selected locations on Lift 6 at El. 748.6, performed at the Contractor\u2019s request for verification. RB-FPR-BA-2026 (Daily Placement Log, Lift 6; Cover; Notes 1, 3, 6) records: 8-in loose lift (\u2264 12-in maximum, Art. 3.3.A); 11,400-sf pad with four tests, satisfying \u201cone per 5,000 sf per lift\u201d and the \u201cnot fewer than three per lift\u201d minimum (Art. 3.7.A.1); compaction by CS56B smooth-drum with PS-150C pneumatic follow-pass and walk-behind plate at edges, per the 06/19/2026 test strip (Art. 3.4.A); subgrade proof-rolled and accepted in writing (TPM-26-063) before Lift 1 (Art. 3.6.A); each lift tested and accepted before the next lift was placed (Art. 1.6.B); and the report issued within 24 h of testing (Art. 3.7.B). The raw dry-density and moisture data are therefore valid and usable for the Article 3.4.B re-evaluation in Finding 3. The nuclear-gauge operator\u2019s radiation-safety training and D6938 competency per Article 1.4.B are to be confirmed on file at Vantree \u2014 a minor documentation gap."])

cur = finding(cur, "Finding 5 \u2014 Placed-material correspondence for the acceptance basis is established in the record.",
 ["VMT-25-0918-P04 characterizes the Larchwood Pit structural fill as a well-graded silty sand and gravel, USCS SM/SW-SM, with 9.4% passing the No. 200 sieve and non-plastic fines \u2014 meeting the Article 2.1.B gradation and plasticity limits (\u2264 12% passing No. 200; PI \u2264 6) and the Article 2.1.C deleterious-material exclusion (VMT-25-0918-P04, pp.1, 3). RB-FPR-BA-2026 (Note 4) ties the material actually placed to that source via RFI 079 (closed 10/10/2025), and RB-FPR-BB-2025 (Cover; Note 3) confirms the same source and D1557 Proctor were accepted under Article 3.4.B on Block B. This establishes the D1557 Method C denominators (128.4 pcf / 9.2%) as the correct basis for the Block A slab-on-grade fill. Vantree should confirm on the corrected report that the placed material corresponds to VMT-25-0918-P04 and that no material change requiring a new D1557 determination occurred (Art. 1.4.C, 3.7.A.2)."])

cur = finding(cur, "Finding 6 \u2014 The pour-readiness assertion based on SF-26-0708 is not supported.",
 ["The 07/14/2026 pour-readiness notification (Kendrow to Vance) lists \u201cSlab-on-grade fill compaction report SF-26-0708 issued 07/09/2026 \u2014 all four tests exceed 95% requirement\u201d among the compliance items for the 07/22/2026 Level-3 placement hold-point, for which written release is requested by 07/20/2026. That assertion rests on the density-only, D698-based disposition in SF-26-0708 and is not supported by the Article 3.4.B evaluation above. The 07/22/2026 hold-point release cannot be predicated on SF-26-0708 as issued."])

# ---- Section 5: CONCLUSION AND RECOMMENDATION ----
cur = h5._p
cur = add_runs_after(cur, [("DETERMINATION:  ", True, 10, False),
   ("REJECTED (as submitted).", True, 10, False)], sa=4)
cur = add_p_after(cur,
 "Lift 6 of the Block A slab-on-grade structural fill is not accepted under Specification Section 31 20 00, "
 "Article 3.4.B. The field testing was performed in accordance with the specification and the raw data are "
 "usable, but the record as issued (SF-26-0708) is not sufficient to support an acceptance determination "
 "because it (i) evaluated the tests against the wrong reference Proctor (D698 Phase 1 borrow) and (ii) omitted "
 "the moisture criterion. Re-evaluation of the raw data against the governing ASTM D1557 Method C reference "
 "(Vantree VMT-25-0918-P04) is documented in Finding 3 and shows that FD-15 (grid D-5) and FD-16 (grid F-4) "
 "satisfy both the density and moisture criteria, while FD-14 (grid B-3) and FD-17 (grid G-2) fail the moisture "
 "criterion \u2014 the fill at those locations was placed and compacted dry of the \u22121% lower limit. As issued, "
 "SF-26-0708 is non-conforming and its \u201call PASS\u201d disposition is invalid (Art. 3.4.D, 3.7.B\u2013C). The lift is "
 "not accepted as a whole; acceptance cannot be averaged across test locations (Art. 3.4.C.3, 3.4.D).", size=10, sa=4)

cur = add_p_after(cur, "Action required before anything is built on this fill (per Articles 3.4.C, 3.6, 3.7, 3.8):", bold=True, sa=2, sb=2)
acts = [
 "1.  Vantree to issue a corrected (or supplemental) Field Density Report that evaluates each test against the ASTM D1557 Method C denominators of VMT-25-0918-P04 (\u03b3d,max = 128.4 pcf, wopt = 9.2%), states the placed-material correspondence (Larchwood Pit structural fill; stockpile north of Block C per RFI 079), and reports \u2014 for each test location \u2014 percent compaction, moisture deviation from optimum, and the Article 3.4.B accept/reject disposition considering both criteria (Art. 3.7.B\u2013C).",
 "2.  Rework and retest the FD-14 (grid B-3) and FD-17 (grid G-2) areas: scarify, moisture-condition to within 8.2%\u201311.2%, recompact, and retest by ASTM D6938. Both the density criterion (\u2265 122.0 pcf) and the moisture criterion (8.2%\u201311.2%) must pass against the D1557 reference on the retest before the lift is accepted (Art. 3.4.C). If the Contractor disputes the nuclear-gauge moisture, ASTM D2216 (oven-dry) may be used as the referee (Art. 1.2.A.4). Isolated failing tests may not be averaged with passing tests (Art. 3.4.C.3, 3.4.D).",
 "3.  Thelbridge to issue written acceptance of Lift 6 upon receipt of the corrected report and passing retests. No capillary-break course or slab-on-grade construction may be placed on the fill, and no additional lift may be placed, until the lift is accepted in writing (Art. 3.6.B, 3.8). The accepted fill is to be protected from disturbance, precipitation, freezing, and construction traffic until covered; any disturbed or softened area is to be reworked and retested at the Contractor\u2019s expense (Art. 3.8).",
 "4.  Confirm that the underlying Lifts 1\u20135 field density reports (FDR-BA-01 through FDR-BA-05) were evaluated against the same ASTM D1557 Method C denominators, given that SF-26-0708 used the wrong reference; placed-material correspondence is to be confirmed across the pad.",
 "5.  This determination does not release the 07/22/2026 Level-3 hold-point. Verification Register Item 054 remains OPEN pending the corrective action above and re-verification, with a closure target on or before 07/20/2026. This record is transmitted to Adrian Vance, Project Engineer, for consolidation into the pre-pour verification package and for any hold-point disposition.",
]
for a in acts:
    cur = add_p_after(cur, a, size=10, sa=2, li=18)

# ---- Signature block ----
def fill_simple(p, value, bold=False, size=10):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    r = p.add_run(); r.text = value; r.bold = bold; r.font.size = Pt(size); r.font.name='Calibri'

fill_simple(p_name,  "Karen Tarbray", bold=True, size=10)
fill_simple(p_title, "Materials / QA Reviewer")
fill_simple(p_dateblk, "Date: 07/16/2026")

doc.save(OUT)
print("SAVED:", OUT)
