# Incidents and Security

Applies when a system is down or someone reports something suspicious.

## 1. Incidents

When an employee emails IT that a system is not working, judge the severity in this order:

1. The email says the problem affects only the reporter, their own device or their own login, whatever system it names: Minor.
2. Otherwise, the severity follows the system the email names: Critical for a system every employee uses, or when the email says customer data is visible to people who should not see it; Major for any other named system.

| Severity | Definition | Action |
|---|---|---|
| Critical | the email names a system every employee uses: email, Slack, the shared drive, a spreadsheet, or Asana; or says customer data is exposed | Asana task in the Bugs project assigned to the IT Manager, priority High, due today; post in #it for the IT Manager; post in #general that it is known and being worked; post in #support with the system and the time it went down, so Support tells customers under Support/customers.md, section 4 |
| Major | the email names any other system | Asana task in the Bugs project, priority High; post in the channel of the department that system belongs to: Salesforce in #sales, Zendesk in #support, QuickBooks in #finance, BambooHR in #hr |
| Minor | the email says only the reporter is affected | Asana task in the Bugs project, priority Medium; reply to the reporter |

If an open task in the Bugs project already names the same system, that is the same system whatever the severity, skip every other action in this section, including every channel post: add a comment to that task and reply to the reporter with the task. Tasks anywhere else, such as follow-up work that mentions the system, are not that task. File follow-up work the IT Manager asks for in the General project.

The Affected Customers sheet, which lists which organizations are affected by each system, is maintained by the IT Manager. Read it when it is needed to answer a question; never add, edit, or remove a row on it.

## 2. Maintenance windows

When the IT Manager posts a planned maintenance in #it with date, start time, end time, and systems:

- Post in #general the date, the start time, the end time, and what will be unavailable.
- Post in #support the same, so customers on the Affected Customers sheet are told under Support/customers.md, section 4.

## 3. Phishing

When an employee forwards a suspicious email to IT:

1. Add a row to the Security Events sheet with sender, subject, and who reported it.
2. If the reporter says they clicked a link or entered a password, set their rows on the Access sheet to Reset Required and reply that they must reset now. Otherwise reply thanking them.
3. If the Security Events sheet already has the same sender and subject from another reporter, post in #general: do not open it, delete it, report it.
