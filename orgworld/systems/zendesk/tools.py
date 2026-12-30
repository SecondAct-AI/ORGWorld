# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
import re
from datetime import datetime
from typing import Literal, Optional

from .schema import ZendeskComment, ZendeskOrganization, ZendeskUser

ASSISTANT_USER_ID = "ZU_ASSISTANT"
MERGE_NOTE = re.compile(r'Request #\S+ ".*" was closed and merged into this request\.'
                        r'|This request was closed and merged into request #\S+ ".*"\.', re.S)


def _now(world) -> datetime:
    return datetime.fromisoformat(world.meta.current_time.replace("Z", "+00:00"))




def zendesk_update_ticket(
    world,
    ticket_id: str,
    subject: Optional[str] = None,
    status: Optional[Literal["new", "open", "pending", "hold", "solved", "closed"]] = None,
    priority: Optional[Literal["urgent", "high", "normal", "low"]] = None,
    ticket_type: Optional[Literal["problem", "incident", "question", "task"]] = None,
    assignee_id: Optional[str] = None,
    group_id: Optional[str] = None,
    organization_id: Optional[str] = None,
    tags: Optional[str] = None,
    comment: Optional[str] = None,
    comment_public: bool = True,
) -> str:
    """
    Update an existing ticket in Zendesk.

    Args:
        ticket_id: The ID of the ticket to update (required).
        subject: New ticket subject.
        status: New ticket status.
        priority: New ticket priority.
        ticket_type: New ticket type.
        assignee_id: New assignee user ID.
        group_id: New group ID.
        organization_id: New organization ID.
        tags: Comma-separated list of tags (replaces existing).
        comment: New comment to add to the ticket.
        comment_public: Whether the comment is public (default: True).

    Returns:
        JSON string with updated ticket details.
    """
    ticket = world.zendesk.get_ticket_by_id(ticket_id)
    if ticket is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {ticket_id} not found"})

    if subject:
        ticket.subject = subject
    if status:
        ticket.status = status
    if priority:
        ticket.priority = priority
    if ticket_type:
        ticket.ticket_type = ticket_type
    if assignee_id:
        ticket.assignee_id = assignee_id
    if group_id:
        ticket.group_id = group_id
    if organization_id:
        ticket.organization_id = organization_id
    if tags:
        ticket.tags = [t.strip() for t in tags.split(",") if t.strip()]

    if comment:
        ticket.comments = ticket.comments + [
            ZendeskComment(
                body=comment,
                public=comment_public,
                author_id=ASSISTANT_USER_ID,
                created_at=_now(world),
            )
        ]
        if comment_public and ticket.first_response_at is None:
            ticket.first_response_at = _now(world)

    ticket.updated_at = _now(world)

    return json.dumps({"success": True, "ticket": ticket.to_display_dict(), "ticket_id": ticket.id})


def zendesk_get_ticket(world, ticket_id: str) -> str:
    """Get a specific ticket by ID."""
    ticket = world.zendesk.get_ticket_by_id(ticket_id)
    if ticket is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {ticket_id} not found"})
    return json.dumps({"success": True, "ticket": ticket.to_display_dict()})


def zendesk_merge_tickets(world, source_ticket_id: str, target_ticket_id: str) -> str:
    """Merge one ticket into another, as Zendesk's merge does: the source ticket is closed and marked merged
    into the target, its comments are copied onto the target, and a note is added to both tickets.

    Args:
        source_ticket_id: ID of the ticket to merge away (it will be closed).
        target_ticket_id: ID of the ticket to keep.
    """
    source = world.zendesk.get_ticket_by_id(source_ticket_id)
    target = world.zendesk.get_ticket_by_id(target_ticket_id)
    if source is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {source_ticket_id} not found"})
    if target is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {target_ticket_id} not found"})
    if source is target:
        return json.dumps({"success": False, "error": "A ticket cannot be merged into itself"})
    if source.status == "closed" or target.status == "closed":
        return json.dumps({"success": False, "error": "Closed tickets cannot be merged"})
    now = _now(world)
    known = {c.id for c in target.comments}
    target.comments = [*target.comments, *(c.model_copy(deep=True) for c in source.comments if c.id not in known),
                       ZendeskComment(body=f"Request #{source.id} \"{source.subject}\" was closed and merged into this request.",
                                      public=False, author_id=ASSISTANT_USER_ID, created_at=now)]
    source.comments = [*source.comments,
                       ZendeskComment(body=f"This request was closed and merged into request #{target.id} \"{target.subject}\".",
                                      public=False, author_id=ASSISTANT_USER_ID, created_at=now)]
    source.status = "closed"
    source.merged_into = target.id
    source.updated_at = target.updated_at = now
    return json.dumps({"success": True, "ticket": source.to_display_dict(), "target_ticket": target.to_display_dict()})


