#!/usr/bin/env python3
"""Build the engineering memo to Callaway re: County Comment G-4 (emergency spillway, Sheet C-9)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ---- base styles ----
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.06

def set_margins(section, top=0.8, bottom=0.8, left=0.9, right=0.9):
    section.top_margin = Inches(top)
    section.bottom_margin = Inches(bottom)
    section.left_margin = Inches(left)
    section.right_margin = Inches(right)
for s in doc.sections:
    set_margins(s)

def h(text, size=12.5, color=(0x1F,0x35,0x64), space_before=10, space_after=4, bold=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(*color)
    return p

def body(text, after=6, bold=False, italic=False, justify=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p

def bullet(text, after=3):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(after)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(text)
    return p

def num(text, after=3):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.space_after = Pt(after)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(text)
    return p

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor)
    tcPr.append(sh)

def set_cell_text(cell, text, bold=False, size=9.0, color=None, align=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    if align: p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)

# =================== LETTERHEAD ===================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(0)
r = p.add_run('SUNDIAL ENGINEERING & SURVEY')
r.bold = True; r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x1F,0x35,0x64)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
r = p.add_run('4720 South Rainbow Boulevard, Suite 210 · Las Vegas, Nevada 89103 · Nevada Certificate of Authority No. C-3874 · (702) 555-0142')
r.font.size = Pt(8.0); r.font.color.rgb = RGBColor(0x55,0x55,0x55)
# divider
pdiv = doc.add_paragraph()
pdiv.paragraph_format.space_after = Pt(8)
pPr = pdiv._p.get_or_add_pPr()
pbdr = OxmlElement('w:pBdr')
bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'10'); bottom.set(qn('w:space'),'1'); bottom.set(qn('w:color'),'1F3564')
pbdr.append(bottom); pPr.append(pbdr)

# =================== MEMO BLOCK ===================
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
r = p.add_run('MEMORANDUM'); r.bold = True; r.font.size = Pt(13)

tbl = doc.add_table(rows=4, cols=2)
tbl.allow_autofit = False
tbl.columns[0].width = Inches(1.15)
tbl.columns[1].width = Inches(5.95)
rows = [
 ('TO:', 'Callaway Land Partners — Garrett Nokes, VP Land Development'),
 ('FROM:', 'Jonathan R. Kessler, PE — Principal-in-Charge / Engineer of Record, Sundial Engineering & Survey (Nevada PE No. 14203)'),
 ('DATE:', 'October 31, 2026'),
 ('RE:', 'Desert Sage Ranch Phase 3 (IP-26-100288 / FM-26-100290) — County Comment G-4, Emergency Spillway on Sheet C-9: Engineering Disposition Prior to Drainage Lead Assignment'),
]
for i,(k,v) in enumerate(rows):
    set_cell_text(tbl.cell(i,0), k, bold=True, size=9.5, color=(0x1F,0x35,0x64))
    set_cell_text(tbl.cell(i,1), v, bold=(i==3), size=9.5)
    tbl.cell(i,0).width = Inches(1.15)
    tbl.cell(i,1).width = Inches(5.95)
doc.add_paragraph().paragraph_format.space_after = Pt(2)

# =================== 1. PURPOSE ===================
h('1.  Purpose and Question Presented')
body('Clark County Public Works issued first-round plan-check comments on the Phase 3 improvement plans on October 9, 2026 (Dale Yeoman, PE, Civil Plans Examiner, letter ref. IP-26-100288 / FM-26-100290). Comment G-4 states: "The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual." Before the drainage lead is assigned the G-4 response, this memo records my engineering disposition on the four questions you asked — (a) whether the spillway as drawn on C-9 holds up against the governing records; (b) whether G-4 can be answered with what is on the sheet today; (c) whether the required revisions trigger an amendment to the accepted Master Drainage Study; and (d) where the emergency overflow ends up once it leaves the berm — and states what the spillway detail and basin notes must say on the revised C-9. A single disposition is given to each question.')

# =================== 2. RECORDS REVIEWED ===================
h('2.  Records Reviewed')
bullet('Phase 3 Improvement Plans, Sheets C-1 through C-9 (first submittal 08/21/2026) — Sheet C-6 detention basin plan, Sheet C-9 detention basin details/sections/weir detail/basin notes, Sundial Engineering & Survey.')
bullet('Phase 3 QA/QC Checklist (Sundial Procedure QC-05 Rev. 4), 08/18/2026 — Tab 3 cross-reference check, item 27 (weir crest detail), Sundial Engineering & Survey.')
bullet('Master Drainage Study — Desert Sage Ranch (140 ac), Revision 1, February 2022 — Appendix C-2 (peak discharge by phase), Appendix D-1 (routed results), Appendix D-2 (Phase 3 basin stage-storage-discharge), Table 4-1 (detention allocations), Section 5 (outfall allowance); prepared and sealed by Jonathan R. Kessler, PE; accepted by CCRFCD 02/28/2022.')
bullet('Phase 3 Hydrology Worksheet, Sundial, 07/2026 — tributary breakdown, sub-basin peak flows.')
bullet('Phase 3 Storm Drain HGL Worksheet, Sundial, 07/2026 — Inputs (tailwater), Pipe Schedule (R14 = 88.4 cfs), HGL Summary (S-15).')
bullet('Phase 3 Detention Calculation (preliminary), Sundial / M. Reyes-Ojeda, 09/25/2026 — marked "PRELIMINARY — internal working file."')
bullet('Clark County Public Works, Phase 3 First-Round Plan-Check Comments, Dale Yeoman, PE, 10/09/2026 — Comment G-4.')
bullet('Clark County Public Works, Phase 2 Comments (1st & 2nd round), 09/28/2022 — Comments G-2 and G-3 (precedent).')
bullet('CCRFCD Master Drainage Study Acceptance Letter, Timothy L. Anders, PE, 02/28/2022 — detention allocations and amendment triggers.')
bullet('Phase 2 As-Built Record Drawings, Sundial — existing 30-in RCP shared outfall stub, invert 2,850.75 ft.')

# =================== 3. DOES IT HOLD UP ===================
h('3.  Disposition — Does the Spillway as Drawn Hold Up?')
body('Yes — the spillway as drawn on C-9 is consistent with the accepted Master Drainage Study and meets the CCRFCD freeboard criterion for the governing 100-year design storm. The detention-basin geometry, storage allocation, water-surface elevation, and shared-outfall cap on C-9 all match the values fixed at District acceptance (Master Drainage Study, Appendix D-2; CCRFCD acceptance letter, 02/28/2022). The emergency spillway crest sits above the 100-year water surface, so the spillway is dry during the design storm exactly as the accepted storage-indication routing establishes; it is a safety feature that engages only for storms exceeding the 100-year. The deficiencies Comment G-4 identifies are documentation and a drafting error, not a hydraulic inadequacy, and they are closable without re-sizing the basin or re-routing the outfall.')

# values table
h('3.1  Verified spillway and basin values (each value with its source of record)', size=10.5, space_before=6, space_after=3)
vrows = [
 ('Parameter','Value','Source of record'),
 ('100-year water-surface elevation (WSE)','2,857.91 ft','Master Study Appx D-2; C-9 basin note; HGL Inputs (tailwater at S-15)'),
 ('Emergency spillway (weir) crest elevation','2,858.50 ft','Master Study Appx D-2; C-9 Detail 4/C-9; C-6 plan callout'),
 ('Top of berm elevation','2,859.20 ft','Master Study Appx D-2; C-9; C-6 plan callout'),
 ('Basin bottom elevation','2,851.00 ft','Master Study Appx D-2; C-9 section'),
 ('Phase 3 allocated detention volume','6.4 ac-ft','CCRFCD acceptance letter (table); Master Study Table 4-1; C-9 basin note'),
 ('Phase 3 tributary area','40.0 ac','CCRFCD acceptance letter; Master Study; Hydrology Worksheet'),
 ('Phase 3 impervious cover (build-out)','42 %','CCRFCD acceptance letter; Hydrology Worksheet (matches Master Study Table 3-1)'),
 ('Phase 3 routed peak inflow to basin','88.4 cfs','Master Study Appx C-2 & D-1; Hydrology Worksheet; HGL Pipe Schedule R14'),
 ('Phase 3 routed peak outflow','27.9 cfs','Master Study Appx D-1 & D-2 (at WSE 2,857.91 ft)'),
 ('Principal outlet discharge at spillway crest','41.5 cfs','Master Study Appx D-2 (orifice + weir; spillway dry)'),
 ('Shared outfall 100-yr cap (full 140 ac)','78 cfs','CCRFCD acceptance letter (Sec. 5); Master Study Sec. 5; C-1/C-6 notes'),
 ('Freeboard, WSE to top of berm','1.29 ft','C-9 basin note; computed 2,859.20 - 2,857.91 = 1.29 ft'),
 ('CCRFCD minimum freeboard','1.0 ft','C-9 basin note; Phase 2 comment G-3'),
 ('Crest above WSE (exact)','0.59 ft','Computed 2,858.50 - 2,857.91 = 0.59 ft (C-9 detail shows 0.71 ft in error; basin note rounds to 0.60 ft)'),
 ('Crest below top of berm','0.70 ft','C-9 basin note; computed 2,859.20 - 2,858.50 = 0.70 ft'),
 ('Surcharge storage, crest to berm top','0.90 ac-ft','Computed from Appx D-2: 8.02 - 7.12 = 0.90 ac-ft'),
 ('Weir length (along berm)','20 ft','C-9 Detail 4/C-9'),
 ('Weir width (direction of flow)','6 ft','C-9 Detail 4/C-9'),
 ('Downstream apron','15 ft x 20 ft grouted rip-rap, D50 = 12 in','C-9 Detail 4/C-9; Clark County Std. Drawing SD-402'),
 ('Apron toe / natural grade elevation','2,853.00 ft','C-9 Detail 4/C-9'),
 ('Weir surface','12 in x 18 in articulated concrete block over geotextile','C-9 Detail 4/C-9'),
 ('Spillway capacity at top of berm (Cw = 3.0, H = 0.70 ft)','35.14 cfs','Computed: broad-crested weir Q = 3.0 x 20 x 0.70^1.5'),
 ('Existing shared outfall stub invert (30-in RCP)','2,850.75 ft','Phase 2 As-Builts; C-6 plan; C-9 outlet detail'),
]
# (freeboard source text corrected in the vrows definition above)
t = doc.add_table(rows=1, cols=3)
t.style = 'Table Grid'
t.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = [Inches(2.55), Inches(1.55), Inches(3.0)]
hdr = t.rows[0].cells
for j,txt in enumerate(vrows[0]):
    set_cell_text(hdr[j], txt, bold=True, size=8.6, color=(0xFF,0xFF,0xFF))
    shade(hdr[j], '1F3564'); hdr[j].width = widths[j]
for row in vrows[1:]:
    cells = t.add_row().cells
    for j,txt in enumerate(row):
        set_cell_text(cells[j], txt, bold=(j==0), size=8.6)
        cells[j].width = widths[j]
body('')
body('The freeboard from the 100-year water surface (2,857.91 ft) to the top of berm (2,859.20 ft) is 1.29 ft, exceeding the CCRFCD 1.0-ft minimum by 0.29 ft (C-9 basin note; Phase 2 comment G-3 criterion). The spillway crest (2,858.50 ft) is 0.59 ft above the 100-year water surface, so the spillway is dry through the design storm; the crest is 0.70 ft below the top of berm. The storm-drain HGL worksheet independently confirms the trunk and the basin tailwater (2,857.91 ft at S-15) and was checked against a raised tailwater of 2,858.50 ft — the spillway crest and the highest water surface the basin can physically hold — with the HGL rising no more than 0.4 ft at S-14 and freeboard at every Line A structure staying above the CCRFCD 0.50-ft minimum (Storm Drain HGL, Inputs / sensitivity note).')
body('One open engineering item remains in the record (not on the sheet): the Master Drainage Study stage-storage-discharge table (Appendix D-2) terminates at the spillway crest — outflow 41.5 cfs at elevation 2,858.50 ft — and gives no discharge at the top of berm. The storage-indication routing therefore demonstrates the 100-year condition but does not extend above the crest, so the emergency-spillway capacity for storms exceeding the 100-year is not yet documented anywhere in the record. The sizing calculation that G-4 requires is that missing analysis; the drainage lead must perform it and show the as-drawn weir (length 20 ft, crest 2,858.50 ft) passes the design exceedance with freeboard to the top of berm, per the CCRFCD manual. As drawn, the geometry is what the District accepted; no re-design is indicated by the governing 100-year check.')

# =================== 4. CAN G-4 BE ANSWERED AS DRAWN ===================
h('4.  Disposition — Can G-4 Be Answered With the Sheet as Drawn Today?')
body('No — not fully. The spillway section, the apron, and the erosion protection are present on C-9, but three items required by G-4 are missing or wrong on the sheet as it stands today:')
num('Freeboard is not dimensioned on the spillway section. The basin note states the freeboard (1.29 ft) but the section does not carry the dimension; G-4 asks for "freeboard dimensioning," and the Phase 2 precedent (comment G-3, resolved by annotating and dimensioning the WSEL and freeboard) confirms the county expects the dimension on the drawing, not merely in a note.')
num('The weir sizing calculation is absent. C-9 shows the weir geometry but no capacity calculation, and the accepted Master Drainage Study does not carry the routing above the spillway crest, so the spillway capacity for the exceedance storm is documented nowhere in the record.')
num('A dimensional error must be corrected. The spillway detail callout on C-9 states the weir crest is "0.71 ft above the 100-year water surface." The crest (2,858.50 ft) minus the water surface (2,857.91 ft) is 0.59 ft; the basin note rounds this to 0.60 ft. The 0.71-ft figure is wrong by 0.12 ft and conflicts with the basin note on the same sheet. (The internal QA/QC checklist, Tab 3 item 27, verified only that the crest elevation matches the basin section and did not check the crest-to-water-surface difference or the freeboard dimension, which is why the error and the G-4 gaps were not caught before submittal.)')
body('Accordingly the drainage lead must add the freeboard dimension, add the sizing calculation, and correct the 0.71-ft figure; the spillway section and apron/erosion details already on C-9 are retained.')

# =================== 5. AMENDMENT ANALYSIS ===================
h('5.  Disposition — Do the Revisions Trigger an Amendment to the Accepted Master Study?')
body('No — provided the G-4 sizing calculation is based on the values accepted in the Master Drainage Study. The CCRFCD acceptance letter (02/28/2022) requires a formal amendment and District re-review only for changes to the accepted detention allocations, the outfall allowance, or the tributary-area assumptions — expressly including any revision of phase tributary area, impervious-cover assumption, hydrologic methodology, storage-indication input, phase boundary, detention-basin location, or shared-outfall discharge cap. The G-4 revisions touch none of these: dimensioning the freeboard, adding the weir capacity calculation, and correcting the 0.71-ft error leave the storage allocation (6.4 ac-ft), the outfall cap (78 cfs), the tributary area (40.0 ac), the impervious assumption (42 %), the methodology (storage-indication), the basin location (Common-Area Parcel "E"), and the spillway crest/top-of-berm elevations (2,858.50 ft / 2,859.20 ft) exactly as accepted. The Phase 2 precedent confirms the treatment: Phase 2 comment G-2 (reconcile the DB-2 outlet detail with the master-study table) and G-3 (dimension the WSEL and freeboard) were both resolved by revising the detail and annotating the plan — not by amending the master study.')
body('Important caveat — do not use the preliminary detention worksheet. The file DSR_Ph3_Detention_Calc_prelim.xlsx (M. Reyes-Ojeda, 09/25/2026, marked "PRELIMINARY — internal working file") is internally inconsistent with the accepted Master Drainage Study and must not be used as the sizing basis for G-4:', after=4)
# discrepancy table
drows = [
 ('Parameter','Preliminary worksheet','Accepted master study','Effect if adopted'),
 ('Required storage','8.1 ac-ft','6.4 ac-ft','Exceeds the accepted allocation'),
 ('Impervious cover','65 %','42 %','Departs from the accepted assumption'),
 ('Composite peak inflow','32.1 cfs','88.4 cfs','Departs from the accepted routing'),
 ('Release rate at 100-yr peak','6.0 cfs','27.9 cfs','Departs from the accepted routing'),
 ('Offsite tributary','26.5 ac from the north','None for Phase 3 (offsite enters Phase 1)','Contrary to Master Study Sec. 2 / phasing exhibit'),
 ('100-yr, 6-hr rainfall depth','2.42 in','2.38 in','Differs from Hydrology / HGL worksheets'),
]
dt = doc.add_table(rows=1, cols=4)
dt.style = 'Table Grid'
dt.alignment = WD_TABLE_ALIGNMENT.CENTER
dwidths = [Inches(1.7), Inches(1.5), Inches(1.85), Inches(2.05)]
hcells = dt.rows[0].cells
for j,txt in enumerate(drows[0]):
    set_cell_text(hcells[j], txt, bold=True, size=8.4, color=(0xFF,0xFF,0xFF))
    shade(hcells[j], '8B0000'); hcells[j].width = dwidths[j]
for row in drows[1:]:
    cells = dt.add_row().cells
    for j,txt in enumerate(row):
        set_cell_text(cells[j], txt, bold=(j==0), size=8.4)
        cells[j].width = dwidths[j]
body('')
body('The Phase 3 Hydrology Worksheet (07/2026) and the Phase 3 Storm Drain HGL Worksheet (07/2026) are each consistent with the accepted Master Drainage Study — 40.0 ac, 42 % impervious, 96.8 cfs summed and 88.4 cfs routed, 27.9 cfs routed outflow, 2,857.91 ft tailwater, 6.4 ac-ft allocation, 78 cfs outfall cap — and together with Appendix D-2 of the Master Study they are the correct basis for the G-4 sizing calculation. If the drainage lead were to adopt the preliminary worksheet values (8.1 ac-ft, 65 % impervious, 32.1 cfs), that would be a departure from the accepted allocations and assumptions and would trigger the amendment procedure in the acceptance letter. As long as the G-4 work stays within the accepted parameters, no amendment is required.')

# =================== 6. REQUIRED C-9 REVISIONS ===================
h('6.  What the Spillway Detail and Basin Notes Must Say on the Revised C-9')
body('Spillway detail (Detail 4/C-9) — add and correct:', after=3, bold=True)
bullet('Dimension the freeboard on the section: 1.29 ft from the 100-year water surface (2,857.91 ft) to the top of berm (2,859.20 ft); show the crest 0.59 ft above the 100-year water surface (correct the erroneous 0.71 ft to 0.59 ft) and 0.70 ft below the top of berm.')
bullet('Add the broad-crested weir sizing calculation: Q = Cw × L × H^1.5, with L = 20 ft and the weir coefficient Cw taken from the CCRFCD Hydrologic Criteria and Drainage Design Manual; at the maximum available head (top of berm, H = 0.70 ft) the capacity is 35.14 cfs at Cw = 3.0 (range 30.45 cfs at Cw = 2.6 to 39.01 cfs at Cw = 3.33). Show that this capacity, added to the principal-outlet discharge (41.5 cfs at the crest per Master Study Appendix D-2), passes the design exceedance with freeboard to the top of berm, and reference the routed 88.4 cfs Phase 3 inflow and the 0.90 ac-ft of surcharge storage between the crest and the berm top.')
bullet('Retain the apron and erosion protection as drawn: 15 ft × 20 ft grouted rip-rap, D50 = 12 in, from the weir toe to natural grade at 2,853.00 ft, per Clark County Standard Drawing SD-402; 12 in × 18 in articulated concrete block over geotextile filter fabric on the weir surface.')
body('Basin notes — add and correct:', after=3, bold=True)
bullet('State the required allocation (6.4 ac-ft) and the volume provided (6.4 ac-ft, stored between the basin bottom at 2,851.00 ft and the 100-year water surface at 2,857.91 ft) and reference the governing accepted study by title, date, and acceptance date — "Master Drainage Study, Desert Sage Ranch (140 ac), Revision 1 dated February 2022, accepted by CCRFCD 02/28/2022, Table 4-1" (this also satisfies Comment G-3 on the basin summary block).')
bullet('Restate the freeboard (1.29 ft, meeting the CCRFCD 1.0-ft minimum) and correct the crest-to-water-surface figure to 0.59 ft (the note currently shows 0.60 ft, rounded; the exact value is 0.59 ft).')
bullet('Add a revision triangle on C-9 and an entry in the revision block, per the first-round comment instructions (the QA/QC checklist shows the revision triangle blank on the first submittal).')

# =================== 7. OVERFLOW DESTINATION ===================
h('7.  Where the Overflow Ends Up Once It Leaves the Berm')
body('The emergency spillway is on the east berm. Per the C-9 detail callout, when the basin water surface rises above the weir crest (2,858.50 ft) — that is, only for storms exceeding the 100-year — the overflow spreads to the downstream open swale in Common-Area Parcel "E" and exits at the Windmill Lane gutter line. This is a surface overflow path, separate from and parallel to the principal outlet, which is the 30-in RCP from the outlet control structure (orifice-plate invert 2,851.00 ft) running at 0.25 % to the existing shared outfall stub (invert 2,850.75 ft per the Phase 2 as-builts) at the southwest corner of the parent parcel and thence to the CCRFCD regional facility, capped at 78 cfs for the full 140 acres. In other words, the emergency overflow does not reach the regional flood-control facility; it daylights to the Windmill Lane street gutter via the Parcel "E" swale. The sizing calculation should confirm that the downstream swale and the Windmill Lane gutter can convey the design overflow without erosion, consistent with the erosion-protection requirement of G-4 and Clark County Standard Drawing SD-402.')

# =================== 8. RECOMMENDATION ===================
h('8.  Recommendation')
body('Proceed to assign Comment G-4 to the drainage lead. The spillway as drawn holds up against the accepted Master Drainage Study and the CCRFCD freeboard criterion for the 100-year design storm; the G-4 response is confined to dimensioning the freeboard on the section, adding the broad-crested weir sizing calculation (based on the accepted Appendix D-2 stage-storage-discharge and the 88.4 cfs routed inflow, not the preliminary detention worksheet), correcting the 0.71-ft error to 0.59 ft, and adding the revision triangle. None of this triggers an amendment to the accepted Master Drainage Study so long as the accepted parameters are held. The one new analysis — demonstrating that the 20-ft weir passes the exceedance storm with freeboard to the top of berm, and that the Parcel "E" swale and Windmill Lane gutter convey the design overflow — is the drainage lead\'s deliverable; if that calculation were to show the as-drawn weir short, the resulting geometry change would have to be evaluated against the amendment triggers before resubmittal, but nothing in the current record indicates that is the case.')

doc.add_paragraph().paragraph_format.space_after = Pt(6)
# signature
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
p.add_run('Respectfully,').italic = True
doc.add_paragraph().paragraph_format.space_after = Pt(14)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('Jonathan R. Kessler, PE'); r.bold = True
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('Principal-in-Charge / Engineer of Record'); r.font.size = Pt(9.5)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('Sundial Engineering & Survey · Nevada PE No. 14203'); r.font.size = Pt(9.5)

# footer / cc
doc.add_paragraph().paragraph_format.space_after = Pt(6)
pdiv = doc.add_paragraph()
pPr = pdiv._p.get_or_add_pPr()
pbdr = OxmlElement('w:pBdr')
top = OxmlElement('w:top')
top.set(qn('w:val'),'single'); top.set(qn('w:sz'),'6'); top.set(qn('w:space'),'1'); top.set(qn('w:color'),'999999')
pbdr.append(top); pPr.append(pbdr)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('cc:  Max Braddock, PM (Sundial) · M. Reyes-Ojeda, Drainage (Sundial) · Priya Sarwal, QA/QC (Sundial) · Project file 2201-03')
r.font.size = Pt(8.5); r.font.color.rgb = RGBColor(0x55,0x55,0x55)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('Project: Desert Sage Ranch, Phase 3 · IP-26-100288 / FM-26-100290 · APN 177-27-201-001 (portion) · Section 27, T.22 S., R.60 E., M.D.M., Enterprise, Clark County, Nevada')
r.font.size = Pt(8.5); r.font.color.rgb = RGBColor(0x55,0x55,0x55)

out = '/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx'
doc.save(out)
print('SAVED:', out)
