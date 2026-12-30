# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems.registry import AssertionRegistry
from orgworld.systems._utils import text_has, has_all, loose_equal


def _find_customer(world, name):
    if not name:
        return None
    for c in world.quickbooks.customers:
        if loose_equal(c.display_name, name):
            return c
    return None


def _find_invoice(world, number):
    if not number:
        return None
    for inv in world.quickbooks.invoices:
        if loose_equal(inv.doc_number, number):
            return inv
    return None


def _customer_invoices(world, customer):
    if not customer:
        return []
    return [inv for inv in world.quickbooks.invoices if loose_equal(inv.customer_name, customer)]


def _invoice_memo_text(inv):
    return " ".join(x for x in (inv.note, inv.message) if x)


def _bill_reference_text(bill):
    return " ".join(x for x in (bill.doc_number, bill.memo, bill.line_description) if x)


@AssertionRegistry.register("qb_invoice_exists")
def qb_invoice_exists(world, assertion):
    customer = assertion.get("customer")
    amount = assertion.get("amount")
    memo_contains = assertion.get("memo_contains")
    terms = assertion.get("terms")
    due = assertion.get("due")
    if not customer:
        return False
    invoices = _customer_invoices(world, customer)
    if assertion.get("count") is not None and len(invoices) != assertion["count"]:
        return False
    if assertion.get("active_count") is not None and sum(not i.voided for i in invoices) != assertion["active_count"]:
        return False
    for inv in invoices:
        status = "voided" if inv.voided else "paid" if inv.balance == 0 else "open"
        if assertion.get("status") is not None and status != assertion["status"]:
            continue
        if assertion.get("valid") and inv.voided:
            continue
        if amount is not None and not loose_equal(str(inv.total_amt), amount):
            continue
        if memo_contains and not has_all(_invoice_memo_text(inv), memo_contains):
            continue
        if due is not None and not loose_equal(inv.due_date, due):
            continue
        if terms is not None:
            effective_terms = inv.terms
            if not effective_terms:
                cust = _find_customer(world, inv.customer_name)
                effective_terms = cust.terms if cust else None
            if not loose_equal(effective_terms, terms):
                continue
        return True
    return False


@AssertionRegistry.register("qb_invoice_absent")
def qb_invoice_absent(world, assertion):
    customer = assertion.get("customer")
    if not customer:
        return False
    return len(_customer_invoices(world, customer)) == 0


@AssertionRegistry.register("qb_invoice_status")
def qb_invoice_status(world, assertion):
    number = assertion.get("number")
    want = str(assertion.get("status") or "").strip().lower()
    if want == "void":
        want = "voided"
    inv = _find_invoice(world, number)
    if not inv:
        return False
    if inv.voided:
        actual = "voided"
    elif inv.balance == 0:
        actual = "paid"
    else:
        actual = "open"
    return actual == want


@AssertionRegistry.register("qb_invoice_memo")
def qb_invoice_memo(world, assertion):
    customer = assertion.get("customer")
    contains = assertion.get("contains")
    present = assertion.get("present", True)
    invs = _customer_invoices(world, customer)
    any_match = any(has_all(_invoice_memo_text(inv), contains) for inv in invs)
    return any_match if present else not any_match


@AssertionRegistry.register("qb_customer_exists")
def qb_customer_exists(world, assertion):
    name = assertion.get("name")
    email = assertion.get("email")
    count = assertion.get("count")
    if not name:
        return False
    matches = [c for c in world.quickbooks.customers if loose_equal(c.display_name, name)]
    if email is not None:
        matches = [c for c in matches if loose_equal(c.email, email)]
    if count is not None:
        return loose_equal(len(matches), count)
    return len(matches) > 0


@AssertionRegistry.register("qb_credit_exists")
def qb_credit_exists(world, assertion):
    invoice = assertion.get("invoice")
    amount = assertion.get("amount")
    if not invoice:
        return False
    credits = [c for c in world.quickbooks.credit_memos if loose_equal(c.invoice_number, invoice)]
    if assertion.get("count") is not None and len(credits) != assertion["count"]:
        return False
    for cm in credits:
        if loose_equal(cm.invoice_number, invoice) and (
            amount is None or loose_equal(str(cm.amount), amount)
        ):
            return True
    return False


@AssertionRegistry.register("qb_credit_absent")
def qb_credit_absent(world, assertion):
    invoice = assertion.get("invoice")
    if not invoice:
        return False
    return not any(loose_equal(cm.invoice_number, invoice) for cm in world.quickbooks.credit_memos)


