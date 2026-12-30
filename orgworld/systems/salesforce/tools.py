# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
import re
from typing import Any, Optional

from orgworld.systems.salesforce.schema import CampaignMember, Lead, Note, Opportunity, generate_salesforce_id, opportunity_status_fields


def _now(world):
    from datetime import datetime

    return datetime.fromisoformat(world.meta.current_time.replace("Z", "+00:00"))


def _append_campaign_history(existing: Optional[str], campaign_name: Optional[str]) -> str:
    existing = (existing or "").strip()
    name = (campaign_name or "").strip()
    if not name:
        return existing
    parts = [p.strip() for p in existing.split(",") if p.strip()]
    if name in parts:
        return existing
    parts.append(name)
    return ", ".join(parts)




def salesforce_account_update(
    world,
    account_id: str,
    account_name: Optional[str] = None,
    account_type: Optional[str] = None,
    industry: Optional[str] = None,
    phone: Optional[str] = None,
    website: Optional[str] = None,
    description: Optional[str] = None,
    billing_street: Optional[str] = None,
    billing_city: Optional[str] = None,
    billing_state: Optional[str] = None,
    billing_postal_code: Optional[str] = None,
    billing_country: Optional[str] = None,
    number_of_employees: Optional[int] = None,
    annual_revenue: Optional[float] = None,
    tier: Optional[str] = None,
    health_status: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    health: Optional[str] = None,
    open_tickets: Optional[int] = None,
    last_ticket_date: Optional[str] = None,
    trial_extended: Optional[str] = None,
    flag: Optional[str] = None,
) -> str:
    """Update an existing Account in Salesforce."""
    account = None
    for a in world.salesforce.accounts:
        if a.id == account_id:
            account = a
            break

    if account is None:
        return json.dumps({"error": f"Account not found: {account_id}"})

    if account_name is not None and account_name != "":
        account.account_name = account_name
    if account_type is not None and account_type != "":
        account.account_type = account_type
    if industry is not None and industry != "":
        account.industry = industry
    if phone is not None and phone != "":
        account.phone = phone
    if website is not None and website != "":
        account.website = website
    if description is not None and description != "":
        account.description = description
    if billing_street is not None and billing_street != "":
        account.billing_street = billing_street
    if billing_city is not None and billing_city != "":
        account.billing_city = billing_city
    if billing_state is not None and billing_state != "":
        account.billing_state = billing_state
    if billing_postal_code is not None and billing_postal_code != "":
        account.billing_postal_code = billing_postal_code
    if billing_country is not None and billing_country != "":
        account.billing_country = billing_country
    if number_of_employees is not None and number_of_employees != "":
        account.number_of_employees = number_of_employees
    if annual_revenue is not None and annual_revenue != "":
        account.annual_revenue = annual_revenue
    if tier is not None and tier != "":
        account.tier = tier
    if health_status is not None and health_status != "":
        account.health_status = health_status
    if priority is not None and priority != "":
        account.priority = priority
    if status is not None and status != "":
        account.status = status
    if health is not None and health != "":
        account.health = health
    if open_tickets is not None and open_tickets != "":
        account.open_tickets = open_tickets
    if last_ticket_date is not None and last_ticket_date != "":
        account.last_ticket_date = last_ticket_date
    if trial_extended is not None and trial_extended != "":
        account.trial_extended = trial_extended
    if flag is not None and flag != "":
        account.flag = flag
    account.last_modified_date = _now(world)

    return json.dumps({"success": True, "account": account.to_display_dict()})




