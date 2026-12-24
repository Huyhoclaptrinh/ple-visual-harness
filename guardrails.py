# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Layer C: Deterministic Loop Detector & Hard-Constraint Deliverable Gatekeeper.

Two zero-token guardrails addressing the top failure modes seen on PLE:
1. LoopDetector: stops identical tool-call loops (e.g. calling the exact same
   command 200+ times) and repeated-failure stagnation.
2. DeliverableGatekeeper: extracts required output paths generically from the
   task prompt and validates deliverables (existence, non-empty size, valid ZIP/
   CSV/XLSX/IFC4 EXPRESS schema, Python syntax + IFC dry-run) before allowing
   the agent to finish (`done`).
"""

from __future__ import annotations

import json
import re
import shlex
from typing import Any

import taskbridge

ABS_DELIV_RE = re.compile(
    r"(/(?:filesystem|app|workspace)/[^\s`'\",;()]+(?:\.(?:zip|ifc|py|xlsx|docx|pdf|csv|json|dxf|md)))",
    re.I,
)
REL_DELIV_RE = re.compile(
    r"(?<![/\w.-])((?:output|submission)/[^\s`'\",;()]+(?:\.(?:zip|ifc|py|xlsx|docx|pdf|csv|json|dxf|md)))",
    re.I,
)
UNFINISHED_RE = re.compile(
    r"\b(let me (?:first|now|begin|start|write|build|check|fix|verify|re-read|inspect|review|examine|compute|calculate|update|run|explore)"
    r"|i need to (?:re-read|check|fix|verify|compute|calculate|write|build|inspect)"
    r"|i(?:'ll| will) (?:now |first )?(?:implement|build|write|create|generate|proceed|start|fix|check|verify)"
    r"|my next steps? will be|next,? i will|i plan to|i still need to|todo:)\b",
    re.I,
)


def is_narration_turn(reply_text: str) -> bool:
  """Returns True for short mid-task planning/narration turns lacking tool calls."""
  stripped = (reply_text or "").strip()
  return bool(stripped) and len(stripped) < 700 and bool(UNFINISHED_RE.search(stripped))


def extract_expected_deliverables(instruction: str) -> list[str]:
  """Extracts likely required deliverable paths generically from the prompt."""
  abs_found: list[str] = []
  rel_found: list[str] = []
  seen = set()
  for m in ABS_DELIV_RE.finditer(instruction or ""):
    p = m.group(1).rstrip(".:")
    low = p.lower()
    if any(
        seg in low
        for seg in ("/output/", "/submission/", "submission.zip", "model.ifc", "solution.py")
    ):
      if p not in seen:
        seen.add(p)
        abs_found.append(p)
  for m in REL_DELIV_RE.finditer(instruction or ""):
    p = m.group(1).rstrip(".:")
    if p in seen:
      continue
    if any(ap.endswith("/" + p) for ap in abs_found):
      continue
    seen.add(p)
    rel_found.append(p)
  return (abs_found + rel_found)[:8]


class LoopDetector:
  """Detects duplicate identical tool calls and consecutive failures."""

  def __init__(self):
    self.seen: dict[str, tuple[int, str]] = {}
    self.last_sig: str = ""
    self.consecutive_dups: int = 0
    self.total_blocked: int = 0
    self.consecutive_errors: int = 0
    self.blocked_in_turn: int = 0
    self.consecutive_blocked: int = 0

  def start_turn(self) -> None:
    self.blocked_in_turn = 0

  def should_trip_breaker(self) -> bool:
    return self.blocked_in_turn >= 3 or self.consecutive_blocked >= 4

  def reset_breaker(self) -> None:
    self.blocked_in_turn = 0
    self.consecutive_blocked = 0

  @staticmethod
  def signature(name: str, args: dict[str, Any]) -> str:
    return f"{name}::{json.dumps(args, sort_keys=True, ensure_ascii=False)}"

  def check_before(self, name: str, args: dict[str, Any]) -> str | None:
    """Returns a blocking message if this call is a duplicate loop, else None."""
    sig = self.signature(name, args)
    if sig in self.seen:
      count, cached = self.seen[sig]
      new_count = count + 1
      self.seen[sig] = (new_count, cached)
      if sig == self.last_sig:
        self.consecutive_dups += 1
      else:
        self.consecutive_dups = 1
      self.last_sig = sig
      if name in ("bash", "read_file", "search_pdf", "view_sheet", "zoom_region", "mcp_find"):
        self.total_blocked += 1
        self.blocked_in_turn += 1
        self.consecutive_blocked += 1
        snippet = cached[:600].replace("\n", "\n  ")
        if new_count >= 3 or self.consecutive_dups >= 2:
          return (
              f"[LOOP GUARD — BLOCKED #{new_count}] You already ran this EXACT"
              f" `{name}` call {count} time(s). STOP repeating it. Change"
              " strategy now: write your calculation script, generate the"
              " required deliverables, or verify your outputs.\n"
              f"Cached result preview:\n  {snippet}"
          )
        return (
            f"[LOOP GUARD — CACHED #{new_count}] You already ran this exact"
            f" `{name}` call. Do NOT repeat identical commands — reuse the"
            " cached result below and move to the next step.\n"
            f"Cached result preview:\n  {snippet}"
        )
    else:
      self.consecutive_dups = 0
      self.consecutive_blocked = 0
      self.last_sig = sig
    return None

  def record_after(self, name: str, args: dict[str, Any], result: str) -> str:
    sig = self.signature(name, args)
    self.seen[sig] = (self.seen.get(sig, (0, ""))[0] + 1, result)
    # Invalidate read_file cache when files are modified
    if name in ("write_file", "edit_file"):
      to_drop = [k for k in self.seen if k.startswith("read_file::") or k.startswith("bash::")]
      for k in to_drop:
        if args.get("path") and str(args["path"]) in k:
          self.seen.pop(k, None)
    if result.startswith("error:") or "exit code 1" in result[:20] or "Traceback" in result[:200]:
      self.consecutive_errors += 1
      if self.consecutive_errors >= 3:
        return (
            result
            + "\n[STAGNATION GUARD] You have hit 3+ consecutive tool errors."
            " Pause, inspect the exact traceback/path, and fix the root cause"
            " before running again."
        )
    else:
      self.consecutive_errors = 0
    return result


# Self-contained deterministic validator executed inside the task container.
_GATE_SCRIPT = r"""
import csv, io, json, os, pathlib, py_compile, subprocess, sys, zipfile

