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

"""Layer A: Zero-token project & multi-format indexer for engineering workspaces.

Runs a self-contained Python script inside the task container once at session
start (0 LLM tokens) to map directories, flag superseded/archive revisions,
summarize PDFs/DXFs/IFCs/images/spreadsheets/CSVs, and extract cross-sheet
references. Also provides a targeted `search_pdf` helper for large standards.
"""

from __future__ import annotations

import json
import shlex
from typing import Any

import taskbridge

MAX_INDEX_CHARS = 12_000
MAX_FILES = 500

# Executed inside the task container via `python3 -c`. Must stay pure stdlib
# with optional try/except imports so it works even on bare python:3.11-slim.
_INDEX_SCRIPT = r"""
import collections, csv, json, os, pathlib, re, struct, sys

MAX_CHARS = int(sys.argv[1])
MAX_FILES = int(sys.argv[2])
ROOTS_RAW = json.loads(sys.argv[3])

SKIP_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    ".mypy_cache", ".pytest_cache", ".cache", "proc", "sys", "dev", "tmp",
}
ARCHIVE_RE = re.compile(r"(supersed|archive|obsolete|deprecated|old_rev|90_archive)", re.I)
REV_RE = re.compile(r"(?:^|[_\-\s])rev[_\-\s]?([0-9]+|[a-z])(?=[_\-\s\.]|$)", re.I)
SHEET_RE = re.compile(r"\b(?:Detail\s+\d+/[A-Z]{1,3}-?\d{2,4}|[ASEMCPGFL]-\d{3}[A-Z]?)\b")
STEP_ENTITY_RE = re.compile(r"=\s*(IFC[A-Z0-9_]+)\s*\(")
STEP_SCHEMA_RE = re.compile(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", re.I)
STEP_NAMED_RE = re.compile(r"=\s*(IFCSITE|IFCBUILDING|IFCBUILDINGSTOREY)\s*\([^,]*,[^,]*,\s*'([^']*)'", re.I)

def fmt_size(n):
    if n < 1024:
        return f"{n}B"
    if n < 1024 * 1024:
        return f"{n/1024:.1f}KB"
    return f"{n/1024/1024:.1f}MB"

def png_dims(path):
    try:
        with open(path, "rb") as f:
            hdr = f.read(24)
        if len(hdr) >= 24 and hdr[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", hdr[16:24])
            return w, h
    except Exception:
        pass
    return None

def img_dims(path):
    if path.lower().endswith(".png"):
        d = png_dims(path)
        if d:
            return d
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None

def rev_rank(val):
    if val.isdigit():
        return (0, int(val))
    return (1, ord(val.upper()) - ord("A"))

seen_dirs = set()
files = []
for raw in ROOTS_RAW:
    if not raw or not os.path.isdir(raw):
        continue
    rp = os.path.realpath(raw)
    if rp in seen_dirs:
        continue
    seen_dirs.add(rp)
    for cur, dirs, fnames in os.walk(raw):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for fn in sorted(fnames):
            if fn.startswith("."):
                continue
            full = os.path.join(cur, fn)
            try:
                st = os.stat(full)
                if not os.path.isfile(full):
                    continue
                files.append((full, st.st_size))
            except OSError:
                continue
            if len(files) >= MAX_FILES:
                break
        if len(files) >= MAX_FILES:
            break

# Optional library availability
avail = {}
for mod in ("pymupdf", "fitz", "pdfplumber", "ezdxf", "ifcopenshell", "openpyxl", "PIL", "shapely", "numpy", "scipy", "docx"):
    try:
        __import__(mod)
        avail[mod] = True
    except Exception:
        avail[mod] = False

out = []
out.append("## Zero-Token Project Index")
out.append(f"- Roots scanned: {', '.join(sorted(seen_dirs))}")
out.append(f"- Files found: {len(files)}{'+' if len(files) >= MAX_FILES else ''}")
yes_libs = [k for k, v in avail.items() if v]
no_libs = [k for k, v in avail.items() if not v]
out.append(f"- Task container libs: YES=[{', '.join(yes_libs)}] | NO=[{', '.join(no_libs)}]")

# Extension counts & dir summary
ext_cnt = collections.Counter()
ext_sz = collections.Counter()
by_ext = collections.defaultdict(list)
special_dirs = set()
for fp, sz in files:
    ext = pathlib.Path(fp).suffix.lower() or "(no ext)"
    ext_cnt[ext] += 1
    ext_sz[ext] += sz
    by_ext[ext].append((fp, sz))
    low = fp.lower()
    for tag in ("/output", "/submission", "/templates", "/drawings"):
        idx = low.find(tag)
        if idx != -1:
            end = fp.find("/", idx + 1)
            special_dirs.add(fp[: end if end != -1 else len(fp)])

out.append("- By type: " + ", ".join(f"{e}: {c} ({fmt_size(ext_sz[e])})" for e, c in ext_cnt.most_common()))
if special_dirs:
    out.append("- Key folders: " + ", ".join(sorted(special_dirs)[:12]))

# Revision hygiene / SUPERSEDED warnings
superseded = []
rev_groups = collections.defaultdict(list)
for fp, sz in files:
    bn = os.path.basename(fp)
    if ARCHIVE_RE.search(fp):
        superseded.append(fp)
    m = REV_RE.search(bn)
    if m:
        stem = REV_RE.sub("", os.path.splitext(bn)[0]).strip("_- ").lower()
        rev_groups[stem].append((rev_rank(m.group(1)), m.group(1), fp))

older_revs = []
for stem, items in sorted(rev_groups.items()):
    if len(items) > 1:
        items.sort()
        best = items[-1]
        for r in items[:-1]:
            if r[0] < best[0]:
                older_revs.append((r[2], r[1], best[2], best[1]))

if superseded or older_revs:
    out.append("\n### Revision Hygiene WARNING (Do NOT use superseded files as governing criteria)")
    for fp in superseded[:15]:
        out.append(f"- [SUPERSEDED/ARCHIVE] {fp}")
    for old_fp, old_r, new_fp, new_r in older_revs[:10]:
        if old_fp not in superseded[:15]:
            out.append(f"- [OLDER REV {old_r}] {os.path.basename(old_fp)} -> prefer REV {new_r}: {os.path.basename(new_fp)}")

# Raster images / drawings
imgs = []
for e in (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"):
    imgs.extend(by_ext.get(e, []))
if imgs:
    out.append(f"\n### Raster Drawings / Images ({len(imgs)}) — inspect with view_sheet / zoom_region!")
    for fp, sz in imgs[:24]:
        d = img_dims(fp)
        dim_s = f"{d[0]}x{d[1]}px" if d else "unknown-px"
        out.append(f"- {fp} ({dim_s}, {fmt_size(sz)})")
    if len(imgs) > 24:
        out.append(f"- ... and {len(imgs) - 24} more images")

# PDFs
pdfs = by_ext.get(".pdf", [])
if pdfs:
    out.append(f"\n### PDFs ({len(pdfs)}) — use search_pdf for large standards (>15 pages)")
    pdf_mod = None
    if avail["pymupdf"]:
        import pymupdf as pdf_mod
    elif avail["fitz"]:
        import fitz as pdf_mod
    for fp, sz in pdfs[:20]:
        if ARCHIVE_RE.search(fp):
            out.append(f"- [SKIPPED ARCHIVE] {fp} ({fmt_size(sz)})")
            continue
        if pdf_mod is None:
            out.append(f"- {fp} ({fmt_size(sz)})")
            continue
        try:
            doc = pdf_mod.open(fp)
            n_pg = len(doc)
            p0 = doc[0].get_text("text") if n_pg > 0 else ""
            has_imgs = bool(doc[0].get_images()) if n_pg > 0 else False
            kind = "vector+img" if (len(p0.strip()) > 30 and has_imgs) else ("vector" if len(p0.strip()) > 30 else "raster/scanned")
            title_snip = " ".join(p0.split())[:110]
            refs = sorted(set(SHEET_RE.findall(p0[:4000])))[:6]
            ref_s = f" | refs: {', '.join(refs)}" if refs else ""
            toc = []
            if n_pg > 15:
                for lvl, t, pg in (doc.get_toc() or [])[:6]:
                    toc.append(f"p{pg}:{t[:35]}")
            toc_s = f" | TOC: {'; '.join(toc)}" if toc else ""
            out.append(f"- {fp} ({n_pg}p, {fmt_size(sz)}, {kind}){ref_s}{toc_s}")
            if title_snip:
                out.append(f"  p1: {title_snip}")
            doc.close()
        except Exception as exc:
            out.append(f"- {fp} ({fmt_size(sz)}, err={type(exc).__name__})")
    if len(pdfs) > 20:
        out.append(f"- ... and {len(pdfs) - 20} more PDFs")

# DXFs
dxfs = by_ext.get(".dxf", [])
if dxfs:
    out.append(f"\n### CAD DXFs ({len(dxfs)})")
    for fp, sz in dxfs[:12]:
        if ARCHIVE_RE.search(fp):
            out.append(f"- [SKIPPED ARCHIVE] {fp} ({fmt_size(sz)})")
            continue
        if not avail["ezdxf"]:
            out.append(f"- {fp} ({fmt_size(sz)})")
            continue
        try:
            import ezdxf
            doc = ezdxf.readfile(fp)
            msp = doc.modelspace()
            layers = [l.dxf.name for l in doc.layers][:12]
            etypes = collections.Counter(e.dxftype() for e in msp)
            texts = []
            for e in msp:
                if e.dxftype() == "TEXT" and getattr(e.dxf, "text", "").strip():
                    texts.append(e.dxf.text.strip()[:40])
                elif e.dxftype() == "MTEXT" and hasattr(e, "text") and e.text.strip():
                    texts.append(" ".join(e.text.split())[:40])
                if len(texts) >= 6:
                    break
            et_s = ", ".join(f"{k}:{v}" for k, v in etypes.most_common(6))
            tx_s = f" | txt: {'; '.join(texts)}" if texts else ""
            out.append(f"- {fp} ({fmt_size(sz)}) | entities: {et_s} | layers({len(doc.layers)}): {', '.join(layers[:8])}{tx_s}")
        except Exception as exc:
            out.append(f"- {fp} ({fmt_size(sz)}, err={type(exc).__name__})")

# IFCs
ifcs = by_ext.get(".ifc", [])
if ifcs:
    out.append(f"\n### BIM IFC Models ({len(ifcs)})")
    for fp, sz in ifcs[:10]:
        try:
            schema = "?"
            named = []
            counts = collections.Counter()
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for i, line in enumerate(f):
                    if i < 40 and schema == "?":
                        sm = STEP_SCHEMA_RE.search(line)
                        if sm:
                            schema = sm.group(1)
                    em = STEP_ENTITY_RE.search(line)
                    if em:
                        counts[em.group(1)] += 1
                    if len(named) < 12:
                        nm = STEP_NAMED_RE.search(line)
                        if nm:
                            named.append(f"{nm.group(1)}={nm.group(2)!r}")
                    if sz > 50_000_000 and i > 400_000:
                        break
            top_e = ", ".join(f"{k}:{v}" for k, v in counts.most_common(8))
            nm_s = f" | named: {', '.join(named[:6])}" if named else ""
            out.append(f"- {fp} ({fmt_size(sz)}, schema={schema}){nm_s} | top: {top_e}")
        except Exception as exc:
            out.append(f"- {fp} ({fmt_size(sz)}, err={type(exc).__name__})")

# Spreadsheets
xlsxs = by_ext.get(".xlsx", [])
if xlsxs:
    out.append(f"\n### Spreadsheets ({len(xlsxs)})")
    for fp, sz in xlsxs[:12]:
        if ARCHIVE_RE.search(fp):
            out.append(f"- [SKIPPED ARCHIVE] {fp} ({fmt_size(sz)})")
            continue
        if not avail["openpyxl"]:
            out.append(f"- {fp} ({fmt_size(sz)})")
            continue
        try:
            import openpyxl
            wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
            s_info = []
            for sn in wb.sheetnames[:8]:
                ws = wb[sn]
                hdr = ""
                for row in ws.iter_rows(min_row=1, max_row=2, max_col=8, values_only=True):
                    vals = [str(v)[:20] for v in row if v is not None]
                    if vals:
                        hdr = f"[{', '.join(vals[:5])}]"
                        break
                s_info.append(f"{sn}{hdr}")
            wb.close()
            out.append(f"- {fp} ({fmt_size(sz)}) | sheets: {'; '.join(s_info)}")
        except Exception as exc:
            out.append(f"- {fp} ({fmt_size(sz)}, err={type(exc).__name__})")

# CSVs
csvs = by_ext.get(".csv", [])
if csvs:
    out.append(f"\n### CSV Data Files ({len(csvs)})")
    for fp, sz in csvs[:18]:
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                hdr = f.readline().strip()[:100]
                nrows = sum(1 for _ in f)
            out.append(f"- {fp} ({nrows} rows, {fmt_size(sz)}) | cols: {hdr}")
        except Exception:
            out.append(f"- {fp} ({fmt_size(sz)})")
    if len(csvs) > 18:
        out.append(f"- ... and {len(csvs) - 18} more CSVs")

# Markdown / text / scripts
for label, exts in [("Docs/Specs (.md/.txt/.docx)", (".md", ".txt", ".docx")), ("Scripts (.py)", (".py",))]:
    items = []
    for e in exts:
        items.extend(by_ext.get(e, []))
    if items:
        out.append(f"\n### {label} ({len(items)})")
        for fp, sz in items[:20]:
            out.append(f"- {fp} ({fmt_size(sz)})")
        if len(items) > 20:
            out.append(f"- ... and {len(items) - 20} more")

text = "\n".join(out)
if len(text) > MAX_CHARS:
    text = text[: MAX_CHARS - 60] + "\n\n[... index truncated; inspect remaining dirs with bash ...]"
print(text)
"""