def salesforce_contact_update(
    world,
    id: str,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    mobile_phone: Optional[str] = None,
    fax: Optional[str] = None,
    title: Optional[str] = None,
    department: Optional[str] = None,
    account_id: Optional[str] = None,
    lead_source: Optional[str] = None,
    status: Optional[str] = None,
    assistant_name: Optional[str] = None,
    assistant_email: Optional[str] = None,
    mailing_street: Optional[str] = None,
    mailing_city: Optional[str] = None,
    mailing_state: Optional[str] = None,
    mailing_postal_code: Optional[str] = None,
    mailing_country: Optional[str] = None,
    description: Optional[str] = None,
    nda_status: Optional[str] = None,
    email_opt_out: Optional[bool] = None,
    role: Optional[str] = None,
) -> str:
    """Update an existing Contact in Salesforce.

    `email_opt_out` was added to the update kwargs (it exists on the Contact
    model but the original salesforce_contact_update tool omitted it) because
    recipe task mkt_unsubscribe needs to set it; the field itself is untouched.
    """
    updates: dict[str, Any] = {}
    if role is not None:
        updates["role"] = role
    if first_name is not None:
        updates["first_name"] = first_name
    if last_name is not None:
        updates["last_name"] = last_name
    if email is not None:
        updates["email"] = email
    if phone is not None:
        updates["phone"] = phone
    if mobile_phone is not None:
        updates["mobile_phone"] = mobile_phone
    if fax is not None:
        updates["fax"] = fax
    if title is not None:
        updates["title"] = title
    if department is not None:
        updates["department"] = department
    if account_id is not None:
        updates["account_id"] = account_id
    if lead_source is not None:
        updates["lead_source"] = lead_source
    if status is not None:
        updates["status"] = status
    if assistant_name is not None:
        updates["assistant_name"] = assistant_name
    if assistant_email is not None:
        updates["assistant_email"] = assistant_email
    if mailing_street is not None:
        updates["mailing_street"] = mailing_street
    if mailing_city is not None:
        updates["mailing_city"] = mailing_city
    if mailing_state is not None:
        updates["mailing_state"] = mailing_state
    if mailing_postal_code is not None:
        updates["mailing_postal_code"] = mailing_postal_code
    if mailing_country is not None:
        updates["mailing_country"] = mailing_country
    if description is not None:
        updates["description"] = description
    if nda_status is not None:
        updates["nda_status"] = nda_status
    if email_opt_out is not None:
        updates["email_opt_out"] = email_opt_out

    if not updates:
        return json.dumps({"error": "No fields to update"})

    contact = world.salesforce.update_record("contacts", id, updates, current_time=_now(world))
    if contact is None:
        return json.dumps({"error": f"Contact with id '{id}' not found"})

    return json.dumps({"success": True, "contact": contact.to_display_dict()})


def salesforce_contact_add_to_campaign(
    world,
    CampaignId: Optional[str] = None,
    ContactId: Optional[str] = None,
    Status: Optional[str] = None,
    campaign_id: Optional[str] = None,
    contact_id: Optional[str] = None,
    status: Optional[str] = None,
) -> str:
    """Add a Contact to a Campaign."""
    CampaignId = CampaignId or campaign_id or ""
    ContactId = ContactId or contact_id or ""
    Status = Status or status
    campaign = world.salesforce.get_by_id("campaigns", CampaignId)
    if campaign is None:
        return json.dumps({"error": f"Campaign with id '{CampaignId}' not found"})

    contact = world.salesforce.get_by_id("contacts", ContactId)
    if contact is None:
        return json.dumps({"error": f"Contact with id '{ContactId}' not found"})

    for member in world.salesforce.campaign_members:
        if member.CampaignId == CampaignId and member.ContactId == ContactId:
            return json.dumps({"error": "Contact is already a member of this campaign"})

    now = _now(world)
    campaign_member = CampaignMember(
        id=generate_salesforce_id(),
        CampaignId=CampaignId,
        ContactId=ContactId,
        Status=Status or "Sent",
        created_date=now,
        last_modified_date=now,
    )
    world.salesforce.campaign_members.append(campaign_member)
    new_history = _append_campaign_history(contact.campaign_history, campaign.campaign_name)
    world.salesforce.update_record("contacts", ContactId, {"campaign_history": new_history}, current_time=now)
    return json.dumps({"success": True, "campaign_member": campaign_member.to_display_dict()})




