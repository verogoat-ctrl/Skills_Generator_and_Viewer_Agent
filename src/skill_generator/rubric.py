from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from skill_generator.schema import LevelRubricLine


def _first_proficiency_levels(root: dict[str, Any]) -> list[dict[str, Any]] | None:
    comps = root.get("competencies")
    if not isinstance(comps, list):
        return None
    for comp in comps:
        if not isinstance(comp, dict):
            continue
        skills = comp.get("skills")
        if not isinstance(skills, list):
            continue
        for sk in skills:
            if not isinstance(sk, dict):
                continue
            blocks = sk.get("building_blocks")
            if not isinstance(blocks, list) or not blocks:
                continue
            first = blocks[0]
            if not isinstance(first, dict):
                continue
            pl = first.get("proficiency_levels")
            if isinstance(pl, list) and pl:
                return pl
    return None


def load_level_rubric(path: Path) -> list[LevelRubricLine]:
    """Take level names/subtitles from the first building block in the progression file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Progression JSON must be an object")
    levels = _first_proficiency_levels(data)
    if not levels:
        raise ValueError("Could not find proficiency_levels in progression JSON")
    out: list[LevelRubricLine] = []
    for entry in levels:
        if not isinstance(entry, dict):
            continue
        try:
            lvl = int(entry["level"])
            name = str(entry["level_name"]).strip()
            sub = str(entry["level_subtitle"]).strip()
        except (KeyError, TypeError, ValueError):
            continue
        out.append(LevelRubricLine(level=lvl, level_name=name, level_subtitle=sub))
    out.sort(key=lambda x: x.level)
    if len(out) != 5 or {x.level for x in out} != {1, 2, 3, 4, 5}:
        raise ValueError("Expected exactly five proficiency levels numbered 1–5")
    return out


def format_rubric_for_prompt(lines: list[LevelRubricLine]) -> str:
    parts = []
    for ln in lines:
        parts.append(
            f"Level {ln.level} — {ln.level_name} ({ln.level_subtitle})"
        )
    return "\n".join(parts)
