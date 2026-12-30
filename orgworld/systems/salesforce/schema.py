# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import Field, model_validator
from pydantic import BaseModel, ConfigDict


def generate_salesforce_id() -> str:
    from orgworld.systems import _rng

    return _rng.hex_id(18)


class SalesforceRecord(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(
        default_factory=generate_salesforce_id, description="Unique Salesforce record identifier"
    )
    created_date: Optional[datetime] = Field(
        None, description="When this record was created; set by the creating tool from world.meta.current_time"
    )
    last_modified_date: Optional[datetime] = Field(
        None, description="When this record was last modified; set by the writing tool from world.meta.current_time"
    )
    owner_id: Optional[str] = Field(None, description="ID of the user who owns this record")

    def to_display_dict(self) -> dict:
        return {"id": self.id}


_ACCOUNT_ALIASES = {
    "type": "account_type",
}


class Account(SalesforceRecord):

    model_config = {"populate_by_name": True, "extra": "forbid"}

    @model_validator(mode="before")
    @classmethod
    def normalize_account_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            for alias, snake in _ACCOUNT_ALIASES.items():
                if alias in data and snake not in data:
                    data[snake] = data.pop(alias)
        return data

    account_name: str = Field(..., description="Name of the account (mandatory)")
    account_type: Optional[str] = Field(None, description="Classification of the account")
    industry: Optional[str] = Field(None, description="Industry sector")
    description: Optional[str] = Field(None, description="Free-text description")

    phone: Optional[str] = Field(None, description="Primary phone number")
    fax: Optional[str] = Field(None, description="Fax number")
    website: Optional[str] = Field(None, description="Company website URL")

    billing_street: Optional[str] = None
    billing_city: Optional[str] = None
    billing_state: Optional[str] = None
    billing_postal_code: Optional[str] = None
    billing_country: Optional[str] = None
    shipping_street: Optional[str] = None
    shipping_city: Optional[str] = None
    shipping_state: Optional[str] = None
    shipping_postal_code: Optional[str] = None
    shipping_country: Optional[str] = None

    number_of_employees: Optional[int] = Field(None, description="Total headcount")
    annual_revenue: Optional[float] = Field(None, description="Yearly revenue figure")
    rating: Optional[str] = Field(None, description="Rating assigned to the account")

    parent_id: Optional[str] = Field(None, description="ID of the parent account")

    tier: Optional[str] = Field(None, description="Customer tier (e.g., Enterprise, SMB)")
    health_status: Optional[str] = Field(
        None, description="Current health indicator (green, yellow, red)"
    )
    priority: Optional[str] = Field(None, description="Importance level (High, Medium, Low)")

    currency: Optional[str] = Field(
        None, description="Currency used by this account (e.g., USD, EUR, GBP)"
    )

    last_activity: Optional[datetime] = Field(None, description="Timestamp of most recent activity")
    health_score: Optional[int] = Field(None, description="Numeric health score for the account")

    do_not_contact: Optional[bool] = Field(None, description="Flag indicating contact suppression")
    email: Optional[str] = Field(None, description="Primary email address for the account")

    region: Optional[str] = Field(None, description="Geographic region (e.g., NA, EU, APAC)")
    country: Optional[str] = Field(None, description="Country where the account is based")
    domain: Optional[str] = Field(None, description="Web domain of the company (e.g., acme.com)")

    contract_end: Optional[str] = Field(None, description="Date the contract expires (YYYY-MM-DD)")
    contract_value: Optional[float] = Field(None, description="Current annual contract value")
    contract_renewal_date: Optional[str] = Field(
        None, description="Scheduled renewal date (ISO 8601)"
    )
    auto_renew: Optional[bool] = Field(None, description="Indicates automatic renewal is enabled")
    payment_terms: Optional[str] = Field(None, description="Agreed payment terms (e.g., Net 30)")

    status: Optional[str] = Field(
        None, description="Account status per the handbook (e.g., Active, Credit Hold)"
    )
    health: Optional[str] = Field(
        None, description="Health flag set by Support/Sales per the handbook (e.g., At Risk)"
    )
    open_tickets: Optional[int] = Field(
        None, description="Count of currently open support tickets for this account"
    )
    last_ticket_date: Optional[str] = Field(
        None, description="Date of the most recent support ticket (YYYY-MM-DD)"
    )
    trial_extended: Optional[str] = Field(
        None,
        description="New trial end date once extended per Marketing/leads-and-trials.md; empty/None means not extended",
    )
    flag: Optional[str] = Field(
        None, description="Free-text account marker used by the handbook (e.g., Problem)"
    )

    def to_display_dict(self) -> dict:
        d = {
            "Id": self.id,
            "Name": self.account_name,
            "Type": self.account_type,
            "Industry": self.industry,
            "Phone": self.phone,
            "Website": self.website,
            "Email": self.email,
            "BillingStreet": self.billing_street,
            "BillingCity": self.billing_city,
            "BillingState": self.billing_state,
            "BillingPostalCode": self.billing_postal_code,
            "BillingCountry": self.billing_country,
            "OwnerId": self.owner_id,
            "ParentId": self.parent_id,
            "Description": self.description,
            "AnnualRevenue": self.annual_revenue,
            "Tier": self.tier,
            "HealthStatus": self.health_status,
            "Priority": self.priority,
            "Currency": self.currency,
            "LastActivity": self.last_activity.isoformat() if self.last_activity else None,
            "HealthScore": self.health_score,
            "DoNotContact": self.do_not_contact,
            "Region": self.region,
            "Country": self.country,
            "ContractEnd": self.contract_end,
            "ContractValue": self.contract_value,
            "ContractRenewalDate": self.contract_renewal_date,
            "AutoRenew": self.auto_renew,
            "PaymentTerms": self.payment_terms,
            "Status": self.status,
            "Health": self.health,
            "Open Tickets": self.open_tickets,
            "Last Ticket Date": self.last_ticket_date,
            "Trial Extended": self.trial_extended,
            "Flag": self.flag,
            "Domain": self.domain,
            "Employees": self.number_of_employees,
        }
        return {k: v for k, v in d.items() if v is not None}


class Contact(SalesforceRecord):

    first_name: Optional[str] = Field(None, description="Given name")
    last_name: str = Field(..., description="Family name (mandatory)")

    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Primary phone number")
    mobile_phone: Optional[str] = Field(None, description="Mobile phone number")
    fax: Optional[str] = Field(None, description="Fax number")

    account_id: Optional[str] = Field(None, description="ID of the associated account")
    account_name: Optional[str] = Field(
        None, description="Denormalized account name for quick access"
    )
    title: Optional[str] = Field(None, description="Job title held by the contact")
    department: Optional[str] = Field(None, description="Department the contact belongs to")

    assistant_name: Optional[str] = Field(None, description="Name of the contact's assistant")
    assistant_email: Optional[str] = Field(
        None, description="Email address of the contact's assistant"
    )
    delegate_email: Optional[str] = Field(
        None, description="Email address of the contact's delegate"
    )

    mailing_street: Optional[str] = None
    mailing_city: Optional[str] = None
    mailing_state: Optional[str] = None
    mailing_postal_code: Optional[str] = None
    mailing_country: Optional[str] = None

    description: Optional[str] = None
    notes: Optional[str] = Field(
        None, description="Miscellaneous notes or comments about the contact"
    )
    lead_source: Optional[str] = None
    status: Optional[str] = Field(
        None, description="Current contact status (e.g., Active, Inactive)"
    )
    industry: Optional[str] = Field(None, description="Industry sector (e.g., Technology, Finance)")
    years_at_company: Optional[int] = Field(
        None, description="Number of years the contact has been with their company"
    )
    nda_status: Optional[str] = Field(None, description="Status of the NDA (e.g., Sent, Signed)")

    role: Optional[str] = Field(
        None, description="Functional role of the contact (e.g., Legal Signer, Executive)"
    )
    seniority_level: Optional[int] = Field(
        None, description="Numeric seniority ranking on a 1-5 scale"
    )
    is_primary: Optional[bool] = Field(
        None, description="Marks this contact as the primary point of contact"
    )

    engagement_score: Optional[int] = Field(
        None, description="Engagement score ranging from 0 to 100"
    )
    lead_score: Optional[int] = Field(None, description="Quality score assigned to this contact")
    webinar_registered: Optional[bool] = Field(
        None, description="Indicates the contact has signed up for a webinar"
    )

    email_opt_out: Optional[bool] = Field(
        None, description="Set to True when the contact has unsubscribed from emails"
    )
    timezone: Optional[str] = Field(
        None, description="Contact's local timezone (e.g., America/New_York)"
    )

    last_activity_date: Optional[datetime] = Field(
        None, description="Date of the most recent recorded activity"
    )

    campaign_history: Optional[str] = Field(
        default="",
        description="Names of events/campaigns this contact has been added to, per Marketing/leads-and-trials.md",
    )

    @property
    def name(self) -> str:
        parts = [p for p in [self.first_name, self.last_name] if p]
        return " ".join(parts)

    def to_display_dict(self) -> dict:
        d = {
            "Id": self.id,
            "Name": self.name,
            "FirstName": self.first_name,
            "LastName": self.last_name,
            "Email": self.email,
            "Phone": self.phone,
            "MobilePhone": self.mobile_phone,
            "Fax": self.fax,
            "AccountId": self.account_id,
            "AccountName": self.account_name,
            "Title": self.title,
            "Department": self.department,
            "AssistantName": self.assistant_name,
            "AssistantEmail": self.assistant_email,
            "Description": self.description,
            "Notes": self.notes,
            "Status": self.status,
            "Campaign History": self.campaign_history,
            "Industry": self.industry,
            "YearsAtCompany": self.years_at_company,
            "Role": self.role,
            "SeniorityLevel": self.seniority_level,
            "IsPrimary": self.is_primary,
            "EngagementScore": self.engagement_score,
            "LeadScore": self.lead_score,
            "WebinarRegistered": self.webinar_registered,
            "EmailOptOut": self.email_opt_out,
            "Timezone": self.timezone,
            "NdaStatus": self.nda_status,
            "CreatedDate": self.created_date.isoformat() if self.created_date else None,
            "OwnerId": self.owner_id,
            "LastActivityDate": self.last_activity_date.isoformat()
            if self.last_activity_date
            else None,
            "LastModifiedDate": self.last_modified_date.isoformat()
            if self.last_modified_date
            else None,
        }
        return {k: v for k, v in d.items() if v is not None}


_LEAD_ALIASES = {
    "source": "lead_source",
}


class Lead(SalesforceRecord):

    model_config = {"populate_by_name": True, "extra": "forbid"}

    @model_validator(mode="before")
    @classmethod
    def normalize_lead_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            for alias, snake in _LEAD_ALIASES.items():
                if alias in data and snake not in data:
                    data[snake] = data.pop(alias)
        return data

    first_name: Optional[str] = Field(None, description="Given name of the lead")
    last_name: str = Field(..., description="Family name of the lead (mandatory)")

    company: Optional[str] = Field(None, description="Name of the lead's company")
    title: Optional[str] = Field(None, description="Job title held by the lead")

    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Primary phone number")
    mobile_phone: Optional[str] = Field(None, description="Mobile phone number")

    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None

    status: str = Field(default="Open", description="Current status of the lead")
    lead_source: Optional[str] = Field(
        None, description="Channel or source that generated the lead"
    )
    industry: Optional[str] = Field(None, description="Industry sector of the lead's company")
    rating: Optional[str] = Field(None, description="Quality rating assigned to the lead")
    description: Optional[str] = None
    linkedin_url: Optional[str] = Field(None, description="URL to the lead's LinkedIn profile")

    lead_score: Optional[int] = Field(None, description="Numeric quality score for the lead")
    has_opened_email: Optional[bool] = Field(
        None, description="Whether the lead has opened any email"
    )
    email_opens: Optional[int] = Field(
        None, description="Total number of emails opened by the lead"
    )
    days_since_activity: Optional[int] = Field(
        None, description="Number of days elapsed since the last recorded activity"
    )
    last_activity_date: Optional[datetime] = Field(
        None, description="Date of the most recent activity"
    )
    first_touch_date: Optional[datetime] = Field(
        None, description="Date of the initial interaction"
    )
    estimated_value: Optional[float] = Field(
        None, description="Projected deal value if the lead converts"
    )
    annual_revenue: Optional[float] = Field(
        None, description="Annual revenue of the lead's company"
    )
    number_of_employees: Optional[int] = Field(
        None, description="Size of the lead's company workforce"
    )

    is_converted: bool = Field(default=False, description="Indicates the lead has been converted")
    converted_account_id: Optional[str] = None
    converted_contact_id: Optional[str] = None
    converted_opportunity_id: Optional[str] = None

    campaign_history: Optional[str] = Field(
        default="",
        description="Names of events/campaigns this lead has been added to, per Marketing/leads-and-trials.md",
    )
    activity_history: list[dict] = Field(
        default_factory=list,
        description="Activity History related list: emails and tasks logged against this lead (Type, Subject, Date, ...)",
    )

    @property
    def name(self) -> str:
        parts = [p for p in [self.first_name, self.last_name] if p]
        return " ".join(parts)

    def to_display_dict(self) -> dict:
        d = {
            "Id": self.id,
            "Name": self.name,
            "FirstName": self.first_name,
            "LastName": self.last_name,
            "Company": self.company,
            "Email": self.email,
            "Phone": self.phone,
            "Status": self.status,
            "Title": self.title,
            "Industry": self.industry,
            "Rating": self.rating,
            "LeadSource": self.lead_source,
            "Description": self.description,
            "LinkedInUrl": self.linkedin_url,
            "LeadScore": self.lead_score,
            "HasOpenedEmail": self.has_opened_email,
            "EmailOpens": self.email_opens,
            "DaysSinceActivity": self.days_since_activity,
            "LastActivityDate": self.last_activity_date.isoformat()
            if self.last_activity_date
            else None,
            "FirstTouchDate": self.first_touch_date.isoformat() if self.first_touch_date else None,
            "EstimatedValue": self.estimated_value,
            "AnnualRevenue": self.annual_revenue,
            "NumberOfEmployees": self.number_of_employees,
            "OwnerId": self.owner_id,
            "Owner": self.owner_id,
            "Campaign History": self.campaign_history,
            "Activity History": self.activity_history,
        }
        return {k: v for k, v in d.items() if v is not None}


def opportunity_status_fields(stage):
    return {"is_closed": stage in {"Closed Won", "Closed Lost"}, "is_won": stage == "Closed Won"}


class Opportunity(SalesforceRecord):

    model_config = {"populate_by_name": True, "extra": "forbid"}

    @model_validator(mode="before")
    @classmethod
    def normalize_opportunity_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            if "last_stage_change" in data and "last_stage_change_date" not in data:
                data["last_stage_change_date"] = data.pop("last_stage_change")
        return data

    name: Optional[str] = Field(None, description="Name of the opportunity")
    campaign_source: Optional[str] = Field(None, description="Campaign the opportunity came from")
    account_id: Optional[str] = Field(None, description="ID of the associated account")
    contact_id: Optional[str] = Field(None, description="ID of the primary contact")

    amount: Optional[float] = Field(None, description="Monetary value of the opportunity")
    close_date: Optional[datetime] = Field(None, description="Anticipated date the deal will close")
    stage_name: Optional[str] = Field(
        None, description="Pipeline stage the opportunity is currently in", validation_alias="stage"
    )
    probability: Optional[int] = Field(
        None, description="Estimated likelihood of winning, expressed as a percentage"
    )
    type: Optional[str] = Field(None, description="Type or category of the opportunity")

    lead_source: Optional[str] = Field(None, description="Channel that originated this opportunity")
    campaign_id: Optional[str] = Field(
        None, description="ID of the campaign that influenced this opportunity"
    )

    is_closed: bool = Field(
        default=False, description="Indicates the opportunity is no longer open"
    )
    is_won: bool = Field(
        default=False, description="Indicates the opportunity was successfully closed as won"
    )

    description: Optional[str] = None
    competitor: Optional[str] = Field(None, description="Name of the main competing vendor")
    risk_level: Optional[str] = Field(
        None, description="Assessed risk level (High, Medium, or Low)"
    )
    next_step: Optional[str] = Field(
        None, description="Description of the next action to advance the deal"
    )
    last_stage_change_date: Optional[datetime] = Field(
        None, description="Timestamp of the most recent stage transition"
    )
    currency: Optional[str] = Field(
        None, description="Currency for the deal amount (e.g., USD, EUR, GBP)"
    )
    product_type: Optional[str] = Field(
        None, description="Product category involved (e.g., Software, Hardware)"
    )
    contract_end_date: Optional[datetime] = Field(
        None, description="Date the associated contract expires"
    )
    trial_end_date: Optional[datetime] = Field(None, description="Date the trial period ends")

    quote_status: Optional[str] = Field(None, description="Approval state of the associated quote")
    quote_number: Optional[str] = Field(None, description="Identifier assigned to the quote")
    quote_term_months: Optional[int] = Field(None, description="Duration of the quote in months")
    quote_special_terms: Optional[str] = Field(
        None, description="Any special conditions attached to the quote"
    )

    plan: Optional[str] = Field(None, description="Subscription plan name (e.g., Plus, Enterprise)")
    seats: Optional[int] = Field(None, description="Number of seats on this opportunity")
    flag: Optional[str] = Field(
        None, description="Free-text opportunity marker used by the handbook (e.g., Test, Priority)"
    )
    loss_reason: Optional[str] = Field(
        None, description="Reason given when the opportunity is Closed Lost (e.g., Churned)"
    )

    def to_display_dict(self) -> dict:
        d = {
            "Id": self.id,
            "Name": self.name,
            "AccountId": self.account_id,
            "ContactId": self.contact_id,
            "CampaignId": self.campaign_id,
            "Type": self.type,
            "LeadSource": self.lead_source,
            "Amount": self.amount,
            "CloseDate": self.close_date.isoformat() if self.close_date else None,
            "StageName": self.stage_name,
            "Probability": self.probability,
            "IsClosed": self.is_closed,
            "IsWon": self.is_won,
            "NextStep": self.next_step,
            "Description": self.description,
            "Competitor": self.competitor,
            "Risk_Level__c": self.risk_level,
            "LastStageChangeDate": self.last_stage_change_date.isoformat()
            if self.last_stage_change_date
            else None,
            "Currency": self.currency,
            "ProductType": self.product_type,
            "ContractEndDate": self.contract_end_date.isoformat()
            if self.contract_end_date
            else None,
            "TrialEndDate": self.trial_end_date.isoformat() if self.trial_end_date else None,
            "QuoteStatus": self.quote_status,
            "QuoteNumber": self.quote_number,
            "QuoteTermMonths": self.quote_term_months,
            "QuoteSpecialTerms": self.quote_special_terms,
            "OwnerId": self.owner_id,
            "Owner": self.owner_id,
            "Plan": self.plan,
            "Seats": self.seats,
            "Flag": self.flag,
            "Loss Reason": self.loss_reason,
        }
        return {k: v for k, v in d.items() if v is not None}


_PASCAL_TO_SNAKE = {
    "Subject": "subject",
    "AccountId": "account_id",
    "ContactId": "contact_id",
    "Status": "status",
    "Priority": "priority",
    "Description": "description",
    "Origin": "origin",
    "Type": "type",
    "Reason": "reason",
}


class Case(SalesforceRecord):

    model_config = {"populate_by_name": True, "extra": "forbid"}

    @model_validator(mode="before")
    @classmethod
    def normalize_case_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            for pascal, snake in _PASCAL_TO_SNAKE.items():
                if pascal in data and snake not in data:
                    data[snake] = data.pop(pascal)
        return data

    subject: Optional[str] = Field(None, description="Short summary of the case")
    supplied_name: Optional[str] = Field(
        None, description="Submitter's name captured from a web form"
    )
    description: Optional[str] = Field(None, description="Detailed explanation of the case")
    status: str = Field(default="New", description="Current case status")
    priority: str = Field(default="Medium", description="Urgency level assigned to the case")
    origin: Optional[str] = Field(None, description="Channel through which the case was submitted")
    type: Optional[str] = Field(None, description="Classification of the case")
    reason: Optional[str] = Field(None, description="Stated reason or cause for the case")

    account_id: Optional[str] = Field(None, description="ID of the linked account")
    contact_id: Optional[str] = Field(None, description="ID of the linked contact")
    parent_id: Optional[str] = Field(
        None, description="ID of a parent case, if this is a child case"
    )

    is_closed: bool = Field(default=False, description="Indicates the case has been closed")
    is_escalated: bool = Field(default=False, description="Indicates the case has been escalated")

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Subject": self.subject,
            "Description": self.description,
            "Status": self.status,
            "Priority": self.priority,
            "Origin": self.origin,
            "Type": self.type,
            "Reason": self.reason,
            "AccountId": self.account_id,
            "ContactId": self.contact_id,
            "ParentId": self.parent_id,
            "IsClosed": self.is_closed,
            "IsEscalated": self.is_escalated,
        }


