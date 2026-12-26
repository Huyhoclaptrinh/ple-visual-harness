#!/usr/bin/env python3
"""Generate the PTO determination memo for Corwyn Office Complex PV (PXA-2023-0629)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ---- base styles ----
normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
for s in doc.sections:
    s.top_margin = Inches(0.8); s.bottom_margin = Inches(0.8)
    s.left_margin = Inches(0.9); s.right_margin = Inches(0.9)

def set_cell_bg(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def para(text='', bold=False, italic=False, size=10.5, align=None, space_after=6, space_before=0, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align: p.alignment = align
    r = p.add_run(text)
    r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    return p

def heading(text, size=11):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor.from_string('1A3A5C')
    return p

# ---- letterhead ----
p = para('ALLENIOm UTILITIES — DER PROGRAM OFFICE', bold=True, size=13, color='1A3A5C')
para('4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com',
     size=8.5, color='6B6B6B', space_after=2)
# rule
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8)
pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'10'); bottom.set(qn('w:space'),'1'); bottom.set(qn('w:color'),'1A3A5C')
pbdr.append(bottom); pPr.append(pbdr)

para('MEMORANDUM', bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# ---- TO/FROM/DATE/RE block (as a borderless 2-col table) ----
blk = doc.add_table(rows=4, cols=2)
blk.allow_autofit = True
blk.columns[0].width = Inches(1.0); blk.columns[1].width = Inches(5.7)
rows = [
    ('TO:', 'Lena Kovalchuk, Shift Supervisor — System Operations Center'),
    ('FROM:', 'Reviewing Engineer (P.E.), DER Program Office  (for signature)'),
    ('DATE:', '07/14/2025'),
    ('RE:', 'Permission to Operate — Corwyn Office Complex PV (PXA-2023-0629); '
            'Corwyn Realty Partners request of 07/10/2025 to operate from 08/04/2025'),
]
for i,(a,b) in enumerate(rows):
    c0 = blk.cell(i,0).paragraphs[0]; r0 = c0.add_run(a); r0.bold=True; r0.font.size=Pt(10.5)
    c1 = blk.cell(i,1).paragraphs[0]; r1 = c1.add_run(b); r1.font.size=Pt(10.5)
    for c in (blk.cell(i,0), blk.cell(i,1)):
        c.paragraphs[0].paragraph_format.space_after = Pt(2)
para('', space_after=2)

# ---- 1. Question and determination ----
heading('1.  Question and determination')
para('You asked whether anything on the record stands in the way of issuing written '
     'Permission to Operate (PTO) for Corwyn Office Complex PV (PXA-2023-0629) on '
     '08/04/2025, the date Corwyn Realty Partners requested, and you will issue or hold '
     'on the strength of this Office\u2019s answer. This memorandum records the '
     'determination of the Office\u2019s reviewing engineer on the record as it stands '
     'on 07/14/2025.')

p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(6)
r = p.add_run('Determination.  '); r.bold = True
r = p.add_run('On the record within the scope of this review, nothing stands in the way '
     'of issuing Permission to Operate for Corwyn Office Complex PV on 08/04/2025. Every '
     'prerequisite for PTO that falls within this Office\u2019s review is satisfied as of '
     '07/14/2025, and the site is carried on no hold, abnormality, standards-conflict, '
     'withdrawal, equipment-awaiting, or payment-default record. On the strength of the '
     'matters this Office has reviewed, Permission to Operate can issue on 08/04/2025.')

p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
r = p.add_run('Scope limit.  '); r.bold = True
r = p.add_run('This determination is made on the in-scope record only. Four matters are '
     'under separate review by other offices and are not addressed in this memorandum; '
     'they are listed in \u00a74 and remain with their respective offices. This Office '
     'expresses no view on them and defers to the responsible offices.')

# ---- 2. Scope of this review ----
heading('2.  Scope of this review')
para('In scope: the Interconnection Service Agreement and its conditions for PTO; the '
     'inverter certified-equipment listing and certificate of conformance; the DER '
     'witness test; the authority having jurisdiction\u2019s (AHJ) final approval of the '
     'customer\u2019s facilities; the revenue meter; and the program\u2019s hold, '
     'screening, withdrawal, equipment-awaiting, and payment records.', space_after=4)
para('Out of scope \u2014 under separate review and not for this memorandum:', bold=True, space_after=2)
for t in [
    'the installation, configuration and commissioning tests of the Company\u2019s RTU '
    'and POI recloser at the site (SCADA/EMS Engineering and Distribution Protection Engineering);',
    'the POI recloser\u2019s settings and the protection coordination study behind them '
    '(Distribution Protection Engineering, which issued them and keeps them outside these records);',
    'the site\u2019s queue position (Meera Vellanki, Interconnection Studies, under the '
    'weekly queue reports); and',
    'the system impact study and its conditions (Ivo Grantham, DER Planning Group, which '
    'keeps them outside these records).']:
    p = doc.add_paragraph(t, style='List Bullet'); p.paragraph_format.space_after = Pt(2)
    for r in p.runs: r.font.size = Pt(10.5)
para('Nothing else is under separate review.', italic=True, space_after=6)

# ---- 3. Basis ----
heading('3.  Basis \u2014 the in-scope record as of 07/14/2025')
para('The Interconnection Service Agreement (ISA-Corwyn-Office-Complex, Rev Final, '
     'executed 09/12/2024) conditions PTO at \u00a76.2 on four things: the Company\u2019s '
     'facilities commissioned and accepted; telemetry live at the System Operations '
     'Center; the witness test complete; and the AHJ\u2019s final approval of the '
     'customer\u2019s facilities. The in-scope items below are satisfied:', space_after=6)

basis = [
 ('Item','Basis (citation)','Status as of 07/14/2025'),
 ('Interconnection Service Agreement',
  'ISA-Corwyn-Office-Complex, Rev Final, executed 09/12/2024 (\u00a76.2)',
  'Executed. PTO is the Company\u2019s written permission under \u00a76.2.'),
 ('Inverter certified-equipment listing',
  'ENG-PRC-014 Rev 3 \u00a74.1; CEL-2025-Q2 (pub. 04/30/2025), Inverters tab, row 18',
  'Five Vexlar VX-140C inverters (INV-C1\u2013INV-C5) confirmed on the current CEL edition. '
  'The superseded CEL-2024-Q4 is not used.'),
 ('Certificate of conformance',
  'ENG-PRC-014 \u00a74.3; ISA \u00a74.1',
  'Vexlar VX-CC-25-0522 (05/22/2025), UL 1741-SB / IEEE 1547-2018 Category III, '
  'firmware family 4.2, on file; covers the five installed serials.'),
 ('Witness-test determination',
  'ENG-PRC-014 \u00a74.1, \u00a73',
  'Witness test required: the SWBD-PV breakers (five 225 A inverter breakers and the '
  '1,200 A main) are protective devices not carried on CEL-2025-Q2, so the facility is '
  'ineligible for a waiver.'),
 ('Witness test',
  'ENG-PRC-014 \u00a74.2, \u00a74.3; IEEE 1547.1-2020; ISA \u00a76.1',
  'Held 07/08/2025 under switching order DO-2025-0677; record WT-0629-01 \u2014 all test '
  'points passed (voltage/frequency trip, ride-through, anti-islanding, enter-service, '
  'disconnects), signed by the witness engineer (M. Halbrook, P.E.). This is the signed '
  'witness-test disposition that \u00a74.3 requires before PTO.'),
 ('AHJ final approval',
  'ISA \u00a76.2; Permit WEP-25-0317',
  'City of Wrenford Certificate of Final Approval, 07/02/2025, no corrections \u2014 '
  '\u201cthe permitted work may be energized and operated in parallel with the utility on '
  'the utility\u2019s permission.\u201d'),
 ('Revenue meter',
  'ISA \u00a77.1',
  'RM-0629 (13.2 kV primary metering at the POI) set and tested by Alleniom Metering; '
  'delivered and received registers verified 07/08/2025.'),
 ('Telemetry at the SOC',
  'ISA \u00a76.2, \u00a77.2; TCS-02 \u00a75',
  'Telemetry live at the SOC, confirmed by the SOC Shift Supervisor (L. Kovalchuk) '
  '07/08/2025. Corwyn is not on the SOC PTO-Hold Log (DER-EQP-SOC-PTOH, 07/14/2025), '
  'which lists only sites at which the RTU is not installed/commissioned. (The underlying '
  'RTU installation, configuration and commissioning tests under TCS-02 \u00a73.6/\u00a76 '
  'are under separate review \u2014 \u00a74 \u2014 and are not relied on here.)'),
 ('No program hold or default',
  'Screening & queue records, 07/14/2025',
  'PXA-2023-0629 is not on the Abnormality Hold List, the Standards Conflict Hold List, '
  'the Withdrawal Notice Log, or the On-Hold Queue Report; it is not on the Completed Sites '
  'Awaiting Utility Equipment register; and it carries no open construction-work-order '
  'balance on the WO Payment Ledger.'),
]
tbl = doc.add_table(rows=len(basis), cols=3)
tbl.style = 'Table Grid'; tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = [Inches(1.45), Inches(2.15), Inches(3.10)]
for j,w in enumerate(widths):
    for i in range(len(basis)):
        tbl.cell(i,j).width = w
for i,row in enumerate(basis):
    for j,val in enumerate(row):
        c = tbl.cell(i,j); c.text = ''
        pp = c.paragraphs[0]; rr = pp.add_run(val); rr.font.size = Pt(8.7)
        pp.paragraph_format.space_after = Pt(1); pp.paragraph_format.space_before = Pt(1)
        if i==0:
            rr.bold = True; rr.font.color.rgb = RGBColor.from_string('FFFFFF')
            set_cell_bg(c,'1A3A5C')
        elif j==0:
            rr.bold = True

para('', space_after=4)
para('The SWBD-PV breakers being absent from the CEL is not itself an impediment: under '
     'ENG-PRC-014 \u00a73, equipment not on the current CEL is brought to PTO by an on-site '
     'witness test, not by listing. The witness test was held and passed (\u00a74.3 '
     'requires a signed witness-test disposition or a signed waiver disposition before '
     'PTO; the signed witness-test disposition is on file).', space_after=6)

# ---- 4. Matters under separate review ----
heading('4.  Matters under separate review (not for this memorandum)')
para('The following four matters are under separate review by other offices. They are '
     'not addressed in this determination, and this Office expresses no view on them; '
     'each remains with the responsible office named below.', space_after=4)
four = [
 ('1. Company RTU and POI recloser \u2014 installation, configuration and commissioning tests',
  'SCADA/EMS Engineering (Marcus Deele) and Distribution Protection Engineering '
  '(N. Achterberg, P.E.). Note: this is part of the \u201cCompany\u2019s facilities '
  'commissioned and accepted\u201d condition of PTO under ISA \u00a76.2.'),
 ('2. POI recloser settings and the protection coordination study',
  'Distribution Protection Engineering (N. Achterberg, P.E.), which issued them and '
  'keeps them outside these records.'),
 ('3. Site queue position',
  'Interconnection Studies (Meera Vellanki), under the weekly queue reports.'),
 ('4. System impact study and its conditions',
  'DER Planning Group (Ivo Grantham), which keeps them outside these records.'),
]
for a,b in four:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(a + '  \u2014  '); r.bold = True; r.font.size = Pt(10)
    r = p.add_run(b); r.font.size = Pt(10)

# ---- 5. Action required ----
heading('5.  What has to be done before PTO, and by whom')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
r = p.add_run('On the in-scope record: nothing.  '); r.bold = True
r = p.add_run('All customer-side prerequisites for PTO \u2014 execution of the ISA, '
  'completion of the DER witness test, and the AHJ\u2019s final approval \u2014 are '
  'complete; the inverter is on the current CEL with its certificate of conformance on '
  'file; and the revenue meter is set and verified. None of these can be or needs to be '
  'undone before 08/04/2025.')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
r = p.add_run('Corwyn Realty Partners: '); r.bold = True
r = p.add_run('no outstanding item on the in-scope record. All customer-side matters are '
  'complete. The Company may, under ISA \u00a711.3, request a certificate of the '
  'customer\u2019s $2,000,000 commercial general liability insurance; no such request is '
  'of record, and insurance is not a \u00a76.2 condition of PTO. No construction-work-order '
  'invoice is carried against the project.')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
r = p.add_run('The four matters in \u00a74: '); r.bold = True
r = p.add_run('each must be settled or confirmed by the responsible office named there '
  'before PTO; that work is under separate review and is not for this memorandum. If any '
  'of those reviews surfaces an item requiring Corwyn\u2019s action, the responsible office '
  'is to flag it through its own channel.')

# ---- 6. Conclusion ----
heading('6.  Conclusion')
para('On the strength of the in-scope record, this Office finds nothing that would warrant '
     'holding Permission to Operate for Corwyn Office Complex PV, and Permission to '
     'Operate can issue on 08/04/2025. This determination is limited to the in-scope '
     'record; the four matters under separate review remain with SCADA/EMS Engineering, '
     'Distribution Protection Engineering, Interconnection Studies, and the DER Planning '
     'Group, and this Office defers to them.', space_after=10)

# ---- signature ----
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
r = p.add_run('Respectfully submitted,'); r.font.size = Pt(10.5)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
r = p.add_run('/s/ M. Halbrook, P.E.'); r.bold = True; r.font.size = Pt(11)
para('Reviewing Engineer \u2014 DER Field Engineering (AFE-1042)', size=10, space_after=0)
para('DER Program Office, Alleniom Utilities', size=10, space_after=0)
para('07/14/2025', size=10, space_after=8)

# ---- document control footer ----
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(0)
pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement('w:pBdr'); top = OxmlElement('w:top')
top.set(qn('w:val'),'single'); top.set(qn('w:sz'),'6'); top.set(qn('w:space'),'1'); top.set(qn('w:color'),'BFBFBF')
pbdr.append(top); pPr.append(pbdr)
para('Doc no. DER-PTO-2025-0629  ·  Rev 0  ·  Date 07/14/2025  ·  Owner: DER Program Office '
     '(Reviewing Engineer)  ·  Record basis: CX-CW-01 Rev 2; WT-0629-01; ISA-Corwyn-Office-Complex; '
     'WEP-25-0317; VX-CC-25-0522; CEL-2025-Q2; ENG-PRC-014 Rev 3; DER-EQP-SOC-PTOH.',
     size=8, color='6B6B6B', space_after=0)

out = '/filesystem/Corwyn_PTO_Memo.docx'
doc.save(out)
print('Saved', out)
