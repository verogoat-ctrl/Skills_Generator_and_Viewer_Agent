# Skill Generator (Dreyfus / LDM building blocks)

Generates, for each **building block** in `v2_MAIN.json`, five Dreyfus stages with:

- **Markers** of proficiency  
- **Failure modes**  
- **Diagnostic questions**  
- **Coaching questions**  

Level names and subtitles come from the first block in `dreyfus_progression.json`. Optional grounding text is taken from `Dreyfus-skill-level.pdf`.

## Setup

```powershell
cd "path\to\Skill_Generator"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

Copy `.env.example` to `.env` and set `OPENAI_API_KEY` (and optionally `OPENAI_MODEL`, `OPENAI_BASE_URL`).

## Run

From this folder (where the JSON/PDF files live):

```powershell
# End-to-end (34 blocks — many API calls)
skill-generator

# Smoke test: no API
skill-generator --mock --limit 2

# First 3 blocks with the API
skill-generator --limit 3
```

Outputs:

- `output/dreyfus_matrix.json` — all blocks  
- `output/dreyfus_matrix.md` — readable export  
- `output/block_<id>.json` — one file per block  

Flags:

| Flag | Meaning |
|------|---------|
| `--input` | Path to building blocks JSON (default `./v2_MAIN.json`) |
| `--rubric` | Path to progression JSON (default `./dreyfus_progression.json`) |
| `--paper` | PDF path (default `./Dreyfus-skill-level.pdf` if it exists) |
| `--no-paper` | Do not send PDF text to the model |
| `--out` | Output directory (default `./output`) |
| `--limit N` | Only first N blocks |
| `--mock` | Placeholder content, no API |
| `--resume-from ID` | Generate only from this id onward (e.g. `2.5`). Earlier ids are pulled from existing `output/block_*.json` so `dreyfus_matrix.*` stays complete. |
| `--skip-existing` | Skip API calls when `output/block_<id>.json` already exists (for the active segment). Use with `--resume-from` after an interrupted run. |

**Example:** Stopped after `2.4` — continue without redoing finished blocks:

```powershell
skill-generator --resume-from 2.5 --skip-existing
```

You can use `--skip-existing` alone to fill in only missing `block_*.json` files across the full catalog (no API calls for blocks already on disk).

## Notes

- `v2_MAIN.json` may contain `NaN`; the loader normalizes that to JSON `null` before parsing.  
- Duplicate building block *names* are distinguished by id (`1.7` vs `2.6`, etc.).  
- Generated text is draft quality; edit `output/*.json` or the Markdown export as needed.