class CaseComment(SalesforceRecord):

    parent_id: str = Field(..., description="ID of the case this comment belongs to (mandatory)")
    CommentBody: str = Field(..., description="Text content of the comment (mandatory)")
    IsPublished: bool = Field(
        default=False, description="When True, the comment is visible on the customer portal"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "ParentId": self.parent_id,
            "CommentBody": self.CommentBody,
            "IsPublished": self.IsPublished,
        }


class Task(SalesforceRecord):

    @model_validator(mode="before")
    @classmethod
    def normalize_task_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        data = dict(data)
        if "who_id" in data and "contact_id" not in data:
            data["contact_id"] = data.pop("who_id")
        elif "who_id" in data:
            data.pop("who_id")
        if "what_id" in data and "related_to_id" not in data:
            data["related_to_id"] = data.pop("what_id")
        elif "what_id" in data:
            data.pop("what_id")
        return data

    subject: str = Field(..., description="Short description or title of the task (mandatory)")
    description: Optional[str] = Field(None, description="Additional details about the task")
    status: str = Field(default="Not Started", description="Current completion status of the task")
    priority: str = Field(default="Normal", description="Priority level assigned to the task")
    due_date: Optional[datetime] = Field(
        None, description="Date by which the task should be completed"
    )

    contact_id: Optional[str] = Field(None, description="ID of the related Contact or Lead")
    related_to_id: Optional[str] = Field(
        None, description="ID of the linked Account, Opportunity, or other object"
    )
    assigned_to_id: Optional[str] = Field(
        None, description="ID of the user responsible for this task"
    )

    is_closed: bool = Field(
        default=False, description="Indicates the task has been completed or closed"
    )

    @property
    def who_id(self) -> Optional[str]:
        return self.contact_id

    @property
    def what_id(self) -> Optional[str]:
        return self.related_to_id

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Subject": self.subject,
            "Status": self.status,
            "Priority": self.priority,
            "ActivityDate": self.due_date.isoformat() if self.due_date else None,
            "IsClosed": self.is_closed,
            "Description": self.description,
            "WhoId": self.contact_id,
            "WhatId": self.related_to_id,
            "OwnerId": self.assigned_to_id,
        }


