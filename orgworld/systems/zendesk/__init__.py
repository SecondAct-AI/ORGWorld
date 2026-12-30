# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.
from .schema import ZendeskComment, ZendeskGroup, ZendeskOrganization, ZendeskState, ZendeskTicket, ZendeskUser
from .tools import ASSISTANT_USER_ID, TOOLS
from . import assertions

State = ZendeskState


def load(world, env):
    z = env.get("world", {}).get("zendesk", {})
    world.zendesk.groups = [ZendeskGroup(**g) for g in z.get("groups", [])]

    orgs = []
    org_id_by_name = {}
    for o in z.get("organizations", []):
        org = ZendeskOrganization(
            id=o["id"],
            name=o["Name"],
            tier=o.get("Tier", "Standard"),
            tags=o.get("Tags") or [],
        )
        orgs.append(org)
        org_id_by_name[o["Name"]] = org.id
    world.zendesk.organizations = orgs

    users = []
    for u in z.get("users", []):
        users.append(
            ZendeskUser(
                id=u["id"],
                name=u["Name"],
                email=u.get("Email"),
                organization_id=org_id_by_name.get(u.get("organization")),
            )
        )
    domain = env.get("company", {}).get("domain", "example.com")
    users.append(
        ZendeskUser(
            id=ASSISTANT_USER_ID,
            name="Company Assistant",
            email=f"assistant@{domain}",
            role="agent",
        )
    )
    world.zendesk.users = users

    tickets = []
    for t in z.get("tickets", []) or []:
        organization_name = t.get("organization")
        organization_id = org_id_by_name.get(organization_name)

        group_name = t.get("group")
        group_id = None
        if group_name:
            group = world.zendesk.get_group_by_name(group_name)
            if group is None:
                group = ZendeskGroup(name=group_name)
                world.zendesk.groups.append(group)
            group_id = group.id

        requester_email = t.get("requester")
        requester = world.zendesk.get_user_by_email(requester_email) if requester_email else None

        kwargs = {
            "id": t["id"],
            "subject": t.get("subject", ""),
            "requester_id": requester.id if requester else None,
            "organization_id": organization_id,
            "group_id": group_id,
            "tags": t.get("tags") or [],
            "created_at": t.get("created"),
            "first_response_at": t.get("First Response At"),
        }
        if t.get("status") is not None:
            kwargs["status"] = t["status"]
        if t.get("priority") is not None:
            kwargs["priority"] = t["priority"]
        ticket = ZendeskTicket(**kwargs)
        for c in t.get("comments") or []:
            author = world.zendesk.get_user_by_email(c["author"]) if c.get("author") else None
            ticket.comments.append(ZendeskComment(body=c.get("body", ""), public=c.get("public", True),
                                                  author_id=author.id if author else None, created_at=c.get("created")))
        tickets.append(ticket)
    world.zendesk.tickets = tickets


def smoke(world, env):
    if not world.zendesk.organizations:
        import json as _json

        result = _json.loads(TOOLS["zendesk_create_organization"](world, name="Smoke Org"))
        org = world.zendesk.get_organization_by_id(result["organization_id"])
    else:
        org = world.zendesk.organizations[0]
    TOOLS["zendesk_update_organization"](
        world, organization_id=org.id, tags="churn-risk", notes="smoke test note", tier="Key"
    )
    return [
        {"type": "zd_org_field", "name": org.name, "field": "tags", "value": "churn-risk"},
        {"type": "zd_org_field", "name": org.name, "field": "notes", "value": "smoke test note"},
        {"type": "zd_org_exists", "name": org.name, "tier": "Key"},
    ]
