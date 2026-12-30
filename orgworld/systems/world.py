from __future__ import annotations
import importlib
from pydantic import BaseModel, ConfigDict, Field, create_model

SYSTEMS = ["gmail", "slack", "google_sheets", "google_drive", "salesforce", "zendesk", "asana", "quickbooks", "bamboohr", "project"]


class Meta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_time: str = "2026-09-03T09:00:00Z"
    opened_at: str = "2026-09-03T09:00:00Z"


_fields = {"meta": (Meta, Field(default_factory=Meta))}
for _s in SYSTEMS:
    _cls = importlib.import_module(f"orgworld.systems.{_s}").State
    _fields[_s] = (_cls, Field(default_factory=_cls))
World = create_model("World", __config__=ConfigDict(extra="forbid", validate_assignment=True), **_fields)