class Event(SalesforceRecord):

    subject: str = Field(..., description="Title or subject of the event (mandatory)")
    description: Optional[str] = Field(None, description="Additional details about the event")
    location: Optional[str] = Field(None, description="Where the event takes place")
    start_datetime: datetime = Field(..., description="Date and time when the event begins")
    end_datetime: datetime = Field(..., description="Date and time when the event ends")
    is_all_day_event: bool = Field(
        default=False, description="Set to True for events spanning an entire day"
    )

    who_id: Optional[str] = Field(None, description="ID of the associated Contact or Lead")
    what_id: Optional[str] = Field(
        None, description="ID of the linked Account, Opportunity, or other object"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Subject": self.subject,
            "Location": self.location,
            "StartDateTime": self.start_datetime.isoformat(),
            "EndDateTime": self.end_datetime.isoformat(),
            "IsAllDayEvent": self.is_all_day_event,
        }


class Note(SalesforceRecord):

    parent_id: str = Field(..., description="ID of the record this note is attached to (mandatory)")
    custom_type: Optional[str] = Field(
        None,
        description="Specifies which object type to target (e.g., account, contact, lead, opportunity)",
    )
    title: Optional[str] = Field(None, description="Heading or subject of the note")
    body: Optional[str] = Field(None, description="Main text content of the note")
    is_private: bool = Field(
        default=False, description="When True, only the owner can view this note"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "ParentId": self.parent_id,
            "Title": self.title,
            "Body": self.body,
        }


