# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from orgworld.systems._utils import has_all, loose_equal, person, text_has
from orgworld.systems.registry import AssertionRegistry
from orgworld.systems.salesforce.schema import Account

_FIELD_MAPS: dict[str, dict[str, str]] = {
    "Account": {
        "name": "account_name",
        "domain": "domain",
        "contact email": "email",
        "employees": "number_of_employees",
        "status": "status",
        "open tickets": "open_tickets",
        "last ticket date": "last_ticket_date",
        "health": "health",
        "flag": "flag",
        "trial extended": "trial_extended",
    },
    "Contact": {
        "account": "account_name",
        "name": "name",
        "email": "email",
        "role": "role",
        "phone": "phone",
        "address": "mailing_street",
        "title": "title",
        "status": "status",
        "campaign history": "campaign_history",
    },
    "Lead": {
        "name": "name",
        "company": "company",
        "email": "email",
        "owner": "owner_id",
        "campaign history": "campaign_history",
        "source": "lead_source",
        "description": "description",
        "phone": "phone",
        "title": "title",
    },
    "Opportunity": {
        "account": "account_id",
        "name": "name",
        "stage": "stage_name",
        "amount": "amount",
        "owner": "owner_id",
        "close date": "close_date",
        "plan": "plan",
        "seats": "seats",
        "flag": "flag",
        "last stage change": "last_stage_change_date",
        "loss reason": "loss_reason",
    },
}

_PREFIX_COLLECTIONS = (
    ("ACC-", "accounts"),
    ("CON-", "contacts"),
    ("LEAD-", "leads"),
    ("OPP-", "opportunities"),
)


def _field_attr(record, label) -> str:
    key = str(label or "").strip().lower()
    mapped = _FIELD_MAPS.get(type(record).__name__, {}).get(key)
    return mapped or key.replace(" ", "_")


def _norm_value(value):
    from datetime import datetime

    if isinstance(value, datetime):
        return value.date().isoformat()
    return value


def _compare(world, attr, actual, expected) -> bool:
    if attr == "owner_id":
        pa, pb = person(world, actual), person(world, expected)
        if pa and pb:
            return pa["id"] == pb["id"]
    return loose_equal(_norm_value(actual), expected)


def _find_record(world, ref):
    if not ref:
        return None
    ref_str = str(ref).strip()
    upper = ref_str.upper()
    for prefix, collection in _PREFIX_COLLECTIONS:
        if upper.startswith(prefix):
            for rec in getattr(world.salesforce, collection, []):
                if str(rec.id).upper() == upper:
                    return rec
            return None
    for _, collection in _PREFIX_COLLECTIONS:
        for rec in getattr(world.salesforce, collection, []):
            if str(rec.id).upper() == upper:
                return rec
    needle = ref_str.lower()
    for acc in world.salesforce.accounts:
        if (acc.account_name or "").strip().lower() == needle:
            return acc
    for collection in ("leads", "contacts"):
        for rec in getattr(world.salesforce, collection, []):
            if (getattr(rec, "email", None) or "").strip().lower() == needle:
                return rec
    for opp in world.salesforce.opportunities:
        if (opp.name or "").strip().lower() == needle:
            return opp
    return None


def _fields_match(world, record, fields: dict) -> bool:
    for label, expected in (fields or {}).items():
        attr = _field_attr(record, label)
        if not hasattr(record, attr):
            return False
        if not _compare(world, attr, getattr(record, attr, None), expected):
            return False
    return True


def _leads_and_contacts_with_email(world, email):
    email_l = str(email or "").strip().lower()
    if not email_l:
        return [], []
    leads = [l for l in world.salesforce.leads if (l.email or "").strip().lower() == email_l]
    contacts = [
        c for c in world.salesforce.contacts if (c.email or "").strip().lower() == email_l
    ]
    return leads, contacts


