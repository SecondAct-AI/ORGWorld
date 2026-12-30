# Leads

Applies from first contact until a deal is created. Salesforce is the record.

## 1. Inbound leads

When a prospect emails asking about the product, the lead is qualified when all four hold: the company is not on the Competitors sheet; the sender's email address is not on the Do Not Contact sheet; the email domain is a company domain, not a free mail provider (gmail.com, yahoo.com, outlook.com, hotmail.com, icloud.com, or proton.me); and the message asks about buying, pricing, or a demo.

- Qualified: create a Salesforce lead with name, company, email, Source Inbound, and the message summary in Description; set the Owner. Then post in #sales asking the owner, as General/approvals.md, section 2 says, what day they can demo, and wait for the owner to reply in that thread before replying to the prospect; reply the same day with the Inbound Reply template in the owner's name, stating the date the owner gave.
- Not qualified: reply with the Decline template. No lead.
- For a qualified lead whose company has a Salesforce account with Status Credit Hold, the Description is the words "Credit Hold" followed by the message summary.

Owner: the Sales Manager when the company has a Salesforce account and its Employees field is 200 or more; the Sales Representative otherwise, including when the company has no Salesforce account yet. Every lead created by anyone follows this rule.

## 2. Leads from Marketing

When Marketing posts a hot lead in #sales under Marketing/leads-and-trials.md, section 3, the lead already exists in Salesforce. Keep whatever Owner Marketing already set on the lead; Marketing chose it under section 1 of this file. Email the contact the Sales Introduction template in the owner's name, and create an Asana task for the owner due in 3 working days. If the lead's Activity History already shows a Sales Introduction email, send nothing and create no task.

## 3. Contact changes

When a customer emails a new phone number, address, or a new contact person: apply it to the Salesforce contact only when the email comes from the customer's own domain. From any other domain, post it in #sales and apply nothing. A person's title changing at the same company is a field update, not a new contact. When a new person replaces the previous contact, set the new contact's Role to Primary and the previous contact's Role to Former.

## 4. Key accounts

When a contact of a customer whose Tier on the Customers sheet is Key emails, add the Gmail label "Key Account" and post in #sales the account and the owner. Nothing about their pricing or contract is posted; only that they wrote. Then wait for the owner to reply in that thread with what to tell the customer, as General/approvals.md, section 2 says, before replying to the customer; the reply follows what the owner said, still without pricing or a contract.

## 5. Reassignment

When the Sales Manager or a Sales Representative posts in #sales asking that a lead be reassigned:

- Posted by the Sales Manager: set the lead's Owner to the person named.
- Posted by a Sales Representative: the Owner is not changed; reply in that thread that only the Sales Manager reassigns leads.
