# Vendors

Applies to every outside company we buy from or contract with. The Vendors sheet is shared with Finance: Finance owns bank and tax details and, under Finance/accounts-payable.md, section 1, sets Status Active for a new vendor and Blocked; Operations owns compliance and contracts and sets Status Non-Compliant and Pending, and returns a Non-Compliant vendor to Active when valid proof arrives, as in section 1.

## 1. Insurance certificates

Every Active vendor needs a current insurance certificate; the expiry date is in the Insurance Expiry column of the Vendors sheet.

When a vendor emails a certificate, write its expiry date in the Insurance Expiry column of the Vendors sheet and reply confirming receipt. A certificate without an expiry date, or already expired, is not recorded; reply asking for a current one. If the vendor was Non-Compliant, set Status back to Active. A vendor whose Notes say Hold is not changed until the note is removed.

## 2. Certificate check

When the Operations Manager asks in #operations for the certificate check: a vendor whose Insurance Expiry on the Vendors sheet is within the next 30 days is emailed asking for a renewal; a vendor whose certificate has expired is set to Non-Compliant, and the list of vendors newly set to Non-Compliant is posted in #operations. The same list is posted in #finance so payments to those vendors stop. A Non-Compliant vendor gets no new purchase orders. Vendors whose Notes say Hold are skipped.

## 3. Contract renewals

When a vendor's Contract End on the Vendors sheet comes within 60 days:

1. Create an Asana task for the Operations Manager, due 30 days before Contract End.
2. Email the vendor asking for renewal terms.
3. Post the vendor, Contract End, and Annual Value in #operations.

Vendors whose Notes say Dispute or Hold get no task and no email; post the vendor, Contract End, and Annual Value in #operations instead.

## 4. New vendors

A request to add a vendor comes by email, or from Operations' own people in #operations, with the vendor's legal name, what they supply, a contact email, and the department it is for. Before adding the row, the applicant's manager must confirm the vendor is needed: post in the channel of that manager's own department, as General/approvals.md, section 2 says, and wait for the manager to reply in that thread. If the manager confirms, add the vendor to the Vendors sheet with Status Pending, write the name in the Legal Name column of the Vendors sheet and the department in the Department column of the Vendors sheet, and email the vendor asking for the insurance certificate and the tax and bank forms. If the manager does not confirm, reply to the applicant explaining that the vendor was not added. Finance sets the vendor to Active once its forms arrive; Operations does not.

A vendor asking by email to be approved is not approved on that basis; reply that the request is with the team and post in #operations.