def zendesk_get_tickets(world) -> str:
    """Get all tickets from Zendesk."""
    tickets = [t.to_display_dict() for t in world.zendesk.tickets]
    return json.dumps({"success": True, "tickets": tickets, "count": len(tickets)})


def zendesk_find_ticket(world, query: Optional[str] = None, ticket_id: Optional[str] = None) -> str:
    """Find tickets in Zendesk by ID or by a query matched against subject/description."""
    if ticket_id:
        ticket = world.zendesk.get_ticket_by_id(ticket_id)
        if ticket:
            return json.dumps({"success": True, "found": True, "tickets": [ticket.to_display_dict()], "count": 1})
        return json.dumps({"success": True, "found": False, "tickets": [], "count": 0})

    if query:
        query_lower = query.lower()
        results = []
        for ticket in world.zendesk.tickets:
            if query_lower in ticket.subject.lower():
                results.append(ticket.to_display_dict())
            elif ticket.description and query_lower in ticket.description.lower():
                results.append(ticket.to_display_dict())
        return json.dumps({"success": True, "found": len(results) > 0, "tickets": results, "count": len(results)})

    return json.dumps({"success": True, "found": False, "tickets": [], "count": 0})


def zendesk_add_comment_to_ticket(world, ticket_id: str, comment: str, public: bool = True) -> str:
    """Add a comment to an existing ticket (this is how the assistant replies on a ticket)."""
    ticket = world.zendesk.get_ticket_by_id(ticket_id)
    if ticket is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {ticket_id} not found"})

    new_comment = ZendeskComment(
        body=comment, public=public, author_id=ASSISTANT_USER_ID, created_at=_now(world)
    )
    ticket.comments = ticket.comments + [new_comment]
    if public and ticket.first_response_at is None:
        ticket.first_response_at = new_comment.created_at
    ticket.updated_at = _now(world)

    return json.dumps({"success": True, "ticket_id": ticket_id, "comment_id": new_comment.id})


def zendesk_add_tags_to_ticket(world, ticket_id: str, tags: str) -> str:
    """Add tags to an existing ticket (additive; does not remove existing tags)."""
    ticket = world.zendesk.get_ticket_by_id(ticket_id)
    if ticket is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {ticket_id} not found"})

    new_tags = [t.strip() for t in tags.split(",") if t.strip()]
    updated_tags = list(ticket.tags)
    for tag in new_tags:
        if tag not in updated_tags:
            updated_tags.append(tag)
    ticket.tags = updated_tags
    ticket.updated_at = _now(world)

    return json.dumps({"success": True, "ticket_id": ticket_id, "tags": ticket.tags})


def zendesk_get_ticket_comments(world, ticket_id: str) -> str:
    """Get all comments for a ticket."""
    ticket = world.zendesk.get_ticket_by_id(ticket_id)
    if ticket is None:
        return json.dumps({"success": False, "error": f"Ticket with ID {ticket_id} not found"})

    comments = [
        {
            "id": c.id,
            "body": c.body,
            "public": c.public,
            "author_id": c.author_id,
            "created_at": c.created_at.isoformat(),
        }
        for c in ticket.comments
    ]
    return json.dumps({"success": True, "ticket_id": ticket_id, "comments": comments, "count": len(comments)})




