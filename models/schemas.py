"""Typed schemas used by page and API layers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class InputField:
    key: str
    label: str
    input_type: str  # "image", "audio", "text", "file"
    accepted_types: list[str] = field(default_factory=list)
    playback_only: bool = False
    placeholder: str = ""


@dataclass(frozen=True)
class ActionColumn:
    key: str
    label: str
    model_type: str  # "vl" or "text"
    prompt: str


@dataclass(frozen=True)
class ProjectConfig:
    id: str
    name: str
    description: str
    accepted_file_types: list[str]
    project_id: str = ""
    api_key_env: str = ""
    action_table_name: str = ""
    inputs: list[InputField] = field(default_factory=list)
    outputs: list[ActionColumn] = field(default_factory=list)


@dataclass
class ActionResult:
    column_key: str
    model_name: str
    output_text: str
    raw: dict[str, Any] | None = None
