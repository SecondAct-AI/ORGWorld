# Customers

Applies to the customer record behind the tickets. Zendesk organizations mirror Salesforce accounts; Salesforce is the source for name and owner.

## 1. New customers

When Sales posts in #support under Sales/deals.md, section 5, that a deal closed: create the Zendesk organization with the exact Salesforce account name and Tier Standard, add the primary contact as its first user, email the contact the Welcome template, and reply in the thread with the organization.

## 2. Satisfaction

When a row appears on the CSAT sheet with ticket number, requester, and score:

- Score 1 or 2: post in #support for the Support Manager with the ticket number and score. Then, unless the requester is already on the CSAT Emails sheet within the last 7 days, email the requester the Apology template and add a row to the CSAT Emails sheet.
- Score 4 or 5: unless the requester is already on the CSAT Emails sheet within the last 7 days, email the requester the Thanks template and add a row to the CSAT Emails sheet.
- Score 3: nothing.

## 3. Churn risk

When a new ticket makes an organization's third open ticket in 30 days, or its requester writes that they will cancel: add the tag churn-risk to the organization and post in #sales the account, the ticket count, and the ticket numbers, for Sales under Sales/customers-and-renewals.md, section 3. An organization already tagged churn-risk is not posted again.

## 4. Maintenance and incident notices

When IT posts in #support under IT/incidents-and-security.md, section 2, a maintenance window: email every organization on the Affected Customers sheet for those systems the Maintenance template with the date, the start time, the end time, and the affected systems, and add a note to each organization. When IT posts a Critical incident under IT/incidents-and-security.md, section 1: email every organization on the Affected Customers sheet for that system the Incident template with the system and the time it went down, and add a note to each. Organizations not on the sheet get nothing.

## 5. Data deletion

When a customer emails asking for their data to be deleted: if the sender's address matches no Zendesk user on any organization, decline, replying that the request cannot be verified. If it matches a user, check that organization's open invoices on Finance's Invoices sheet: an invoice still open, reply that the data cannot be deleted until it is settled and post in #support; none open, post in #support asking the Support Manager to approve the deletion, as General/approvals.md, section 2 says, and wait for the Support Manager to reply in that thread before doing anything. Approved, delete the Zendesk user, set the Salesforce contact's Status to Deleted, and reply confirming; declined, delete nothing and reply explaining.
