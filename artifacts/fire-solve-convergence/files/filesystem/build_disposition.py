#!/usr/bin/env python3
# Build CFDME-2025-041_transient_solve_disposition_revA.docx
import math
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------- computed values (all verified in companion calc) ----------
D   = 3.0
f   = 1.5*D**-0.5            # 0.866025 Hz
T   = 1.0/f                  # 1.154701 s
wInt= round(T/25, 6)         # 0.046188 s  (largest, 25 samples/period)
endTime = 8.0 + 20*T        # 31.0940 s   (shortest)
wc_study = 5 + 45/60.0      # 5.75 h (fine-grid study, t=40 s)
t_study  = 40.0
wc_one   = wc_study*endTime/t_study
wc_full  = 6*wc_one
a3_h     = 6 + 41/60.0
dev_pct  = abs(T-1.15)/T*100

def hhmm(h):
    return "%dh %dm" % (int(h), round((h-int(h))*60))

doc = Document()

# ---- base style ----
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10.5)

def set_cell_bg(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'),'clear'); shd.set(qn('w:color'),'auto'); shd.set(qn('w:fill'),hexcolor)
    tcPr.append(shd)

def add_para(text='', bold=False, italic=False, size=10.5, after=6, before=0, align=None, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    if align: p.alignment = align
    r = p.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    return p

def heading(num, text, size=12):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    r = p.add_run("%s  %s" % (num, text)); r.bold=True; r.font.size=Pt(size)
    r.font.color.rgb = RGBColor(0x1F,0x3A,0x5F)
    # bottom border
    pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom'); bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'6'); bottom.set(qn('w:space'),'2'); bottom.set(qn('w:color'),'1F3A5F')
    pbdr.append(bottom); pPr.append(pbdr)
    return p

def subhead(text, size=10.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text); r.bold=True; r.font.size=Pt(size)
    r.font.color.rgb = RGBColor(0x33,0x33,0x33)
    return p

def bullet(text, bold_lead=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(2)
    if bold_lead:
        r=p.add_run(bold_lead); r.bold=True
    p.add_run(text)
    return p

def codeblock(lines):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6); p.paragraph_format.space_before=Pt(2)
    p.paragraph_format.left_indent = Inches(0.2)
    r = p.add_run("\n".join(lines))
    r.font.name='Consolas'; r.font.size=Pt(8.5)
    rPr = r._r.get_or_add_rPr(); rf=OxmlElement('w:rFonts'); rf.set(qn('w:ascii'),'Consolas'); rf.set(qn('w:hAnsi'),'Consolas'); rPr.append(rf)
    # light shading
    pPr=p._p.get_or_add_pPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:val'),'clear'); shd.set(qn('w:color'),'auto'); shd.set(qn('w:fill'),'F2F2F2'); pPr.append(shd)
    return p

def make_table(headers, rows, widths=None, hdr_bg='1F3A5F'):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    hdr = t.rows[0].cells
    for i,h in enumerate(headers):
        hdr[i].text=''
        rp=hdr[i].paragraphs[0].add_run(h); rp.bold=True; rp.font.size=Pt(9); rp.font.color.rgb=RGBColor(0xFF,0xFF,0xFF)
        set_cell_bg(hdr[i], hdr_bg)
    for row in rows:
        cells = t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text=''
            rr=cells[i].paragraphs[0].add_run(str(val)); rr.font.size=Pt(9)
    if widths:
        for i,w in enumerate(widths):
            for r in t.rows:
                r.cells[i].width = Inches(w)
    return t

# ============================================================ LETTERHEAD
add_para('THE CFD ME   |   Tucson, Arizona   |   AZ PE #48213', bold=True, size=11, after=0, color=(0x1F,0x3A,0x5F))
p = doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
r=p.add_run('4820 E River Rd, Suite 220, Tucson, AZ 85718  |  The CFD Mechanical Engineer, LLC'); r.font.size=Pt(8.5); r.italic=True
# rule
pr=doc.add_paragraph(); pr.paragraph_format.space_after=Pt(6)
pPr=pr._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); b=OxmlElement('w:bottom'); b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'12'); b.set(qn('w:space'),'1'); b.set(qn('w:color'),'1F3A5F'); pbdr.append(b); pPr.append(pbdr)

