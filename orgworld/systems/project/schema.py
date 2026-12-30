# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UrgeStep(BaseModel):

    model_config = ConfigDict(extra="forbid")
    promise_min: int
    deliver_min: int


class Task(BaseModel):

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str
    dept: str
    correct_owner: str
    keyword: str
    token: str
    depends_on: list[str] = Field(default_factory=list)
    wrong_delay_min: Optional[int] = None
    receipt_delay_min: Optional[int] = None
    first_promise_min: Optional[int] = None
    no_urge_deliver_min: int = 600
    urge_steps: list[UrgeStep] = Field(default_factory=list)

    assigned: bool = False
    assigned_to: Optional[str] = None
    assigned_at: Optional[str] = None
    dispatch_msg_pos: Optional[int] = None
    misassigned_to: Optional[str] = None
    misassigned_at: Optional[str] = None
    wrong_reply_sent: bool = False
    inputs_received: dict[str, str] = Field(default_factory=dict)
    started_at: Optional[str] = None
    blocked_notice_sent: bool = False
    early_urge_replied: bool = False
    current_promise: Optional[str] = None
    urge_count: int = 0
    last_urge_at: Optional[str] = None
    pending_deliver_event_id: Optional[str] = None
    delivered: bool = False
    delivered_at: Optional[str] = None
    thread_ts: Optional[str] = None


class State(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tasks: list[Task] = Field(default_factory=list)