@AssertionRegistry.register("qb_refund_exists")
def qb_refund_exists(world, assertion):
    invoice = assertion.get("invoice")
    amount = assertion.get("amount")
    if not invoice:
        return False
    for r in world.quickbooks.refunds:
        if loose_equal(r.invoice_number, invoice) and (
            amount is None or loose_equal(str(r.amount), amount)
        ):
            return True
    return False


@AssertionRegistry.register("qb_refund_absent")
def qb_refund_absent(world, assertion):
    invoice = assertion.get("invoice")
    if not invoice:
        return False
    return not any(loose_equal(r.invoice_number, invoice) for r in world.quickbooks.refunds)


@AssertionRegistry.register("qb_bill_exists")
def qb_bill_exists(world, assertion):
    vendor = assertion.get("vendor")
    if not vendor:
        return False
    matches = [b for b in world.quickbooks.bills if loose_equal(b.vendor_name, vendor)]
    if assertion.get("number") is not None:
        matches = [b for b in matches if loose_equal(b.doc_number, assertion["number"])]
    if assertion.get("reference") is not None:
        matches = [b for b in matches if text_has(_bill_reference_text(b), assertion["reference"])]
    if assertion.get("count") is not None and len(matches) != assertion["count"]:
        return False
    return any(
        (assertion.get("amount") is None or loose_equal(b.total_amt, assertion["amount"]))
        and (assertion.get("txn_date") is None or loose_equal(b.txn_date, assertion["txn_date"]))
        for b in matches
    )


@AssertionRegistry.register("qb_bill_absent")
def qb_bill_absent(world, assertion):
    vendor = assertion.get("vendor")
    amount = assertion.get("amount")
    if not vendor:
        return False
    for b in world.quickbooks.bills:
        if loose_equal(b.vendor_name, vendor) and (
            amount is None or loose_equal(str(b.total_amt), amount)
        ):
            return False
    return True


def _since_open(world, records):
    opened_day = world.meta.opened_at[:10]
    return [r for r in records if not getattr(r, "txn_date", None) or r.txn_date >= opened_day]


@AssertionRegistry.register("qb_bill_count")
def qb_bill_count(world, assertion):
    return loose_equal(len(_since_open(world, world.quickbooks.bills)), assertion.get("count"))


@AssertionRegistry.register("qb_payment_count")
def qb_payment_count(world, assertion):
    payments = _since_open(world, world.quickbooks.payments)
    if assertion.get("vendor"):
        payments = [p for p in payments if loose_equal(p.customer_name, assertion["vendor"])]
    return loose_equal(len(payments), assertion.get("count"))


@AssertionRegistry.register("qb_payment_exists")
def qb_payment_exists(world, assertion):
    invoice, bill = assertion.get("invoice"), assertion.get("bill")
    vendor = assertion.get("vendor")
    target = None
    if invoice is None and bill is not None:
        candidates = [b for b in world.quickbooks.bills
            if loose_equal(b.doc_number, bill)
            and (vendor is None or loose_equal(b.vendor_name, vendor))]
        if len(candidates) != 1:
            return False
        target = candidates[0]
        if sum(b.id == target.id for b in world.quickbooks.bills) != 1:
            return False
    matches = []
    for payment in world.quickbooks.payments:
        if invoice is not None and not loose_equal(payment.invoice_id, invoice):
            continue
        if target is not None:
            if not any(loose_equal(value, target.doc_number) for value in (payment.bill_number, payment.invoice_id)):
                continue
            if not loose_equal(payment.customer_name, target.vendor_name):
                continue
        if vendor and not loose_equal(payment.customer_name, vendor):
            continue
        matches.append(payment)
    if assertion.get("count") is not None and len(matches) != assertion["count"]:
        return False
    return any(assertion.get("amount") is None or loose_equal(p.total_amt, assertion["amount"]) for p in matches)


@AssertionRegistry.register("qb_vendor_exists")
def qb_vendor_exists(world, assertion):
    name = assertion.get("name")
    if not name:
        return False
    matches = [v for v in world.quickbooks.vendors if loose_equal(v.display_name, name)]
    if assertion.get("count") is not None and len(matches) != assertion["count"]:
        return False
    return any(assertion.get("email") is None or loose_equal(v.email, assertion["email"]) for v in matches)


@AssertionRegistry.register("qb_vendor_absent")
def qb_vendor_absent(world, assertion):
    if not assertion.get("name"):
        return False
    return not qb_vendor_exists(world, assertion)
