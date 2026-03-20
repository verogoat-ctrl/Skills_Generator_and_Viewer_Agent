from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from skill_generator.schema import BuildingBlockResult

_LEVEL_COLORS = {
    1: "E8F0FE",  # light blue
    2: "E6F4EA",  # light green
    3: "FEF7E0",  # light yellow
    4: "FCE8E6",  # light red
    5: "F3E8FD",  # light purple
}

_HEADER_FILL = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
_HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
_COMP_FILL = PatternFill(start_color="374151", end_color="374151", fill_type="solid")
_COMP_FONT = Font(bold=True, color="FFFFFF", size=12)
_THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)
_WRAP = Alignment(wrap_text=True, vertical="top")

_COLUMNS = [
    ("ID", 6),
    ("Competency", 18),
    ("LDM Skill", 28),
    ("LDM Sub-Skill", 28),
    ("Alternative LDM Skill", 28),
    ("Building Block", 24),
    ("Description", 36),
    ("Cognitive Mechanisms", 28),
    ("Level", 6),
    ("Level Name", 16),
    ("Markers of Proficiency", 48),
    ("Common Failure Modes", 48),
    ("Diagnostic Questions", 48),
    ("Coaching Questions", 48),
]


def _join_bullets(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    return "\n".join(f"• {item}" for item in items)


def _competency_label(block_id: str) -> str:
    prefix = block_id.split(".")[0]
    return {
        "1": "Problem Solving",
        "2": "Communication",
        "3": "Building Relationships & Counseling Clients",
    }.get(prefix, f"Competency {prefix}")


def write_xlsx(results: list[BuildingBlockResult], path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Dreyfus Matrix"

    for col_idx, (name, width) in enumerate(_COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=name)
        cell.fill = _HEADER_FILL
        cell.font = _HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = _THIN_BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(_COLUMNS))}1"

    row = 2
    prev_comp = None

    for block in results:
        comp = _competency_label(block.id)

        if comp != prev_comp:
            for col_idx in range(1, len(_COLUMNS) + 1):
                cell = ws.cell(row=row, column=col_idx)
                cell.fill = _COMP_FILL
                cell.font = _COMP_FONT
                cell.border = _THIN_BORDER
            ws.cell(row=row, column=1, value=comp).font = _COMP_FONT
            ws.cell(row=row, column=1).fill = _COMP_FILL
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=len(_COLUMNS))
            prev_comp = comp
            row += 1

        first_row = row
        for stage in block.stages:
            fill = PatternFill(
                start_color=_LEVEL_COLORS.get(stage.level, "FFFFFF"),
                end_color=_LEVEL_COLORS.get(stage.level, "FFFFFF"),
                fill_type="solid",
            )
            values = [
                block.id,
                comp,
                block.ldm_skill,
                block.ldm_sub_skill,
                block.alternative_ldm_skill,
                block.building_block,
                block.description.replace("\n", "\n"),
                block.main_cognitive_mechanisms,
                stage.level,
                stage.level_name,
                _join_bullets(stage.markers),
                _join_bullets(stage.failure_modes),
                _join_bullets(stage.diagnostic_questions),
                _join_bullets(stage.coaching_questions),
            ]
            for col_idx, val in enumerate(values, start=1):
                cell = ws.cell(row=row, column=col_idx, value=val)
                cell.alignment = _WRAP
                cell.border = _THIN_BORDER
                cell.fill = fill
            row += 1

        for col_idx in range(1, 9):
            if first_row < row - 1:
                ws.merge_cells(
                    start_row=first_row, start_column=col_idx,
                    end_row=row - 1, end_column=col_idx,
                )
            cell = ws.cell(row=first_row, column=col_idx)
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.font = Font(bold=True if col_idx == 6 else False, size=11)

    wb.save(str(path))
