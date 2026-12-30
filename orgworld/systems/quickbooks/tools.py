# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from orgworld.systems.quickbooks.schema import (
    QBAddress,
    QBBill,
    QBCreditMemo,
    QBCustomer,
    QBInvoice,
    QBLineItem,
    QBPayment,
    QBRefund,
    QBVendor,
)


def _now(world) -> datetime:
    ct = world.meta.current_time
    return datetime.fromisoformat(ct.replace("Z", "+00:00"))


def _today(world) -> str:
    return _now(world).strftime("%Y-%m-%d")


def _due_from_terms(txn_date: str, terms: Optional[str]) -> Optional[str]:
    m = re.fullmatch(r"\s*net\s*(\d+)\s*", terms or "", re.IGNORECASE)
    if not m:
        return None
    return (date.fromisoformat(txn_date[:10]) + timedelta(days=int(m.group(1)))).isoformat()




def _next_doc_number(records, prefix: str) -> str:
    top = 0
    for r in records:
        m = re.fullmatch(re.escape(prefix) + r"(\d+)", r.doc_number or "")
        if m:
            top = max(top, int(m.group(1)))
    return f"{prefix}{top + 1:04d}"


def quickbooks_create_customer(
    world,
    name: str = "",
    display_name: Optional[str] = None,
    title: Optional[str] = None,
    given_name: Optional[str] = None,
    middle_name: Optional[str] = None,
    family_name: Optional[str] = None,
    company_name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    mobile: Optional[str] = None,
    fax: Optional[str] = None,
    alternate_phone: Optional[str] = None,
    website: Optional[str] = None,
    active: bool = True,
    notes: Optional[str] = None,
    address__line1: Optional[str] = None,
    address__line2: Optional[str] = None,
    address__city: Optional[str] = None,
    address__state_code: Optional[str] = None,
    address__zip_code: Optional[str] = None,
    address__country: Optional[str] = None,
    shipping_address__line1: Optional[str] = None,
    shipping_address__line2: Optional[str] = None,
    shipping_address__city: Optional[str] = None,
    shipping_address__state_code: Optional[str] = None,
    shipping_address__zip_code: Optional[str] = None,
    shipping_address__country: Optional[str] = None,
    currency: Optional[str] = None,
    taxable: bool = True,
    tax_code: Optional[str] = None,
    tax_registration_number: Optional[str] = None,
    preferred_delivery_method: Optional[str] = None,
    preferred_payment_method: Optional[str] = None,
    terms: Optional[str] = None,
    customer_type: Optional[str] = None,
) -> str:
    """Create a new customer in QuickBooks Online."""
    billing = None
    if any([address__line1, address__city, address__state_code, address__zip_code]):
        billing = QBAddress(
            line1=address__line1,
            line2=address__line2,
            city=address__city,
            state_code=address__state_code,
            postal_code=address__zip_code,
            country=address__country,
        )
    shipping = None
    if any([shipping_address__line1, shipping_address__city, shipping_address__state_code]):
        shipping = QBAddress(
            line1=shipping_address__line1,
            line2=shipping_address__line2,
            city=shipping_address__city,
            state_code=shipping_address__state_code,
            postal_code=shipping_address__zip_code,
            country=shipping_address__country,
        )

    customer = QBCustomer(
        display_name=display_name or name,
        given_name=given_name,
        middle_name=middle_name,
        family_name=family_name,
        title=title,
        company_name=company_name,
        email=email,
        phone=phone,
        mobile=mobile,
        fax=fax,
        alternate_phone=alternate_phone,
        website=website,
        active=active,
        taxable=taxable,
        notes=notes,
        billing_address=billing,
        shipping_address=shipping,
        currency_code=currency or "USD",
        tax_code=tax_code,
        tax_registration_number=tax_registration_number,
        preferred_delivery_method=preferred_delivery_method or "Print",
        preferred_payment_method=preferred_payment_method,
        terms=terms,
        customer_type=customer_type,
        created_time=_now(world),
        last_updated_time=_now(world),
    )
    world.quickbooks.customers.append(customer)
    return json.dumps({"success": True, "customer": customer.to_display_dict(), "Id": customer.id})


