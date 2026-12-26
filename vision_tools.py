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

"""Layer B: Guided active visual inspection tools running in the Serve container.

Uses Pillow + PyMuPDF installed in `/opt/harness/venv` so coordinate-grid
overlays and high-DPI ROI zoom work on ANY task container — even bare
`python:3.11-slim` images that lack Pillow or PyMuPDF.
"""

from __future__ import annotations

import base64
import hashlib
import io
import os
import pathlib
import re
import shlex
import time
from typing import Any

import taskbridge

CACHE_DIR = pathlib.Path("/tmp/vision_cache")
MAX_CACHE_BYTES = 128 * 1024 * 1024  # Respect Serve container 1 GB /tmp cap
MAX_PNG_B64_BYTES = 1_200_000  # Switch to JPEG if encoded PNG exceeds 1.2 MB
CHUNK_READ_BYTES = 6 * 1024 * 1024

GRID_RE = re.compile(r"^(\d+)\s*[xX×]\s*(\d+)$")
CELL_RE = re.compile(r"^([A-Za-z]+)(\d+)$")


def _col_label(idx: int) -> str:
  """0 -> 'A', 1 -> 'B', ..."""
  s = ""
  n = idx + 1
  while n > 0:
    n, r = divmod(n - 1, 26)
    s = chr(ord("A") + r) + s
  return s


def _col_index(label: str) -> int:
  val = 0
  for ch in label.upper():
    val = val * 26 + (ord(ch) - ord("A") + 1)
  return val - 1


def _parse_grid(grid: str) -> tuple[int, int]:
  m = GRID_RE.match((grid or "4x4").strip())
  if not m:
    return 4, 4
  cols = max(1, min(12, int(m.group(1))))
  rows = max(1, min(12, int(m.group(2))))
  return cols, rows


def parse_region_box(
    grid_cell: str,
    grid: str,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    pad: float = 0.08,
) -> tuple[float, float, float, float, str]:
  """Resolves a grid cell/range (e.g. 'B2' or 'B2:C3') or normalized box."""
  cols, rows = _parse_grid(grid)
  gc = (grid_cell or "").strip()
  if gc:
    parts = [p.strip() for p in gc.split(":") if p.strip()]
    m1 = CELL_RE.match(parts[0]) if parts else None
    m2 = CELL_RE.match(parts[1]) if len(parts) > 1 else m1
    if m1 and m2:
      c1 = max(0, min(cols - 1, _col_index(m1.group(1))))
      r1 = max(0, min(rows - 1, int(m1.group(2)) - 1))
      c2 = max(0, min(cols - 1, _col_index(m2.group(1))))
      r2 = max(0, min(rows - 1, int(m2.group(2)) - 1))
      lo_c, hi_c = min(c1, c2), max(c1, c2)
      lo_r, hi_r = min(r1, r2), max(r1, r2)
      cw, ch = 1.0 / cols, 1.0 / rows
      nx1 = max(0.0, lo_c * cw - cw * pad)
      ny1 = max(0.0, lo_r * ch - ch * pad)
      nx2 = min(1.0, (hi_c + 1) * cw + cw * pad)
      ny2 = min(1.0, (hi_r + 1) * ch + ch * pad)
      return nx1, ny1, nx2, ny2, gc.upper()

  lo_x, hi_x = max(0.0, min(x1, x2)), min(1.0, max(x1, x2))
  lo_y, hi_y = max(0.0, min(y1, y2)), min(1.0, max(y1, y2))
  if hi_x - lo_x < 0.01 or hi_y - lo_y < 0.01:
    return 0.0, 0.0, 1.0, 1.0, "full"
  return lo_x, lo_y, hi_x, hi_y, f"[{lo_x:.2f},{lo_y:.2f}]-[{hi_x:.2f},{hi_y:.2f}]"