# ---- title block ----
add_para('TECHNICAL NOTE — TRANSIENT SOLVE DISPOSITION', bold=True, size=14, after=2, color=(0x1F,0x3A,0x5F))
add_para('Third steady-solve attempt, Ocotillo WUI desert-fire case  |  rev A', bold=True, size=11, after=8)

meta = make_table(
    ['Field','Entry'],
    [['Project number','CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1'],
     ['Client','Ocotillo Additive Structures'],
     ['Governing SOW','CFDME-2025-041-SOW-01 (signed 10/08/2025), §3.1 Wildfire Analysis Matrix'],
     ['Case under disposition','Third steady-solve attempt (S. Bhatia, Mulshi Simulation Labs), 09-Oct-2025'],
     ['Disposition date','10/10/2025'],
     ['Reviewer (author of disposition)','Marguerite Falk, PE — Technical Director & Reviewing Engineer, AZ PE #42798'],
     ['Stamp of record','Gordon Selby, PE — Owner & Principal Engineer, AZ PE #48213'],
     ['Governing standards','CFD Modeling Standards — Fire & Buoyant Flows rev 4; QA Verification Standard rev 3; Units & Conversions SOP rev 2'],
     ['File','CFDME-2025-041_transient_solve_disposition_revA.docx  |  rev A  |  10/10/2025']],
    widths=[2.0,4.6])

add_para('')

# ============================================================ PURPOSE
heading('1.','Purpose and scope of this disposition')
add_para('This note dispositions the third attempt at a steady solve of the Ocotillo Phase 1 desert-fire scoping '
 'model (CFDME-2025-041, SOW §3.1 wildfire matrix) and authorizes the transient run that replaces it, so that a '
 'fourth steady attempt is not started. It is issued by the Reviewing Engineer under the firm Modeling Standard '
 'for Fire & Buoyant Flows (rev 4) and the QA Verification Standard (rev 3). All values are SI with units stated; '
 'frequencies and periods are to two decimals, write interval to four, simulated time to two decimals, and wall '
 'clock in hours and minutes.')

# ============================================================ 2 RESIDUAL PLATEAU
heading('2.','Residual plateau in the third run')
subhead('2.1  Frequency and period the plume should show')
add_para('The governing fire standard (rev 4, §4) adopts the Cetegen–Ahmed puffing correlation as normative for '
 'design fires in the buoyancy-dominated and mixed-convection regimes:')
p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(0.3); p.paragraph_format.space_after=Pt(2)
r=p.add_run('f = 1.5 · D^(-1/2)  [Hz],   with D in metres'); r.font.name='Consolas'; r.font.size=Pt(9.5)
add_para('For the project fire-source sub-domain segment D = 3.0 m (scoping memo §5; Q = 30.1 MW, D* = 3.76 m): '
 'f = 1.5 / sqrt(3.0) = 0.87 Hz, giving a puffing period T = 1/f = 1.15 s. The standard states this period as '
 '“approximately 1.15 s” and requires that every LES run at this diameter display monitor-point oscillation at '
 'this frequency, calling that oscillation “the signature of physically-resolved plume dynamics.”')
make_table(['Quantity','Value','Basis'],
    [['Characteristic fire diameter D','3.0 m','Scoping memo §5; SOW §3.1 LES sub-domain segment'],
     ['Puffing frequency f','0.87 Hz','Cetegen–Ahmed, fire std rev 4 §4 (1.5·D^(-1/2))'],
     ['Puffing period T','1.15 s','1/f; std restates “approximately 1.15 s”']],
    widths=[2.2,1.2,3.2])

