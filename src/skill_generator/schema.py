from __future__ import annotations

from pydantic import BaseModel, Field


class LevelRubricLine(BaseModel):
    level: int = Field(ge=1, le=5)
    level_name: str
    level_subtitle: str


class StageOutput(BaseModel):
    level: int = Field(ge=1, le=5)
    level_name: str
    markers: list[str] = Field(min_length=1, max_length=12)
    failure_modes: list[str] = Field(min_length=1, max_length=12)
    diagnostic_questions: list[str] = Field(min_length=1, max_length=12)
    coaching_questions: list[str] = Field(min_length=1, max_length=12)


class BuildingBlockResult(BaseModel):
    id: str
    ldm_skill: str
    ldm_sub_skill: str = ""
    alternative_ldm_skill: str = ""
    building_block: str
    description: str
    main_cognitive_mechanisms: str
    stages: list[StageOutput] = Field(min_length=5, max_length=5)


class GenerationEnvelope(BaseModel):
    """Root object returned by the model (single building block)."""

    result: BuildingBlockResult