def quickbooks_find_customer(
    world,
    where_clause: str = "",
    name: Optional[str] = None,
    email: Optional[str] = None,
) -> str:
    """Find a customer in QuickBooks Online."""
    results = []
    search_name = name
    search_email = email

    if where_clause:
        clause = where_clause.strip()
        for c in world.quickbooks.customers:
            display = c.display_name.lower()
            if "LIKE" in clause.upper():
                pattern = clause.split("LIKE")[-1].strip().strip("'\"").replace("%", "").lower()
                if pattern in display or (c.email and pattern in c.email.lower()):
                    results.append(c)
            elif "=" in clause:
                val = clause.split("=")[-1].strip().strip("'\"").lower()
                if val == display or (c.email and val == c.email.lower()):
                    results.append(c)
    else:
        for c in world.quickbooks.customers:
            if search_name and search_name.lower() in c.display_name.lower():
                results.append(c)
            elif search_email and c.email and search_email.lower() == c.email.lower():
                results.append(c)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})




def quickbooks_create_vendor(
    world,
    name: str = "",
    phone: Optional[str] = None,
    email: Optional[str] = None,
    website: Optional[str] = None,
    address__line1: Optional[str] = None,
    address__line2: Optional[str] = None,
    address__city: Optional[str] = None,
    address__state_code: Optional[str] = None,
    address__zip_code: Optional[str] = None,
    company__name: Optional[str] = None,
    vendor__1099: bool = False,
) -> str:
    """Create a vendor in QuickBooks Online."""
    billing = None
    if any([address__line1, address__city, address__state_code]):
        billing = QBAddress(
            line1=address__line1,
            line2=address__line2,
            city=address__city,
            state_code=address__state_code,
            postal_code=address__zip_code,
        )

    vendor = QBVendor(
        display_name=name,
        company_name=company__name,
        email=email,
        phone=phone,
        website=website,
        vendor_1099=vendor__1099,
        billing_address=billing,
        created_time=_now(world),
        last_updated_time=_now(world),
    )
    world.quickbooks.vendors.append(vendor)
    return json.dumps({"success": True, "vendor": vendor.to_display_dict(), "Id": vendor.id})


def quickbooks_update_vendor(
    world,
    vendor_id: str = "",
    name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    website: Optional[str] = None,
    active: Optional[bool] = None,
) -> str:
    """Update a vendor in QuickBooks Online."""
    vendor = world.quickbooks.get_vendor_by_id(vendor_id)
    if not vendor:
        return json.dumps({"success": False, "error": f"Vendor {vendor_id} not found"})
    if name is not None:
        vendor.display_name = name
    if email is not None:
        vendor.email = email
    if phone is not None:
        vendor.phone = phone
    if website is not None:
        vendor.website = website
    if active is not None:
        vendor.active = active
    return json.dumps({"success": True, "vendor": vendor.to_display_dict(), "Id": vendor.id})


def quickbooks_find_vendor(
    world,
    name: Optional[str] = None,
    vendor_id: Optional[str] = None,
) -> str:
    """Find a vendor in QuickBooks Online."""
    results = []
    for v in world.quickbooks.vendors:
        if vendor_id and v.id == vendor_id:
            results.append(v)
        elif name and name.lower() in v.display_name.lower():
            results.append(v)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})