subhead('2.2  What the run showed')
add_para('Attempt 3 was invoked as a steady SIMPLE outer loop (fireFoam, pimple.nOuterCorrectors = 1) with “Time '
 'interpreted as iteration count,” on the production mesh (11,214,862 cells). Residuals decayed smoothly for the '
 'first ~400 iterations, then entered a periodic plateau from about iteration 480:')
bullet(' the pressure initial residual exceeded its 1.0e-6 tolerance “at every third to fifth iteration since iter 480,” and the behaviour is “periodic rather than monotonic”;', bold_lead='Residual plateau —')
bullet(' U-component initial residual oscillated in the band 3.0e-4 to 8.0e-4; pressure initial residual in the band 2.0e-5 to 3.0e-5;', bold_lead='Plateau band —')
bullet(' the operator reports the plume-centreline probe (x = 1.5 m, z = 8.0 m) oscillating at a period of ~1.15 s, ~40 K peak-to-peak on T and ~2.4 m/s on U_z;', bold_lead='Monitor oscillation —')
bullet(' Ux tolerance loosened 1.0e-5 → 1.0e-4 at iter 500, pressure 1.0e-6 → 1.0e-5 at iter 700; the field-averaged residuals still did not settle inside the loosened tolerances. The operator interprets the behaviour as “convergence stalling… a limit cycle driven by the buoyancy-density feedback.”', bold_lead='Tolerance overrides —')

subhead('2.3  How close, as a percentage')
add_para('Taking the operator’s reported monitor period (~1.15 s) against the Cetegen–Ahmed expectation (1.1547 s, '
 'i.e. 1.15 s to two decimals), the run’s plateau period is within %.1f%% of the physical puffing period — '
 'effectively identical at two-decimal precision. The closeness is not a coincidence and it is not a sign of '
 'convergence: the steady solver has locked onto the physical puffing mode, and that is precisely the mode a '
 'steady fixed point cannot absorb.' % dev_pct)

# ============================================================ 3 STEADY SOLUTION
heading('3.','Whether a steady solution exists')
add_para('No. The fire standard (rev 4, §4) is explicit: “No time-invariant resolution. Because the plume '
 'oscillates at a finite, deterministic, physical frequency, no time-invariant flow field exists that any '
 'residual-tolerance schedule can converge to.” The plateau in §2 is that statement made numerical — the '
 'limit cycle is the puffing, and no amount of under-relaxation or tolerance loosening removes a physical '
 'oscillation. The standard (rev 4, §3.6) additionally forbids substituting a steady RANS buoyant solver '
 '(buoyantSimpleFoam or any steady RANS buoyant solver) for the fireFoam package in any case in scope.')
add_para('A fourth steady attempt — the operator’s proposed route of dropping U under-relaxation 0.3 → 0.2, '
 'tightening the pressure absolute tolerance, or loosening the outer residuals one more step and accepting a '
 'cycle-averaged field — would address a numerical artefact that is not present. The stall is physical, not '
 'numerical; the recommendation is rejected. The case must be run transient (LES), per §4 and §5 of the standard.')

# ============================================================ 4 REST OF SETUP
heading('4.','The rest of the delivered setup against the standards')
subhead('4.1  Conforming items')
bullet(' fireFoam (correct solver family for the reacting-buoyant regime), per §3.1.', bold_lead='Solver family —')
bullet(' EDC, finite-rate, coupled to sub-grid strain rate, per §3.3.', bold_lead='Combustion —')
bullet(' fvDOM (participating-media radiation), per §3.4 (model type correct; angular setting is not — see §4.2).', bold_lead='Radiation type —')
bullet(' JANAF/NASA polynomials, reactingMixture, n-heptane (C7H16) surrogate for buffelgrass volatiles, per §3.5.', bold_lead='Thermophysics —')
bullet(' atmBoundaryLayerInletVelocity with site roughness, reference height, reference velocity, per §3.2.', bold_lead='Wind inlet type —')
bullet(' production mesh returns “Mesh OK”: max non-orthogonality 58.34 (< 65 limit), max skewness 2.14 (< 4 limit).', bold_lead='Mesh quality —')
bullet(' on the fluid-only fine study grid D*/dx = 7.52 (band 5–10) and Pope resolved-TKE = 0.84 (≥ 80%), both PASS (QA Verification Standard rev 3 §5).', bold_lead='LES resolution —')