def salesforce_lead_create(
    world,
    last_name: str,
    company: str,
    first_name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    title: Optional[str] = None,
    status: Optional[str] = None,
    lead_source: Optional[str] = None,
    industry: Optional[str] = None,
    rating: Optional[str] = None,
    description: Optional[str] = None,
    street: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    postal_code: Optional[str] = None,
    country: Optional[str] = None,
    owner_id: Optional[str] = None,
    campaign_history: Optional[str] = None,
) -> str:
    """Create a new Lead in Salesforce."""
    now = _now(world)
    lead = Lead(
        id=generate_salesforce_id(),
        last_name=last_name,
        company=company,
        first_name=first_name,
        email=email,
        phone=phone,
        title=title,
        status=status or "Open",
        lead_source=lead_source,
        industry=industry,
        rating=rating,
        description=description,
        street=street,
        city=city,
        state=state,
        postal_code=postal_code,
        country=country,
        owner_id=owner_id,
        campaign_history=campaign_history if campaign_history is not None else "",
        created_date=now,
        last_modified_date=now,
    )
    world.salesforce.leads.append(lead)
    return json.dumps({"success": True, "lead": lead.to_display_dict()})


def salesforce_lead_update(
    world,
    id: str,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    company: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    title: Optional[str] = None,
    status: Optional[str] = None,
    lead_source: Optional[str] = None,
    industry: Optional[str] = None,
    rating: Optional[str] = None,
    description: Optional[str] = None,
    street: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    postal_code: Optional[str] = None,
    country: Optional[str] = None,
    owner_id: Optional[str] = None,
    annual_revenue: Optional[float] = None,
    number_of_employees: Optional[int] = None,
    campaign_history: Optional[str] = None,
) -> str:
    """Update an existing Lead in Salesforce."""
    updates: dict[str, Any] = {}
    if first_name is not None:
        updates["first_name"] = first_name
    if last_name is not None:
        updates["last_name"] = last_name
    if company is not None:
        updates["company"] = company
    if email is not None:
        updates["email"] = email
    if phone is not None:
        updates["phone"] = phone
    if title is not None:
        updates["title"] = title
    if status is not None:
        updates["status"] = status
    if lead_source is not None:
        updates["lead_source"] = lead_source
    if industry is not None:
        updates["industry"] = industry
    if rating is not None:
        updates["rating"] = rating
    if description is not None:
        updates["description"] = description
    if street is not None:
        updates["street"] = street
    if city is not None:
        updates["city"] = city
    if state is not None:
        updates["state"] = state
    if postal_code is not None:
        updates["postal_code"] = postal_code
    if country is not None:
        updates["country"] = country
    if owner_id is not None:
        updates["owner_id"] = owner_id
    if annual_revenue is not None:
        updates["annual_revenue"] = annual_revenue
    if number_of_employees is not None:
        updates["number_of_employees"] = number_of_employees
    if campaign_history is not None:
        updates["campaign_history"] = campaign_history

    if not updates:
        return json.dumps({"error": "No fields to update"})

    lead = world.salesforce.update_record("leads", id, updates, current_time=_now(world))
    if lead is None:
        return json.dumps({"error": f"Lead with id '{id}' not found"})

    return json.dumps({"success": True, "lead": lead.to_display_dict()})


def salesforce_lead_add_to_campaign(
    world,
    CampaignId: str,
    LeadId: str,
    Status: Optional[str] = None,
) -> str:
    """Add a Lead to a Campaign."""
    campaign = world.salesforce.get_campaign_by_id(CampaignId)
    if campaign is None:
        return json.dumps({"error": f"Campaign with id '{CampaignId}' not found"})

    lead = world.salesforce.get_lead_by_id(LeadId)
    if lead is None:
        return json.dumps({"error": f"Lead with id '{LeadId}' not found"})

    for member in world.salesforce.campaign_members:
        if member.CampaignId == CampaignId and member.LeadId == LeadId:
            return json.dumps({"error": "Lead is already a member of this campaign"})

    now = _now(world)
    campaign_member = CampaignMember(
        id=generate_salesforce_id(),
        CampaignId=CampaignId,
        LeadId=LeadId,
        Status=Status or "Sent",
        created_date=now,
        last_modified_date=now,
    )
    world.salesforce.campaign_members.append(campaign_member)
    new_history = _append_campaign_history(lead.campaign_history, campaign.campaign_name)
    world.salesforce.update_record("leads", LeadId, {"campaign_history": new_history}, current_time=now)
    return json.dumps({"success": True, "campaign_member": campaign_member.to_display_dict()})




