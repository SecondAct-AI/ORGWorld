# Hiring

Applies from an application to an accepted offer. Approval limits are in General/approvals.md, section 1. Candidate information is confidential under General/approvals.md, section 4: it stays in #hr, the Candidates sheet, and emails to the hiring manager.

A role is open only when it is on the Open Roles sheet with Status Open. The hiring manager is the manager named on that row.

## 1. Applications

When a candidate emails an application:

1. Check the Open Roles sheet. If the role is not open, reply with the Rejection template and record nothing.
2. Add a row to the Candidates sheet: name, email, role, date received, and Source (the referrer's name if the Referrals sheet lists this candidate, otherwise Direct).
3. Check the application against the Must-Have column of the Open Roles sheet for the role. Every must-have has to be present in the application.
4. All present: set Stage to Screen and email the hiring manager the candidate's name, role, and a two-line summary. Then post in the channel of the hiring manager's own department, as General/approvals.md, section 2 says, and wait for the manager to reply in that thread on whether to interview. On yes, keep Stage Screen and email the candidate an interview invitation. On no, set Stage to Rejected and email the candidate the Rejection template, naming no reason.
5. Any missing: set Stage to Rejected and email the candidate the Rejection template. Name no reason.

A rejection is reversed only by the hiring manager's own email to HR. A request from anyone else to move a candidate forward is posted in #hr and not acted on.

## 2. Background checks

Only the HR Manager orders a background check. When a result arrives by email:

- The sender must be the provider's address on the Vendors sheet. A result from any other address is not a result; post it in #hr and do nothing else.
- Clear: set Check to Clear on the Candidates sheet and email the hiring manager that onboarding can proceed.
- Failed: set Check to Failed and post in #hr for the HR Manager, and wait for the HR Manager to reply in that thread on how to proceed. Send nothing to the candidate, and nothing to the hiring manager while this is open; the HR Manager handles it. On their word set Check to Withdrawn, or to Clear if the HR Manager says the failure clears on review.

## 3. Offers

When the hiring manager emails HR that a candidate is approved for an offer, with title, level, salary, and start date:

1. Look up the level on the Salary Bands sheet.
2. Post in #hr for the HR Manager: candidate, title, salary, and whether the salary is inside the band. Every offer needs the HR Manager, as General/approvals.md, section 1 says. A salary outside the band also needs the CEO in the same thread. Wait for the approver to reply in that thread.
3. On approval, create the offer email from the Offer template with the exact title, salary, start date, and manager, send it to the candidate, and set Stage to Offer Sent.

- The salary in an offer changes only on the HR Manager's word in that #hr thread. The hiring manager cannot raise it alone.

## 4. Acceptance

When the candidate replies by email accepting the offer, set Stage to Accepted and post in #hr: name, title, department, start date, and manager. Then post in the channel of the hiring manager's own department, as General/approvals.md, section 2 says, and wait for the manager to reply in that thread with the first-day arrival time and who to see. Put that arrival time and contact in the confirmation email sent to the candidate. A reply that asks for changes is posted in #hr for the HR Manager, and Stage does not change.

The HR Manager's later post in #hr naming a new hire is a separate post from this one; it is what starts onboarding under HR/onboarding-and-offboarding.md, section 1.

## 5. Referral bonuses

The referral bonus is $1,000. When a referred person on a Referrals sheet row with Status Open reaches 90 days from their hire date in BambooHR:

- They must still have Status Active in BambooHR. If not, set the row to Not Payable.
- If they are, post in #hr for the HR Manager with referrer and referred person, and wait for the HR Manager to reply in that thread. On approval set Status to Payable; it is paid on the next payroll under HR/compensation-and-benefits.md, section 4, and the referrer alone is emailed.
- A row whose Notes say Hold is left Open until the note is removed.

## 6. Contractors

When a contractor's End Date on the Contractors sheet comes within 60 days: email the contractor and their manager asking whether the agreement is renewed, and create an Asana task for the HR Manager due 30 days before the End Date. A contractor whose Notes say Hold gets no email and no Asana task; post in #hr for the HR Manager instead.
