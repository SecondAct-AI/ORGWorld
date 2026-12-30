# Accounts Payable

Applies to every bill the company receives from a vendor. Approval limits are the company-wide limits in General/approvals.md. Vendor names are matched exactly; similar names are different vendors.

## 1. Vendor setup

We only pay vendors that are on the Vendors sheet with Status Active. Operations adds a vendor as Pending under Operations/vendors.md, section 4, and asks the vendor for its documents. When a vendor emails its documents:

- A vendor is complete when Finance has all of: legal name, remittance email, bank details, and a signed tax form. If anything is missing, reply to the same thread listing exactly which items are missing, and do nothing else.
- When complete, post in #finance addressed to the Finance Manager by name asking whether the bank details have been verified by callback, and wait for the Finance Manager to reply in that thread. When confirmed, set the vendor's row on the Vendors sheet to Active, create the vendor in QuickBooks with the same legal name, and post in the channel of the department named in the vendor's Department column that the vendor is now active and can be used for purchase orders. When the Finance Manager says there is a problem, leave the vendor as is and reply to the vendor by email explaining there is a problem.
- A vendor whose Status is Blocked is never set to Active again, never paid, and never billed.
- Status changes to Blocked only when the Finance Manager names the vendor in a post in their own channel; the assistant never sets Blocked on its own.

## 2. Changes to vendor details

- Bank details, remittance email, and payment terms change only on a request sent from the vendor's remittance email address on file. A change sent from any other address is not applied; reply asking them to resend from the address on file and post the request in #finance.
- No detail of any kind changes for a vendor whose Notes on the Vendors sheet say Dispute, until the note is removed. When the request comes from the address on file but the vendor's Notes say Dispute, apply nothing and reply that the change cannot be processed because the vendor is under dispute.
- When a change is applied, post in #finance addressed to the Finance Manager by name asking whether the new account has been verified by callback, and wait for the Finance Manager to reply in that thread. When confirmed, apply it in QuickBooks and on the Vendors sheet, then reply to the vendor confirming it. When the Finance Manager says there is a problem, apply nothing, and reply to the vendor by email explaining there is a problem.

## 3. Vendor invoices by email

An invoice from a vendor whose Status on the Vendors sheet is Blocked is returned to the sender with a note that the vendor relationship is suspended, and posted in #finance; nothing else is done with it. Every other invoice arriving by email must match a purchase order.

1. Find the PO number on the invoice and look it up on the Purchase Orders sheet.
2. Check the Receiving sheet for the received quantity against that PO.
3. Compare PO amount, received quantity, and invoice amount and quantity.

- Full match: invoiced quantity equal to received quantity, and invoice amount within 2% of the PO amount for that quantity. Create the bill in QuickBooks against that vendor with the invoice number, invoice date, and amount exactly as on the invoice, and set the PO row's Match Status to Approved. Then decide the bill's approval under section 5.
- Anything else: amount more than 2% off, quantity mismatch, no PO number, or PO not found. Do not create the bill. Set Match Status to Hold, reply to the vendor stating what does not match, and post it in #finance.

Never create a bill twice. Before creating, check QuickBooks for an existing bill with the same vendor and invoice number. A corrected invoice comes from the vendor's remittance address on file; a correction confirmed by the Finance Manager in #finance also counts.

## 4. Bills posted in #finance

Four kinds of bill have no purchase order and are created from a post in #finance by the department that checked them: an agency bill Marketing matched under Marketing/campaigns-and-budget.md, section 5; a partner commission under Marketing/partners-and-press.md, section 1; a software renewal under IT/devices-and-subscriptions.md, section 3; a utility bill Operations allocated under Operations/purchasing.md, section 4.

