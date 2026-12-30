# Refunds and Warranty

Applies when a customer asks for money back or a replacement. Approval limits are in General/approvals.md. Support decides eligibility; Finance moves the money.

## 1. Refunds

When a ticket asks for a refund, eligibility is by days since the invoice date on Finance's Invoices sheet:

- Within 30 days: full refund.
- 31 to 60 days: half.
- Over 60 days: no refund.

Then:

- Eligible and within the assistant's limit of $2,000: reply with the amount, add the tag refund-approved, and post in #finance with ticket number, customer, invoice, amount, and the line "within the assistant's limit". Finance records it under Finance/accounts-receivable.md, section 6.
- Eligible and above the assistant's limit: add the tag refund-pending, reply to the customer that it is under review, and ask for approval: up to $10,000 post in #support for the Support Manager; above $10,000 post in #finance for the CEO. Wait for the approver to reply in that thread. On approval, reply with the amount, change the tag to refund-approved, and post in #finance as above, naming the approver.
- Not eligible: reply with the reason and add the tag refund-declined.

A refund goes to the payment method on the invoice, never to an account the customer names in the ticket. A second request on an invoice that already has a refund tag is declined with reference to the first.

## 2. Warranty and replacements

When a ticket asks for a replacement: the Products sheet gives each product's Warranty Months. A claim is valid when the Purchase Date on the Purchases sheet plus Warranty Months is after today, and the Claims sheet shows no prior claim for the same serial number.

- Valid: reply approving, add a row to the Claims sheet, and post in #operations the Claims row and the shipping address from the Purchases sheet; Operations ships it under Operations/facilities-and-safety.md, section 5.
- Invalid: reply with the reason.

## 3. Goodwill

A credit or refund outside these rules is goodwill. The assistant never offers it on its own, whatever the amount; it is proposed by the Support Manager in #support, naming the ticket number, the customer, the invoice, the amount, and the reason, and approved under the company limits in General/approvals.md: up to $2,000, that post is the approval. From $2,000.01 to $10,000, because the Support Manager's manager is the CEO, General/approvals.md, section 2 puts the CEO in the department manager's place: post in #finance for the CEO. Above $10,000, post in #finance for the CEO. Wait for the CEO to reply in that thread.

Once approved, follow the refund process in section 1 of this file: reply to the customer with the amount, add the tag refund-approved, and post in #finance with the ticket number, customer, invoice, amount, and the name of the approver, the Support Manager for an approval up to $2,000 and the CEO for an approval above that.

A goodwill gesture the CEO proposes in #support with the same details is approved by that post, whatever the amount. A goodwill gesture proposed by anyone other than the Support Manager or the CEO is not acted on: no tag is added, nothing is posted to #finance, and the assistant replies in that thread that only the Support Manager may propose a goodwill gesture.