class Campaign(SalesforceRecord):

    campaign_name: str = Field(..., description="Name of the campaign (mandatory)")
    campaign_type: Optional[str] = Field(None, description="Category or type of the campaign")
    status: str = Field(default="Planned", description="Current campaign status")
    start_date: Optional[datetime] = Field(None, description="When the campaign begins")
    end_date: Optional[datetime] = Field(None, description="When the campaign concludes")
    description: Optional[str] = None
    is_active: bool = Field(default=True, description="Whether the campaign is currently active")
    parent_id: Optional[str] = Field(None, description="ID of the parent campaign, if any")
    budgeted_cost: Optional[float] = Field(None, description="Planned spend for this campaign")
    expected_revenue: Optional[float] = Field(
        None, description="Projected revenue attributed to this campaign"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Name": self.campaign_name,
            "Type": self.campaign_type,
            "Status": self.status,
            "IsActive": self.is_active,
        }


class CampaignMember(SalesforceRecord):

    CampaignId: str = Field(..., description="ID of the related campaign (mandatory)")
    ContactId: Optional[str] = Field(
        None, description="ID of the associated contact, if applicable"
    )
    LeadId: Optional[str] = Field(None, description="ID of the associated lead, if applicable")
    Status: str = Field(default="Sent", description="Participation status of this member")

    def to_display_dict(self) -> dict:
        result = {
            "Id": self.id,
            "CampaignId": self.CampaignId,
            "Status": self.Status,
        }
        if self.ContactId:
            result["ContactId"] = self.ContactId
        if self.LeadId:
            result["LeadId"] = self.LeadId
        return result


