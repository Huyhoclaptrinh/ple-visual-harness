# Vector-First, Vision-Second: `ple-visual-harness`

An open-source agent harness for **Physical-Engineering's Last Exam (PLE)** that treats technical drawings and project folders as structured vector-and-spatial documents rather than flat images—combining zero-token PDF/workspace pre-indexing, grid-guided active visual zoom, deterministic deliverable verification, and adaptive reasoning effort under strict container budgets (2 vCPU, 4 GB RAM, no GPU).

- **License:** Apache-2.0 (`LICENSE`)
- **Primary Stage 1 / Stage 2 Submission (`main`):** `google-cloud/glm-5.2` (v3 harness, `95fdefe` + exported 29/29 `artifacts/`)
- **Cross-Model Ablation Branch (`feat/step3-v4-multimodal`):** `google-cloud/gemma-4-26b` (v4 multimodal, `0ea7a5a`)

## 4-Layer Architecture

| File | Layer | Role |
|---|---|---|
| `indexer.py` | **A — Zero-Token Pre-Indexing** | Scans project folders before Turn 1 (`$0` tokens), flags `SUPERSEDED`/archive revisions, detects container libraries (`ifcopenshell`, `pymupdf`, `ezdxf`, `shapely`, etc.), extracts PDF metadata/callouts, and provides `search_pdf`. |
| `vision_tools.py` | **B — Guided Active Vision** | Runs inside the **Serve container** (`Pillow` + `PyMuPDF`, `146 MiB` bundle) so `view_sheet` (`A1..D4` grid) and `zoom_region` (`300 DPI` ROI crop + PDF vector text) work on bare task containers. Enforces bounded LRU cache and vision budgets; auto-gates off for text-only models. |
| `guardrails.py` | **C — Deterministic Guardrails** | `LoopDetector` caches/blocks repeated identical tool calls with a circuit breaker. `DeliverableGatekeeper` validates deliverables (ZIP/CSV/XLSX/PDF/DOCX integrity, Python syntax, IFC4 EXPRESS schema via `ifcopenshell.validate` or pure-Python STEP fallback) before allowing `done`. |
| `serve.py` | **D — Adaptive Effort & Compaction** | Lowers `reasoning_effort` to `medium` on pure-lookup turns, escalates to `max`/`high` for coding/verification, compacts old tool results at `COMPACT_AT_TOKENS`, and bridges MCP tools over `taskbridge.py`. |
| `submission.yaml` | Configuration | Declares `model_api: google-cloud/glm-5.2`, `/opt/harness/venv` build, entrypoint, and feature flags. |

## Tech Stack

- **Serve container:** Python 3.12, `uv`, `openai==3.26.1`, `websockets==15.0.1`, `pillow>=11.0.0,<13.0.0`, `pymupdf>=1.25.0,<1.29.0`
- **Orchestrator & proxy:** `google-research/ple`, `harbor==0.20.0`, `kit/model_proxy` (LiteLLM on GCP Vertex AI)
- **Dataset:** `google/physical-engineerings-last-exam` (downloaded at eval time into `~/.cache/plebench/`; **never redistributed in this repository**)

## 29/29 Public Dev Benchmark Results

| Metric | `glm-5.2` v3 (`main`, text-only) | `gemma-4-26b` v4 (`0ea7a5a`, multimodal) |
|---|---|---|
| Tasks measured | **`29/29`** (`unmeasured: []`) | **`29/29`** (`unmeasured: []`) |
| **Overall mean (29 tasks)** | **`0.246536`** (+78.6% vs `0.138` gate) | `0.060736` |
| **12 pure-`checks` (no LLM judge)** | **`0.1489`** (+7.9% vs `0.138` gate) | `0.0174` |
| **17 `rubric`/`checks-judge`** | `0.3154` *(dev judge: `glm-5.2` + `gpt-oss-120b` regrade)* | `0.0913` |
| Total input tokens | `416.57M` | `57.16M` |
| Prompt cache hit | **`90.6%`** (`377.46M`) | `9.7%` (`5.52M`) |
| Total agent runtime | `28.23h` | `7.11h` (4.0× faster) |
| Committed `artifacts/` | `141 MiB` (`624` files, `27/29 usable`) | *(kept separate, `--no-export`)* |

> **Dev judge disclosure:** Local dev `rubric` and `checks-judge` tasks were graded with `JUDGE_MODEL=glm-5.2` (except `foundation-strategy`, re-graded with `JUDGE_MODEL=gpt-oss-120b` after `glm-5.2-judge` exhausted its 16k output limit on reasoning). Official Stage 2 grading uses Claude Opus 5.5; the 12 judge-free `checks` tasks (`0.1489`) serve as the unbiased anchor.

### Discipline Breakdown (29 Dev Tasks)

| Discipline | Tasks | `glm-5.2` v3 | `gemma-4-26b` v4 |
|---|---:|---:|---:|
| Structural | 4 | `0.1528` | `0.0107` |
| Civil | 9 | `0.3156` | `0.0896` |
| Electrical | 9 | `0.2471` | `0.0847` |
| Mechanical | 7 | `0.2106` | `0.0214` |

## Setup & Testing

### 1. Local unit checks (no Docker required)
```bash
python3 -m py_compile serve.py indexer.py vision_tools.py guardrails.py taskbridge.py
```

### 2. Full evaluation on Linux (requires kernel `CONFIG_NFT_FIB_INET` for Harbor `no-network` mode)
```bash
# Start Vertex AI LiteLLM proxy from google-research/ple (keep keys in gitignored local.env)
set -a && source ~/ple/local.env && set +a
~/ple/kit/model_proxy/start.sh &

# Verify compliance, smoke test, MCP bridge, and artifacts/
cd ~/ple
uv run python -m kit check ../ple-visual-harness --env-file local.env

# Run evaluation (use --no-export to avoid modifying artifacts/)
uv run python eval/run.py ../ple-visual-harness --env-file local.env --trials 1 --no-export
```

### 3. Artifact validation
```bash
cd ~/ple
uv run python -m kit artifacts ../ple-visual-harness
```
