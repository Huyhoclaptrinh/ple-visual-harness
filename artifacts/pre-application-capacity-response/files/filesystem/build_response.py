#!/usr/bin/env python3
"""Build the DER Program Office pre-application response for Feeder ALN-108."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

RESP_DATE = "07/14/2025"
OUT = "/filesystem/ALN-108_PreApplication_Response.docx"

doc = Document()

# ---- base styles ----
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.08

def set_cell_bg(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    return h

def para(text, bold=False, italic=False, size=None, align=None, space_after=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p

def kv_table(rows, col0_w=1.7, col1_w=5.0):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for k, v in rows:
        row = t.add_row().cells
        row[0].width = Inches(col0_w)
        row[1].width = Inches(col1_w)
        pk = row[0].paragraphs[0]
        rk = pk.add_run(str(k))
        rk.bold = True
        rk.font.size = Pt(9.5)
        set_cell_bg(row[0], "E8EDF3")
        pv = row[1].paragraphs[0]
        rv = pv.add_run(str(v))
        rv.font.size = Pt(9.5)
    return t

# =====================================================================
# LETTERHEAD
# =====================================================================
lp = doc.add_paragraph()
lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = lp.add_run("ALLENIOM UTILITIES — DER PROGRAM OFFICE")
r.bold = True
r.font.size = Pt(13)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
lp2 = doc.add_paragraph()
r = lp2.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA · (612) 555-0100 · der.program@alleniom.com · alleniom.com")
r.font.size = Pt(8.5)
r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
lp2.paragraph_format.space_after = Pt(8)

# horizontal rule
hr = doc.add_paragraph()
pPr = hr._p.get_or_add_pPr()
pbdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "1F3A5F")
pbdr.append(bottom)
pPr.append(pbdr)
hr.paragraph_format.space_after = Pt(8)

para("PRE-APPLICATION CAPACITY CONFIRMATION — RESPONSE AND CASE FILE", bold=True, size=12)
para("Feeder ALN-108 (Elderpine substation, 13.2 kV, pure-generation) · Northline Renewables LLC · 3 MW pure-generation project",
     italic=True, size=9.5)

# Document control table
kv_table([
    ("Doc no.", "CORR-PREAPP-ALN-108-2025-0714"),
    ("Rev", "0"),
    ("Date", RESP_DATE),
    ("Owner", "DER Program Office"),
    ("Prepared by", "DER Program Office (der.program@alleniom.com)"),
    ("Subject", "Pre-Application Capacity Confirmation Response — Feeder ALN-108 — Northline Renewables LLC "
                "(3 MW pure-generation); request dated 07/02/2025"),
    ("Classification", "Program correspondence / case file"),
    ("Request of record", "2025-07-02_PreApp_Request_ALN-108.pdf (Northline Renewables LLC, signed 07/02/2025)"),
    ("Records anchor date", "07/14/2025 (DER Program records as they stand on this date)"),
    ("Response deadline context", "Issued in advance of the 08/15/2025 Alleron Municipal League response (DIR-2025-0627 / RA-2025-07-01)"),
])
doc.add_paragraph().paragraph_format.space_after = Pt(2)

# =====================================================================
# PART A — RESPONSE TO NORTHLINE
# =====================================================================
add_heading("Part A — Response to Northline Renewables LLC", level=1)

para("To:\tPeter Ashford, Director of Project Development, Northline Renewables LLC", size=10)
para("\tpeter.ashford@northlinerenewables.com · (612) 555-1826", size=10)
para("From:\tDER Program Office, Alleniom Utilities", size=10)
para("Date:\t" + RESP_DATE, size=10)
para("Re:\tPre-Application Request — 3 MW pure-generation project on Feeder ALN-108 "
     "(Elderpine substation service area); request dated 07/02/2025", size=10)

para("Dear Mr. Ashford,", )

para("Thank you for your pre-application request of July 2, 2025, in which you ask the DER Program "
     "Office to confirm in writing that the 3.0 MW available capacity published for Feeder ALN-108 "
     "remains current, to identify any conditions or upgrade indications that would apply to a 3 MW "
     "project at this location, and to schedule a pre-application dialogue. We have reviewed your "
     "request against the published Feeder Hosting Capacity Map (HCM-2024-Q2, published 05/15/2024), "
     "the Distribution Planning interim update for Feeder ALN-108 (PLN-ALN-108-2024-10, Rev 1, dated "
     "10/15/2024), and the DER Program Office active-queue register as of 07/14/2025. Our response to "
     "each of your three requested items follows.")

para("1.  Written confirmation of currently available capacity on Feeder ALN-108 at the requested 3 MW nameplate.",
     bold=True)
para("We are not able to confirm that the 3.0 MW published figure remains current. The 3.0 MW value is "
     "the published available capacity of record on HCM-2024-Q2 (05/15/2024) for Feeder ALN-108 (Elderpine "
     "substation, 13.2 kV, pure-generation category, last planning study 04/2024), and it remains the "
     "figure shown on the published map because no republication has occurred since 05/15/2024. However, "
     "the published map's own applicability note states that published values do not reflect "
     "interconnection-queue activity recorded after the publication date, and that a pre-application "
     "capacity response is prepared against the published value as adjusted for queue entries added "
     "since publication. Applying that published methodology, the 3.0 MW figure does not reflect the "
     "current state of the feeder.")
para("Distribution Planning's interim update (PLN-ALN-108-2024-10, Rev 1, 10/15/2024) had already reduced "
     "the working interim available capacity to 1.8 MW, after netting one post-publication pure-generation "
     "queue addition on ALN-108 — PXA-2024-0231 (Grantwyck Solar LLC, 1.2 MW, queued 09/18/2024) — against "
     "the published 3.0 MW. Since that interim study, a further pure-generation application has been queued "
     "on ALN-108 — PXA-2025-0044 (Cindermere Renewables LLC, 1.0 MW, queued 02/06/2025, currently in "
     "technical screening) — which post-dates the 10/15/2024 study and is not reflected in its 1.8 MW "
     "interim figure. Under the same published methodology, and under the interim study's own reissuance "
     "trigger, that entry must be netted. The current interim working available capacity is therefore "
     "approximately:")

# calculation block (monospace, indented)
calc = doc.add_paragraph()
calc.paragraph_format.left_indent = Inches(0.4)
calc.paragraph_format.space_after = Pt(4)
rc = calc.add_run("3.0 MW  (published available capacity, HCM-2024-Q2, 05/15/2024)\n"
                  "– 1.2 MW  (PXA-2024-0231 Grantwyck Solar LLC, queued 09/18/2024 — netted in PLN-ALN-108-2024-10 Rev 1)\n"
                  "– 1.0 MW  (PXA-2025-0044 Cindermere Renewables LLC, queued 02/06/2025 — post-study addition)\n"
                  "───────\n"
                  "≈ 0.8 MW  current interim working available capacity (as of 07/14/2025)")
rc.font.name = "Consolas"
rc.font.size = Pt(9.5)

para("Two earlier ALN-108 applications — PXA-2023-0894 (Ravenford Data Services, 1.1 MW, ISA executed) and "
     "PXA-2024-0091 (Fenwyn Industries Corp, 690 kW, construction) — were queued before the 05/15/2024 "
     "publication and are already reflected in the published 3.0 MW baseline; consistent with the interim "
     "study's methodology they are not netted a second time. No ALN-108 application has been withdrawn since "
     "publication, so all of the above remain in the active queue and continue to hold feeder-headroom "
     "allocations (DIS-01 Rev 4 §7).")
para("On that basis, a 3.0 MW pure-generation interconnection exceeds the current interim available capacity "
     "on Feeder ALN-108 by approximately 2.2 MW, and we cannot confirm that 3.0 MW remains available. We "
     "recognize that your project was deliberately sized to sit at, rather than above, the published 3.0 MW "
     "figure; regrettably, the figure you relied on had already been superseded for working purposes by the "
     "10/15/2024 Distribution Planning interim update (1.8 MW) and, as of 02/06/2025, by the additional "
     "Cindermere queue entry (≈0.8 MW). Both of those developments pre-date your 07/02/2025 request.")

para("2.  Any known conditions, restrictions, or upgrade indications.", bold=True)
para("Feeder ALN-108 is flagged by Distribution Planning for a priority feeder-level re-study under the "
     "Hosting Capacity Map's published refresh-prioritization criteria (earliest pending "
     "pre-application/application date, capacity requested relative to published headroom, and "
     "pure-generation weighting). The 10/15/2024 interim study recommended that a refreshed feeder-level "
     "planning study be scheduled in advance of the next quarterly map refresh. Until that re-study is "
     "complete, the ≈0.8 MW figure is a working interim reference only; it is not a substitute for a full "
     "feeder-level planning study, and it is subject to revision upon re-study, further queue additions, or "
     "withdrawals. Any formal interconnection application of consequential size on ALN-108 — including one "
     "at or near the current interim figure — will require a full feeder-level planning study following "
     "standard Distribution Planning methodology, and may identify upgrade indications (thermal, voltage, "
     "or protection) not captured by the interim nameplate netting. A 3.0 MW project, in particular, would "
     "not be supportable on current headroom and would be expected to require system upgrades and/or a "
     "revised scope, the extent of which can only be established through that study.")
para("We also note, for completeness, that a pre-application request does not establish a queue position and "
     "does not reserve or hold feeder headroom. Under the Company's APUC-filed interconnection tariff, a "
     "queue position is established only on a complete application (Tariff §12.3), and applications are "
     "processed in queue order on a nondiscriminatory basis (Tariff §12.7). The current interim available "
     "capacity is therefore available to whatever complete application is next in queue order; it is not "
     "reserved to this request. A 3.0 MW project falls within the Program's medium-scale DER class "
     "(1–5 MW) at Tariff §12.2 and within the Program scope threshold (≥500 kW).")

para("3.  Scheduling of a pre-application dialogue.", bold=True)
para("We welcome a pre-application dialogue and will convene a meeting with Distribution Planning and the "
     "DER Program Office. Given the material change to the working capacity figure, we recommend that the "
     "dialogue occur before you finalize project sizing, and that Distribution Planning's confirmation of the "
     "interim position be obtained first. Please contact the DER Program Office at "
     "der.program@alleniom.com or (612) 555-0100 to schedule; we will coordinate Distribution Planning's "
     "participation (contact: June Halloway, Distribution Planning Engineer).")
para("We regret that we cannot give you the confirmation you sought at the 3.0 MW figure, and we want to be "
     "direct about it so that you can resize the project or await the feeder re-study before committing "
     "further. We are committed to working with you in good faith through the pre-application dialogue and "
     "the subsequent formal application process.")

sig = doc.add_paragraph()
sig.paragraph_format.space_before = Pt(6)
rs = sig.add_run("Respectfully,\n\nDER Program Office\nAlleniom Utilities\n"
                 "der.program@alleniom.com · (612) 555-0100")
rs.font.size = Pt(10)

doc.add_page_break()

# =====================================================================
# PART B — DETERMINATIONS AND BASIS
# =====================================================================
add_heading("Part B — Engineering Determinations and Basis", level=1)
para("Each determination below states the call made, one way or the other, together with the basis relied "
     "on. Determinations are recorded against the DER Program records as they stand at 07/14/2025.")

det_rows = [
    ("1", "Does the published 3.0 MW available capacity for Feeder ALN-108 remain current as of 07/14/2025?",
     "NO — not current.",
     "HCM-2024-Q2 (05/15/2024) Applicability note: published values do not reflect queue activity recorded "
     "after the publication date; a pre-application capacity response is prepared against the published value "
     "as adjusted for queue entries added since publication. PLN-ALN-108-2024-10 Rev 1 (10/15/2024): interim "
     "figure 1.8 MW after netting PXA-2024-0231 (1.2 MW). Active Queue Report as of 07/14/2025: PXA-2025-0044 "
     "(1.0 MW) added post-study (02/06/2025). The 3.0 MW figure has not been the working figure since "
     "10/15/2024 and was further eroded as of 02/06/2025 — both before the 07/02/2025 request."),
    ("2", "What is the current interim working available capacity on Feeder ALN-108?",
     "Approximately 0.8 MW (3.0 − 1.2 − 1.0).",
     "Straight-line nameplate netting per the PLN-ALN-108-2024-10 Rev 1 methodology (3.0 MW − 1.2 MW = 1.8 MW), "
     "carried forward by netting the one post-study addition PXA-2025-0044 (1.0 MW, queued 02/06/2025). "
     "Pre-publication entries PXA-2023-0894 (1.1 MW) and PXA-2024-0091 (690 kW) are already in the published "
     "3.0 MW baseline and are not re-netted. Withdrawal Notice Log and On-Hold Queue as of 07/14/2025 show no "
     "ALN-108 withdrawal; all four ALN-108 active-queue entries continue to hold headroom."),
    ("3", "Is the 3.0 MW pure-generation request supportable on current feeder headroom?",
     "NO — exceeds by ≈ 2.2 MW.",
     "Requested 3.0 MW-AC interconnection (≈3.9 MW-DC) vs. ≈0.8 MW interim available. The request would not "
     "pass the published capacity screen absent a feeder re-study showing additional headroom or system "
     "upgrades. The interim nameplate netting is not a substitute for a full feeder-level planning study."),
    ("4", "Are there conditions, restrictions, or upgrade indications?",
     "YES.",
     "PLN-ALN-108-2024-10 Rev 1 §5: feeder flagged for priority re-study under the HCM refresh-prioritization "
     "criteria; full feeder-level planning study required for any consequential application; interim figure "
     "subject to revision upon re-study, further queue additions, or withdrawals. Tariff §12.2: 3 MW = "
     "medium-scale DER (1–5 MW), in Program scope (≥500 kW). DIS-01 Rev 4 §7: queued/executed applications "
     "hold feeder-headroom allocations, released only on withdrawal and then available to subsequent "
     "applications in queue order."),
    ("5", "Does the pre-application establish a queue position or reserve feeder headroom for Northline?",
     "NO.",
     "Tariff §12.3: a queue position is established only on a complete application (the pre-application is "
     "not a complete application). Tariff §12.7: applications are processed in queue order on a "
     "nondiscriminatory basis. DIR-2025-0627: no queue-date inheritance and no informal reservation outside "
     "what the tariff and program policy permit. The current interim headroom is available to the next "
     "complete application in queue order; it is not reserved to this request."),
    ("6", "Should the capacity figure be confirmed against the current feeder state before external communication?",
     "YES — and it has been.",
     "Tasking memo RA-2025-07-01 §3.7: before any capacity figure from the published hosting-capacity map is "
     "communicated externally, confirm that it reflects the current state of the affected feeder, and "
     "request a priority refresh from Distribution Planning under the published refresh-prioritization "
     "criteria. This response applies that requirement: the published 3.0 MW was confirmed against the "
     "10/15/2024 interim study and the 07/14/2025 active queue before any figure was stated to Northline."),
    ("7", "Is a standards/procedural conflict present requiring an ERP-9 referral?",
     "NO.",
     "The project's DER category (pure generation) matches the feeder's published category (pure generation); "
     "no DIS-01/DPS-07 conflict is implicated at the pre-application stage. ERP-9 Rev 2 (Form ER-11) applies "
     "only to standards conflicts encountered at screening or design; none is identified here. No referral "
     "is required to issue this capacity-confirmation response."),
    ("8", "Should the Distribution Planning interim study be reissued to reflect the post-study addition?",
     "YES — reissue/supersede required.",
     "PLN-ALN-108-2024-10 Rev 1 states the document should be reissued or superseded if any further queue "
     "activity on ALN-108 arises before the next quarterly map refresh. PXA-2025-0044 (1.0 MW, queued "
     "02/06/2025) is such an activity. Logged as follow-up FU-1."),
]

t = doc.add_table(rows=1, cols=4)
t.style = "Table Grid"
hdr = t.rows[0].cells
heads = ["No.", "Question / Determination", "Call (one way or the other)", "Basis relied on"]
widths = [Inches(0.35), Inches(2.05), Inches(1.25), Inches(3.05)]
for i, h in enumerate(heads):
    hdr[i].width = widths[i]
    p = hdr[i].paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    set_cell_bg(hdr[i], "1F3A5F")
for n, q, call, basis in det_rows:
    cells = t.add_row().cells
    for i, val in enumerate([n, q, call, basis]):
        cells[i].width = widths[i]
        p = cells[i].paragraphs[0]
        r = p.add_run(val)
        r.font.size = Pt(8.5)
        if i == 2:
            r.bold = True
        if i == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph().paragraph_format.space_after = Pt(2)
para("Note on the published figure. The 3.0 MW value remains the published available capacity of record on "
     "HCM-2024-Q2; it has not been superseded by map republication, so the published map itself continues to "
     "show 3.0 MW. The determination above concerns whether that published figure remains current for the "
     "purpose of a pre-application capacity response, and it does not. Consistent with the map's own "
     "applicability note, the response is prepared against the published value as adjusted for queue entries "
     "added since publication.", italic=True, size=9)

doc.add_page_break()

# =====================================================================
# PART C — CASE TRACKING RECORD
# =====================================================================
add_heading("Part C — Case Tracking Record (Program Office)", level=1)
para("The following entries record the disposition of the request's case in the Program Office case "
     "tracking, the follow-up the response requires, and the case closure.")

add_heading("C.1  Case intake", level=2)
kv_table([
    ("Case No.", "PREAPP-2025-ALN-108"),
    ("Intake date", "07/02/2025 (received at der.program@alleniom.com)"),
    ("Requester", "Peter Ashford, Director of Project Development, Northline Renewables LLC"),
    ("Subject", "Pre-application capacity confirmation — 3 MW pure generation, Feeder ALN-108 "
                "(Elderpine substation service area), in-service target Q4 2026"),
    ("DER category", "Pure generation (front-of-meter, export-only)"),
    ("Requested response items", "(1) written confirmation that 3.0 MW remains current; (2) conditions/"
                                 "restrictions/upgrade indications; (3) scheduling of a pre-application dialogue"),
    ("Request of record", "2025-07-02_PreApp_Request_ALN-108.pdf (signed 07/02/2025)"),
    ("Records reviewed", "HCM-2024-Q2 (05/15/2024); PLN-ALN-108-2024-10 Rev 1 (10/15/2024); Active Queue "
                          "Report as of 07/14/2025; Withdrawal Notice Log & On-Hold Queue as of 07/14/2025; "
                          "RA-2025-07-01 §3.7; DIR-2025-0627; Tariff §12.2 / §12.3 / §12.7; DIS-01 Rev 4 §7"),
])

add_heading("C.2  Disposition recorded on the case (the call)", level=2)
para("Capacity figure NOT confirmed at 3.0 MW. The published 3.0 MW (HCM-2024-Q2, 05/15/2024) remains the "
     "published value of record on the map but is not current. The current interim working available "
     "capacity on Feeder ALN-108 is approximately 0.8 MW, computed as 3.0 MW − 1.2 MW (PXA-2024-0231, "
     "post-publication, netted in PLN-ALN-108-2024-10 Rev 1) − 1.0 MW (PXA-2025-0044, post-study addition). "
     "The 3.0 MW request exceeds current headroom by approximately 2.2 MW and is not supportable on current "
     "feeder headroom. The pre-application does not establish a queue position and does not reserve "
     "headroom. Northline is directed to Distribution Planning for confirmation of the interim position and "
     "for the pre-application dialogue; the project should be resized to the interim figure (or below) or "
     "await the feeder re-study before further commitment. Written response issued to Northline (Part A).",
     size=9.5)

add_heading("C.3  Follow-up log (actions the response requires)", level=2)
fu_rows = [
    ("FU-1", "07/14/2025", "DER Program Office → Distribution Planning (J. Halloway)",
     "Request a priority feeder-level re-study / HCM refresh for ALN-108 under the published "
     "refresh-prioritization criteria; reissue/supersede PLN-ALN-108-2024-10 Rev 1 to reflect the "
     "PXA-2025-0044 (1.0 MW, 02/06/2025) post-study addition (the study's own reissuance trigger).",
     "Open"),
    ("FU-2", "07/14/2025", "DER Program Office",
     "Obtain Distribution Planning's written confirmation of the interim ≈0.8 MW position before any "
     "further external reliance on an ALN-108 capacity figure (RA-2025-07-01 §3.7).",
     "Open (pending FU-1)"),
    ("FU-3", "07/14/2025", "DER Program Office",
     "Convene the pre-application dialogue meeting with Distribution Planning and the DER Program Office "
     "for Northline; coordinate scheduling on Northline's contact.",
     "Open (awaiting Northline scheduling reply)"),
    ("FU-4", "07/14/2025", "DER Program Office / Interconnection Studies",
     "On receipt of any formal application from Northline for ALN-108, process under Tariff §12.3 "
     "(complete-application queue position) and §12.7 (queue-order) and trigger a full feeder-level "
     "planning study; no informal reservation or queue-date inheritance.",
     "Open (contingent on application filing)"),
]
ft = doc.add_table(rows=1, cols=5)
ft.style = "Table Grid"
fheads = ["Ref", "Date", "Owner", "Action", "Status"]
fwidths = [Inches(0.5), Inches(0.8), Inches(1.5), Inches(3.3), Inches(1.1)]
for i, h in enumerate(fheads):
    c = ft.rows[0].cells[i]
    c.width = fwidths[i]
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    set_cell_bg(c, "1F3A5F")
for row in fu_rows:
    cells = ft.add_row().cells
    for i, val in enumerate(row):
        cells[i].width = fwidths[i]
        r = cells[i].paragraphs[0].add_run(val)
        r.font.size = Pt(8.5)
        if i == 0:
            r.bold = True
para("Follow-ups FU-1 through FU-4 remain open as tracked actions arising from the response. They are "
     "logged here on the request's case; the case itself is closed at C.4 with the disposition recorded.",
     italic=True, size=8.5)

add_heading("C.4  Case closure", level=2)
kv_table([
    ("Case No.", "PREAPP-2025-ALN-108"),
    ("Status", "CLOSED"),
    ("Closure date", RESP_DATE),
    ("Closed by", "DER Program Office"),
    ("Closure summary", "Pre-application capacity-confirmation request for Feeder ALN-108 (Northline "
                        "Renewables LLC, 3 MW pure generation, request 07/02/2025) reviewed and disposed. "
                        "The published 3.0 MW figure was not confirmed; the current interim working available "
                        "capacity was determined at approximately 0.8 MW on the basis of HCM-2024-Q2 "
                        "(05/15/2024), PLN-ALN-108-2024-10 Rev 1 (10/15/2024), and the Active Queue Report as "
                        "of 07/14/2025. Written response issued to Northline (Part A); each determination and "
                        "its basis recorded (Part B). Follow-ups FU-1 through FU-4 logged and remain open as "
                        "tracked actions; the request case is closed with disposition recorded. No standards "
                        "conflict requiring ERP-9 referral; no queue position or headroom reservation created."),
])

doc.add_page_break()

# =====================================================================
# PART D — RECORDS RELIED UPON
# =====================================================================
add_heading("Part D — Records Relied Upon", level=1)
para("The following DER Program records, as they stand at 07/14/2025, were relied upon for the "
     "determinations in this response. Revision hygiene observed: superseded or archived records were not "
     "used as governing criteria; the current published map and the current interim planning study govern.")

refs = [
    ("2025-07-02_PreApp_Request_ALN-108.pdf", "Northline Renewables LLC pre-application request, signed 07/02/2025 "
        "(request of record; cites HCM-2024-Q2 published 05/15/2024)."),
    ("Hosting_Capacity_Map_Export_2024-05-15.xlsx (HCM-2024-Q2, Rev 1, 05/15/2024)",
     "Published Feeder Hosting Capacity Map; Title Block (Applicability and Refresh-prioritization criteria) "
     "and Feeder Capacity tab — ALN-108: Elderpine, 13.2 kV, pure generation, last study 04/2024, published "
     "available capacity 3.0 MW."),
    ("2024-10-15_ALN-108_Planning_Study.docx (PLN-ALN-108-2024-10, Rev 1, 10/15/2024)",
     "Distribution Planning interim update; identifies PXA-2024-0231 (1.2 MW, queued 09/18/2024) as the sole "
     "post-publication addition; interim netted available capacity 1.8 MW; reissuance trigger stated."),
    ("2025-07-14_Active_Queue_Report.xlsx (as of 07/14/2025)",
     "Active queue; four ALN-108 entries: PXA-2023-0894 (1.1 MW, ISA executed), PXA-2024-0091 (690 kW, "
     "construction), PXA-2024-0231 (1.2 MW, system impact study), PXA-2025-0044 (1.0 MW, technical screening)."),
    ("Queue/Withdrawal_Notice_Log.xlsx and Queue/2025-07-14_On_Hold_Queue_Report.xlsx (as of 07/14/2025)",
     "Confirm no ALN-108 application withdrawn or on hold since publication; all ALN-108 entries remain "
     "active and hold headroom allocations."),
    ("2025-07-01_RegAffairs_Tasking_Memo.docx (RA-2025-07-01, Rev 1, 07/01/2025)",
     "§3.7 Hosting-capacity corrections — confirm any published hosting-capacity figure reflects the current "
     "state of the affected feeder before external communication; request a priority refresh from "
     "Distribution Planning under the refresh-prioritization criteria."),
    ("2025-06-27_Backlog_Review_Directive.docx (DIR-2025-0627, Rev 1, 06/27/2025)",
     "Backlog review; 08/15/2025 League response and 09/10/2025 APUC briefing; tariff-defensibility and "
     "no informal reservation / queue-date inheritance outside tariff and program policy."),
    ("Tariff_Excerpt_S12_Interconnection.pdf (APUC-filed Tariff, Vol. III, §12, effective 03/01/2024)",
     "§12.2 scope (≥500 kW; 1–5 MW medium-scale); §12.3 queue position on complete application only; "
     "§12.7 nondiscriminatory queue-order processing."),
    ("DIS-01_Rev4_DER_Interconnection_Standard.pdf (DIS-01 Rev 4, effective 03/01/2024)",
     "§7: withdrawal of an executed ISA releases related feeder-headroom allocations, available to "
     "subsequent applications in queue order (queued applications hold headroom allocations)."),
    ("DER_Program_Contact_Directory.xlsx (as of 07/2025)",
     "Program and Distribution Planning contacts (June Halloway, Distribution Planning Engineer) for "
     "follow-up routing."),
]
for name, desc in refs:
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(name + " — ")
    r.bold = True
    r.font.size = Pt(9)
    r2 = p.add_run(desc)
    r2.font.size = Pt(9)

para("")
para("End of document — DER Program Office pre-application response and case file, "
     "CORR-PREAPP-ALN-108-2025-0714 Rev 0, " + RESP_DATE + ".", italic=True, size=8.5)

doc.save(OUT)
print("SAVED:", OUT, os.path.getsize(OUT), "bytes")