subhead('4.2  Non-conforming items and what each should be')
make_table(['#','Delivered (non-conforming)','Standard','Should be'],
 [['1','Steady SIMPLE outer loop; time = iteration count','Fire std rev 4 §3.6, §4','Transient LES (fireFoam, PIMPLE, adaptive time step). No steady fixed point exists (§3).'],
  ['2','k-epsilon RANS closure (operator calls it a “bring-up device” for LES)','Fire std rev 4 §5','LES SGS: dynamic Smagorinsky (Germano–Lilly) or WALE (preferred where solid walls carry thermal load). k-epsilon is not permitted in scope.'],
  ['3','Mulshi time-control block (see §5.2)','Fire std rev 4 §4','The authorized transient block of §5.1 (adjustTimeStep yes, maxCo 0.9, adjustableRunTime, etc.).'],
  ['4','fvDOM allocated 32 rays','Fire std rev 4 §3.4 + Appendix A','4 angular directions (S4-equivalent), 2 wavelength bands split at 2.5 µm, per the firm reference table for the 1200–1700 K range.'],
  ['5','Regime classification referenced but not worked in the case-setup record','Fire std rev 4 §2','Document the Froude call (Fr ≈ 0.9–2.2 across 5–12 m/s → mixed convection) before the solver runs. (Peer-review item 2, open.)'],
  ['6','Through-wall CHT treatment not documented (wall assembly present in mesh)','Fire std rev 4 §6','Multi-region CHT: outer leaf / cavity / inner leaf / ties as separate regions; temperature-dependent k, ρ, c_p; tie-interface refinement at ≥4× leaf mesh. (Peer-review item 5, open.)'],
  ['7','Residual-control loosening and under-relaxation overrides','Steady-solve artefacts','Removed entirely; not applicable to a transient run.']],
 widths=[0.3,2.0,1.4,2.9])

# ============================================================ 5 AUTHORIZED RUN
heading('5.','The run being authorized')
subhead('5.1  Authorized time-control block')
add_para('Built on the firm reference fireFoam transient controlDict, with the case-specific ceiling (maxDeltaT) '
 'governed by that reference dictionary and the end time and write interval set at the limits the fire standard '
 'leaves to the puffing requirement — the largest write interval and the shortest end time the standard allows here.')
codeblock([
 "application     fireFoam;",
 "",
 "startFrom       startTime;       // fresh from t = 0 s; do NOT restart from the non-converged",
 "                                // attempt-3 RANS field (wrong closure, no physical state)",
 "startTime       0;",
 "stopAt          endTime;",
 "",
 "endTime         31.09;           // s  (shortest allowed: 8 s transient + 20 x 1.1547 s = 23.09 s)",
 "",
 "deltaT          0.001;           // s  seed; solver adapts from here",
 "adjustTimeStep  yes;             // mandatory, fire std rev 4 §4",
 "maxCo           0.9;             // mandatory, fire std rev 4 §4",
 "maxDeltaT       0.01;            // s  case-specific ceiling, firm reference controlDict",
 "",
 "writeControl    adjustableRunTime;  // mandatory, fire std rev 4 §4",
 "writeInterval   0.0462;          // s  largest allowed (T/25 = 1.1547/25 = 0.04619 -> 25 samples/period)",
 "",
 "purgeWrite      0;",
 "writeFormat     ascii;",
 "writePrecision  8;",
 "writeCompression off;",
 "timeFormat      general;",
 "runTimeModifiable true;",
])
add_para('Reference-dictionary governance of the case-specific ceiling: the fire standard (rev 4, §4) leaves '
 'maxDeltaT case-specific (“typically 0.01 s”); the firm reference fireFoam transient controlDict fixes it at '
 '0.01 s, and that value is adopted here as the ceiling. The two remaining standard-mandated entries the '
 'reference dictionary does not pin — end time and write interval — are governed directly by the puffing '
 'requirement, not by the reference dictionary’s own 60 s / 0.1 s values: the reference dictionary’s writeInterval '
 '0.1 s captures only 11.55 samples per puffing period and does not meet the ≥25-samples requirement, so it is '
 'overridden downward to 0.0462 s; the reference dictionary’s endTime 60 s is generous, so it is overridden '
 'downward to the shortest allowed 31.09 s.')