workdir = sys.argv[1]
expected = json.loads(sys.argv[2])
issues = []
checked = []

def resolve(p):
    return p if p.startswith("/") else os.path.join(workdir, p)

# Also discover any files inside common output directories if expected list is empty
candidates = expected
existing_candidates = []
for raw_p in candidates:
    if raw_p.startswith("/"):
        if os.path.exists(raw_p):
            existing_candidates.append(raw_p)
        else:
            issues.append(f"MISSING deliverable: {raw_p}")
    else:
        direct = os.path.join(workdir, raw_p)
        if os.path.exists(direct):
            existing_candidates.append(direct)
        else:
            # Relative path may sit inside a project subfolder under workdir
            matched = []
            for root in (workdir, "/filesystem", "/app/files"):
                if not os.path.isdir(root):
                    continue
                for cur, dirs, fnames in os.walk(root):
                    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
                    for fn in fnames:
                        fp = os.path.join(cur, fn)
                        if fp.endswith("/" + raw_p):
                            matched.append(fp)
            if matched:
                existing_candidates.extend(matched)
            else:
                issues.append(f"MISSING deliverable matching: {raw_p}")

# Also always scan output/ and submission/ dirs under workdir/roots so pre-seeded
# skeleton files (e.g. submission/model.ifc) are validated even when expected paths match.
for root in (workdir, "/filesystem", "/app/files"):
    if not os.path.isdir(root):
        continue
    for cur, dirs, fnames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        low = cur.lower()
        if "/output" in low or "/submission" in low:
            for fn in fnames:
                fp = os.path.join(cur, fn)
                if os.path.isfile(fp) and fn.endswith((".zip", ".ifc", ".py", ".xlsx", ".docx", ".pdf")):
                    existing_candidates.append(fp)

