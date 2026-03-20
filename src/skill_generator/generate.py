from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from anthropic import Anthropic
from pydantic import ValidationError

from skill_generator.io_util import apply_tag_mapping, load_lenient_json_array, load_tag_mapping, normalize_row
from skill_generator.llm_client import call_json_object, repair_json_retry
from skill_generator.pdf_text import extract_pdf_text
from skill_generator.prompts import SYSTEM, user_prompt
from skill_generator.rubric import format_rubric_for_prompt, load_level_rubric
from skill_generator.schema import BuildingBlockResult, LevelRubricLine, StageOutput

Client = Anthropic

_ID_RE = re.compile(r"^\d+\.\d+$")


def block_part_path(out_dir: Path, block_id: str) -> Path:
    return out_dir / f"block_{block_id.replace('.', '_')}.json"


def parse_block_id(block_id: str) -> tuple[int, ...]:
    s = block_id.strip()
    if not _ID_RE.match(s):
        raise ValueError(f"Invalid block id {block_id!r}; expected form like 1.10 or 2.3")
    return tuple(int(p) for p in s.split("."))


def _load_part_file(path: Path) -> BuildingBlockResult:
    return BuildingBlockResult.model_validate_json(path.read_text(encoding="utf-8"))


def _unwrap_result(obj: dict[str, Any]) -> dict[str, Any]:
    if "result" in obj and isinstance(obj["result"], dict):
        return obj["result"]
    return obj


def _normalize_stages(
    inner: dict[str, Any],
    row: dict[str, str],
    rubric_by_level: dict[int, LevelRubricLine],
) -> BuildingBlockResult:
    raw_stages = inner.get("stages")
    if not isinstance(raw_stages, list) or len(raw_stages) != 5:
        raise ValueError("Expected result.stages to be a list of length 5")

    by_level: dict[int, dict[str, Any]] = {}
    for item in raw_stages:
        if not isinstance(item, dict):
            raise ValueError("Each stage must be an object")
        lvl = int(item["level"])
        by_level[lvl] = item

    if set(by_level.keys()) != {1, 2, 3, 4, 5}:
        raise ValueError("Stages must include levels 1–5 exactly once")

    stages: list[StageOutput] = []
    for lvl in (1, 2, 3, 4, 5):
        rub = rubric_by_level[lvl]
        s = by_level[lvl]

        def as_str_list(key: str) -> list[str]:
            v = s.get(key)
            if not isinstance(v, list):
                raise ValueError(f"stage level {lvl}: {key} must be a list")
            out = []
            for x in v:
                if isinstance(x, str) and x.strip():
                    out.append(x.strip())
                elif x is not None:
                    out.append(str(x).strip())
            return out

        stages.append(
            StageOutput(
                level=lvl,
                level_name=rub.level_name,
                markers=as_str_list("markers"),
                failure_modes=as_str_list("failure_modes"),
                diagnostic_questions=as_str_list("diagnostic_questions"),
                coaching_questions=as_str_list("coaching_questions"),
            )
        )

    return BuildingBlockResult(
        id=row["id"],
        ldm_skill=row["ldm_skill"],
        ldm_sub_skill=row.get("ldm_sub_skill", ""),
        alternative_ldm_skill=row.get("alternative_ldm_skill", ""),
        building_block=row["building_block"],
        description=row["description"],
        main_cognitive_mechanisms=row["main_cognitive_mechanisms"],
        stages=stages,
    )


def parse_and_validate(
    obj: dict[str, Any],
    row: dict[str, str],
    rubric_by_level: dict[int, LevelRubricLine],
) -> BuildingBlockResult:
    inner = _unwrap_result(obj)
    return _normalize_stages(inner, row, rubric_by_level)


def generate_one(
    client: Client,
    *,
    model: str,
    rubric_lines: list[LevelRubricLine],
    rubric_text: str,
    paper_excerpt: str,
    row: dict[str, str],
) -> BuildingBlockResult:
    rubric_by_level = {r.level: r for r in rubric_lines}
    u = user_prompt(
        rubric_text=rubric_text,
        paper_excerpt=paper_excerpt,
        block_id=row["id"],
        ldm_skill=row["ldm_skill"],
        building_block=row["building_block"],
        description=row["description"],
        main_cognitive_mechanisms=row["main_cognitive_mechanisms"],
    )
    obj: dict[str, Any] | None = None
    try:
        obj = call_json_object(client, model=model, system=SYSTEM, user=u)
        return parse_and_validate(obj, row, rubric_by_level)
    except (json.JSONDecodeError, ValueError, KeyError, ValidationError, TypeError) as e:
        broken = json.dumps(obj, ensure_ascii=False) if obj is not None else ""
        obj2 = repair_json_retry(
            client,
            model=model,
            system=SYSTEM,
            broken_content=broken or str(e),
            error=str(e),
        )
        return parse_and_validate(obj2, row, rubric_by_level)