_SEARCH_PDF_SCRIPT = r"""
import json, re, sys
path, query, max_hits = sys.argv[1], sys.argv[2], int(sys.argv[3])
try:
    import pymupdf as fitz
except ImportError:
    import fitz

doc = fitz.open(path)
pat = re.compile(re.escape(query), re.I)
words = [w for w in re.split(r"\s+", query.strip()) if w]
hits = []
for i, page in enumerate(doc):
    txt = page.get_text("text")
    m = pat.search(txt)
    if not m and len(words) > 1:
        low = txt.lower()
        if all(w.lower() in low for w in words):
            pos = low.find(words[0].lower())
            start = max(0, pos - 120)
            end = min(len(txt), pos + 280)
            hits.append({"page": i + 1, "snippet": " ".join(txt[start:end].split())})
    elif m:
        start = max(0, m.start() - 120)
        end = min(len(txt), m.end() + 280)
        hits.append({"page": i + 1, "snippet": " ".join(txt[start:end].split())})
    if len(hits) >= max_hits:
        break
print(json.dumps({"path": path, "pages": len(doc), "query": query, "hits": hits}))
doc.close()
"""


async def build_project_index(session: taskbridge.Session) -> str:
  """Runs the zero-token multi-format workspace indexer inside the task container."""
  roots = [session.workdir]
  for extra in ("/filesystem", "/app/files", "/app"):
    if extra != session.workdir:
      roots.append(extra)
  cmd = (
      f"python3 -c {shlex.quote(_INDEX_SCRIPT)}"
      f" {MAX_INDEX_CHARS} {MAX_FILES} {shlex.quote(json.dumps(roots))}"
  )
  try:
    res = await session.exec(cmd, timeout_sec=45)
  except Exception as exc:  # pylint: disable=broad-exception-caught
    await session.log(f"indexer failed: {type(exc).__name__}: {exc}")
    return ""
  if res.get("exit_code") != 0 or not (res.get("output") or "").strip():
    await session.log(
        f"indexer exit={res.get('exit_code')}: {(res.get('output') or '')[:200]}"
    )
    return ""
  return res["output"].strip()


