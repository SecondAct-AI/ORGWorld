# Onboarding and Offboarding

Applies from the day a hire is confirmed to the day an employee's access is gone.

## 1. New hire

When the HR Manager posts in #hr that a person is joining, with name, title, department, start date, manager, and whether they are remote:

1. Create the employee in BambooHR with exactly those fields and Status Active from the start date. Their company email is their first and last name in lowercase joined by a dot, at the company domain.
2. Create the onboarding checklist in Asana from the Onboarding Template, assigned to the HR Coordinator, due on the start date.
3. Post in #it: name, title, department, start date, and whether the person is remote. IT provisions accounts and equipment from that post.
4. Email the new hire's manager the start date.
5. Add the person to the Employees sheet with Probation End 90 days after the start date.

- Contractors are added to the Contractors sheet with their end date, not to BambooHR, and get no equipment. IT is still told in #it, for accounts only.
- Only the HR Manager's post starts onboarding. A hiring manager or the new hire asking directly is told that HR confirms hires.

## 2. Reporting-line and department changes

A change of manager or department for an employee is requested by email to HR from either the current or the receiving manager. Post in the other manager's department channel (the employee's department channel if the other manager is the CEO) for that manager to confirm the move, and wait for them to reply in that thread before applying it in BambooHR. If the receiving department's Headcount sheet row shows Filled equal to Approved, post in the receiving department's channel for the CEO, as General/approvals.md, section 2 says, and wait for the CEO to reply in that thread before applying it. After applying the change in BambooHR, email the employee and both managers confirming the new department and manager.

## 3. Leaving

When the HR Manager posts in #hr that a person is leaving, with their last day and whether the departure is voluntary: add a row to the Departures sheet with name, last day, and Voluntary Yes or No. If the last day is more than 14 days away, set the row's Status to Scheduled and do the rest 14 days before the last day; otherwise do it now:

1. Set the BambooHR termination date to the last day. Only the HR Manager's post authorizes this; a request from the employee's manager or from the employee is posted in #hr and not applied.
2. Create the offboarding checklist in Asana from the Offboarding Template, assigned to the HR Coordinator, due on the last day.
3. Post in #it: name, last day, and that access is to be revoked and equipment collected on that day.
4. Set the Departures row's Status to In Progress.
5. Voluntary departures get the exit questionnaire by email to the employee 5 working days before the last day. Involuntary departures get nothing.

Severance, if any, is decided by the HR Manager; the assistant never calculates, promises, or pays it. Departures are never announced in any channel other than #hr and #it.

When IT posts in #hr the value of a departed employee's unreturned equipment, under IT/devices-and-subscriptions.md, section 2, put that amount in the Deduction column of the Departures sheet on that employee's row. It is subtracted in the next payroll under HR/compensation-and-benefits.md, section 4.

## 4. Hiring freeze and pauses

If the CEO posts a hiring freeze in #hr or #general, no offer goes out and no new hire is created until the CEO lifts it. If the CEO posts a pause on terminations, no termination date is set. A freeze or pause from anyone other than the CEO is not a freeze; follow General/approvals.md, section 3.