class Document(SalesforceRecord):

    FolderId: str = Field(
        ..., description="ID of the folder that contains this document (mandatory)"
    )
    File: str = Field(..., description="Raw file content (mandatory)")
    Description: Optional[str] = Field(
        None, description="Human-readable description of the document"
    )
    Keywords: Optional[str] = Field(None, description="Comma-delimited list of search keywords")
    Name: Optional[str] = Field(None, description="Display name of the document")
    ContentType: Optional[str] = Field(None, description="MIME type indicating the document format")
    IsPublic: bool = Field(
        default=False, description="When True, the document is publicly accessible"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "FolderId": self.FolderId,
            "Body": self.File,
            "Description": self.Description,
            "Keywords": self.Keywords,
        }


class Attachment(SalesforceRecord):

    File: str = Field(..., description="Raw file content (mandatory)")
    Parent: str = Field(..., description="ID of the parent record (mandatory)")
    Description: Optional[str] = Field(
        None, description="Human-readable description of the attachment"
    )
    IsPrivate: bool = Field(
        default=False, description="Controls visibility; True restricts access to owner only"
    )
    Name: Optional[str] = Field(None, description="Display name of the file")
    ContentType: Optional[str] = Field(None, description="MIME type indicating the file format")

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Body": self.File,
            "ParentId": self.Parent,
            "Description": self.Description,
            "IsPrivate": self.IsPrivate,
        }


