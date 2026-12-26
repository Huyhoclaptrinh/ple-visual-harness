#!/usr/bin/env python3
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# Base style
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.08

# Margins
for s in doc.sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

def para(text='', bold=False, italic=False, size=11, after=6, before=0, align=None, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return p

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.05
    # support a leading bold label before a tab
    if '\t' in text:
        label, rest = text.split('\t', 1)
        r = p.add_run(label)
        r.bold = True
        p.add_run('\t' + rest)
    else:
        p.add_run(text)
    return p

# ---- Letterhead ----
p = para('ALLENIOM UTILITIES — DER PROGRAM OFFICE', bold=True, size=13, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
para('4200 Veldmere Boulevard, Halston, Alleron 01HA', size=9, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
para('(612) 555-0100  ·  der.program@alleniom.com  ·  alleniom.com', size=9, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)

# horizontal rule
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(8)
pPr = p._p.get_or_add_pPr()
pbdr = pPr.makeelement(qn('w:pBdr'), {})
bottom = pbdr.makeelement(qn('w:bottom'), {qn('w:val'):'single', qn('w:sz'):'6', qn('w:space'):'1', qn('w:color'):'1F3864'})
pbdr.append(bottom)
pPr.append(pbdr)

# ---- Date ----
para('July 14, 2025', after=10)

# ---- Recipient ----
para('Imogen Strathe, Project Manager', after=0)
para('Halbray Community Solar LP', after=0)
para('6120 Halbray Road, Kelloway Township, Alleron 07KT', after=0)
para('project office (612) 555-0784', after=10)

# ---- Re ----
p = para(after=10)
r = p.add_run('Re:  '); r.bold = True
r = p.add_run('Pre-PTO backfeed request — Halbray Field Solar Site 3 (PXA-2024-0002), feeder ALN-159')
r.bold = True
p2 = para(after=10)
r = p2.add_run('Requested energization date: 07/29/2025'); r.bold = True

# ---- Salutation ----
para('Dear Ms. Strathe:', after=8)

# ---- Opening ----
para('Thank you for your letter of 07/09/2025, asking Alleniom to energize the step-up transformer and the ac '
     'collection system at Halbray Field Solar Site 3 from feeder ALN-159 on 07/29/2025, under the pre-PTO '
     'backfeed term of your executed Interconnection Service Agreement (ISA-Halbray-Field-Site-3), so that your '
     'contractor can run the inverters\u2019 pre-start checks on utility power with the inverters disabled. This '
     'reply is based on the records as they stand on 07/14/2025.', after=8)

# ---- Plain answer ----
p = para(after=8)
r = p.add_run('Plain answer.  '); r.bold = True
p.add_run('We cannot yet confirm 07/29/2025 unconditionally. One prerequisite on the record is still open: the '
          'Kelloway Township final electrical inspection and approval under permit EP-25-0418. Every other item '
          'the backfeed requires is complete. If that inspection passes and final approval issues before 07/29/2025, '
          'the date is achievable; if it does not, it is not.')

# ---- What is complete ----
p = para(after=6)
r = p.add_run('What is already complete.  '); r.bold = True
p.add_run('Our commissioning record for the site (DER Commissioning Checklist CX-HB-03, Rev 0, 07/14/2025, '
          'coordinator S. Rennick) shows the following in place:')

bullet('Interconnection Service Agreement.\tISA-Halbray-Field-Site-3 was executed on 11/18/2024 and includes the '
       'pre-PTO backfeed term. Your written request of 07/09/2025 invokes it; the backfeed is therefore a '
       'contractual option the Company may perform. Under that term the generating facility stays disabled and '
       'does not operate in parallel during the backfeed, and Distribution Operations performs the switching '
       'under its own switching order.')
bullet('Construction.\tYou report construction complete on 07/03/2025. The construction record (Equipment '
       'Schedule E-201 Rev B, Inverter Skid Schedule E-301 Rev B, and the auxiliary-power and tracker-row wiring '
       'schedules, all by Tamsworth Electrical Constructors Inc., dated 06/20/2025) is consistent with a complete '
       '2.3 MW ac (2,300 kW) facility: four inverter skids of 575 kW each (two Nordreem NG-XT-225 and one '
       'Nordreem NG-XT-125 per skid), on an 800 V ac collection system to switchboard CSB-1, the 2,500 kVA, '
       '13.2 kV\u2013800Y/462 V step-up transformer T-1 with its 13.2 kV primary switch, and arc-flash and equipment '
       'labeling applied 07/02/2025.')
bullet('Utility RTU.\tInstalled and end-to-end point-to-point tested, and accepted by SCADA/EMS Engineering '
       '(Marcus Deele) on 07/02/2025 (TCS-02 \u00a73.6).')
bullet('POI recloser settings and protection coordination study.\tIssued by Distribution Protection Engineering '
       '(N. Achterberg, P.E.) on 06/16/2025 (DPS-07 \u00a75.1).')
bullet('POI recloser site acceptance.\tItems 1 to 7 complete and accepted in writing by Distribution Protection '
       'Engineering (N. Achterberg, P.E.) on 07/07/2025 (DPS-07 \u00a76.2).')
bullet('Revenue meter.\tRM-0002 set by Alleniom Metering on 07/08/2025.')
bullet('Inverter certified-equipment listing.\tThe eight NG-XT-225 and four NG-XT-125 inverters are listed on the '
       'current Certified Equipment List, CEL-2025-Q2 (Nordreem Grid; UL 1741-SB), so the inverter listing check is '
       'satisfied (ENG-PRC-014 \u00a74.1).')

para('Halbray does not appear on either of our equipment-hold rosters \u2014 the SOC PTO-Hold Log '
     '(DER-EQP-SOC-PTOH, telemetry-based refusals of permission to operate) or the Completed Sites Awaiting '
     'Utility Equipment register (DER-EQP-COMPL) \u2014 confirming that the utility-owned RTU and POI recloser are '
     'installed and accepted, not outstanding.', after=8)

# ---- The one item in the way ----
p = para(after=6)
r = p.add_run('The one item that stands in the way \u2014 and what it rests on.  '); r.bold = True
p.add_run('The Kelloway Township final electrical inspection under permit EP-25-0418 has not yet been performed. '
          'The permit, issued 05/12/2025 to permit holder Tamsworth Electrical Constructors Inc. (Alleron '
          'Electrical Contractor Lic. #EC-11847) for property owner Halbray Community Solar LP, covers the '
          '2.3 MW ac ground-mounted photovoltaic system \u2014 four inverter skids, the ac collection system, the '
          '2,500 kVA pad-mounted step-up transformer and its 13.2 kV interconnection. The backfeed energizes the '
          'step-up transformer and the ac collection system, both within that scope. The permit states plainly: '
          '\u201cNo permitted work shall be energized before final approval,\u201d under NFPA 70 (National Electrical '
          'Code, 2023 edition) as adopted by Township Ordinance 2024-03. You report the final inspection is booked '
          'for 07/24/2025, and our commissioning checklist records the same \u2014 status \u201cBooked for '
          '07/24/2025.\u201d As of 07/14/2025 the inspection has not occurred and no final approval is on file. '
          '(The final-approval document dated 07/02/2025 in our correspondence is for a different site \u2014 '
          'Wrenford, permit WEP-25-0317 \u2014 and does not bear on Halbray.) Energizing on 07/29/2025 before that '
          'approval would put the Company and your contractor in violation of the Township permit and the 2023 NEC '
          'it adopts, so we will not do it.')

# ---- What has to be done ----
p = para(after=6)
r = p.add_run('What has to be done, and by whom.  '); r.bold = True
p.add_run('The permit holder \u2014 Tamsworth Electrical Constructors Inc. \u2014 must complete the final electrical '
          'inspection booked for 07/24/2025 with the Kelloway Township Building Department (Graham Telford, '
          'Electrical Inspector) and obtain final approval. You, as the property owner and interconnection '
          'customer, should then forward that final approval to the DER Program Office. Once final approval is on '
          'the record, Alleniom can proceed: Distribution Operations will perform the backfeed switching under its '
          'own switching order. So the path to 07/29/2025 is: pass the 07/24/2025 inspection, obtain the '
          'Township\u2019s final approval, and get it to us in time for the switching window.')

# ---- Items under separate review ----
p = para(after=6)
r = p.add_run('Items under separate review.  '); r.bold = True
p.add_run('The following are being finalized under separate review and are not, on the records I reviewed, the '
          'item standing in the way of the backfeed; I note them so you have the full picture:')

bullet('Utility RTU and POI recloser\u2014under review with SCADA/EMS Engineering and Distribution Protection '
       'Engineering, who have accepted them (accepted 07/02/2025 and 07/07/2025 on the commissioning record).')
bullet('Recloser settings and protection coordination study\u2014with Distribution Protection Engineering, which '
       'issued them (06/16/2025) and retains them outside these records.')
bullet('Backfeed switching\u2014with Distribution Operations, under its own switching order.')
bullet('Queue position\u2014with Meera Vellanki under the weekly queue reports.')
bullet('System impact study and its conditions\u2014with Interconnection Studies, which retains them outside '
       'these records.')

para('Two further commissioning items \u2014 the on-site witness test determination and the System Operations '
     'Center\u2019s confirmation of live telemetry \u2014 fall due at the permission-to-operate request, not at the '
     'backfeed, and remain open as expected; they do not block the backfeed.', after=8)

# ---- Bottom line ----
p = para(after=8)
r = p.add_run('Bottom line.  '); r.bold = True
p.add_run('The backfeed is contractually available to you and the engineering and metering are ready; the single '
          'open gate is the Kelloway Township final approval under permit EP-25-0418. Please have Tamsworth '
          'complete the 07/24/2025 inspection and send us the Township\u2019s final approval as soon as it issues. '
          'Provided we have it before 07/29/2025, we will confirm the date and coordinate the switching with '
          'Distribution Operations. If the inspection does not pass, or if approval arrives too late for the '
          '07/29/2025 window, we will work with you on the next available date.')

para('Please direct the final approval and any questions to the DER Program Office, der.program@alleniom.com or '
     '(612) 555-0100.', after=10)

# ---- Signature ----
para('Sincerely,', after=10)
para('S. Rennick', after=0)
para('Commissioning Coordinator, DER Program Office', after=0)
para('Alleniom Utilities', after=0)
para('der.program@alleniom.com  ·  (612) 555-0100', after=0)

doc.save('/filesystem/Halbray_Backfeed_Reply.docx')
print('Saved /filesystem/Halbray_Backfeed_Reply.docx')
