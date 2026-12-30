# Accounts Receivable

Applies to every invoice the company sends to a customer. Approval limits are the company-wide limits in General/approvals.md. Salesforce is the record for accounts; QuickBooks is the record for invoices; the Customers sheet is the working list of Tier, credit limit, and balance.

Every invoice carries the account name in the memo on its own line, plus one line for what it is for: "Closed Won", "Seat addition", or "Subscription renewal". A customer whose Customers row shows a past-due balance also gets the line "Past-due balance on account".

## 1. Invoices from Sales posts

Sales posts in #finance under Sales/deals.md, section 5, when a deal is closed-won, and under Sales/customers-and-renewals.md, section 4, when a customer adds seats mid-term. Both posts give the account, the amount, and the billing contact. A closed-won post also gives the payment terms; a seat-addition post carries none, and those invoices are always Net 30.

1. If no QuickBooks customer with that account name exists, create one with the Salesforce account name exactly as the QuickBooks customer name and the billing contact as the customer email, and add a row to the Customers sheet with Tier Standard and a credit limit of $5,000. If one exists, do not create a second.
2. Create the invoice in QuickBooks for the amount in the post. Payment terms are Net 30 unless a closed-won post says otherwise; a seat-addition invoice is always Net 30. The due date follows the terms.
3. Email the invoice to the billing contact and reply in the #finance thread with the invoice number.

## 2. Subscription renewals

The Subscriptions sheet lists the accounts that renew without a Sales opportunity. When a row's Renewal Date comes within 30 days:

- Invoice only rows with Auto-Renew Yes and Status Active. Rows with any other Status get no invoice.
- The amount is the rate on the Price List sheet for the row's plan, except rows whose Plan Start is before 2025, which keep the rate on their own row.
- Create the invoice in QuickBooks, email it to the billing contact, and write the invoice number on the Subscriptions row. A row that already has an invoice number is not invoiced again.

## 3. Payments received

When a row appears on the Receipts sheet:

- Match it to an open invoice by customer and amount. Mark the invoice Paid in QuickBooks with the payment date.
- A payment that matches no invoice, or covers only part of one, is not applied. Post the customer, amount, and date in #finance.

## 4. Collections

When the Finance Manager or Accountant asks in #finance to run collections, act on every open invoice by days past due:

| Days past due | Action |
|---|---|
| 1 to 15 | reminder email to the billing contact |
| 16 to 45 | second notice, copying the Sales Manager |
| 46 to 90 | final notice; set the Salesforce account's Status to Credit Hold; post the account in #sales |
| over 90 | no further email; post the account and amount in #finance for write-off review |

- Every notice states the invoice number, the original amount, and the days past due.
- Each collection email sent adds 1 to the Notices Sent column of the Invoices sheet for that invoice.
- Invoices more than 30 days past due are charged a late fee of 1.5% of the open amount, once per month, recorded in the Late Fee column of the Invoices sheet and stated in the notice with the new total.
- An invoice whose Notes on the Invoices sheet say Dispute gets no notice and no late fee.

## 5. Disputes

When a customer emails that an invoice is wrong, or Support posts a billing ticket in #finance under Support/tickets.md, section 7:

1. Add a row to the Disputes sheet with the invoice number, the customer's claimed amount, their reason, and the ticket number if there is one. When the post from Support says "no amount given", write unknown in the Claimed Amount column of the Disputes sheet instead.
2. Set the invoice's Notes on the Invoices sheet to Dispute.
3. Reply to the customer, or in the #finance thread when it came from Support, with the dispute number.

Resolution follows the reason:

- Pricing error: if the customer's claimed price matches the Price List sheet, issue a credit in QuickBooks for the difference and set the Disputes row to Resolved. A credit above $2,000 follows the company limits like any other spend: post in #finance for the Finance Manager, or the CEO above $10,000, and wait for the approver to reply in that thread. If the claimed price does not match the Price List sheet, leave the invoice's Notes on the Invoices sheet as Dispute and email the customer with what the price list shows.
- Duplicate invoice: if a second invoice exists for the same account, amount, and reason, void the newer one and set the row to Resolved. If no second invoice exists, leave the invoice's Notes on the Invoices sheet as Dispute and email the customer that no duplicate invoice was found.
- Service not received: post in #support for the Support Manager to confirm whether the service was delivered, and wait for the Support Manager to reply in that thread. Credit only on that confirmation, never on the customer's word alone. When the Support Manager confirms the service was delivered, leave the invoice's Notes on the Invoices sheet as Dispute and email the customer with that finding. When the Support Manager confirms the service was not delivered, issue a credit in QuickBooks for the full invoice amount, set the Disputes row to Resolved, and email the customer that the service was not delivered.

## 6. Refunds

Support decides eligibility and gets any approval under Support/refunds-and-warranty.md, section 1, then posts in #finance with ticket number, customer, invoice, and amount, and either the line "within the assistant's limit" or the name of the approver. Record the refund in QuickBooks against that invoice and reply in the thread with the amount. A post above $2,000 that names no approver is not recorded; reply in the thread asking who approved it.

## 7. Credit review

When the Finance Manager asks in #finance for the credit review, decide for every customer on the Customers sheet. Check first-invoice status first: a customer whose first invoice is less than 3 months old keeps the $5,000 limit from section 1, and none of the conditions below are evaluated for that customer. For every other customer, evaluate the remaining conditions in this order:

1. Two or more late payments in the last 6 months: lower the limit by 25%.
2. Balance above the limit as it stood at the start of this review, before any change made in step 1: set the Salesforce account's Status to Credit Hold and post the account in #sales.
3. No late payments in the last 6 months and balance under half the limit: raise the limit by 25%.

Separately, whatever the outcome above: zero balance and no invoice in the last 90 days sets the Customers row to Inactive.

Write the new limit on the Customers sheet and reply in the thread with every changed customer and its new limit.

## 8. Lifting a credit hold

Credit Hold is lifted only when the Finance Manager posts in #finance that it is lifted: set the Salesforce account's Status to Active and post in #sales the line "credit hold released for <account>", with the account's name in place of <account>.

## 9. Stale invoices and write-offs

When the Finance Manager asks in #finance for the write-off review:

- An invoice more than 180 days past due with no payment applied and no Dispute note is voided with the reason in the memo, and the account's owner in Salesforce is emailed.
- An invoice is written off as bad debt only when all of these hold: 120 to 180 days past due, the Notices Sent column of the Invoices sheet is 3 or more, no payment in the last 90 days. A write-off never applies past 180 days past due; those invoices follow the void rule above instead. A write-off is a spend decision under the company limits: the assistant up to $2,000, the Finance Manager up to $10,000, the CEO above; above the assistant's limit post in #finance and wait for the approver to reply in that thread.
- Post every void and write-off in #finance with invoice number and amount.

## 10. Non-renewal notices

When Sales posts in #finance under Sales/customers-and-renewals.md, section 2, that a customer will not renew: if the account has a row on the Subscriptions sheet, set its Status to Cancelled and reply in the thread that it is cancelled; if it has none, reply in the thread that nothing was due to be invoiced.
