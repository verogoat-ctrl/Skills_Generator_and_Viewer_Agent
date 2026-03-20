from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any


def load_lenient_json_array(path: Path) -> list[dict[str, Any]]:
    """Load v2_MAIN-style export where NaN may appear (invalid in strict JSON)."""
    raw = path.read_text(encoding="utf-8")
    fixed = re.sub(r"\bNaN\b", "null", raw)
    data = json.loads(fixed)
    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array in {path}")
    return [row for row in data if isinstance(row, dict)]


def is_building_block_row(row: dict[str, Any]) -> bool:
    key = row.get("#")
    if not isinstance(key, str):
        return False
    return bool(re.match(r"^\d+\.\d+$", key.strip()))


def normalize_row(row: dict[str, Any]) -> dict[str, Any] | None:
    if not is_building_block_row(row):
        return None
    bb = row.get("Building Block")
    if not isinstance(bb, str) or not bb.strip():
        return None
    desc = row.get("Description")
    ldm = row.get("LDM Skill")
    mech = row.get("Main Cognitive Mechanisms")
    return {
        "id": str(row["#"]).strip(),
        "building_block": bb.strip(),
        "description": desc.strip() if isinstance(desc, str) else "",
        "ldm_skill": ldm.strip() if isinstance(ldm, str) else "",
        "main_cognitive_mechanisms": mech.strip() if isinstance(mech, str) else "",
        "ldm_sub_skill": "",
        "alternative_ldm_skill": "",
    }


def load_tag_mapping(path: Path) -> dict[str, dict[str, str]]:
    """Load a semicolon-delimited CSV mapping block ids to extra tag fields."""
    mapping: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        id_key = next((k for k in (reader.fieldnames or []) if k.strip().lstrip("\ufeff") == "#"), "#")
        for row in reader:
            block_id = (row.get(id_key) or "").strip()
            if not re.match(r"^\d+\.\d+$", block_id):
                continue
            mapping[block_id] = {
                "ldm_sub_skill": (row.get("LDM Sub-Skill") or "").strip(),
                "alternative_ldm_skill": (row.get("Alternative LDM Skill") or "").strip(),
            }
    return mapping


def apply_tag_mapping(rows: list[dict[str, str]], mapping: dict[str, dict[str, str]]) -> None:
    for row in rows:
        tags = mapping.get(row["id"], {})
        row["ldm_sub_skill"] = tags.get("ldm_sub_skill", "")
        row["alternative_ldm_skill"] = tags.get("alternative_ldm_skill", "")