def mock_result(row: dict[str, str], rubric_lines: list[LevelRubricLine]) -> BuildingBlockResult:
    rubric_by_level = {r.level: r for r in rubric_lines}
    stages = []
    for lvl in (1, 2, 3, 4, 5):
        rub = rubric_by_level[lvl]
        stages.append(
            StageOutput(
                level=lvl,
                level_name=rub.level_name,
                markers=[f"[mock] Observable marker for {row['building_block']} at {rub.level_name}"],
                failure_modes=[f"[mock] Typical failure at {rub.level_name}"],
                diagnostic_questions=[f"[mock] How do you currently approach {row['building_block']}?"],
                coaching_questions=[f"[mock] What would help you grow beyond {rub.level_name}?"],
            )
        )
    return BuildingBlockResult(
        id=row["id"],
        ldm_skill=row["ldm_skill"],
        ldm_sub_skill=row.get("ldm_sub_skill", ""),
        alternative_ldm_skill=row.get("alternative_ldm_skill", ""),
        building_block=row["building_block"],
        description=row["description"],
        main_cognitive_mechanisms=row["main_cognitive_mechanisms"],
        stages=stages,
    )


def run_batch(
    *,
    input_path: Path,
    rubric_path: Path,
    paper_path: Path | None,
    tags_path: Path | None = None,
    out_dir: Path,
    client: Client | None,
    model: str,
    limit: int | None,
    mock: bool,
    resume_from: str | None = None,
    skip_existing: bool = False,
) -> list[BuildingBlockResult]:
    rows_in = load_lenient_json_array(input_path)
    rows: list[dict[str, str]] = []
    for r in rows_in:
        n = normalize_row(r)
        if n:
            rows.append(n)
    if tags_path and tags_path.exists():
        tag_map = load_tag_mapping(tags_path)
        apply_tag_mapping(rows, tag_map)
    if limit is not None:
        rows = rows[:limit]

    resume_key: tuple[int, ...] | None = None
    if resume_from is not None:
        resume_key = parse_block_id(resume_from)

    rubric_lines = load_level_rubric(rubric_path)
    rubric_text = format_rubric_for_prompt(rubric_lines)
    paper_excerpt = ""
    if paper_path and paper_path.exists():
        paper_excerpt = extract_pdf_text(paper_path)

    def _patch_tags(res: BuildingBlockResult, row: dict[str, str]) -> BuildingBlockResult:
        res.ldm_sub_skill = row.get("ldm_sub_skill", "")
        res.alternative_ldm_skill = row.get("alternative_ldm_skill", "")
        return res

    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[BuildingBlockResult] = []

    for row in rows:
        bid = row["id"]
        part_path = block_part_path(out_dir, bid)
        row_key = parse_block_id(bid)

        before_resume = resume_key is not None and row_key < resume_key
        if before_resume:
            if part_path.exists():
                try:
                    results.append(_patch_tags(_load_part_file(part_path), row))
                except (ValidationError, json.JSONDecodeError, OSError) as e:
                    print(
                        f"Warning: could not load {part_path.name} ({e}); "
                        "omitting from this run's combined output.",
                        file=sys.stderr,
                    )
            else:
                print(
                    f"Warning: no {part_path.name} for block {bid} before "
                    f"--resume-from {resume_from!r}; omitting from combined output.",
                    file=sys.stderr,
                )
            continue

        if skip_existing and part_path.exists():
            try:
                results.append(_patch_tags(_load_part_file(part_path), row))
                continue
            except (ValidationError, json.JSONDecodeError, OSError) as e:
                print(
                    f"Warning: {part_path.name} invalid ({e}); regenerating.",
                    file=sys.stderr,
                )

        if mock:
            res = mock_result(row, rubric_lines)
        elif client is None:
            raise RuntimeError("Anthropic client is missing; set ANTHROPIC_API_KEY or use --mock")
        else:
            res = generate_one(
                client,
                model=model,
                rubric_lines=rubric_lines,
                rubric_text=rubric_text,
                paper_excerpt=paper_excerpt,
                row=row,
            )
        results.append(res)
        part_path.write_text(res.model_dump_json(indent=2), encoding="utf-8")

    results.sort(key=lambda r: parse_block_id(r.id))
    combined = [r.model_dump() for r in results]
    (out_dir / "dreyfus_matrix.json").write_text(
        json.dumps(combined, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return results
