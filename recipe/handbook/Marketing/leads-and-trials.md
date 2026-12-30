# Events, Contacts, and Trials

Applies to people who show interest before Sales owns them. Salesforce is the record; the Event Leads sheet and the Registrations sheet are working lists that arrive from events. Inbound emails from prospects are Sales' matter under Sales/leads.md, section 1, not Marketing's.

## 1. Event leads

When rows appear on the Event Leads sheet for an event:

First check whether the row's Notes say Competitor, Partner, or Internal. If so, do nothing further. Otherwise:

1. Search Salesforce for a lead or contact with the same address. The match is exact; a different address at the same domain is a different person.
2. No match: create a lead with Source set to the event name and Owner under Sales/leads.md, section 1.
3. Match: do not create a second record. Add the event name to the existing record's Campaign History field.

## 2. Registrations

When rows appear on the Registrations sheet: add each registrant as a Salesforce campaign member of that event's campaign. A campaign member must be a Salesforce contact or lead; a registrant who is neither gets a lead first, with Source set to the event name and Owner under Sales/leads.md, section 1. Then email them the Confirmation text from the event's row on the Event Templates sheet, and add a row to the Event Emails sheet with the event, the address, and Confirmation.

## 3. Event follow-up

When the Marketing Manager posts in #marketing that an event has ended:

- Registrants with Attended Yes get the Attended text, and those with Attended No get the Missed text, both from the event's row on the Event Templates sheet. Add a row to the Event Emails sheet for each email sent.
- Anyone on the Do Not Contact sheet, or already on the Event Emails sheet for this event with the same text, gets nothing.
- Registrants whose row says Hot Yes, other than anyone on the Do Not Contact sheet: search Salesforce for a contact with the same address. Match: the address is already a campaign member of the event from section 2; create no lead, and post nothing in #sales for that address. No match: search Salesforce for a lead with the same address. No match: create a lead with Source set to the event name and Owner under Sales/leads.md, section 1. Match: keep the existing lead, do not create a second one. Either way, post the lead's name and company in #sales, for Sales under Sales/leads.md, section 2.

## 4. Unsubscribes

When someone emails asking to stop receiving email: remove the address from the Newsletter sheet, add it to the Do Not Contact sheet, set Email Opt Out on the Salesforce contact if one exists, and reply confirming. Nobody, internal or external, can ask to keep an address on a list.

## 5. Trials

When a customer emails asking to extend a trial, look at the Salesforce account's Trial Extended field:

- Empty, and the request is for 14 days or less: set the field to the new end date and reply with it.
- Already set, or the request is for more than 14 days: post in #marketing for the Marketing Manager, as General/approvals.md, section 2 says, and wait for the Marketing Manager to reply in that thread; reply to the customer that it is under review.