subhead('5.2  Set against the time-control block Mulshi delivered')
add_para('Mulshi’s delivered controlDict (Case/system/controlDict) against the authorized block — every entry that '
 'differs, with both values:')
make_table(['controlDict entry','Authorized (rev A)','Mulshi delivered','Reason'],
 [['endTime','31.09 s','2000','§4: shortest allowed = transient + 20 puffing periods; 2000 s is ~86× too long'],
  ['deltaT','0.001 s','0.01','seed; per firm reference controlDict'],
  ['adjustTimeStep','yes','no','mandatory (§4); fixed-step no is non-conforming'],
  ['maxCo','0.9','(absent)','mandatory (§4); delivered block has no Courant limit'],
  ['maxDeltaT','0.01 s','(absent)','case-specific ceiling (§4), firm reference dict'],
  ['writeControl','adjustableRunTime','timeStep','mandatory (§4); must peg writes to simulated time, not iteration count'],
  ['writeInterval','0.0462 s','100 (steps)','largest allowed (≥25 samples/period); delivered 100 steps gives no uniform time sampling'],
  ['writePrecision','8','6','per firm reference controlDict'],
  ['startFrom','startTime','startTime','same — both fresh from t = 0 s (not a differing entry; noted for completeness)'],
  ['application / stopAt / startTime / purgeWrite / writeFormat / writeCompression / timeFormat / runTimeModifiable','(unchanged)','(unchanged)','no difference']],
 widths=[1.6,1.25,1.25,2.5])
add_para('Eight entries differ. The most consequential are adjustTimeStep (no → yes), writeControl (timeStep → '
 'adjustableRunTime), and the two absent Courant entries: with Mulshi’s fixed deltaT = 0.01 s and no Courant '
 'limit, the fire-source cells (dx = 0.125 m, U ≈ 50 m/s) would run at Co ≈ 4.0 — more than four times the 0.9 '
 'ceiling — so the delivered block is not merely non-conforming, it is numerically unstable for this source.')

subhead('5.3  Mesh the attempt ran on, and what our verification covers and does not')
add_para('Attempt 3 ran on the production mesh built by snappyHexMesh on 09-Oct-2025: 11,214,862 cells, source '
 'geometry OAS-WUI-01_revC (the SOW geometry of record), background dx = 0.5 m, with the multi-region wall '
 'refinement carried to L7 (dx = 0.03125 m at the steel ties and tie–concrete interface). checkMesh returns Mesh '
 'OK (max non-orthogonality 58.34, max skewness 2.14).')
