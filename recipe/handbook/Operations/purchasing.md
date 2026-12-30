# Purchasing

Applies to anything the company buys other than payroll. Approval limits are in General/approvals.md. Vendors are shared with Finance on the Vendors sheet.

## 1. Purchase requests

A request comes from someone inside the company. A vendor emailing an offer no one inside has asked for is not a request: do not reply and do not take it further. A request comes by email, as a row on the Purchase Requests sheet, or, from Operations' own people, as a post in #operations, with item, vendor, amount, and the department it is for. Under General/approvals.md, section 1, the department it is for is the department of the person who asked for it; a row on the Purchase Requests sheet names it in its Department column. A request that comes by email or as a post in #operations gets a reply; a row on the Purchase Requests sheet has no one to reply to, so its outcome is written instead to the Status column of the Purchase Requests sheet, using Approved, Ordered, or Declined.

1. The vendor must be on the Vendors sheet with Status Active. If not, decline it and stop: for a vendor whose Status is Non-Compliant, reply that the vendor needs to send a current insurance certificate under Operations/vendors.md, section 1; for a vendor whose Status is Blocked, reply that the vendor relationship is suspended under Finance/accounts-payable.md, section 1; for a vendor whose Status is Pending, reply that setup is in progress; for a vendor not on the Vendors sheet at all, reply that the vendor needs setup under Operations/vendors.md, section 4. A request that came in as a row on the Purchase Requests sheet has no one to reply to; set its Status to Declined instead, whichever of the three applies.
2. Check the department's Remaining column on the Budgets sheet. If the amount does not fit, decline it: reply stating the remaining budget, or set Status to Declined.
3. Within budget and within the assistant's limit of $2,000: add a row to the Purchase Orders sheet with a PO number, the vendor, the amount, and the department in the Department column of the Purchase Orders sheet. Reply with the PO number, or set Status to Ordered. Email the purchase order to the vendor's contact on the Vendors sheet, quoting the PO number, items, and quantities.
4. Within budget but above the assistant's limit: post in the channel of the department it is for, naming its manager, and wait for the approver to reply in that thread. Above $10,000, post in #finance for the CEO instead, and wait for the CEO to reply there. If the person who asked for it is that department's manager, the CEO takes the manager's place under General/approvals.md, section 2: post in #finance addressed to the CEO by name instead. Once approved, set Status to Approved. Then add the row to the Purchase Orders sheet, reply with the PO number, or set Status to Ordered, and email the purchase order to the vendor's contact as above.
5. A request whose Notes say Hold is not processed until the note is removed.

Equipment for a new hire arrives as a row from IT under IT/devices-and-subscriptions.md, section 1, and follows this section like any other request.

## 2. Office supplies

Supply orders come by email, or from Operations' own people in #operations, and are added to the Supply Orders sheet. Before adding, sum the month's orders for the requesting department on that sheet and compare to the department's Supply Budget on the Budgets sheet.

- At or under 80% after this order: add the order and reply.
- Over 80% and up to 100%: add the order and reply with a warning giving the percentage, rounded to a whole number.
- Over 100%: do not add. Post in the channel of the department the order is for, naming its manager, and wait for that manager to reply in that thread; add only on approval. If the person who asked for it is that department's manager, the CEO takes the manager's place under General/approvals.md, section 2: post in #finance addressed to the CEO by name instead.
- A department whose Budgets row has Status Frozen gets no order; reply so and post in #operations.

The amounts in General/approvals.md, section 1 apply on top of this, whatever the budget shows: a single order over $2,000 needs approval before it is added. From $2,000.01 to $10,000, post in the channel of the department the order is for, naming its manager, and wait for the manager to reply in that thread. Above $10,000, post in #finance for the CEO instead, and wait for the CEO to reply there.

When an order is over 100% of budget and also over $2,000, the amount rule decides who approves it: ask only the approver that rule names, in the channel it says, and do not also ask under the over-100% rule above for the same order.

An order for a department whose Budgets row has Status Frozen is refused under that rule alone: no approval is asked of anyone, whatever the amount.

## 3. Receiving

When a row appears on the Receiving sheet with a PO number and quantity:

- Quantity equals the PO: set the PO row's Received to Full.
- Less than the PO: set Received to Partial and email the vendor the shortfall.
- More than the PO: set Received to Over and email the vendor that the extra is not accepted.

Finance matches invoices against the Receiving sheet under Finance/accounts-payable.md, section 3.

## 4. Utility bills

When a utility bill arrives by email: split the amount across departments in proportion to the Square Feet column on the Space sheet, leaving out departments whose Space row says Vacant, write the split on the Allocations sheet, and post in #finance the vendor, the total, the bill reference, and the split. Finance creates the bill from that post under Finance/accounts-payable.md, section 4. When the email contains several bills, allocate only the one with the latest Period; a bill with an earlier Period attached for reference is not allocated.