class Email(SalesforceRecord):

    to_address: str = Field(..., description="Primary recipient email address")
    cc_address: Optional[str] = Field(None, description="Carbon copy recipient address")
    bcc_address: Optional[str] = Field(None, description="Blind carbon copy recipient address")
    subject: str = Field(..., description="Subject line of the email")
    text_body: str = Field(default="", description="Plain-text version of the email body")
    html_body: Optional[str] = Field(None, description="HTML-formatted version of the email body")
    sender_type: str = Field(
        default="CurrentUser", description="Indicates who is listed as the sender"
    )
    related_to_id: Optional[str] = Field(
        None, description="ID of a Salesforce record this email is linked to"
    )

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "ToAddress": self.to_address,
            "CcAddress": self.cc_address,
            "BccAddress": self.bcc_address,
            "Subject": self.subject,
            "TextBody": self.text_body,
            "HtmlBody": self.html_body,
        }


class Folder(SalesforceRecord):

    Name: str = Field(..., description="Display name of the folder (mandatory)")
    Type: Optional[str] = Field(
        None, description="Category of content stored (e.g., Document, Email, Report)"
    )
    AccessType: Optional[str] = Field(
        "Public", description="Visibility setting (e.g., Public, Hidden, Shared)"
    )
    DeveloperName: Optional[str] = Field(None, description="Internal API name for the folder")

    def to_display_dict(self) -> dict:
        return {
            "Id": self.id,
            "Name": self.Name,
            "Type": self.Type,
            "AccessType": self.AccessType,
        }