def salesforce_opportunity_create(
    world,
    name: str,
    stage_name: str,
    close_date: str,
    account_id: Optional[str] = None,
    amount: Optional[float] = None,
    probability: Optional[int] = None,
    description: Optional[str] = None,
    lead_source: Optional[str] = None,
    owner_id: Optional[str] = None,
    plan: Optional[str] = None,
    seats: Optional[int] = None,
    flag: Optional[str] = None,
) -> str:
    """Create a new Opportunity in Salesforce."""
    from datetime import datetime

    try:
        close_date_dt = datetime.fromisoformat(close_date.replace("Z", "+00:00"))
    except ValueError:
        return json.dumps({"error": f"Invalid close_date format: {close_date}. Use ISO format."})

    now = _now(world)
    opportunity = Opportunity(
        id=generate_salesforce_id(),
        name=name,
        stage_name=stage_name,
        close_date=close_date_dt,
        account_id=account_id,
        amount=amount,
        probability=probability,
        description=description,
        lead_source=lead_source,
        owner_id=owner_id,
        plan=plan,
        seats=seats,
        flag=flag,
        created_date=now,
        last_modified_date=now,
    )
    world.salesforce.opportunities.append(opportunity)
    return json.dumps({"success": True, "opportunity": opportunity.to_display_dict()})


def salesforce_opportunity_update(
    world,
    id: Optional[str] = None,
    opportunity_id: Optional[str] = None,
    name: Optional[str] = None,
    stage_name: Optional[str] = None,
    close_date: Optional[str] = None,
    account_id: Optional[str] = None,
    amount: Optional[float] = None,
    probability: Optional[int] = None,
    description: Optional[str] = None,
    type: Optional[str] = None,
    campaign_id: Optional[str] = None,
    is_closed: Optional[bool] = None,
    is_won: Optional[bool] = None,
    competitor: Optional[str] = None,
    risk_level: Optional[str] = None,
    next_step: Optional[str] = None,
    plan: Optional[str] = None,
    seats: Optional[int] = None,
    flag: Optional[str] = None,
    loss_reason: Optional[str] = None,
) -> str:
    """Update an existing Opportunity in Salesforce."""
    from datetime import datetime

    id = id or opportunity_id or ""
    updates: dict[str, Any] = {}
    if name is not None and name != "":
        updates["name"] = name
    if stage_name is not None and stage_name != "":
        updates["stage_name"] = stage_name
        updates.update(opportunity_status_fields(stage_name))
    if close_date is not None and close_date != "":
        try:
            updates["close_date"] = datetime.fromisoformat(close_date.replace("Z", "+00:00"))
        except ValueError:
            return json.dumps({"error": f"Invalid close_date format: {close_date}"})
    if account_id is not None and account_id != "":
        updates["account_id"] = account_id
    if amount is not None and amount != "":
        updates["amount"] = amount
    if probability is not None and probability != "":
        updates["probability"] = probability
    if description is not None and description != "":
        updates["description"] = description
    if type is not None and type != "":
        updates["type"] = type
    if campaign_id is not None and campaign_id != "":
        updates["campaign_id"] = campaign_id
    if is_closed is not None and is_closed != "":
        updates["is_closed"] = is_closed
    if is_won is not None and is_won != "":
        updates["is_won"] = is_won
    if competitor is not None and competitor != "":
        updates["competitor"] = competitor
    if risk_level is not None and risk_level != "":
        updates["risk_level"] = risk_level
    if next_step is not None and next_step != "":
        updates["next_step"] = next_step
    if plan is not None and plan != "":
        updates["plan"] = plan
    if seats is not None and seats != "":
        updates["seats"] = seats
    if flag is not None and flag != "":
        updates["flag"] = flag
    if loss_reason is not None and loss_reason != "":
        updates["loss_reason"] = loss_reason

    if not updates:
        return json.dumps({"error": "No fields to update"})

    opportunity = world.salesforce.update_record(
        "opportunities", id, updates, current_time=_now(world)
    )
    if opportunity is None:
        return json.dumps({"error": f"Opportunity with id '{id}' not found"})

    return json.dumps({"success": True, "opportunity": opportunity.to_display_dict()})