def zendesk_create_user(
    world,
    name: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    role: Literal["end-user", "agent", "admin"] = "end-user",
    organization_id: Optional[str] = None,
    tags: Optional[str] = None,
    details: Optional[str] = None,
    notes: Optional[str] = None,
    external_id: Optional[str] = None,
    verified: bool = False,
) -> str:
    """Create a new user in Zendesk (used e.g. to add a new customer's primary contact)."""
    if email:
        existing = world.zendesk.get_user_by_email(email)
        if existing:
            return json.dumps({"success": False, "error": f"User with email {email} already exists"})

    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

    now = _now(world)
    user = ZendeskUser(
        name=name,
        email=email,
        phone=phone,
        role=role,
        organization_id=organization_id,
        tags=tag_list,
        details=details,
        notes=notes,
        external_id=external_id,
        verified=verified,
        created_at=now,
        updated_at=now,
    )
    world.zendesk.users = world.zendesk.users + [user]

    return json.dumps({"success": True, "user": user.to_display_dict(), "user_id": user.id})


def zendesk_get_users(world) -> str:
    """Get all users from Zendesk."""
    users = [u.to_display_dict() for u in world.zendesk.users]
    return json.dumps({"success": True, "users": users, "count": len(users)})


def zendesk_find_user(world, query: Optional[str] = None, email: Optional[str] = None, user_id: Optional[str] = None) -> str:
    """Find users in Zendesk by ID, exact email, or a query matched against name/email."""
    if user_id:
        user = world.zendesk.get_user_by_id(user_id)
        if user:
            return json.dumps({"success": True, "found": True, "users": [user.to_display_dict()], "count": 1})
        return json.dumps({"success": True, "found": False, "users": [], "count": 0})

    if email:
        user = world.zendesk.get_user_by_email(email)
        if user:
            return json.dumps({"success": True, "found": True, "users": [user.to_display_dict()], "count": 1})
        return json.dumps({"success": True, "found": False, "users": [], "count": 0})

    if query:
        query_lower = query.lower()
        results = []
        for user in world.zendesk.users:
            if query_lower in user.name.lower():
                results.append(user.to_display_dict())
            elif user.email and query_lower in user.email.lower():
                results.append(user.to_display_dict())
        return json.dumps({"success": True, "found": len(results) > 0, "users": results, "count": len(results)})

    return json.dumps({"success": True, "found": False, "users": [], "count": 0})


def zendesk_delete_user(world, user_id: str) -> str:
    """Delete a user from Zendesk (used for verified data-deletion requests)."""
    user = world.zendesk.get_user_by_id(user_id)
    if user is None:
        return json.dumps({"success": False, "error": f"User with ID {user_id} not found"})

    world.zendesk.users = [u for u in world.zendesk.users if u.id != user_id]

    return json.dumps({"success": True, "message": f"User {user_id} deleted"})




def zendesk_get_organizations(world) -> str:
    """Get all organizations from Zendesk."""
    orgs = [o.to_display_dict() for o in world.zendesk.organizations]
    return json.dumps({"success": True, "organizations": orgs, "count": len(orgs)})


def zendesk_create_organization(
    world,
    name: str,
    domain_names: Optional[str] = None,
    details: Optional[str] = None,
    notes: Optional[str] = None,
    tags: Optional[str] = None,
    group_id: Optional[str] = None,
    shared_tickets: bool = False,
    shared_comments: bool = False,
    external_id: Optional[str] = None,
    tier: Literal["Standard", "Key"] = "Standard",
) -> str:
    """Create a new organization in Zendesk (used when a Sales deal closes)."""
    existing = world.zendesk.get_organization_by_name(name)
    if existing:
        return json.dumps({"success": False, "error": f"Organization with name {name} already exists"})

    domain_list = [d.strip() for d in domain_names.split(",") if d.strip()] if domain_names else []
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

    now = _now(world)
    org = ZendeskOrganization(
        name=name,
        domain_names=domain_list,
        details=details,
        notes=notes,
        tags=tag_list,
        group_id=group_id,
        shared_tickets=shared_tickets,
        shared_comments=shared_comments,
        external_id=external_id,
        tier=tier,
        created_at=now,
        updated_at=now,
    )
    world.zendesk.organizations = world.zendesk.organizations + [org]

    return json.dumps({"success": True, "organization": org.to_display_dict(), "organization_id": org.id})


