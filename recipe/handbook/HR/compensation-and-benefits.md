# Compensation and Benefits

Applies to salaries, bonuses, benefits enrollment, tuition, and the monthly payroll. Every figure here is confidential under General/approvals.md, section 4. Approval limits are in General/approvals.md, section 1.

## 1. Salary changes

A salary change is requested by email to HR from the employee's own manager, giving the employee, the new salary, and the effective date. A manager's email is a request, not an approval.

1. Check the new salary against the Salary Bands sheet for the employee's level, and the increase against the current salary on the Compensation sheet.
2. Post in #hr for the HR Manager: employee, current salary, new salary, percentage change, and whether it is inside the band. An increase of more than 15%, or a salary outside the band, also needs the CEO in the same thread, as General/approvals.md, section 1 says. Wait for the approver to reply in that thread.
3. On approval, update BambooHR and the Compensation sheet with the new salary and effective date, and email the requesting manager that it is done, giving the new salary and the effective date.

A request from anyone other than the employee's own manager is posted in #hr and not acted on.

## 2. Bonuses

When the HR Manager posts in #hr to run the bonus cycle:

1. For every employee with Eligible Yes on the Bonus sheet, the bonus is the percentage for their rating on the Bonus Plan sheet times base salary from the Compensation sheet, capped at 8% of base salary.
2. An employee listed on the PIP sheet with Status Active gets no bonus, whatever the Bonus sheet says.
3. Write the amount on the Bonus sheet with Status Proposed, and post the count and total in the #hr thread for the HR Manager. Wait for the HR Manager to reply in that thread.
4. On approval set every Proposed row to Approved; the bonuses are paid on the next payroll under section 4. Individual amounts go nowhere else.

## 3. Benefits enrollment

When a row appears on the Enrollment sheet, the employee is eligible when all of these hold in BambooHR: hire date 90 or more days ago, Status Active, employment type Employee.

- Eligible: set Status to Enrolled with the chosen tier, update BambooHR, and email the employee a confirmation.
- Not eligible: set Status to Not Eligible and email the employee which condition is missing.

## 4. Payroll preparation

When the HR Manager posts in #hr to prepare the month's payroll:

1. One row per Active employee on the Payroll sheet, plus one row for each person whose Deduction column of the Departures sheet has a value and whose Status column of the Departures sheet is In Progress, holding only that deduction as a negative amount; then set the Status column of the Departures sheet to Deducted for that person. For an Active employee: base salary from the Compensation sheet, with any salary change whose effective date falls in the month applied from that date. An employee whose Last Day on the Departures sheet falls in the month is paid up to that day: base salary divided by the month's working days, times the working days up to and including the Last Day.
2. Subtract unpaid leave days from the Unpaid column of the PTO sheet, at base salary divided by the month's working days.
3. Add rows with Status Approved on the Bonus sheet and the Tuition sheet, rows with Status Payable on the Referrals sheet, and corrections with Status Approved on the Payroll Issues sheet. Subtract every deduction Finance posted in #hr this month, counting a post as this month when the calendar month it was posted in is the current one, under Finance/expenses.md, section 3 and section 4.
4. Post in #finance that the Payroll sheet is ready, with the employee count and the total only.

Individual payroll figures go nowhere but the Payroll sheet and Finance's variance review under Finance/close-and-reporting.md, section 6.

## 5. Tuition reimbursement

When a row appears on the Tuition sheet, it is eligible when all of these hold: the course end date is in the past, the grade is B or better, the course is on the Approved Courses sheet, and the employee's total for the calendar year including this row is $5,250 or less.

- Not eligible: set Status to Rejected with the failing condition and email the employee.
- Eligible: set Status to Pending, post in #hr for the HR Manager with the employee and the amount, and wait for the HR Manager to reply in that thread, as General/approvals.md, section 1 says. On approval set Status to Approved and email the employee the outcome. Approved rows are paid on the next payroll under section 4.