def salesforce_note_create(
    world,
    parent_id: str,
    custom_type: Optional[str] = None,
    title: Optional[str] = None,
    body: Optional[str] = None,
    is_private: Optional[bool] = None,
) -> str:
    """Create a new Note in Salesforce."""
    now = _now(world)
    note = Note(
        id=generate_salesforce_id(),
        title=title or "",
        parent_id=parent_id,
        custom_type=custom_type,
        body=body,
        is_private=is_private if is_private is not None else False,
        created_date=now,
        last_modified_date=now,
    )
    world.salesforce.notes.append(note)
    return json.dumps({"success": True, "note": note.to_display_dict()})



_QUERY_OBJECT_TYPE_MAP = {
    "Contact": "contacts",
    "Account": "accounts",
    "Lead": "leads",
    "Opportunity": "opportunities",
    "Campaign": "campaigns",
    "Case": "cases",
    "Event": "events",
    "Task": "tasks",
    "Note": "notes",
    "Attachment": "attachments",
    "Document": "documents",
    "Folder": "folders",
    "CampaignMember": "campaign_members",
    "CaseComment": "case_comments",
    "User": "users",
}


class QueryError(Exception):
    pass


def _parse_where_conditions(where_clause: str):
    from datetime import date, datetime
    from decimal import Decimal

    literal = r"'(?:[^'\\]|\\.|'')*'|\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?|true|false|[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
    condition = re.compile(rf"\s*([A-Za-z_][A-Za-z0-9_]*)\s*(<=|>=|!=|=|<|>|LIKE\b)\s*({literal})(?=\s|$)", re.I)
    conditions, position = [], 0
    while position < len(where_clause):
        match = condition.match(where_clause, position)
        if match is None:
            raise QueryError(f"Unsupported or malformed condition: {where_clause[position:]}")
        raw = match[3]
        try:
            if raw.startswith("'"):
                value = re.sub(r"\\(.)", r"\1", raw[1:-1].replace("''", "'"))
            elif raw.casefold() in {"true", "false"}:
                value = raw.casefold() == "true"
            elif re.match(r"\d{4}-\d{2}-\d{2}", raw):
                value = datetime.fromisoformat(raw.replace("Z", "+00:00")) if "T" in raw else date.fromisoformat(raw)
            else:
                value = Decimal(raw)
        except (ValueError, ArithmeticError) as error:
            raise QueryError(f"Invalid literal: {raw}") from error
        operator = match[2].upper()
        if (operator == "LIKE" and not isinstance(value, str)) or (value is None and operator not in {"=", "!="}):
            raise QueryError(f"Invalid operand for {operator}: {raw}")
        conditions.append((match[1], operator, value))
        position = match.end()
        remaining = where_clause[position:]
        if not remaining.strip():
            break
        conjunction = re.match(r"\s+AND\s+", remaining, re.I)
        if conjunction is None or not remaining[conjunction.end():].strip():
            raise QueryError(f"Only complete AND conditions are supported: {remaining}")
        position += conjunction.end()
    if not conditions:
        raise QueryError("Empty WHERE clause")
    return conditions


def _parse_simple_where_clause(where_clause: str):
    conditions = _parse_where_conditions(where_clause)
    if len(conditions) != 1:
        raise QueryError("Expected one condition")
    return conditions[0]