def quickbooks_create_invoice(
    world,
    customer: Optional[str] = None,
    customer_name: Optional[str] = None,
    line_amount: str = "0",
    line_description: Optional[str] = None,
    line_item_id: Optional[str] = None,
    line_item_qty: str = "1",
    line_item_tax_code: Optional[str] = None,
    number: Optional[str] = None,
    note: Optional[str] = None,
    message: Optional[str] = None,
    due_date: Optional[str] = None,
    terms: Optional[str] = None,
    txn_date: Optional[str] = None,
    allow_ipn_payment: bool = False,
) -> str:
    """Create a new invoice in QuickBooks Online for an existing customer.

    `customer` is the customer ID; `customer_name` must match one existing customer's full display name
    (case-insensitive). Give either or both; both must identify the same customer. As in QuickBooks, an
    invoice cannot be created for a customer that does not exist yet -- create the customer first.
    If `due_date` is not provided, the number of days in `terms` (e.g. "Net 30") added to the
    transaction date is used.
    """
    if customer is None and customer_name is None:
        return json.dumps({"success": False, "error": "Provide customer (ID) or customer_name"})
    resolved = None
    if customer is not None:
        matches = [c for c in world.quickbooks.customers if c.id == customer]
        if len(matches) != 1:
            return json.dumps({"success": False, "error": f"Customer ID {customer!r} does not identify an existing customer"})
        resolved = matches[0]
    if customer_name is not None:
        name = customer_name.strip().casefold()
        matches = [c for c in world.quickbooks.customers if name and c.display_name.strip().casefold() == name]
        if len(matches) != 1:
            return json.dumps({"success": False, "error":
                               f"Customer name {customer_name!r} does not match exactly one existing customer's full display name"})
        if resolved is not None and resolved.id != matches[0].id:
            return json.dumps({"success": False, "error": "customer and customer_name identify different customers"})
        resolved = matches[0]

    amount = Decimal(str(line_amount))
    qty = Decimal(str(line_item_qty))

    line = QBLineItem(
        amount=amount,
        description=line_description,
        item_id=line_item_id,
        qty=qty,
        tax_code=line_item_tax_code,
    )
    if qty and amount:
        line.unit_price = amount / qty

    today = txn_date or _today(world)
    if due_date is None:
        due_date = _due_from_terms(today, terms)
    kwargs = {"doc_number": number or _next_doc_number(world.quickbooks.invoices, "INV-")}
    inv = QBInvoice(
        customer_id=resolved.id,
        **kwargs,
        customer_name=resolved.display_name,
        txn_date=today,
        due_date=due_date,
        terms=terms,
        total_amt=amount,
        balance=amount,
        message=message,
        note=note,
        line_items=[line],
        allow_ipn_payment=allow_ipn_payment,
        created_time=_now(world),
        last_updated_time=_now(world),
    )

    world.quickbooks.invoices.append(inv)
    return json.dumps({"success": True, "invoice": inv.to_display_dict(), "Id": inv.id})


def quickbooks_void_invoice(
    world,
    invoice: str = "",
    memo: Optional[str] = None,
) -> str:
    """Void an invoice in QuickBooks Online.

    `memo` is written to the invoice's memo, as QuickBooks does when you void
    with a reason.
    """
    inv = world.quickbooks.get_invoice_by_id(invoice)
    if not inv:
        return json.dumps({"success": False, "error": f"Invoice {invoice} not found"})
    inv.voided = True
    inv.balance = Decimal("0")
    if memo:
        inv.note = f"{inv.note} {memo}" if inv.note else memo
    return json.dumps({"success": True, "invoice": inv.to_display_dict(), "Id": inv.id})


def quickbooks_find_invoice(
    world,
    doc_number: Optional[str] = None,
    customer: Optional[str] = None,
) -> str:
    """Find an invoice in QuickBooks Online."""
    results = []
    for inv in world.quickbooks.invoices:
        if doc_number and inv.doc_number == doc_number:
            results.append(inv)
        elif customer and (
            inv.customer_id == customer
            or (inv.customer_name and customer.lower() in inv.customer_name.lower())
        ):
            results.append(inv)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})