@AssertionRegistry.register("sf_field_equals")
def sf_field_equals(world, assertion: dict) -> bool:
    record = _find_record(world, assertion.get("record"))
    if record is None:
        return False
    attr = _field_attr(record, assertion.get("field"))
    if not hasattr(record, attr):
        return False
    return _compare(world, attr, getattr(record, attr, None), assertion.get("value"))


@AssertionRegistry.register("sf_field_not_equals")
def sf_field_not_equals(world, assertion: dict) -> bool:
    record = _find_record(world, assertion.get("record"))
    if record is None:
        return False
    attr = _field_attr(record, assertion.get("field"))
    if not hasattr(record, attr):
        return False
    return not _compare(world, attr, getattr(record, attr, None), assertion.get("value"))


@AssertionRegistry.register("sf_field_contains")
def sf_field_contains(world, assertion: dict) -> bool:
    record = _find_record(world, assertion.get("record"))
    if record is None:
        return False
    attr = _field_attr(record, assertion.get("field"))
    if not hasattr(record, attr):
        return False
    actual = getattr(record, attr, None)
    value = assertion.get("value")
    if isinstance(actual, list):
        return any(loose_equal(item, value) for item in actual)
    return text_has(actual, value)


@AssertionRegistry.register("sf_lead_exists")
def sf_lead_exists(world, assertion: dict) -> bool:
    email = assertion.get("email")
    if not email:
        return False
    email_l = str(email).strip().lower()
    fields = assertion.get("fields") or {}
    for lead in world.salesforce.leads:
        if (lead.email or "").strip().lower() != email_l:
            continue
        if _fields_match(world, lead, fields):
            return True
    return False


@AssertionRegistry.register("sf_record_absent")
def sf_record_absent(world, assertion: dict) -> bool:
    leads, contacts = _leads_and_contacts_with_email(world, assertion.get("email"))
    return not leads and not contacts


@AssertionRegistry.register("sf_record_count")
def sf_record_count(world, assertion: dict) -> bool:
    leads, contacts = _leads_and_contacts_with_email(world, assertion.get("email"))
    return loose_equal(len(leads) + len(contacts), assertion.get("count"))


@AssertionRegistry.register("sf_note_exists")
def sf_note_exists(world, assertion: dict) -> bool:
    record = _find_record(world, assertion.get("record"))
    if record is None:
        return False
    contains = assertion.get("contains")
    for note in world.salesforce.notes:
        if note.parent_id != record.id:
            continue
        combined = f"{note.title or ''}\n{note.body or ''}"
        if has_all(combined, contains):
            return True
    return False


@AssertionRegistry.register("sf_campaign_member_exists")
def sf_campaign_member_exists(world, assertion: dict) -> bool:
    campaign_name = assertion.get("campaign")
    email = assertion.get("email")
    if not campaign_name or not email:
        return False
    needle = str(campaign_name).strip().lower()
    campaign = None
    for camp in world.salesforce.campaigns:
        if (camp.campaign_name or "").strip().lower() == needle:
            campaign = camp
            break
    if campaign is None:
        return False
    email_l = str(email).strip().lower()
    contact_ids = {
        c.id for c in world.salesforce.contacts if (c.email or "").strip().lower() == email_l
    }
    lead_ids = {
        l.id for l in world.salesforce.leads if (l.email or "").strip().lower() == email_l
    }
    for member in world.salesforce.campaign_members:
        if member.CampaignId != campaign.id:
            continue
        if (member.ContactId and member.ContactId in contact_ids) or (
            member.LeadId and member.LeadId in lead_ids
        ):
            return True
    return False


@AssertionRegistry.register("sf_opportunity_exists")
def sf_opportunity_exists(world, assertion: dict) -> bool:
    account = _find_record(world, assertion.get("account"))
    if account is None or not isinstance(account, Account):
        return False
    fields = assertion.get("fields") or {}
    for opp in world.salesforce.opportunities:
        if opp.account_id != account.id:
            continue
        if _fields_match(world, opp, fields):
            return True
    return False