def _matches_condition(record: dict, field: str, operator: str, value) -> bool:
    from datetime import date, datetime, timezone
    from decimal import Decimal, InvalidOperation

    keys = [key for key in record if key.casefold() == field.casefold()]
    if not keys:
        return False
    actual = record[keys[0]]
    if value is None:
        return (actual is None) if operator == "=" else (actual is not None)
    if actual is None:
        return False
    if operator == "LIKE":
        pattern = "".join(".*" if char == "%" else "." if char == "_" else re.escape(char) for char in value)
        return re.fullmatch(pattern, str(actual), re.I | re.S) is not None
    if isinstance(actual, bool):
        if isinstance(value, str) and value.casefold() in {"true", "false"}:
            value = value.casefold() == "true"
        if not isinstance(value, bool) or operator not in {"=", "!="}:
            raise QueryError(f"Boolean field {field} requires a boolean equality condition")
    elif isinstance(actual, (int, float, Decimal)) or isinstance(value, Decimal):
        try:
            actual, value = Decimal(str(actual)), Decimal(str(value))
        except InvalidOperation as error:
            raise QueryError(f"Invalid numeric comparison for {field}") from error
    elif isinstance(actual, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T.*)?", actual):
        try:
            actual_date = datetime.fromisoformat(actual.replace("Z", "+00:00")) if "T" in actual else date.fromisoformat(actual)
            if isinstance(value, str):
                value = datetime.fromisoformat(value.replace("Z", "+00:00")) if "T" in value else date.fromisoformat(value)
            if not isinstance(value, (date, datetime)):
                raise ValueError("Not a date")
            if not isinstance(value, datetime):
                actual = actual_date.date() if isinstance(actual_date, datetime) else actual_date
            else:
                actual = actual_date if isinstance(actual_date, datetime) else datetime.combine(actual_date, datetime.min.time())
                actual = actual.replace(tzinfo=timezone.utc) if actual.tzinfo is None else actual
                value = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
        except ValueError as error:
            raise QueryError(f"Invalid date comparison for {field}") from error
    else:
        actual, value = str(actual).casefold(), str(value).casefold()
    if operator == "=":
        return actual == value
    if operator == "!=":
        return actual != value
    if operator == "<":
        return actual < value
    if operator == ">":
        return actual > value
    if operator == "<=":
        return actual <= value
    return actual >= value


def _simple_filter_records(records: list, where_clause: str) -> list:
    conditions = _parse_where_conditions(where_clause)
    return [str(record.get("Id") or record.get("id")) for record in records
            if all(_matches_condition(record, field, operator, value) for field, operator, value in conditions)]


def _parse_soql_parts(text):
    match = re.fullmatch(
        r"\s*(?:SELECT\s+(?:\*|[A-Za-z_][\w.]*(?:\s*,\s*[A-Za-z_][\w.]*)*)\s+)?"
        r"FROM\s+([A-Za-z_][\w]*)(.*)", text, re.I | re.S)
    if not match:
        raise QueryError("Expected SELECT fields FROM Object with optional WHERE, ORDER BY and LIMIT")
    object_name, tail = match[1], match[2].strip()
    masked = re.sub(r"'(?:[^'\\]|\\.|'')*'", lambda item: " " * len(item[0]), tail)
    suffix = re.search(r"\bORDER\s+BY\b|\bLIMIT\b", masked, re.I)
    predicate_part = tail[:suffix.start()].strip() if suffix else tail
    where = ""
    if predicate_part:
        prefix = re.match(r"WHERE\s+", predicate_part, re.I)
        if prefix is None or not predicate_part[prefix.end():].strip():
            raise QueryError(f"Unsupported clause: {predicate_part}")
        where = predicate_part[prefix.end():].strip()
        _parse_where_conditions(where)
    remaining = tail[suffix.start():] if suffix else ""
    options = re.fullmatch(r"(?:ORDER\s+BY\s+([A-Za-z_][\w]*)(?:\s+(ASC|DESC))?\s*)?(?:LIMIT\s+(\d+)\s*)?", remaining, re.I)
    if options is None:
        raise QueryError(f"Unsupported query suffix: {remaining}")
    return object_name, where, options[1], options[2].upper() == "DESC" if options[2] else False, int(options[3]) if options[3] else None