def _prune_cache() -> None:
  if not CACHE_DIR.exists():
    return
  entries = []
  total = 0
  for p in CACHE_DIR.iterdir():
    if p.is_file():
      st = p.stat()
      entries.append((st.st_mtime, st.st_size, p))
      total += st.st_size
  if total <= MAX_CACHE_BYTES:
    return
  entries.sort()  # oldest first
  for _, sz, p in entries:
    try:
      p.unlink()
      total -= sz
    except OSError:
      pass
    if total <= MAX_CACHE_BYTES * 3 // 4:
      break


async def fetch_bytes_cached(session: taskbridge.Session, abs_path: str) -> bytes:
  """Fetches file bytes from task container with bounded Serve-side LRU cache."""
  CACHE_DIR.mkdir(parents=True, exist_ok=True)
  sess_key = str((getattr(session, "task", None) or {}).get("session") or id(session))
  digest = hashlib.sha256(f"{sess_key}:{abs_path}".encode()).hexdigest()[:24]
  ext = pathlib.Path(abs_path).suffix.lower()[:10]
  cpath = CACHE_DIR / f"{digest}{ext}"
  if cpath.exists():
    try:
      os.utime(cpath, None)
      return cpath.read_bytes()
    except OSError:
      pass

  try:
    data = await session.read_file(abs_path)
  except taskbridge.TaskError:
    # Chunked fallback for files > 10 MB
    res = await session.exec(
        f"stat -c%s {shlex.quote(abs_path)}", timeout_sec=30
    )
    if res.get("exit_code") != 0:
      raise
    total_sz = int((res.get("output") or "0").strip().splitlines()[-1])
    if total_sz > 64 * 1024 * 1024:
      raise RuntimeError(f"file too large to cache ({total_sz} bytes)")
    buf = bytearray()
    offset = 0
    while offset < total_sz:
      cmd = (
          f"dd if={shlex.quote(abs_path)} bs=1 skip={offset}"
          f" count={CHUNK_READ_BYTES} 2>/dev/null | base64 -w0"
      )
      chunk_res = await session.exec(cmd, timeout_sec=90)
      if chunk_res.get("exit_code") != 0:
        raise RuntimeError(f"chunk read failed at offset {offset}")
      raw_b64 = (chunk_res.get("output") or "").strip()
      part = base64.b64decode(raw_b64)
      if not part:
        break
      buf.extend(part)
      offset += len(part)
    data = bytes(buf)

  if len(data) <= MAX_CACHE_BYTES // 2:
    try:
      cpath.write_bytes(data)
      _prune_cache()
    except OSError:
      pass
  return data


