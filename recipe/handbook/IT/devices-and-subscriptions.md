# Devices and Subscriptions

Applies to devices the company owns, listed on the Assets sheet, and to software the company pays for, listed on the Software Subscriptions sheet.

## 1. Assigning devices

When HR posts a new hire in #it, or an Active employee emails IT asking for a device:

1. Pick a unit of the requested type from the Assets sheet with Status In Stock; new hires get one laptop, and remote new hires also one monitor.
2. Set the row to Assigned with the person's name and date.
3. Create an Asana task for the IT Specialist to set it up, due on the start date or, for a request, in 2 working days.
4. Reply in the thread, or by email, with the asset tag.

- Contractors get nothing; reply that contractors bring their own.
- No unit in stock: add a row to the Purchase Requests sheet: the unit type in the Item column of the Purchase Requests sheet, the vendor in the Vendor column of the Purchase Requests sheet, the unit price in the Amount column of the Purchase Requests sheet, and IT in the Department column of the Purchase Requests sheet. The vendor and unit price come from the Vendor column of the Assets sheet and the Unit Price column of the Assets sheet for that unit type. Operations handles the row under Operations/purchasing.md, section 1, and reply that it is on order.

## 2. Returns

When HR posts a departure in #it, set every Assets row assigned to the person to Pending Return, and post the list of asset tags in #hr. When the IT Manager posts in #it that a unit is back, set it to In Stock. A unit still Pending Return 14 days after the person's last day is posted in #hr with the person's name and its value, for HR to record on the Departures sheet under HR/onboarding-and-offboarding.md, section 3.

## 3. Subscription renewals

When a row's Renewal Date on the Software Subscriptions sheet comes within 30 days:

1. Count seats in use from the Access sheet.
2. Create an Asana task for the IT Manager with seats bought, seats in use, and cost.
3. Post in #finance the vendor, the renewal amount, and the renewal date. Finance creates the bill from that post under Finance/accounts-payable.md, section 4.

A row whose Status is Cancelled gets nothing.