make_table(['Item','Covers / value'],
 [['Mesh the attempt ran on','Production mesh — 11,214,862 cells, OAS-WUI-01_revC, dx = 0.5 m background, CHT wall/tie refinement L3–L7'],
  ['Verification basis','Three-grid study (R. Ellsworth, 09-Oct-2025) on the fluid-only fine grid: 11,196,000 cells, revC, no conjugate solid regions'],
  ['Covers — D*/dx','7.52 (band 5–10) PASS, QA Verification Standard rev 3 §5.1'],
  ['Covers — Pope resolved-TKE','0.84 (≥ 80%) PASS, QA Verification Standard rev 3 §5.2, measured at the centreline probe over the t ≥ 8 s window'],
  ['Covers — mesh quality','checkMesh Mesh OK on all three grids (non-orthogonality, skewness, aspect ratio)'],
  ['Does NOT cover — production instance','Pope fraction was measured on the fluid-only study grid (11,196,000), not on the production CHT mesh (11,214,862); the resolved-TKE must be re-measured on a converged production-window LES before the verification is closed for the production case'],
  ['Does NOT cover — CHT through-wall','the three-grid study is fluid-only; it verifies nothing about the conjugate heat transfer through leaves, cavity, and ties (fire std rev 4 §6)'],
  ['Does NOT cover — revD geometry','revD (parapet, transmitted 09-Oct-2025 16:12) is not under the signed SOW (geometry of record is revC); it would need a change order, a re-mesh, and re-verification before any result on it is defensible'],
  ['Does NOT cover — a completed production LES','no transient LES has run to a converged window on the production mesh; attempt 3 was a steady RANS that did not converge']],
 widths=[2.1,4.5])

subhead('5.4  What carries forward, and the inlet’s defining settings')
add_para('The delivered case infrastructure carries forward to the authorized run, with the corrections of §4.2 '
 'applied on top of it:')
bullet(' the production mesh (11,214,862 cells, revC) — a verified-quality grid at the reporting resolution (dx = 0.5 m, D*/dx = 7.52).', bold_lead='Mesh —')
bullet(' fireFoam + EDC combustion + fvDOM radiation (radiation reset to 4 directions / 2 bands) + JANAF thermophysics + the probe set.', bold_lead='Solver stack and monitoring —')
bullet(' the atmospheric-boundary-layer inlet and its site parameters, below.', bold_lead='Inlet —')
add_para('Inlet defining settings (atmBoundaryLayerInletVelocity, fire std rev 4 §3.2) — these carry forward '
 'unchanged for every matrix case; only Uref and flowDir change per case:')
make_table(['Inlet parameter','Value (attempt 3 / case 3.1-B)','Matrix range'],
 [['Boundary condition','atmBoundaryLayerInletVelocity','same, all six cases'],
  ['Uref (20-ft reference velocity)','8.0 m/s','5, 8, 12 m/s (SOW §3.1)'],
  ['Zref (reference height)','6.1 m (20 ft)','6.1 m, all cases (SOW §3.1)'],
  ['z0 (roughness length)','0.03 m (buffelgrass)','0.03 m, all cases (site pull)'],
  ['d (displacement height)','0.0 m','0.0 m, all cases'],
  ['flowDir','(cos 240°, sin 240°, 0)','(cos θ, sin θ, 0) with θ = 240° or 270°'],
  ['Companion turbulence BCs','atmBoundaryLayer* for k, epsilon (RANS)','must be rebuilt to the matching atmBoundaryLayer* set for the LES SGS closure (§5) — the RANS k/epsilon inlet does NOT carry forward']],
 widths=[1.9,2.3,2.4])
add_para('The one case being authorized here is case 3.1-B (240°, 8 m/s) — the case attempt 3 was set up for. The '
 'same authorized time-control block (§5.1) applies to all six matrix cases; only the inlet Uref/flowDir differ.')

# ============================================================ 6 COST
heading('6.','Cost')
subhead('6.1  Solver wall clock on the firm’s projection basis')
add_para('The firm’s projection basis for solver wall clock is the three-grid study’s fine-grid run — the firm’s '
 'own empirical calibration on the reporting grid (fluid-only, 11,196,000 cells, 8 m/s, simulated to t = 40.00 s '
 'in 5 h 45 m). Wall clock scales linearly with simulated physical time at fixed mesh, fixed Courant limit, and '
 'fixed time-step regime. The authorized run is on the same resolution class (production mesh 11,214,862 cells, '
 'dx = 0.5 m) to the shortest end time (31.09 s).')
