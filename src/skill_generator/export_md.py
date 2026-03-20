from __future__ import annotations

from pathlib import Path

from skill_generator.schema import BuildingBlockResult


def write_markdown(results: list[BuildingBlockResult], path: Path) -> None:
    lines: list[str] = ["# Dreyfus matrix — building blocks\n"]
    for r in results:
        lines.append(f"\n## {r.id} — {r.building_block}\n")
        lines.append(f"**LDM skill:** {r.ldm_skill}  ")
        if r.ldm_sub_skill:
            lines.append(f"**LDM sub-skill:** {r.ldm_sub_skill}  ")
        if r.alternative_ldm_skill:
            lines.append(f"**Alternative LDM skill:** {r.alternative_ldm_skill}  ")
        lines.append(f"**Description:** {r.description.replace(chr(10), ' ')}  ")
        lines.append(f"**Cognitive mechanisms:** {r.main_cognitive_mechanisms}\n")
        for st in r.stages:
            lines.append(
                f"\n### Level {st.level}: {st.level_name}\n"
            )
            lines.append("**Markers**\n")
            for m in st.markers:
                lines.append(f"- {m}")
            lines.append("\n**Failure modes**\n")
            for f in st.failure_modes:
                lines.append(f"- {f}")
            lines.append("\n**Diagnostic questions**\n")
            for q in st.diagnostic_questions:
                lines.append(f"- {q}")
            lines.append("\n**Coaching questions**\n")
            for q in st.coaching_questions:
                lines.append(f"- {q}")
            lines.append("")
    path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
