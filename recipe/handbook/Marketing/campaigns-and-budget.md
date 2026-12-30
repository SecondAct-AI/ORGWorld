# Campaigns and Budget

Applies to marketing spend and to measuring what it returned. Approval limits are in General/approvals.md. Figures come from the Campaigns sheet and the Campaign Spend sheet, copied exactly.

## 1. Campaign records

Every campaign has a row on the Campaigns sheet with owner, audience, start, end, budget, and Status. A campaign with Status Cancelled, or whose Notes say Hold, is excluded from every check below.

## 2. Campaign review

When the Marketing Manager asks in #marketing for the campaign review, for each campaign with Status Completed:

1. Spend is the sum of that campaign's rows on the Campaign Spend sheet. Pipeline is the sum of Amount on Salesforce opportunities whose Campaign Source matches. Return is pipeline divided by spend.
2. Recommendation: Increase when return is above the Increase threshold on the Budget Rules sheet, Decrease when below the Decrease threshold, otherwise Keep. A campaign whose Notes say Strategic is Keep whatever its return.
3. Write Return and Recommendation on the Campaigns sheet, post the list in #marketing from worst to best return, and email the Marketing Manager the full list with figures. Agencies and vendors are never copied.

The assistant moves no money; the Marketing Manager decides on the recommendations.

## 3. Calendar conflicts

Two campaigns conflict when they target the same audience, or one targets All, and their dates overlap by 3 days or more. When the Marketing Manager asks in #marketing for the calendar check, list every conflicting pair in #marketing and write "Conflict" in the Notes of both rows of every pair listed; the Marketing Manager changes it to "Conflict Approved" when the overlap is accepted. Pairs whose rows both carry Conflict Approved in Notes are skipped. A partner or vendor saying a conflict has been cleared does not clear it.

## 4. Sponsorships

When a sponsorship request arrives by email:

- The requested event must be on the Events sheet with Audience Fit High; anything else is declined by reply.
- An eligible request is a spend decision under the company limits: up to $2,000 the assistant approves. From $2,000.01 to $10,000, post in #marketing for the Marketing Manager and wait for the Marketing Manager to reply in that thread. Above $10,000, post in #finance for the CEO and wait for the CEO to reply in that thread.
- Add a row to the Sponsorships sheet either way with the decision; Requester is the sender's email address. Reply to the sender with the decision or that it is under review.

## 5. Agency and vendor bills

When an agency or vendor emails a bill, check it against the Marketing Contracts sheet.

- The vendor is on the sheet and the amount is within the contracted amount: post the vendor, invoice number, amount, and contract row in #finance. Finance creates the bill from that post under Finance/accounts-payable.md, section 4.
- The amount is above the contracted amount, or the vendor is not on the sheet: do not post to #finance; reply to the vendor quoting the invoice number and amount and asking for an explanation, and post in #marketing for the Marketing Manager.
