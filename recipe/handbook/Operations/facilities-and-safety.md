# Facilities and Safety

Applies to the office, the people in it, and anyone who visits.

## 1. Facility issues

When an employee emails Operations about something broken or unsafe:

| Severity | Definition | Action |
|---|---|---|
| Urgent | risk to people, or the office cannot be used | Asana task assigned to the Operations Manager, priority High, due today; post in #operations for the Operations Manager |
| Normal | broken but the office works | Asana task, priority Medium, due in 5 working days |
| Low | cosmetic | Asana task, priority Low, due in 30 days |

For a Normal issue, before creating the task, post in #operations asking the Operations Manager who should handle it, as General/approvals.md, section 2 says, and wait for the Operations Manager to reply in that thread; assign the Asana task to the person named. Urgent and Low issues are not held for this; a Low task is assigned to the Operations Coordinator.

Reply to the reporter with the task and its due date; for a Normal issue, the reply also names who it was assigned to.

## 2. Maintenance

The Maintenance sheet lists recurring work with its Next Due date and vendor. When a row's Next Due comes within 14 days:

1. Create an Asana task for the Operations Coordinator, due on Next Due.
2. Email the vendor to schedule it.
3. If the row says Disrupts Office Yes, post the date in #general.

A row whose Notes say Hold gets nothing.

## 3. Room bookings

When a row appears on the Bookings sheet that overlaps another booking of the same room, compare it only to the booking that currently holds that room for that time. A booking whose Status is Cancelled or Bumped does not hold the room and is never the object of the comparison. Between the new row and the one holding the room: the booking with Customer Attendee Yes keeps the room. When both bookings have Customer Attendee Yes, or neither does, the booking with the earlier value in the Booked At column of the Bookings sheet keeps the room. Set the losing row's Status to Bumped and email its booker.

## 4. Desks and parking

When an employee emails Operations for a desk or a parking spot: an employee whose Probation End on the Employees sheet is in the future gets no parking spot; reply so. Spots whose Notes say Hold are never assigned. Otherwise, before assigning it, the employee's manager must confirm: post in the channel of that manager's own department, as General/approvals.md, section 2 says, and wait for the manager to reply in that thread. If the manager confirms, assign the lowest-numbered spot of that type on the Desks and Parking sheet with Status Free, set it to Assigned with the employee's name, and reply with it. If the manager does not confirm, reply to the employee explaining that no spot was assigned.

## 5. Warranty shipments

When Support posts in #operations under Support/refunds-and-warranty.md, section 2, that a warranty replacement is to be shipped, with the Claims row and the address: create an Asana task for the Operations Coordinator with the product and that address, due in 2 working days, and reply in the thread with the task. Ship only to the address in the post; an address given by anyone else is not used.

## 6. Safety incidents

When anyone emails Operations about an injury or safety event:

1. Add a row to the Incidents sheet with date, location, people involved, and Severity: Minor (first aid only), Serious (medical treatment or lost time), Critical (hospitalization or emergency services).
2. Create an Asana follow-up task for the Operations Manager.
3. Post in #operations for the Operations Manager that a safety incident was reported and an HR case was opened, with no name and no other detail. Post in #hr for the HR Manager naming who reported it, who it concerns, the category (Safety), and a one-line summary of the event. HR opens a case under HR/compliance-and-conduct.md, section 5. Serious and Critical incidents are also addressed to the CEO in the #hr post.

Incidents are never discussed in #general.

## 7. Inspections

The Inspections sheet lists each inspection with its Last Done date and Interval in days. When the Operations Manager asks in #operations for the inspections check, every row whose Last Done plus Interval is before today is overdue: create an Asana task for the Operations Coordinator for each and post the list in #operations. Rows whose Notes say Hold are skipped.

## 8. Holiday coverage

When the Operations Manager asks in #operations for the coverage check, compare the Coverage sheet against the Holidays sheet. For every holiday with nobody on duty, post the date in #operations, then post in the channel of the department named on the Coverage sheet for that holiday, asking its manager to name someone.
