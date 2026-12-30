# Tickets

Applies to every Zendesk ticket from arrival to close. Customer tiers are on the Customers sheet, shared with Finance; Zendesk organizations carry the same Tier field.

## 1. Triage

When a ticket arrives:

1. Category: the first row on the Keyword Rules sheet whose keyword appears in the subject or body gives the category tag.
2. Priority: Urgent when the ticket mentions data loss or a security problem, or says the customer cannot use the product at all; High when the organization's Tier is Key or the category is Billing; Normal otherwise.
3. Assign to the group on the Routing sheet for the category.
4. Send the first reply from the Acknowledgement template, stating the ticket number and the response target for its priority: Urgent 1 hour, High 4 hours, Normal 24 hours.
5. On the Salesforce account, add 1 to Open Tickets and set Last Ticket Date to today.

A ticket whose requester address is on the Blocked sheet skips all of the above: add only the tag blocked, and do not reply, assign, or touch the Salesforce account. This ticket also skips every other rule in the Support handbooks, the rest of this file included, including the churn-risk count in Support/customers.md, section 3.

## 2. Service levels

Response targets count clock hours from when the ticket was created, whatever the time of day. A ticket whose first reply came after its target is breached, even after it has been answered.

When the Support Manager asks in #support for the SLA check: every open ticket past its response target with no reply gets the tag sla-breach, and every open ticket that will pass it within 1 hour gets sla-warning. Post the breached tickets in #support with number, organization, priority, and hours past target.

## 3. Escalation

A ticket is escalated when it is Urgent, or from a Key tier organization, or its requester writes that they will cancel: add the tag escalated and post in #support for the Support Manager with the ticket number, organization, and reason. A ticket already tagged escalated is not posted again. Nothing about a ticket is posted in #general.

## 4. Feature requests

A ticket asking for something the product does not do: add the tag feature-request, add a row to the Feature Requests sheet with organization, request, and ticket number, and reply that it is recorded.

## 5. Bugs

A ticket describing something broken: add the tag bug, create an Asana task in the Bugs project with the ticket number and the steps from the ticket, and reply that it is being investigated. If an open task in the Bugs project already names the same problem, add the ticket number as a comment on it instead of creating a second task. The assistant does not assign Bugs tasks.

## 6. Ticket data check

When the Support Manager asks in #support for the data check:

- Two open tickets from the same requester address with the same subject are duplicates: tag the newer one duplicate, merge it into the older, and comment on the older. Same name with a different address is not a duplicate.
- A ticket with no organization is completed from the Salesforce contact with exactly the requester's address and tagged data-fixed. No match: tag data-missing.
- Post the counts in #support.

## 7. Billing tickets

A ticket saying an invoice or a charge is wrong: add the tag billing and read the ticket for which of three reasons it is: Pricing error, Duplicate invoice, or Service not received. When the ticket gives no invoice number, reply to the customer asking for it, and do not post in #finance until it is given. Once the invoice number is in hand, post the ticket number, the invoice number, the reason, and the amount the customer claims in #finance for Finance under Finance/accounts-receivable.md, section 5; when the ticket does not give an amount, post "no amount given" instead, and reply to the customer that the billing team has it. A ticket asking for a refund is not a billing ticket; it follows Support/refunds-and-warranty.md, section 1.