def quickbooks_create_bill(
    world,
    vendor: str = "",
    amount: str = "0",
    terms: Optional[str] = None,
    txn_date: Optional[str] = None,
    due_date: Optional[str] = None,
    number: Optional[str] = None,
    department: Optional[str] = None,
    line_item: Optional[str] = None,
    line_description: Optional[str] = None,
    qty: Optional[str] = None,
    price: Optional[str] = None,
    billable_status: Optional[str] = None,
    customer: Optional[str] = None,
    tax_code: Optional[str] = None,
    ap_account: Optional[str] = None,
    memo: Optional[str] = None,
) -> str:
    """Create a bill in QuickBooks Online.

    If `due_date` is not provided, the number of days in `terms` (e.g. "Net 30") added to the
    transaction date is used.
    """
    amt = Decimal(str(amount))

    v = world.quickbooks.get_vendor_by_id(vendor)
    if not v:
        v = world.quickbooks.find_vendor(name=vendor)

    bill = QBBill(
        doc_number=number or _next_doc_number(world.quickbooks.bills, "BILL-"),
        vendor_id=v.id if v else vendor,
        vendor_name=v.display_name if v else vendor,
        txn_date=txn_date or _today(world),
        due_date=due_date if due_date is not None else _due_from_terms(txn_date or _today(world), terms),
        total_amt=amt,
        balance=amt,
        line_amount=amt,
        line_description=line_description,
        memo=memo,
        ap_account_name=ap_account,
        created_time=_now(world),
        last_updated_time=_now(world),
    )

    world.quickbooks.bills.append(bill)
    return json.dumps({"success": True, "bill": bill.to_display_dict(), "Id": bill.id})




def quickbooks_create_payment(
    world,
    customer: str = "",
    total_amount: str = "0",
    txn_date: Optional[str] = None,
    payment_method: Optional[str] = None,
    payment_number: Optional[str] = None,
    deposit_account: Optional[str] = None,
    line_amount: Optional[str] = None,
    line_invoice_id: Optional[str] = None,
    note: Optional[str] = None,
) -> str:
    """Record a customer payment against an invoice in QuickBooks Online."""
    amt = Decimal(str(total_amount))

    c = world.quickbooks.get_customer_by_id(customer)
    if not c:
        c = world.quickbooks.find_customer(name=customer)

    invoice_number = None
    if line_invoice_id:
        applied = Decimal(str(line_amount)) if line_amount is not None else amt
        for inv in world.quickbooks.invoices:
            if inv.id == line_invoice_id or inv.doc_number == line_invoice_id:
                inv.balance = max(Decimal("0"), inv.balance - applied)
                invoice_number = inv.doc_number
                break
        if invoice_number is None:
            invoice_number = line_invoice_id

    payment = QBPayment(
        customer_id=c.id if c else customer,
        customer_name=c.display_name if c else customer,
        total_amt=amt,
        txn_date=txn_date or _today(world),
        payment_method=payment_method,
        payment_number=payment_number,
        deposit_account_id=deposit_account,
        invoice_id=invoice_number,
        note=note,
        created_time=_now(world),
        last_updated_time=_now(world),
    )

    world.quickbooks.payments.append(payment)
    return json.dumps({"success": True, "payment": payment.to_display_dict(), "Id": payment.id})


def quickbooks_find_payment(
    world,
    customer: Optional[str] = None,
    payment_id: Optional[str] = None,
) -> str:
    """Find a payment in QuickBooks Online."""
    results = []
    for p in world.quickbooks.payments:
        if payment_id and p.id == payment_id:
            results.append(p)
        elif customer and (
            p.customer_id == customer
            or (p.customer_name and customer.lower() in p.customer_name.lower())
        ):
            results.append(p)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


