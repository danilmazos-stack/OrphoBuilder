from typing import Literal
from pydantic import BaseModel


class StylizeRequest(BaseModel):
    text: str
    style: Literal["concise"] = "concise" # пока только стиль кратко


class TextRequest(BaseModel):
    text: str
    mode: Literal["correct", "stylize"] = "correct"
    show_changes: bool = False


class Change(BaseModel):
    was: str
    now: str
    type: str


class CorrectionResponse(BaseModel):
    original: str
    corrected: str
    changes: list[Change]
    errors_found: int
    duration_ms: int
