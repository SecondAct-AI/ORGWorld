# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class DriveFolder(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str
    name: str
    parent_id: Optional[str] = None


class DriveFile(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str
    name: str
    folder_id: Optional[str] = None
    content: str = ""
    mime_type: str = "text/markdown"
    modified_at: str


class State(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    folders: List[DriveFolder] = Field(default_factory=list)
    files: List[DriveFile] = Field(default_factory=list)