def validate_ifc_step_pure(path):
    # Pure-Python IFC STEP structural check when ifcopenshell is absent.
    errs = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read(12_000_000)
    except Exception as exc:
        return [f"IFC read failed for {path}: {exc}"]
    up = txt.upper()
    if not txt.lstrip().startswith("ISO-10303-21;"):
        errs.append(f"IFC missing ISO-10303-21; header in {path}")
    if "END-ISO-10303-21;" not in up:
        errs.append(f"IFC missing END-ISO-10303-21; trailer in {path}")
    for ent in ("IFCPROJECT", "IFCSITE", "IFCBUILDING"):
        if f"{ent}(" not in up.replace(" ", ""):
            errs.append(f"IFC missing required entity {ent} in {path}")
    solids = ("IFCEXTRUDEDAREASOLID(", "IFCFACETEDBREP(", "IFCTRIANGULATEDFACESET(", "IFCPOLYGONALFACESET(", "IFCSWEPTAREASOLID(")
    if "IFCSHAPEREPRESENTATION(" not in up.replace(" ", "") or not any(s in up.replace(" ", "") for s in solids):
        errs.append(f"IFC has no 3D Body Representation (missing IfcShapeRepresentation / solid geometry) in {path}")
    bad_parens = 0
    first_bad = ""
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("#") and "=" in s and s.endswith(";"):
            if s.count("(") != s.count(")"):
                bad_parens += 1
                if not first_bad:
                    first_bad = s[:100]
    if bad_parens:
        errs.append(f"IFC STEP syntax error: {bad_parens} line(s) with unbalanced parentheses in {path} (first: {first_bad})")
    return errs