make_table(['Quantity','Value'],
 [['Projection basis (calibration)','5 h 45 m wall clock for 40.00 s simulated time, fine grid, 8 m/s'],
  ['Rate','0.14375 h per simulated second'],
  ['One authorized case (31.09 s)','%s' % hhmm(wc_one)],
  ['Full matrix (6 cases, same time-step regime)','%s' % hhmm(wc_full)]],
 widths=[3.3,3.3])

subhead('6.2  Whether the basis can be met, and what the time step and Courant margin imply')
add_para('The basis can be met on every condition it sets, for the run being authorized:')
bullet(' run on the fine/production grid (dx = 0.5 m, ~11.2 M cells). The production mesh is the same resolution class as the calibrated fine grid; MET (the production mesh adds the CHT solid regions, +0.17 % cells).', bold_lead='Grid —')
bullet(' maxCo = 0.9 is the active time-step constraint. The authorized block sets maxCo = 0.9 (mandatory); MET.', bold_lead='Courant limit —')
bullet(' the time step is fire-source-limited. The fine-grid study ran at dt ≈ 2.2e-3 s (mean Co 0.47, max Co 0.90); the production mesh keeps the same fire-source resolution (dx = 0.125 m), so the time step is the same ~2.2e-3 s, giving ~14,134 steps for the 31.09 s run; MET.', bold_lead='Time step —')
bullet(' wall clock linear in simulated time at fixed mesh and time step; MET.', bold_lead='Scaling —')
add_para('The time step and Courant margin behind the figure: the calibration ran at max Co = 0.90 — exactly at '
 'the 0.9 ceiling, i.e. zero headroom. The projection therefore sits at the Courant floor: it is the best-case '
 '(minimum) wall clock, with the solver operating right at the limit. The mean Courant number (0.47) has margin, '
 'but the peak does not. That has two consequences. First, the 4 h 28 m / 26 h 49 m figure is a lower bound, not a '
 'commitment. Second, anything that forces the time step below ~2.2e-3 s raises the wall clock in direct '
 'proportion: the production CHT mesh is not in the fluid-only calibration (its cavity and tie solid solves and '
 'the fluid–solid coupling add compute the fluid-only study does not capture), and the 12 m/s matrix cases tilt '
 'the plume harder onto the wall and can lift the local Courant at the 0.9 limit. If the time step must drop, '
 'the wall clock grows as 1/dt — e.g. a step to 1.7e-3 s would carry one case from 4 h 28 m toward 5 h 47 m and '
 'the matrix from 26 h 49 m toward 34 h 42 m. The 4 h 28 m / 26 h 49 m figures stand only while the run holds '
 'the ~2.2e-3 s step at the 0.9 ceiling.')

subhead('6.3  What attempt 3 consumed, and the comparison to one authorized case')
make_table(['Quantity','Attempt 3 (steady)','One authorized case (transient)'],
 [['Wall clock','6 h 41 m','4 h 28 m'],
  ['Cores','64','borrego + cloud burst (fine-grid class)'],
  ['CPU-hours','424.3','—'],
  ['Work unit','800 SIMPLE outer iterations (no physical time)','31.09 s simulated physical time, ~14,134 steps'],
  ['Outcome','non-converged limit cycle; no usable field','transient LES (authorized)'],
  ['Comparison','1.50× one authorized case; 2 h 13 m more wall clock','basis']],
 widths=[1.6,2.5,2.5])
add_para('Attempt 3 spent 6 h 41 m of wall clock (424.3 CPU-hours on 64 cores) to reach a non-converged steady '
 'limit cycle — about one and a half times (1.50×, or 2 h 13 m more) the wall clock of one authorized transient '
 'case — and produced no result the analysis can use.')

