from __future__ import annotations

import json


SYSTEM = """You are an expert in workplace learning, executive coaching, and the Dreyfus model of skill acquisition.
You write concise, observable, consulting-relevant content for one LDM building block at a time.
Output must be a single JSON object only (no markdown fences, no commentary).
Ground your content in the supplied Dreyfus level names/subtitles and optional article excerpt.
Do not cite external studies or papers by name unless they appear in the excerpt.
Diagnostic questions: elicit the learner's current reasoning, mental model, and how they would act.
Coaching questions: developmental, forward-looking, appropriate to moving from this level toward the next (or deepening mastery at Expert).
Keep each list item one sentence where possible."""


def user_prompt(
    *,
    rubric_text: str,
    paper_excerpt: str,
    block_id: str,
    ldm_skill: str,
    building_block: str,
    description: str,
    main_cognitive_mechanisms: str,
) -> str:
    paper_section = (
        f"Optional article excerpt (for grounding):\n{paper_excerpt}\n\n"
        if paper_excerpt.strip()
        else ""
    )
    return f"""{paper_section}Official level ladder (use these exact level numbers and level_name strings):
{rubric_text}

Building block id: {block_id}
LDM skill: {ldm_skill}
Building block name: {building_block}
Description:
{description}

Main cognitive mechanisms: {main_cognitive_mechanisms}

Task: For THIS building block only, produce exactly five stages (levels 1–5) aligned to the ladder above.
For each stage return 3–6 items per list (markers, failure_modes, diagnostic_questions, coaching_questions).
Markers must be observable behaviors or work products, specific to this building block (not generic platitudes).
Failure_modes must be concrete mistakes or blind spots typical near that level for this building block.

Return JSON with this shape:
{{
  "result": {{
    "id": "{block_id}",
    "ldm_skill": {json.dumps(ldm_skill)},
    "building_block": {json.dumps(building_block)},
    "description": {json.dumps(description)},
    "main_cognitive_mechanisms": {json.dumps(main_cognitive_mechanisms)},
    "stages": [
      {{
        "level": 1,
        "level_name": "<must match ladder for level 1>",
        "markers": ["..."],
        "failure_modes": ["..."],
        "diagnostic_questions": ["..."],
        "coaching_questions": ["..."]
      }}
    ]
  }}
}}

The "stages" array must contain exactly five objects, with "level" 1, 2, 3, 4, 5 in order.
Each stage must use the correct "level_name" from the ladder for that level.
"""