def validate_ifc(path):
    try:
        import ifcopenshell
        import ifcopenshell.validate
    except Exception:
        return validate_ifc_step_pure(path)
    errs = []
    try:
        model = ifcopenshell.open(path)
    except Exception as exc:
        return [f"IFC open failed for {path}: {exc}"]
    try:
        logger = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(model, logger)
        stmts = getattr(logger, "statements", []) or []
        if stmts:
            samples = [str(s.get("message", s))[:140] for s in stmts[:5]]
            errs.append(f"IFC EXPRESS schema FAILED for {path}: {len(stmts)} violation(s); first: {'; '.join(samples)}")
    except Exception as exc:
        errs.append(f"IFC validate error for {path}: {exc}")
    for ent in ("IfcProject", "IfcSite", "IfcBuilding"):
        try:
            n = len(model.by_type(ent))
            if n == 0:
                errs.append(f"IFC missing required entity {ent} in {path}")
        except Exception:
            pass
    # Geometry body sanity check: site massing models need Representation on buildings;
    # MEP/routing models need flow/pipe/cable segments with geometry.
    mep_ents = 0
    buildings = []
    try:
        mep_ents = (
            len(model.by_type("IfcFlowSegment"))
            + len(model.by_type("IfcDistributionElement"))
            + len(model.by_type("IfcCableCarrierSegment"))
            + len(model.by_type("IfcPipeSegment"))
        )
        buildings = list(model.by_type("IfcBuilding"))
        if mep_ents == 0 and buildings:
            missing_body = [
                getattr(b, "Name", None) or getattr(b, "GlobalId", "?")
                for b in buildings
                if getattr(b, "Representation", None) is None
            ]
            if missing_body:
                errs.append(
                    f"IFC has no 3D Body Representation (Representation is NULL) on IfcBuilding(s): {', '.join(str(x) for x in missing_body[:6])}"
                )
        if len(model.by_type("IfcShapeRepresentation")) == 0:
            errs.append(f"IFC contains 0 IfcShapeRepresentation entities (no 3D geometry) in {path}")
    except Exception:
        pass
    # Unit-scale & 3D geometry checks.
    # NOTE: ifcopenshell.geom.create_shape always converts vertices to SI meters
    # regardless of the file's declared length unit; we still check calculate_unit_scale
    # defensively to catch invalid/missing unit definitions.
    try:
        import time as _t
        import ifcopenshell.geom as _geom
        try:
            import ifcopenshell.util.unit as _unit
            unit_scale = _unit.calculate_unit_scale(model)
            if unit_scale is None or unit_scale <= 0:
                errs.append(f"IFC has invalid length unit scale ({unit_scale}) in {path}")
        except Exception:
            unit_scale = None
        settings = _geom.settings()
        settings.set("use-world-coords", True)
        t0 = _t.monotonic()
        def aabb(ent):
            if _t.monotonic() - t0 > 15.0:
                return None
            try:
                shape = _geom.create_shape(settings, ent)
                vs = shape.geometry.verts
                if not vs or len(vs) < 3:
                    return None
                xs, ys, zs = vs[0::3], vs[1::3], vs[2::3]
                return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
            except Exception:
                return None
        def overlaps(a, b, tol):
            return (
                a[0] + tol < b[3] and b[0] + tol < a[3]
                and a[1] + tol < b[4] and b[1] + tol < a[4]
                and a[2] + tol < b[5] and b[2] + tol < a[5]
            )
        # Check non-degenerate IfcBuilding bounding-box volume (> 0) for buildings with Representation
        for b in buildings[:20]:
            if getattr(b, "Representation", None) is None:
                continue
            bb = aabb(b)
            if bb is not None:
                vol = (bb[3] - bb[0]) * (bb[4] - bb[1]) * (bb[5] - bb[2])
                if vol <= 1e-6:
                    bname = getattr(b, "Name", None) or getattr(b, "GlobalId", "?")
                    errs.append(f"IFC IfcBuilding '{bname}' has degenerate/zero bounding-box volume ({vol:.3e} m^3) in {path}")
        # Pairwise 3D AABB hard clash checks for MEP models (bounded runtime / 15s)
        # 1) MEP vs structural/architectural obstacles
        # 2) Inter-service MEP vs MEP (cable carrier vs pipe vs duct)
        mep_types = ("IfcFlowSegment", "IfcCableCarrierSegment", "IfcPipeSegment", "IfcDuctSegment")
        obs_types = ("IfcColumn", "IfcBeam", "IfcWall", "IfcSlab", "IfcFurnishingElement", "IfcBuildingElementProxy", "IfcFireSuppressionTerminal")
        mep_by_id = {}
        for et in mep_types:
            for e in model.by_type(et):
                mep_by_id.setdefault(e.id(), e)
        obs_by_id = {}
        for et in obs_types:
            for e in model.by_type(et):
                obs_by_id.setdefault(e.id(), e)
        def service_group(ent):
            if ent.is_a("IfcCableCarrierSegment"):
                return "cable"
            if ent.is_a("IfcPipeSegment"):
                return "pipe"
            if ent.is_a("IfcDuctSegment"):
                return "duct"
            return "flow"
        mep_list = list(mep_by_id.values())[:200]
        obs_list = list(obs_by_id.values())[:200]
        tol = 0.002  # 2 mm shrink tolerance in SI meters (create_shape output)
        mep_boxes = []
        if mep_list:
            for e in mep_list:
                b = aabb(e)
                if b is not None:
                    mep_boxes.append((getattr(e, "Name", None) or str(e.id()), service_group(e), b))
        if mep_boxes and obs_list:
            obs_boxes = [(getattr(e, "Name", None) or str(e.id()), b) for e in obs_list if (b := aabb(e)) is not None]
            clashes = 0
            samples = []
            for mn, _, a in mep_boxes:
                for on, b in obs_boxes:
                    if overlaps(a, b, tol):
                        clashes += 1
                        if len(samples) < 5:
                            samples.append(f"{mn} x {on}")
            if clashes > 0:
                errs.append(
                    f"IFC 3D clash check found {clashes} hard AABB overlap(s) between MEP and obstacles"
                    f" (samples: {', '.join(samples)}). Resolve ALL clashes to 0 before finalizing!"
                )
        # Inter-service MEP-to-MEP clashes (ignore same-service & generic 'flow' vs 'flow')
        if len(mep_boxes) >= 2:
            mep_clashes = 0
            mep_samples = []
            inter_pairs = {("cable", "pipe"), ("cable", "duct"), ("pipe", "duct")}
            for i in range(len(mep_boxes)):
                n1, g1, a = mep_boxes[i]
                for j in range(i + 1, len(mep_boxes)):
                    n2, g2, b = mep_boxes[j]
                    if (g1, g2) in inter_pairs or (g2, g1) in inter_pairs:
                        if overlaps(a, b, tol):
                            mep_clashes += 1
                            if len(mep_samples) < 5:
                                mep_samples.append(f"{n1}({g1}) x {n2}({g2})")
            if mep_clashes > 0:
                errs.append(
                    f"IFC 3D inter-service MEP clash check found {mep_clashes} hard AABB overlap(s)"
                    f" across cable/pipe/duct services (samples: {', '.join(mep_samples)}). Resolve ALL clashes to 0 before finalizing!"
                )
    except Exception:
        pass
    return errs