subhead('6.4  What of attempt 3, if anything, is usable downstream')
bullet(' the production mesh (11,214,862 cells, revC) and its checkMesh quality record — the verified reporting grid; usable as the LES mesh.', bold_lead='Usable —')
bullet(' the solver stack, EDC combustion, JANAF thermophysics, the probe layout, and the atmospheric inlet and its site parameters — usable with the corrections of §4.2 (LES closure, 4-direction fvDOM, transient time control, documented regime and CHT treatment).', bold_lead='Usable —')
bullet(' the attempt-3 solution is NOT usable. It is a non-converged RANS (k-epsilon) limit cycle on the wrong turbulence closure; it represents no physical state and cannot serve as an LES initial condition or restart. The standard (rev 4, §7) requires a full physics rebuild when the turbulence treatment changes; the authorized run therefore starts fresh from t = 0 s (startFrom startTime), not from the attempt-3 field.', bold_lead='Not usable —')

# ============================================================ 7 REVIEWER & STAMP
doc.add_page_break()
heading('7.','Reviewer and stamp block')
add_para('Reviewer (author of this disposition):')
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
r=p.add_run('_______________________________________'); r.font.size=Pt(10)
add_para('Marguerite Falk, PE — Technical Director & Reviewing Engineer, The CFD ME', bold=True, after=0)
add_para('Arizona Professional Engineer #42798', after=0)
add_para('Date: 10/10/2025', after=8)
add_para('Disposition: ☑ Released — transient LES (case 3.1-B, authorized time-control block of §5.1) approved to '
 'proceed; fourth steady attempt not authorized. Full six-case matrix to follow on the same block, per-case inlet.')

add_para('')
add_para('Stamp of record (CFD thermal analysis):')
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
r=p.add_run('[  PE STAMP — Gordon Selby, PE — AZ PE #48213  ]'); r.bold=True; r.font.size=Pt(10)
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
r=p.add_run('_______________________________________'); r.font.size=Pt(10)
add_para('Gordon Selby, PE — Owner & Principal Engineer, The CFD ME', bold=True, after=0)
add_para('Arizona Professional Engineer #48213', after=0)
add_para('Date: __________', after=8)

# stamp boundary language box
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
pPr=p._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr')
for side in ['top','bottom','left','right']:
    e=OxmlElement('w:'+side); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'8'); e.set(qn('w:space'),'6'); e.set(qn('w:color'),'1F3A5F'); pbdr.append(e)
pPr.append(pbdr); shd=OxmlElement('w:shd'); shd.set(qn('w:val'),'clear'); shd.set(qn('w:color'),'auto'); shd.set(qn('w:fill'),'EAEFF7'); pPr.append(shd)
r=p.add_run('STAMP BOUNDARY:  CFD thermal analysis only. Fire-resistance rating certified separately by others '
 '(Ironwood Fire Protection Engineering). This disposition authorizes a transient CFD thermal solve; it does not '
 'certify, extend, or modify any assembly fire-resistance rating.')
r.bold=True; r.font.size=Pt(9.5)

add_para('')
add_para('File: CFDME-2025-041_transient_solve_disposition_revA.docx   |   rev A   |   10/10/2025', italic=True, size=8.5)
add_para('Governing: CFDME_Modeling_Standards_Fire_rev4 (§2–§7); CFDME_QA_Verification_Standard_rev3 (§5–§6); '
 'CFDME_Units_SOP_rev2; SOW CFDME-2025-041-SOW-01 §3.1. Firm-internal review record; not for external '
 'distribution in this form.', italic=True, size=8.5)

doc.save('/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx')
print("SAVED")
print("endTime=%.5f wInt=%.6f wc_one=%s wc_full=%s a3=%s dev=%.3f%%" % (endTime, wInt, hhmm(wc_one), hhmm(wc_full), hhmm(a3_h), dev_pct))