def quickbooks_create_bill_payment(
    world,
    vendor: str = "",
    total_amount: str = "0",
    txn_date: Optional[str] = None,
    payment_method: Optional[str] = None,
    ap_account: Optional[str] = None,
    bank_account: Optional[str] = None,
    bill_id: Optional[str] = None,
    note: Optional[str] = None,
) -> str:
    """Pay a vendor bill in QuickBooks Online."""
    amt = Decimal(str(total_amount))

    v = world.quickbooks.get_vendor_by_id(vendor)
    if not v:
        v = world.quickbooks.find_vendor(name=vendor)

    bill_number = None
    if bill_id:
        for b in world.quickbooks.bills:
            if b.id == bill_id or b.doc_number == bill_id:
                b.balance = Decimal("0")
                bill_number = b.doc_number
                break
        if bill_number is None:
            bill_number = bill_id

    payment = QBPayment(
        customer_id=v.id if v else vendor,
        customer_name=v.display_name if v else vendor,
        total_amt=amt,
        bill_number=bill_number,
        txn_date=txn_date or _today(world),
        payment_method=payment_method,
        note=note,
        created_time=_now(world),
        last_updated_time=_now(world),
    )

    world.quickbooks.payments.append(payment)
    return json.dumps(
        {"success": True, "bill_payment": payment.to_display_dict(), "Id": payment.id}
    )




def quickbooks_create_credit_memo(
    world,
    invoice_number: str = "",
    amount: str = "0",
    reason: str = "",
) -> str:
    """Issue a credit memo in QuickBooks Online against an existing invoice."""
    inv = world.quickbooks.find_invoice(doc_number=invoice_number)
    if not inv:
        return json.dumps({"success": False, "error": f"Invoice {invoice_number} not found"})

    memo = QBCreditMemo(
        customer_name=inv.customer_name,
        invoice_number=invoice_number,
        amount=Decimal(str(amount)),
        reason=reason or None,
        txn_date=_today(world),
    )
    world.quickbooks.credit_memos.append(memo)
    return json.dumps(
        {"success": True, "credit_memo": memo.to_display_dict(), "Id": memo.id}
    )


def quickbooks_find_credit_memos(
    world,
    invoice_number: Optional[str] = None,
    customer_name: Optional[str] = None,
) -> str:
    """Find credit memos in QuickBooks Online."""
    results = world.quickbooks.find_credit_memos(
        invoice_number=invoice_number, customer_name=customer_name
    )
    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


def quickbooks_record_refund(
    world,
    invoice_number: str = "",
    amount: str = "0",
    payment_method: str = "",
) -> str:
    """Record a refund in QuickBooks Online against an existing invoice."""
    inv = world.quickbooks.find_invoice(doc_number=invoice_number)
    if not inv:
        return json.dumps({"success": False, "error": f"Invoice {invoice_number} not found"})

    refund = QBRefund(
        customer_name=inv.customer_name,
        invoice_number=invoice_number,
        amount=Decimal(str(amount)),
        payment_method=payment_method or None,
        txn_date=_today(world),
    )
    world.quickbooks.refunds.append(refund)
    return json.dumps({"success": True, "refund": refund.to_display_dict(), "Id": refund.id})


def quickbooks_find_refunds(
    world,
    invoice_number: Optional[str] = None,
    customer_name: Optional[str] = None,
) -> str:
    """Find refunds in QuickBooks Online."""
    results = world.quickbooks.find_refunds(
        invoice_number=invoice_number, customer_name=customer_name
    )
    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


def quickbooks_query(
    world,
    query: str = "",
) -> str:
    """Run a query against QuickBooks Online data."""
    q = query.strip().upper()

    results = []
    if "INVOICE" in q:
        results = [inv.to_display_dict() for inv in world.quickbooks.invoices]
    elif "BILL" in q:
        results = [b.to_display_dict() for b in world.quickbooks.bills]
    elif "PAYMENT" in q:
        results = [p.to_display_dict() for p in world.quickbooks.payments]
    elif "CUSTOMER" in q:
        results = [c.to_display_dict() for c in world.quickbooks.customers]
    elif "VENDOR" in q:
        results = [v.to_display_dict() for v in world.quickbooks.vendors]
    elif "ITEM" in q or "PRODUCT" in q:
        results = [i.to_display_dict() for i in world.quickbooks.items]
    elif "ESTIMATE" in q:
        results = [e.to_display_dict() for e in world.quickbooks.estimates]

    return json.dumps({"QueryResponse": results, "count": len(results)})