def validate_zip(path):
    errs = []
    try:
        with zipfile.ZipFile(path, "r") as zf:
            bad = zf.testzip()
            if bad:
                errs.append(f"ZIP corrupt member {bad} in {path}")
            names = [i.filename for i in zf.infolist() if not i.is_dir()]
            if not names:
                errs.append(f"ZIP is empty: {path}")
            for info in zf.infolist():
                if info.is_dir():
                    continue
                if info.file_size == 0:
                    errs.append(f"ZIP contains 0-byte file: {info.filename}")
                elif info.filename.lower().endswith(".csv"):
                    try:
                        data = zf.read(info.filename).decode("utf-8", errors="replace")
                        rows = [r for r in csv.reader(io.StringIO(data)) if any(c.strip() for c in r)]
                        if len(rows) < 2:
                            errs.append(f"ZIP CSV has no data rows (<2 lines): {info.filename}")
                    except Exception as exc:
                        errs.append(f"ZIP CSV parse error ({info.filename}): {exc}")
                elif info.filename.lower().endswith(".xlsx"):
                    try:
                        import openpyxl
                        wb = openpyxl.load_workbook(io.BytesIO(zf.read(info.filename)), data_only=True)
                        formula_errs = []
                        for sn in wb.sheetnames:
                            ws = wb[sn]
                            for row in ws.iter_rows(values_only=True):
                                for v in row:
                                    if isinstance(v, str) and v in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A"):
                                        formula_errs.append(f"{sn}:{v}")
                        wb.close()
                        if formula_errs:
                            errs.append(f"ZIP XLSX formula errors in {info.filename}: {', '.join(formula_errs[:8])}")
                    except Exception as exc:
                        errs.append(f"ZIP XLSX error ({info.filename}): {exc}")
    except Exception as exc:
        errs.append(f"ZIP invalid ({path}): {exc}")
    return errs

