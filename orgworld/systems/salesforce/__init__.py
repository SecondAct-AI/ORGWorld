# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems.salesforce import assertions
from orgworld.systems.salesforce.schema import (
    Account,
    Campaign,
    CampaignMember,
    Contact,
    Lead,
    Opportunity,
    State,
    opportunity_status_fields,
)
from orgworld.systems.salesforce.tools import TOOLS, REQUIRED

__all__ = ["State", "TOOLS", "load", "smoke"]


def _split_name(full_name: str):
    parts = (full_name or "").strip().split(" ")
    if len(parts) == 1:
        return None, parts[0]
    return " ".join(parts[:-1]), parts[-1]


def load(world, env):
    from datetime import datetime

    def _parse_dt(raw):
        if not raw:
            return None
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))

    sf = env.get("world", {}).get("salesforce", {})

    account_id_by_name = {}
    for a in sf.get("accounts", []):
        account = Account(
            id=a["id"],
            account_name=a.get("Name", ""),
            domain=a.get("Domain"),
            email=a.get("Contact Email"),
            number_of_employees=a.get("Employees"),
            status=a.get("Status"),
            open_tickets=a.get("Open Tickets"),
            last_ticket_date=a.get("Last Ticket Date") or None,
            health=a.get("Health"),
            flag=a.get("Flag"),
            trial_extended=a.get("Trial Extended") or None,
            contract_end=a.get("Contract End") or None,
            contract_value=a.get("Contract Value"),
            owner_id=a.get("Owner"),
        )
        world.salesforce.accounts.append(account)
        account_id_by_name[account.account_name] = account.id

    for c in sf.get("contacts", []):
        first, last = _split_name(c.get("Name", ""))
        account_name = c.get("Account")
        contact = Contact(
            id=c["id"],
            first_name=first,
            last_name=last or "",
            email=c.get("Email"),
            phone=c.get("Phone"),
            mailing_street=c.get("Address"),
            title=c.get("Title"),
            status=c.get("Status"),
            account_name=account_name,
            account_id=account_id_by_name.get(account_name),
            role=c.get("Role"),
            email_opt_out=c.get("Email Opt Out") or False,
            campaign_history=c.get("Campaign History", ""),
        )
        world.salesforce.contacts.append(contact)

    for l in sf.get("leads", []):
        first, last = _split_name(l.get("Name", ""))
        lead = Lead(
            id=l["id"],
            first_name=first,
            last_name=last or "",
            company=l.get("Company"),
            email=l.get("Email"),
            phone=l.get("Phone"),
            title=l.get("Title"),
            description=l.get("Description"),
            owner_id=l.get("Owner"),
            campaign_history=l.get("Campaign History", ""),
            lead_source=l.get("Source"),
            activity_history=l.get("Activity History") or [],
        )
        world.salesforce.leads.append(lead)

    for o in sf.get("opportunities", []):
        opp = Opportunity(
            id=o["id"],
            account_id=account_id_by_name.get(o.get("Account")),
            name=o.get("Name"),
            stage_name=o.get("Stage"),
            **opportunity_status_fields(o.get("Stage")),
            amount=o.get("Amount"),
            owner_id=o.get("Owner"),
            close_date=_parse_dt(o.get("Close Date")),
            last_stage_change_date=_parse_dt(o.get("Last Stage Change")),
            plan=o.get("Plan"),
            seats=o.get("Seats"),
            flag=o.get("Flag"),
            loss_reason=o.get("Loss Reason"),
            campaign_source=o.get("Campaign Source"),
        )
        world.salesforce.opportunities.append(opp)

    campaign_id_by_name = {}
    for camp in sf.get("campaigns", []) or []:
        campaign = Campaign(
            id=camp["id"],
            campaign_name=camp.get("Name", ""),
            campaign_type=camp.get("Type"),
            status=camp.get("Status", "Planned"),
            start_date=_parse_dt(camp.get("Start Date")),
            end_date=_parse_dt(camp.get("End Date")),
            description=camp.get("Description"),
        )
        world.salesforce.campaigns.append(campaign)
        campaign_id_by_name[campaign.campaign_name] = campaign.id

    for cm in sf.get("campaign_members", []) or []:
        campaign_id = cm.get("CampaignId") or campaign_id_by_name.get(cm.get("Campaign"))
        if not campaign_id:
            continue
        member_kwargs = {
            "CampaignId": campaign_id,
            "ContactId": cm.get("Contact") or cm.get("ContactId"),
            "LeadId": cm.get("Lead") or cm.get("LeadId"),
            "Status": cm.get("Status", "Sent"),
        }
        if cm.get("id"):
            member_kwargs["id"] = cm["id"]
        world.salesforce.campaign_members.append(CampaignMember(**member_kwargs))


def smoke(world, env):
    account = Account(account_name="smoke-account")
    world.salesforce.accounts.append(account)
    TOOLS["salesforce_account_update"](world, account_id=account.id, status="Credit Hold")

    return [
        {
            "type": "sf_field_equals",
            "record": account.id,
            "field": "Status",
            "value": "Credit Hold",
        },
    ]