class User(SalesforceRecord):

    name: str = Field(..., description="Full name of the user")
    email: str = Field(..., description="Email address associated with the user account")
    username: Optional[str] = Field(None, description="Salesforce login username")

    profile_id: Optional[str] = Field(None, description="ID of the user's assigned profile")
    role_id: Optional[str] = Field(None, description="ID of the user's assigned role")

    is_active: bool = Field(default=True, description="Indicates the user account is enabled")

    @model_validator(mode="before")
    @classmethod
    def convert_status_to_is_active(cls, data: dict) -> dict:
        if isinstance(data, dict) and "status" in data:
            status = data.pop("status")
            if "is_active" not in data:
                data["is_active"] = (
                    status.lower() == "active" if isinstance(status, str) else bool(status)
                )
        return data

    manager_id: Optional[str] = Field(None, description="ID of the user's direct manager")

    first_name: Optional[str] = Field(None, description="Given name")
    last_name: Optional[str] = Field(None, description="Family name")
    title: Optional[str] = Field(None, description="Job title")
    department: Optional[str] = Field(None, description="Organizational department")
    phone: Optional[str] = Field(None, description="Contact phone number")
    notes: Optional[str] = Field(
        None, description="Internal notes or HR-related guidance for this user"
    )

    def to_display_dict(self) -> dict:
        d = {
            "Id": self.id,
            "Name": self.name,
            "Email": self.email,
            "Username": self.username,
            "IsActive": self.is_active,
            "FirstName": self.first_name,
            "LastName": self.last_name,
            "Title": self.title,
            "Department": self.department,
            "Phone": self.phone,
            "ManagerId": self.manager_id,
            "Notes": self.notes,
        }
        return {k: v for k, v in d.items() if v is not None}