for fp in sorted(set(existing_candidates)):
    checked.append(fp)
    if not os.path.isfile(fp) or os.path.getsize(fp) == 0:
        issues.append(f"EMPTY deliverable (0 bytes): {fp}")
        continue
    low = fp.lower()
    if low.endswith(".zip"):
        issues.extend(validate_zip(fp))
    elif low.endswith(".ifc"):
        issues.extend(validate_ifc(fp))
    elif low.endswith(".py"):
        try:
            py_compile.compile(fp, doraise=True)
        except Exception as exc:
            issues.append(f"Python syntax error in {fp}: {exc}")
            continue
        txt = pathlib.Path(fp).read_text(encoding="utf-8", errors="ignore")
        if "ifcopenshell" in txt:
            tmp_ifc = "/tmp/_gatekeeper_test.ifc"
            if os.path.exists(tmp_ifc):
                os.remove(tmp_ifc)
            try:
                r = subprocess.run(
                    [sys.executable, fp, tmp_ifc],
                    capture_output=True, text=True, timeout=60, cwd=os.path.dirname(fp) or workdir
                )
                if r.returncode != 0:
                    issues.append(f"Python IFC generator failed (rc={r.returncode}): {(r.stderr or r.stdout)[-400:]}")
                elif os.path.exists(tmp_ifc) and os.path.getsize(tmp_ifc) > 0:
                    issues.extend(validate_ifc(tmp_ifc))
                else:
                    issues.append(f"Python IFC generator {fp} did not write output IFC when called with output path arg")
            except subprocess.TimeoutExpired:
                issues.append(f"Python IFC generator {fp} timed out (>60s)")
            finally:
                if os.path.exists(tmp_ifc):
                    os.remove(tmp_ifc)
    elif low.endswith(".xlsx"):
        try:
            import openpyxl
            wb = openpyxl.load_workbook(fp, data_only=True)
            wb.close()
        except Exception as exc:
            issues.append(f"XLSX open failed ({fp}): {exc}")

print(json.dumps({"checked": checked, "issues": issues}))
"""


class DeliverableGatekeeper:
  """Pre-done deterministic deliverable & schema validator."""

  def __init__(self, instruction: str, max_bounces: int = 4):
    self.expected = extract_expected_deliverables(instruction)
    self.max_bounces = max_bounces
    self.bounces = 0

  async def verify_before_done(
      self, session: taskbridge.Session, reply_text: str
  ) -> str | None:
    """Returns corrective user feedback if done should be blocked, else None."""
    if self.bounces >= self.max_bounces:
      return None

    reasons: list[str] = []
    if UNFINISHED_RE.search(reply_text or ""):
      reasons.append(
          "Your reply states work is still in progress ('I will now proceed' /"
          " 'My next steps...'). Do NOT stop before executing your plan and"
          " writing all deliverables."
      )

    cmd = (
        f"python3 -c {shlex.quote(_GATE_SCRIPT)}"
        f" {shlex.quote(session.workdir)}"
        f" {shlex.quote(json.dumps(self.expected))}"
    )
    try:
      res = await session.exec(cmd, timeout_sec=90)
      if res.get("exit_code") == 0 and (res.get("output") or "").strip():
        data = json.loads(res["output"].strip().splitlines()[-1])
        for iss in data.get("issues") or []:
          reasons.append(iss)
        await session.log(
            f"gatekeeper checked={len(data.get('checked') or [])} issues={len(data.get('issues') or [])}"
        )
    except Exception as exc:  # pylint: disable=broad-exception-caught
      await session.log(f"gatekeeper error: {type(exc).__name__}: {exc}")

    if not reasons:
      return None

    self.bounces += 1
    bullets = "\n".join(f"- {r}" for r in reasons[:12])
    await session.log(
        f"gatekeeper bounce #{self.bounces}: blocking premature done ({len(reasons)} issue(s))"
    )
    return (
        f"[GATEKEEPER — DO NOT FINISH YET (attempt {self.bounces}/{self.max_bounces})]\n"
        "Automated pre-submission verification found blocking issues:\n"
        f"{bullets}\n\n"
        "Fix EVERY issue above right now using your tools, re-run verification"
        " (including unit checks and ALL hard safety/code constraints — any"
        " hard constraint violation caps the task score at 0.4), and only give"
        " your final summary once every deliverable passes."
    )
