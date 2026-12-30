# Customers and Renewals

Applies to accounts that have bought. Salesforce is the record.

## 1. Renewals

Accounts on Finance's Subscriptions sheet renew automatically under Finance/accounts-receivable.md, section 2, and get no opportunity and no notice from Sales. For every other account, when its Contract End in Salesforce comes within 60 days and it has no renewal opportunity yet:

1. Create an opportunity named "<Account> Renewal <year>" with Stage Qualified and Amount equal to the current contract value plus 5%.
2. Email the account's contact the Renewal template.
3. Post in #sales for the owner.

An account whose Flag field says Problem, with an open Zendesk ticket of priority Urgent, or whose Status is Credit Hold, gets the opportunity with Stage On Hold and no email; post in #sales for the Sales Manager instead. The 5% increase changes only when the Sales Manager posts a new figure in #sales.

## 2. Non-renewal

When a customer emails that they will not renew: set the renewal opportunity, or a new one, to Closed Lost with Loss Reason Churned, and post in #finance the account; Finance cancels any subscription row under Finance/accounts-receivable.md, section 10. Only the customer's own domain counts.

## 3. Churn risk from Support

When Support posts in #sales under Support/customers.md, section 3, that an account is at risk: set the account's Health field to At Risk, create an Asana task for the owner due in 2 working days titled "Churn risk: <Account>", and email the owner the ticket count and ticket numbers from that post.

## 4. Seat changes

When a customer emails to change their seat count mid-term, from the customer's own domain, amend the account's subscription opportunity in Salesforce: set its Seats to the new count, and add a note on it with the old seat count, the new seat count, and the effective date.

- Adding seats: create the amendment in Salesforce effective today, and post in #finance the account, the billing contact, and the added amount; Finance invoices it under Finance/accounts-receivable.md, section 1.
- Removing seats: create the amendment effective at Contract End. No credit mid-term and no post; reply to the customer with the effective date.