def quickbooks_find_product(
    world,
    name: Optional[str] = None,
    sku: Optional[str] = None,
) -> str:
    """Find a product or service in QuickBooks Online."""
    results = []
    for item in world.quickbooks.items:
        if name and name.lower() in item.name.lower():
            results.append(item)
        elif sku and item.sku and sku.lower() == item.sku.lower():
            results.append(item)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


def quickbooks_find_estimate(
    world,
    doc_number: Optional[str] = None,
    customer: Optional[str] = None,
) -> str:
    """Find an estimate in QuickBooks Online."""
    results = []
    for est in world.quickbooks.estimates:
        if doc_number and est.doc_number == doc_number:
            results.append(est)
        elif customer and (
            est.customer_id == customer
            or (est.customer_name and customer.lower() in est.customer_name.lower())
        ):
            results.append(est)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


def quickbooks_find_sales_receipt(
    world,
    doc_number: Optional[str] = None,
    customer: Optional[str] = None,
) -> str:
    """Find a sales receipt in QuickBooks Online."""
    results = []
    for sr in world.quickbooks.sales_receipts:
        if doc_number and sr.doc_number == doc_number:
            results.append(sr)
        elif customer and (
            sr.customer_id == customer
            or (sr.customer_name and customer.lower() in sr.customer_name.lower())
        ):
            results.append(sr)

    if results:
        return json.dumps(
            {"success": True, "found": True, "results": [r.to_display_dict() for r in results]}
        )
    return json.dumps({"success": True, "found": False, "results": []})


REQUIRED = {
    "quickbooks_create_bill": [("vendor",), ("amount",)],
    "quickbooks_create_bill_payment": [("vendor",), ("total_amount",)],
    "quickbooks_create_credit_memo": [("invoice_number",), ("amount",)],
    "quickbooks_create_customer": [("name", "display_name")],
    "quickbooks_create_invoice": [("customer", "customer_name"), ("line_amount",)],
    "quickbooks_create_payment": [("customer",), ("total_amount",)],
    "quickbooks_create_vendor": [("name",)],
    "quickbooks_record_refund": [("invoice_number",), ("amount",)],
    "quickbooks_update_vendor": [("vendor_id",)],
    "quickbooks_void_invoice": [("invoice",)],
}

TOOLS = {
    "quickbooks_create_customer": quickbooks_create_customer,
    "quickbooks_find_customer": quickbooks_find_customer,
    "quickbooks_create_vendor": quickbooks_create_vendor,
    "quickbooks_update_vendor": quickbooks_update_vendor,
    "quickbooks_find_vendor": quickbooks_find_vendor,
    "quickbooks_create_invoice": quickbooks_create_invoice,
    "quickbooks_void_invoice": quickbooks_void_invoice,
    "quickbooks_find_invoice": quickbooks_find_invoice,
    "quickbooks_create_bill": quickbooks_create_bill,
    "quickbooks_create_payment": quickbooks_create_payment,
    "quickbooks_find_payment": quickbooks_find_payment,
    "quickbooks_create_bill_payment": quickbooks_create_bill_payment,
    "quickbooks_create_credit_memo": quickbooks_create_credit_memo,
    "quickbooks_find_credit_memos": quickbooks_find_credit_memos,
    "quickbooks_record_refund": quickbooks_record_refund,
    "quickbooks_find_refunds": quickbooks_find_refunds,
    "quickbooks_query": quickbooks_query,
    "quickbooks_find_product": quickbooks_find_product,
    "quickbooks_find_estimate": quickbooks_find_estimate,
    "quickbooks_find_sales_receipt": quickbooks_find_sales_receipt,
}