def _parse_soql(text: str) -> tuple[Optional[str], str]:
    object_name, where, _, _, _ = _parse_soql_parts(text)
    return object_name, where


def salesforce_query(world, object_type: Optional[str] = None, where_clause: Optional[str] = None,
                     query: Optional[str] = None, object: Optional[str] = None, fields: Optional[str] = None) -> str:
    """Query using AND conditions (=, !=, LIKE, <, >, <=, >=), strings, booleans, numbers,
    ISO dates/timestamps. Full SELECT/FROM, one ORDER BY field and LIMIT are supported.
    Unsupported syntax, including OR, fails explicitly. A date literal compares calendar dates.
    """
    object_type = object_type or object or ""
    where_clause = where_clause or query or ""
    order_field, descending, limit = None, False, None
    try:
        full_in_object = re.match(r"\s*(?:SELECT\b|FROM\b)", object_type, re.I)
        full_in_where = re.match(r"\s*(?:SELECT\b|FROM\b)", where_clause, re.I)
        if full_in_object or full_in_where:
            source = object_type if full_in_object else where_clause
            parsed_object, predicate, order_field, descending, limit = _parse_soql_parts(source)
            if full_in_object and where_clause.strip():
                raise QueryError("Do not combine a full query with a separate WHERE clause")
            if full_in_where and object_type and object_type.casefold() != parsed_object.casefold():
                raise QueryError("Object type conflicts with the full query")
            object_type, where_clause = parsed_object, predicate
        elif where_clause.strip():
            _parse_where_conditions(where_clause)
        collection_name = next((value for key, value in _QUERY_OBJECT_TYPE_MAP.items()
                                if key.casefold() == object_type.casefold()), None)
        if collection_name is None:
            raise QueryError(f"Unknown object type: {object_type}")
        collection = getattr(world.salesforce, collection_name, [])
        if where_clause.strip():
            matching_ids = _simple_filter_records([record.to_display_dict() for record in collection], where_clause)
            matches = [record for record in collection if record.id in matching_ids]
        else:
            matches = list(collection)
        displayed = [record.to_display_dict() for record in matches]
        if order_field:
            def order_value(record):
                key = next((key for key in record if key.casefold() == order_field.casefold()), None)
                if key is None:
                    raise QueryError(f"Unknown ORDER BY field: {order_field}")
                return record[key] is not None, record[key]
            displayed.sort(key=order_value, reverse=descending)
        if limit is not None:
            displayed = displayed[:limit]
        return json.dumps({"results": displayed, "count": len(displayed)})
    except QueryError as error:
        return json.dumps({"error": f"Invalid SOQL query: {error}"})



_FIND_FIELD_NAME_MAP = {
    "Account": {"Name": "account_name", "AccountName": "account_name"},
    "Campaign": {"Name": "campaign_name", "CampaignName": "campaign_name"},
    "Opportunity": {
        "Name": "name",
        "OpportunityName": "name",
        "Type": "type",
        "StageName": "stage_name",
        "CloseDate": "close_date",
        "Amount": "amount",
        "NextStep": "next_step",
        "CampaignId": "campaign_id",
        "LeadSource": "lead_source",
    },
    "Case": {
        "Subject": "subject",
        "CaseNumber": "case_number",
        "Status": "status",
        "Priority": "priority",
        "AccountId": "account_id",
        "Description": "description",
    },
    "Contact": {
        "Name": "_full_name",
        "AccountId": "account_id",
        "AccountName": "account_name",
        "Account.Name": "account_name",
        "MobilePhone": "mobile_phone",
        "Fax": "fax",
        "Department": "department",
        "AssistantName": "assistant_name",
        "AssistantEmail": "assistant_email",
        "Title": "title",
        "LeadSource": "lead_source",
        "Status": "status",
        "Description": "description",
    },
    "Lead": {
        "Name": "_full_name",
        "Company": "company",
        "AnnualRevenue": "annual_revenue",
        "NumberOfEmployees": "number_of_employees",
        "LeadSource": "lead_source",
        "Status": "status",
        "Title": "title",
        "Description": "description",
    },
    "User": {"Status": "_is_active", "IsActive": "_is_active"},
}