async def search_pdf_tool(
    session: taskbridge.Session,
    path: str,
    query: str,
    max_hits: int = 10,
) -> str:
  """Searches a PDF inside the task container (with Serve-side fallback)."""
  max_hits = max(1, min(25, int(max_hits)))
  cmd = (
      f"python3 -c {shlex.quote(_SEARCH_PDF_SCRIPT)}"
      f" {shlex.quote(path)} {shlex.quote(query)} {max_hits}"
  )
  try:
    res = await session.exec(cmd, timeout_sec=45)
  except taskbridge.TaskError as exc:
    return f"error: search_pdf failed: {exc}"
  if res.get("exit_code") == 0 and (res.get("output") or "").strip():
    try:
      data = json.loads(res["output"].strip().splitlines()[-1])
      hits = data.get("hits") or []
      if not hits:
        return (
            f"No matches for {query!r} in {path} ({data.get('pages', '?')} pages)."
        )
      lines = [
          f"PDF search {path} ({data.get('pages', '?')} pages) for {query!r}:"
      ]
      for h in hits:
        lines.append(f"- p.{h['page']}: {h['snippet']}")
      return "\n".join(lines)
    except ValueError:
      return res["output"].strip()

  # Serve-container fallback (works even if task container lacks pymupdf)
  try:
    import pymupdf as fitz  # pylint: disable=g-import-not-at-top
    import re  # pylint: disable=g-import-not-at-top

    raw = await session.read_file(path)
    doc = fitz.open(stream=raw, filetype="pdf")
    pat = re.compile(re.escape(query), re.I)
    hits = []
    for i, page in enumerate(doc):
      txt = page.get_text("text")
      m = pat.search(txt)
      if m:
        s = max(0, m.start() - 120)
        e = min(len(txt), m.end() + 280)
        hits.append(f"- p.{i + 1}: {' '.join(txt[s:e].split())}")
      if len(hits) >= max_hits:
        break
    n_pg = len(doc)
    doc.close()
    if not hits:
      return f"No matches for {query!r} in {path} ({n_pg} pages)."
    return "\n".join([f"PDF search {path} ({n_pg} pages) for {query!r}:"] + hits)
  except Exception as exc:  # pylint: disable=broad-exception-caught
    return f"error: search_pdf failed for {path}: {exc}"