def _overlay_grid(img: Any, grid: str) -> Any:
  """Draws coordinate grid lines and cell labels (A1, B2, ...) onto a copy."""
  from PIL import Image, ImageDraw  # pylint: disable=g-import-not-at-top

  cols, rows = _parse_grid(grid)
  base = img.convert("RGBA")
  w, h = base.size
  overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(overlay)

  lw = max(1, min(3, min(w, h) // 500))
  line_color = (220, 40, 40, 145)
  bg_color = (220, 40, 40, 210)
  txt_color = (255, 255, 255, 255)

  for c in range(1, cols):
    x = int(round(w * c / cols))
    draw.line([(x, 0), (x, h)], fill=line_color, width=lw)
  for r in range(1, rows):
    y = int(round(h * r / rows))
    draw.line([(0, y), (w, y)], fill=line_color, width=lw)

  # Outer frame
  draw.rectangle([(0, 0), (w - 1, h - 1)], outline=(30, 90, 210, 180), width=lw + 1)

  # Normalized axis ticks (0.25, 0.50, 0.75) along top & left borders
  tick_bg = (30, 90, 210, 205)
  tick_len = max(6, min(14, min(w, h) // 100))
  for frac in (0.25, 0.50, 0.75):
    lbl = f"{frac:.2f}"
    tx = int(round(w * frac))
    draw.line([(tx, 0), (tx, tick_len)], fill=tick_bg, width=max(2, lw))
    tbx = max(2, min(w - 36, tx - 17))
    tby_top = 24
    draw.rectangle([(tbx, tby_top), (tbx + 34, tby_top + 14)], fill=tick_bg)
    draw.text((tbx + 4, tby_top + 1), lbl, fill=txt_color)
    ty = int(round(h * frac))
    draw.line([(0, ty), (tick_len, ty)], fill=tick_bg, width=max(2, lw))
    tby = max(24, min(h - 16, ty + 24))
    draw.rectangle([(4, tby), (38, tby + 14)], fill=tick_bg)
    draw.text((8, tby + 1), lbl, fill=txt_color)

  # Labels in top-left of each grid cell
  for r in range(rows):
    for c in range(cols):
      cx = int(round(w * c / cols)) + 4
      cy = int(round(h * r / rows)) + 4
      lbl = f"{_col_label(c)}{r + 1}"
      bw = max(22, len(lbl) * 8 + 8)
      bh = 16
      draw.rectangle([(cx, cy), (cx + bw, cy + bh)], fill=bg_color)
      draw.text((cx + 4, cy + 2), lbl, fill=txt_color)

  return Image.alpha_composite(base, overlay).convert("RGB")


def _encode_image(img: Any) -> tuple[str, str, int]:
  """Encodes PIL image as 3-channel RGB base64 data URL (PNG, or JPEG fallback).

  Two defenses for Vertex AI Gemma 4's strict RGB requirement:
  1. Never pass optimize=True to Pillow's PNG encoder (it can collapse monochrome
     RGB renders to 1-channel grayscale, color type 0).
  2. Draw a 2px chromatic border on RGB images so Vertex AI never rejects pure
     achromatic (R==G==B everywhere) crops from B&W PDFs as grayscale.
  """
  from PIL import ImageDraw  # pylint: disable=g-import-not-at-top

  rgb = img.convert("RGB").copy()
  w, h = rgb.size
  if w >= 2 and h >= 2:
    ImageDraw.Draw(rgb).rectangle(
        [(0, 0), (w - 1, h - 1)], outline=(30, 90, 210), width=2
    )
  buf = io.BytesIO()
  rgb.save(buf, format="PNG", optimize=False)
  raw = buf.getvalue()
  mime = "image/png"
  is_truecolor_rgb_png = len(raw) > 25 and raw[25] == 2
  if len(raw) > MAX_PNG_B64_BYTES or not is_truecolor_rgb_png:
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=88, optimize=True)
    raw = buf.getvalue()
    mime = "image/jpeg"
  b64 = base64.b64encode(raw).decode("ascii")
  return f"data:{mime};base64,{b64}", mime, len(raw)


def _resize_to_max(img: Any, max_dim: int) -> Any:
  from PIL import Image  # pylint: disable=g-import-not-at-top

  w, h = img.size
  longest = max(w, h)
  if longest <= max_dim:
    return img
  scale = max_dim / float(longest)
  nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
  return img.resize((nw, nh), Image.Resampling.LANCZOS)


def render_sheet_sync(
    raw_bytes: bytes,
    path: str,
    page: int = 1,
    grid: str = "4x4",
    dpi: int = 150,
    max_dim: int = 1400,
) -> tuple[str, str]:
  """Returns (data_url, metadata_summary)."""
  from PIL import Image  # pylint: disable=g-import-not-at-top

  ext = pathlib.Path(path).suffix.lower()
  pdf_meta = ""
  if ext == ".pdf":
    import pymupdf as fitz  # pylint: disable=g-import-not-at-top

    doc = fitz.open(stream=raw_bytes, filetype="pdf")
    pidx = max(0, min(len(doc) - 1, int(page) - 1))
    pg = doc[pidx]
    pix = pg.get_pixmap(dpi=max(72, min(300, int(dpi))), alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    txt = " ".join(pg.get_text("text").split())[:500]
    pdf_meta = f" | PDF page {pidx + 1}/{len(doc)}" + (
        f" | p{pidx + 1} text preview: {txt}" if txt else " | (no vector text)"
    )
    doc.close()
  else:
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")

  orig_w, orig_h = img.size
  img = _resize_to_max(img, max(400, min(2200, int(max_dim))))
  gridded = _overlay_grid(img, grid)
  data_url, mime, nbytes = _encode_image(gridded)
  cols, rows = _parse_grid(grid)
  summary = (
      f"Rendered {path} (orig {orig_w}x{orig_h}px -> sent {gridded.size[0]}x{gridded.size[1]}px, "
      f"{mime}, {nbytes // 1024}KB) with {cols}x{rows} coordinate grid "
      f"(A1..{_col_label(cols - 1)}{rows}). Call zoom_region with grid_cell='B2' "
      f"(or range 'B2:C3', or normalized x1,y1,x2,y2) to inspect small callouts, "
      f"symbols, legends, and dimensions at high resolution.{pdf_meta}"
  )
  return data_url, summary


def render_zoom_sync(
    raw_bytes: bytes,
    path: str,
    page: int = 1,
    grid_cell: str = "",
    grid: str = "4x4",
    x1: float = 0.0,
    y1: float = 0.0,
    x2: float = 1.0,
    y2: float = 1.0,
    dpi: int = 300,
    max_dim: int = 1600,
) -> tuple[str, str]:
  """Returns (data_url, metadata_summary) for a high-DPI ROI crop."""
  from PIL import Image  # pylint: disable=g-import-not-at-top

  nx1, ny1, nx2, ny2, region_lbl = parse_region_box(grid_cell, grid, x1, y1, x2, y2)
  ext = pathlib.Path(path).suffix.lower()
  vec_note = ""

  if ext == ".pdf":
    import pymupdf as fitz  # pylint: disable=g-import-not-at-top

    doc = fitz.open(stream=raw_bytes, filetype="pdf")
    pidx = max(0, min(len(doc) - 1, int(page) - 1))
    pg = doc[pidx]
    rect = pg.rect
    clip = fitz.Rect(
        rect.x0 + rect.width * nx1,
        rect.y0 + rect.height * ny1,
        rect.x0 + rect.width * nx2,
        rect.y0 + rect.height * ny2,
    )
    pix = pg.get_pixmap(dpi=max(120, min(400, int(dpi))), clip=clip, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    # Visual-symbolic cross-check: vector words inside this ROI
    words = pg.get_text("words", clip=clip) or []
    if words:
      snippet = " ".join(w[4] for w in words[:120])[:1000]
      vec_note = f"\nVector text inside ROI ({len(words)} words): {snippet}"
    doc.close()
  else:
    full = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    fw, fh = full.size
    box = (
        int(round(fw * nx1)),
        int(round(fh * ny1)),
        max(int(round(fw * nx1)) + 1, int(round(fw * nx2))),
        max(int(round(fh * ny1)) + 1, int(round(fh * ny2))),
    )
    img = full.crop(box)

  crop_w, crop_h = img.size
  # Upscale tiny crops moderately so small valve/device symbols are crisp
  if max(crop_w, crop_h) < 700:
    scale = min(3.0, 900.0 / max(1, max(crop_w, crop_h)))
    img = img.resize(
        (int(round(crop_w * scale)), int(round(crop_h * scale))),
        Image.Resampling.LANCZOS,
    )
  else:
    img = _resize_to_max(img, max(400, min(2200, int(max_dim))))

  data_url, mime, nbytes = _encode_image(img)
  summary = (
      f"Zoomed {path} region={region_lbl} "
      f"norm=({nx1:.3f},{ny1:.3f})-({nx2:.3f},{ny2:.3f}) "
      f"(crop {crop_w}x{crop_h}px -> sent {img.size[0]}x{img.size[1]}px, {mime}, {nbytes // 1024}KB)."
      f"{vec_note}"
  )
  return data_url, summary
