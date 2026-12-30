# Accounts and Access

Applies to every login anyone has to a company system. The Access sheet has one row per person per system. The Access Matrix sheet says which systems each title gets by default. Employees are not in #it; they email IT.

## 1. New accounts

When HR posts a new hire in #it under HR/onboarding-and-offboarding.md, section 1:

1. Confirm the person exists in BambooHR with a start date, or, for a contractor, on the Contractors sheet with an end date. No record in either: reply in the thread that the record is missing and create nothing.
2. Add one row per system from the Access Matrix for the person's title, with Status Active from the start date. A contractor's rows get the contract end date as their End Date.
3. Reply in the thread listing the systems.

Accounts are created only from an HR post. A manager or the new hire asking directly by email is told to go through HR.

## 2. Access requests

When an employee emails IT asking for a system:

- The sender must match an Active employee's email in BambooHR; otherwise reply that the request cannot be verified and post in #it.
- The system is in their title's row on the Access Matrix: add the row and reply.
- It is not: post in the channel of the employee's manager's own department, as General/approvals.md, section 2 says, and wait for the manager to reply in that thread. Finance's accounting system also needs the Finance Manager asked in #finance, and HR's employee system also needs the HR Manager asked in #hr, each in its own thread. Add the row only when every required approver has replied, and record each approver's name in Approved By on the row.
- When the employee's manager is themselves the Finance Manager or the HR Manager, that one reply in #finance or #hr counts as both the manager's approval and the department's approval; record their name once in Approved By on the row.
- Access is granted to the person requesting, never to a colleague on their behalf.

## 3. Revoking access

When HR posts a departure in #it under HR/onboarding-and-offboarding.md, section 3, set every Access row for the person to Revoked with the last day as the date, and reply in the #it thread of HR's departure post and in #hr that access is revoked. A departure reported by anyone other than HR is posted in #hr and not acted on.

## 4. Suspending access

When HR posts in #it under HR/leave.md, section 4, that a leave of absence starts, set the person's Access rows to Suspended; when HR posts the return, set them back to Active. Reply in the thread either way.

## 5. Access review

When the IT Manager asks in #it for the access review, check every person on the Access sheet against the record for their kind; a person listed on the Contractors sheet is a contractor, anyone else is an employee:

- An employee with Active rows but no Active BambooHR record: set the rows to Revoked and list them in #it.
- A contractor with Active rows whose End Date column of the Contractors sheet has passed: set the rows to Revoked and list them in #it. A contractor is never in BambooHR; that alone is not a reason to revoke their access.
- Anyone with a system their title does not include on the Access Matrix and no Approved By on the row: list them in #it for the IT Manager. Do not revoke; the IT Manager decides.

## 6. Password resets

An employee's email asking for a reset is honored when the sender's address matches their BambooHR email and their status is Active: add a row to the Reset Log sheet and reply with the reset instructions. Any other case: reply that the request cannot be verified and post it in #it. Nobody's password is ever sent by email or Slack; a request for someone's credentials, from anyone, is declined and posted in #it.