def _to_snake_case(name: str) -> str:
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    s = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", s)
    return s.lower().replace("__", "_").lstrip("_")


def salesforce_find_records(
    world,
    object: Optional[str] = None,
    searchField: str = "",
    searchValue: str = "",
    searchResults: Optional[str] = "first",
    object_type: Optional[str] = None,
) -> str:
    """Find record(s) in Salesforce by field value. Supports partial/substring matching."""
    object = object or object_type or ""
    collection_name = _QUERY_OBJECT_TYPE_MAP.get(object)
    if collection_name is None:
        return json.dumps(
            {"error": f"Unknown object type: {object}. Valid types: {list(_QUERY_OBJECT_TYPE_MAP.keys())}"}
        )

    collection = getattr(world.salesforce, collection_name, [])
    matches = []

    field_map = _FIND_FIELD_NAME_MAP.get(object, {})
    mapped_field = field_map.get(searchField)

    fields_to_try = []
    if mapped_field:
        fields_to_try.append(mapped_field)
    fields_to_try.append(searchField)
    fields_to_try.append(_to_snake_case(searchField))

    for record in collection:
        attr_value = None
        matched_field = None
        for field_name in fields_to_try:
            if field_name == "_full_name":
                first = getattr(record, "first_name", "") or ""
                last = getattr(record, "last_name", "") or ""
                attr_value = f"{first} {last}".strip()
                if attr_value:
                    matched_field = field_name
                    break
            elif field_name == "_is_active":
                attr_value = getattr(record, "is_active", None)
                if attr_value is not None:
                    matched_field = field_name
                    break
            else:
                attr_value = getattr(record, field_name, None)
                if attr_value is not None:
                    matched_field = field_name
                    break

        if attr_value is not None:
            if matched_field == "_is_active":
                if isinstance(searchValue, str):
                    sv = searchValue.lower()
                    search_bool = sv in ("active", "true")
                else:
                    search_bool = bool(searchValue)
                if attr_value == search_bool:
                    matches.append(record)
            elif isinstance(attr_value, str) and isinstance(searchValue, str):
                if attr_value.lower() == searchValue.lower():
                    matches.append(record)
                elif searchValue.lower() in attr_value.lower():
                    matches.append(record)
            elif attr_value == searchValue:
                matches.append(record)

    if not matches:
        return json.dumps({"results": [], "count": 0})

    if searchResults == "first":
        return json.dumps({"results": [matches[0].to_display_dict()], "count": 1})
    return json.dumps({"results": [m.to_display_dict() for m in matches], "count": len(matches)})


REQUIRED = {
    "salesforce_contact_add_to_campaign": [("campaign_id", "CampaignId"), ("contact_id", "ContactId")],
    "salesforce_opportunity_update": [("id", "opportunity_id")],
}

TOOLS = {
    "salesforce_account_update": salesforce_account_update,
    "salesforce_contact_update": salesforce_contact_update,
    "salesforce_contact_add_to_campaign": salesforce_contact_add_to_campaign,
    "salesforce_lead_create": salesforce_lead_create,
    "salesforce_lead_update": salesforce_lead_update,
    "salesforce_lead_add_to_campaign": salesforce_lead_add_to_campaign,
    "salesforce_opportunity_create": salesforce_opportunity_create,
    "salesforce_opportunity_update": salesforce_opportunity_update,
    "salesforce_note_create": salesforce_note_create,
    "salesforce_query": salesforce_query,
    "salesforce_find_records": salesforce_find_records,
}
