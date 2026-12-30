# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from orgworld.systems._templates import matches_template
from orgworld.systems._utils import has_all, loose_equal
from orgworld.systems.registry import AssertionRegistry
from .tools import ASSISTANT_USER_ID, MERGE_NOTE


def _find_ticket(world, ticket_id):
    if not ticket_id:
        return None
    return world.zendesk.get_ticket_by_id(ticket_id)


def _find_org(world, name):
    if not name:
        return None
    needle = str(name).strip().lower()
    for org in world.zendesk.organizations:
        if (org.name or "").strip().lower() == needle:
            return org
    return None


def _field_matches(obj, field, value) -> bool:
    if not field:
        return False
    actual = getattr(obj, field, None)
    if field == "tags":
        tags = actual or []
        values = value if isinstance(value, list) else [value]
        return all(
            any(str(v).strip().lower() == str(t).strip().lower() for t in tags) for v in values
        )
    return loose_equal(actual, value)


def _assistant_replies(ticket, public=None):
    return [c for c in ticket.comments
            if c.author_id == ASSISTANT_USER_ID
            and not (not c.public and MERGE_NOTE.fullmatch(c.body or ""))
            and (public is None or bool(c.public) == bool(public))]


def _resolve_field_alias(world, field, value):
    if field == "assignee":
        for u in world.zendesk.users:
            if (u.name or "").strip().lower() == str(value).strip().lower():
                return "assignee_id", u.id
        return "assignee_id", value
    if field == "group":
        grp = world.zendesk.get_group_by_name(str(value))
        if grp is not None:
            return "group_id", grp.id
        return "group_id", value
    return field, value


@AssertionRegistry.register("zd_ticket_field")
def zd_ticket_field(world, assertion: dict) -> bool:
    ticket = _find_ticket(world, assertion.get("ticket"))
    if ticket is None:
        return False
    field, value = _resolve_field_alias(world, assertion.get("field"), assertion.get("value"))
    return _field_matches(ticket, field, value)


@AssertionRegistry.register("zd_reply_contains")
def zd_reply_contains(world, assertion: dict) -> bool:
    ticket = _find_ticket(world, assertion.get("ticket"))
    if ticket is None:
        return False
    contains = assertion.get("contains")
    template = assertion.get("template")
    since_ts = assertion.get("since_ts")
    for comment in _assistant_replies(ticket, assertion.get("public")):
        if since_ts is not None and (comment.created_at is None or comment.created_at.timestamp() < float(since_ts)):
            continue
        if not has_all(comment.body, contains):
            continue
        if template and not matches_template(world, template, comment.body):
            continue
        return True
    return False


@AssertionRegistry.register("zd_reply_count")
def zd_reply_count(world, assertion: dict) -> bool:
    ticket = _find_ticket(world, assertion.get("ticket"))
    if ticket is None:
        return False
    return loose_equal(len(_assistant_replies(ticket, assertion.get("public"))), assertion.get("count"))


@AssertionRegistry.register("zd_org_exists")
def zd_org_exists(world, assertion: dict) -> bool:
    org = _find_org(world, assertion.get("name"))
    if org is None:
        return False
    tier = assertion.get("tier")
    if tier is not None and not loose_equal(org.tier, tier):
        return False
    return True


@AssertionRegistry.register("zd_org_absent")
def zd_org_absent(world, assertion: dict) -> bool:
    return _find_org(world, assertion.get("name")) is None


@AssertionRegistry.register("zd_org_field")
def zd_org_field(world, assertion: dict) -> bool:
    org = _find_org(world, assertion.get("name"))
    if org is None:
        return False
    if "contains" in assertion:
        return has_all(getattr(org, assertion.get("field", ""), None), assertion["contains"])
    return _field_matches(org, assertion.get("field"), assertion.get("value"))


@AssertionRegistry.register("zd_user_absent")
def zd_user_absent(world, assertion: dict) -> bool:
    if not assertion.get("email"):
        return False
    return not zd_user_exists(world, assertion)


@AssertionRegistry.register("zd_user_exists")
def zd_user_exists(world, assertion: dict) -> bool:
    email = assertion.get("email")
    if not email:
        return False
    user = world.zendesk.get_user_by_email(email)
    if user is None:
        return False
    organization = assertion.get("organization")
    if organization is not None:
        org = world.zendesk.get_organization_by_id(user.organization_id or "")
        if org is None or not loose_equal(org.name, organization):
            return False
    return True


@AssertionRegistry.register("zd_ticket_tags_exact")
def zd_ticket_tags_exact(world, assertion: dict) -> bool:
    ticket = _find_ticket(world, assertion.get("ticket"))
    if ticket is None:
        return False
    want = {str(t).strip().lower() for t in (assertion.get("tags") or [])}
    have = {str(t).strip().lower() for t in (getattr(ticket, "tags", None) or [])}
    return want == have


@AssertionRegistry.register("zd_ticket_merged")
def zd_ticket_merged(world, assertion):
    source = _find_ticket(world, assertion.get("ticket"))
    target = _find_ticket(world, assertion.get("into"))
    return bool(source and target and source.id != target.id
                and source.status == "closed" and source.merged_into == target.id)
