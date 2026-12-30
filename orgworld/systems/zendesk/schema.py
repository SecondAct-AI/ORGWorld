# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import string

from orgworld.systems import _rng
from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


def generate_zendesk_id() -> str:
    return _rng.choices(string.digits, 10)


class ZendeskComment(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_zendesk_id)
    body: str
    public: bool = True
    author_id: Optional[str] = None
    created_at: Optional[datetime] = None


class ZendeskTicket(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_zendesk_id)
    subject: str
    description: Optional[str] = None
    status: Literal["new", "open", "pending", "hold", "solved", "closed"] = "new"
    priority: Optional[Literal["urgent", "high", "normal", "low"]] = None
    ticket_type: Optional[Literal["problem", "incident", "question", "task"]] = None
    requester_id: Optional[str] = None
    assignee_id: Optional[str] = None
    group_id: Optional[str] = None
    organization_id: Optional[str] = None
    channel: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    comments: List[ZendeskComment] = Field(default_factory=list)
    external_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    first_response_at: Optional[datetime] = Field(
        None, description="When the first public agent reply was posted; used for FRT reporting"
    )
    merged_into: Optional[str] = Field(None, description="Set when this ticket was merged into another ticket (it is closed)")

    def to_display_dict(self) -> dict:
        return {
            "id": self.id,
            "subject": self.subject,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "type": self.ticket_type,
            "requester_id": self.requester_id,
            "assignee_id": self.assignee_id,
            "group_id": self.group_id,
            "organization_id": self.organization_id,
            "tags": self.tags,
            "external_id": self.external_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "first_response_at": self.first_response_at.isoformat()
            if self.first_response_at
            else None,
            "merged_into": self.merged_into,
        }


class ZendeskUser(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_zendesk_id)
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Literal["end-user", "agent", "admin"] = "end-user"
    organization_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    details: Optional[str] = None
    notes: Optional[str] = None
    external_id: Optional[str] = None
    verified: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_display_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "organization_id": self.organization_id,
            "tags": self.tags,
            "details": self.details,
            "notes": self.notes,
            "external_id": self.external_id,
            "verified": self.verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ZendeskOrganization(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_zendesk_id)
    name: str
    domain_names: List[str] = Field(default_factory=list)
    details: Optional[str] = None
    notes: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    group_id: Optional[str] = None
    shared_tickets: bool = False
    shared_comments: bool = False
    external_id: Optional[str] = None
    tier: str = "Standard"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_display_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "domain_names": self.domain_names,
            "details": self.details,
            "notes": self.notes,
            "tags": self.tags,
            "group_id": self.group_id,
            "shared_tickets": self.shared_tickets,
            "shared_comments": self.shared_comments,
            "external_id": self.external_id,
            "tier": self.tier,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ZendeskGroup(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_zendesk_id)
    name: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_display_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ZendeskState(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    tickets: List[ZendeskTicket] = Field(default_factory=list)
    users: List[ZendeskUser] = Field(default_factory=list)
    organizations: List[ZendeskOrganization] = Field(default_factory=list)
    groups: List[ZendeskGroup] = Field(default_factory=list)

    def get_ticket_by_id(self, ticket_id: str) -> Optional[ZendeskTicket]:
        for ticket in self.tickets:
            if ticket.id == ticket_id:
                return ticket
        return None

    def get_user_by_id(self, user_id: str) -> Optional[ZendeskUser]:
        for user in self.users:
            if user.id == user_id:
                return user
        return None

    def get_user_by_email(self, email: str) -> Optional[ZendeskUser]:
        email_lower = email.lower()
        for user in self.users:
            if user.email and user.email.lower() == email_lower:
                return user
        return None

    def get_organization_by_id(self, org_id: str) -> Optional[ZendeskOrganization]:
        for org in self.organizations:
            if org.id == org_id:
                return org
        return None

    def get_organization_by_name(self, name: str) -> Optional[ZendeskOrganization]:
        name_lower = name.lower()
        for org in self.organizations:
            if org.name.lower() == name_lower:
                return org
        return None

    def get_group_by_id(self, group_id: str) -> Optional[ZendeskGroup]:
        for group in self.groups:
            if group.id == group_id:
                return group
        return None

    def get_group_by_name(self, name: str) -> Optional[ZendeskGroup]:
        name_lower = name.lower()
        for group in self.groups:
            if group.name.lower() == name_lower:
                return group
        return None