class State(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    accounts: list[Account] = Field(default_factory=list)
    contacts: list[Contact] = Field(default_factory=list)
    leads: list[Lead] = Field(default_factory=list)
    opportunities: list[Opportunity] = Field(default_factory=list)
    campaigns: list[Campaign] = Field(default_factory=list)
    campaign_members: list[CampaignMember] = Field(default_factory=list)
    cases: list[Case] = Field(default_factory=list)
    case_comments: list[CaseComment] = Field(default_factory=list)
    tasks: list[Task] = Field(default_factory=list)
    events: list[Event] = Field(default_factory=list)
    notes: list[Note] = Field(default_factory=list)
    attachments: list[Attachment] = Field(default_factory=list)
    documents: list[Document] = Field(default_factory=list)
    folders: list[Folder] = Field(default_factory=list)
    emails: list[Email] = Field(default_factory=list)
    users: list[User] = Field(default_factory=list)

    def get_by_id(self, collection: str, record_id: str) -> Optional[SalesforceRecord]:
        records = getattr(self, collection, [])
        for record in records:
            if record.id == record_id:
                return record
        return None

    def update_record(
        self, collection: str, record_id: str, updates: dict, current_time: Optional[datetime] = None
    ) -> Optional[SalesforceRecord]:
        records = getattr(self, collection, [])
        for i, record in enumerate(records):
            if record.id == record_id:
                updated_data = record.model_dump()
                updated_data.update(updates)
                if current_time is not None:
                    updated_data["last_modified_date"] = current_time
                model_class = type(record)
                records[i] = model_class(**updated_data)
                return records[i]
        return None

    def get_lead_by_id(self, record_id: str) -> Optional[Lead]:
        for lead in self.leads:
            if lead.id == record_id:
                return lead
        return None

    def get_campaign_by_id(self, record_id: str) -> Optional[Campaign]:
        for campaign in self.campaigns:
            if campaign.id == record_id:
                return campaign
        return None
