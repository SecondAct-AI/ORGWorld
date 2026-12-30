# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from typing import Dict, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["Active", "On Leave", "Terminated"]
EmploymentType = Literal["Employee", "Contractor"]


class Employee(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    email: str
    title: str
    department: str
    manager_id: Optional[str] = None
    status: Status = "Active"
    employment_type: EmploymentType = "Employee"
    hire_date: str
    termination_date: Optional[str] = None
    salary: Optional[float] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    bank_account: Optional[str] = None
    benefits_tier: Optional[str] = None


class State(BaseModel):
    model_config = ConfigDict(extra="forbid")

    employees: Dict[str, Employee] = Field(default_factory=dict)
