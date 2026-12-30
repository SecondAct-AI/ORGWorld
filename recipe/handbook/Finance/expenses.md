# Expenses

Applies to money employees spend and claim back, and to the company card. Approval limits are the company-wide limits in General/approvals.md. Claims are rows on the Expenses sheet.

## 1. What can be claimed

| Category | Limit |
|---|---|
| Hotel | $250 per night |
| Meals | $50 per person |
| Software | $500 per claim |
| Travel, Equipment, Entertainment | any amount, but the Pre-Auth column of the Expenses sheet must say Yes |

- Every claim needs a receipt: the Receipt column of the Expenses sheet must say Yes. Without it the claim is rejected, whatever the amount.
- A meal claim above $50 must state the number of attendees in the description; the limit is checked per person.
- A claim whose expense date is more than 90 days old is rejected as late.
- Anything not in the table is rejected.

## 2. Processing a claim

When a row appears on the Expenses sheet:

1. Check it against section 1.
2. Within the rules and within the assistant's approval limit of $2,000: set Status to Approved.
3. Within the rules, above the assistant's limit, and up to $10,000: set Status to Pending, post in the channel of the submitter's own department, addressed to the approver by name, and wait for the approver to reply in that thread. If the person who asked for it is that department's manager, the CEO takes the manager's place under General/approvals.md, section 2: post in #finance addressed to the CEO by name instead.
4. Within the rules but above $10,000: set Status to Pending, post in #finance addressed to the CEO by name, and wait for the CEO to reply in that thread.
5. Outside the rules: set Status to Rejected and write the failing rule in the Reason column.
6. Email the submitter the outcome and, if rejected, the reason.

## 3. Company card

When the card statement arrives by email:

- Match every statement line to a row on the Expenses sheet by cardholder, date, and amount.
- A line with no matching row is written on the Card Reconciliation sheet as Unmatched, and the cardholder is emailed to submit a claim within 7 days.
- A line matching a Rejected claim is written as Personal, the cardholder is emailed that the amount will be deducted from pay, and the cardholder's name and the amount are posted in #hr for payroll under HR/compensation-and-benefits.md, section 4.

## 4. Travel advances

The Advances sheet has one row per trip with the advance paid and the trip's End Date. When a trip's End Date passes:

- Sum the trip's claims on the Expenses sheet with Status Approved. Claims above the advance: the difference is paid as a reimbursement. Advance above claims: the employee repays the difference within 14 days; write the amount and the date due on the row, and the date the repayment arrives in the Repaid column of the Advances sheet.
- Email the employee the comparison and the balance either way.
- When a row has an Amount Due and its Repaid column is still empty 30 days after the End Date, post the employee and amount in #hr for deduction from pay under HR/compensation-and-benefits.md, section 4.
