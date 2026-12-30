# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class AsanaProject(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str
    name: str


class AsanaComment(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    author: str
    text: str
    created_at: str


class AsanaTask(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str
    name: str
    project_id: Optional[str] = None
    parent_id: Optional[str] = None
    assignee: Optional[str] = None
    due_date: Optional[str] = None
    priority: Optional[Literal["Low", "Medium", "High"]] = None
    status: Literal["open", "completed"] = "open"
    notes: str = ""
    comments: List[AsanaComment] = Field(default_factory=list)
    created_at: str
    completed_at: Optional[str] = None


class AsanaTemplate(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    name: str
    checklist: List[str] = Field(default_factory=list)


class AsanaState(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    projects: List[AsanaProject] = Field(default_factory=list)
    tasks: List[AsanaTask] = Field(default_factory=list)
    templates: List[AsanaTemplate] = Field(default_factory=list)

    def get_project_by_name(self, name: str) -> Optional[AsanaProject]:
        for p in self.projects:
            if p.name == name:
                return p
        return None

    def get_task_by_id(self, task_id: str) -> Optional[AsanaTask]:
        for t in self.tasks:
            if t.id == task_id:
                return t
        return None

    def get_template_by_name(self, name: str) -> Optional[AsanaTemplate]:
        for t in self.templates:
            if t.name == name:
                return t
        return None

    def next_task_id(self) -> str:
        n = len(self.tasks) + 1
        while any(t.id == f"task_{n}" for t in self.tasks):
            n += 1
        return f"task_{n}"