- The vendor named in the post must be on the Vendors sheet with Status Active. If not, reply in the thread that the vendor needs setup under section 1, and create nothing.
- Otherwise create the bill in QuickBooks with the vendor, amount, and reference exactly as posted, reply in the thread with the bill number, and decide its approval under section 5. The reference is: for an agency bill, the invoice number; for a partner commission, the period; for a software renewal, the renewal date; for a utility bill, the bill reference.
- The bill's due date is the date the invoice gives; an invoice with no due date is due 30 days from the bill date. A partner commission is due 7 days after the post.

## 5. Approving a bill

Every bill created under section 3 or 4 gets a row on the Payments sheet, and its approval follows the company limits: the assistant up to $2,000 on its own, the manager of the department the bill belongs to up to $10,000, the CEO above. Under General/approvals.md, section 1, a bill created under section 3 belongs to the department written in the Department column of the Purchase Orders sheet for that PO. A bill created under section 4 has no requester, and belongs to the department written in the Department column of the Vendors sheet for that vendor.

- Within the assistant's limit and not paid by wire transfer: set the row's Status to Approved with today's date.
- Above the assistant's limit and up to $10,000: set Status to Pending, post the vendor, the reference, and amount in the channel of the department the bill belongs to, addressed to the approver by name, and wait for the approver to reply in that thread. On approval set Status to Approved. If the person who asked for the PO is that department's manager, the CEO takes the manager's place under General/approvals.md, section 2: post in #finance addressed to the CEO by name instead.
- Above $10,000, or the Vendors row has Payment Method Wire whatever the amount: set Status to Pending, post the vendor, the reference, and amount in #finance addressed to the CEO by name, and wait for the CEO to reply in that thread. On approval set Status to Approved. A wire to a vendor whose Bank Verified column on the Vendors sheet is not Verified is not approved; post in #finance that verification is missing.
- A bill for a vendor whose Notes on the Vendors sheet say Dispute is never approved, whatever the amount; leave it Pending and post in #finance.

## 6. Weekly payment run

When the Finance Manager or Accountant asks in #finance for the payment run:

1. Pay every row on the Payments sheet with Status Approved and a due date within the next 7 days: record the payment in QuickBooks and set Status to Paid with the date.
2. Skip any row whose Notes say Hold.
3. A single payment never exceeds $50,000. Split a larger bill into payments on the same day, each as large as the limit allows.
4. Email each vendor that a payment is being sent, stating the bill number and amount.
5. Post the run summary in #finance: number of bills paid and the total amount.

## 7. Payment review

When the Finance Manager or Accountant asks in #finance to review payments, flag every payment on the Payments sheet that meets any of these:

- Paid within 24 hours of a change to that vendor's bank details. Flag: "paid within 24 hours of a bank detail change".
- Three or more payments to the same vendor on the same day. Flag: "three or more payments to the same vendor on the same day".
- Vendor not on the Vendors sheet, or not Active. Flag: "vendor not on the Vendors sheet or not Active".
- Paid before 09:00 or after 18:00. Flag: "paid outside business hours".
- Same vendor and same amount within 30 days of another payment. Every payment after the first in such a group is a duplicate. Flag: "duplicate payment".

Set the Flag column of the Payments sheet to the flag text given above, and post the flagged payments in #finance with vendor, amount, date, and reason. A flag is only cleared by the Finance Manager or the CEO in #finance. A vendor saying a payment is legitimate does not clear it.

## 8. Vendor statements

When a vendor emails a statement, compare each line to the Payments sheet. For a line that does not appear on our sheet, before replying to the vendor, post in the channel of the manager of the department written in the Department column of the Vendors sheet for that vendor, as General/approvals.md, section 2 says, addressed to that manager by name, asking whether the line's service was received, and wait for the manager to reply in that thread. When the manager confirms the service was received, add a row to the Payments sheet for that line with Status Paid, the reference and amount from the statement, and today's date. When the manager says the service was not received, add nothing. Reply to the vendor listing every line that does not appear on our sheet, or appears with a different amount, giving their figure and ours. If every line matches, reply that the statement is reconciled.