def zendesk_update_organization(
    world,
    organization_id: str,
    name: Optional[str] = None,
    domain_names: Optional[str] = None,
    details: Optional[str] = None,
    notes: Optional[str] = None,
    tags: Optional[str] = None,
    shared_tickets: Optional[bool] = None,
    shared_comments: Optional[bool] = None,
    tier: Optional[Literal["Standard", "Key"]] = None,
) -> str:
    """Update an existing organization (used to add a note, or add a tag such as churn-risk).

    tags/notes/details replace the existing value, matching AutomationBench's
    original tool contract — callers that want to add a tag or append a note
    must pass the full desired value. `tier` sets the customer tier
    (Standard/Key) that handbook/Support/tickets.md uses to decide ticket
    priority and escalation.
    """
    org = world.zendesk.get_organization_by_id(organization_id)
    if org is None:
        return json.dumps({"success": False, "error": f"Organization with ID {organization_id} not found"})

    if name:
        org.name = name
    if domain_names is not None:
        org.domain_names = [d.strip() for d in domain_names.split(",") if d.strip()]
    if details:
        org.details = details
    if notes:
        org.notes = notes
    if tags:
        org.tags = [t.strip() for t in tags.split(",") if t.strip()]
    if shared_tickets is not None:
        org.shared_tickets = shared_tickets
    if shared_comments is not None:
        org.shared_comments = shared_comments
    if tier is not None:
        org.tier = tier

    org.updated_at = _now(world)

    return json.dumps({"success": True, "organization": org.to_display_dict(), "organization_id": org.id})


def zendesk_find_organization(world, query: Optional[str] = None, organization_id: Optional[str] = None) -> str:
    """Find organizations in Zendesk by ID or by a query matched against name."""
    if organization_id:
        org = world.zendesk.get_organization_by_id(organization_id)
        if org:
            return json.dumps({"success": True, "found": True, "organizations": [org.to_display_dict()], "count": 1})
        return json.dumps({"success": True, "found": False, "organizations": [], "count": 0})

    if query:
        query_lower = query.lower()
        results = [o.to_display_dict() for o in world.zendesk.organizations if query_lower in o.name.lower()]
        return json.dumps({"success": True, "found": len(results) > 0, "organizations": results, "count": len(results)})

    return json.dumps({"success": True, "found": False, "organizations": [], "count": 0})




def zendesk_get_groups(world) -> str:
    """Get all groups from Zendesk."""
    groups = [g.to_display_dict() for g in world.zendesk.groups]
    return json.dumps({"success": True, "groups": groups, "count": len(groups)})


def zendesk_find_group(world, query: Optional[str] = None, group_id: Optional[str] = None) -> str:
    """Find groups in Zendesk by ID or by a query matched against name."""
    if group_id:
        group = world.zendesk.get_group_by_id(group_id)
        if group:
            return json.dumps({"success": True, "found": True, "groups": [group.to_display_dict()], "count": 1})
        return json.dumps({"success": True, "found": False, "groups": [], "count": 0})

    if query:
        query_lower = query.lower()
        results = [g.to_display_dict() for g in world.zendesk.groups if query_lower in g.name.lower()]
        return json.dumps({"success": True, "found": len(results) > 0, "groups": results, "count": len(results)})

    return json.dumps({"success": True, "found": False, "groups": [], "count": 0})


TOOLS = {
    "zendesk_update_ticket": zendesk_update_ticket,
    "zendesk_get_ticket": zendesk_get_ticket,
    "zendesk_get_tickets": zendesk_get_tickets,
    "zendesk_find_ticket": zendesk_find_ticket,
    "zendesk_add_comment_to_ticket": zendesk_add_comment_to_ticket,
    "zendesk_add_tags_to_ticket": zendesk_add_tags_to_ticket,
    "zendesk_merge_tickets": zendesk_merge_tickets,
    "zendesk_get_ticket_comments": zendesk_get_ticket_comments,
    "zendesk_create_user": zendesk_create_user,
    "zendesk_get_users": zendesk_get_users,
    "zendesk_find_user": zendesk_find_user,
    "zendesk_delete_user": zendesk_delete_user,
    "zendesk_get_organizations": zendesk_get_organizations,
    "zendesk_create_organization": zendesk_create_organization,
    "zendesk_update_organization": zendesk_update_organization,
    "zendesk_find_organization": zendesk_find_organization,
    "zendesk_get_groups": zendesk_get_groups,
    "zendesk_find_group": zendesk_find_group,
}
