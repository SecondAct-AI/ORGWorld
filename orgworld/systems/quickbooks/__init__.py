# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.
from decimal import Decimal

from orgworld.systems.quickbooks.schema import QuickBooksState as State
from orgworld.systems.quickbooks.tools import TOOLS, REQUIRED
from orgworld.systems.quickbooks import assertions

__all__ = ["State", "TOOLS", "load", "smoke"]


def load(world, env):
    from orgworld.systems.quickbooks.schema import QBCustomer, QBInvoice, QBVendor, QBBill, QBPayment

    def _balance(status: str, amount: Decimal) -> Decimal:
        return Decimal("0") if status in ("paid", "void", "voided") else amount

    qb = env.get("world", {}).get("quickbooks", {})

    for c in qb.get("customers", []):
        world.quickbooks.customers.append(
            QBCustomer(
                display_name=c.get("name", ""),
                email=c.get("email"),
            )
        )

    for inv in qb.get("invoices", []):
        amount = Decimal(str(inv.get("amount", 0)))
        status = (inv.get("status") or "").lower()
        voided = status in ("void", "voided")
        customers = [c for c in world.quickbooks.customers if c.display_name == inv.get("customer")]
        world.quickbooks.invoices.append(
            QBInvoice(
                doc_number=inv.get("number", ""),
                customer_name=inv.get("customer"),
                customer_id=customers[0].id if len(customers) == 1 else None,
                total_amt=amount,
                balance=_balance(status, amount),
                voided=voided,
                txn_date=inv.get("date") or "",
                due_date=inv.get("due_date"),
                terms=inv.get("terms"),
                message=inv.get("memo"),
                line_items=inv.get("line_items", []),
            )
        )

    for v in qb.get("vendors", []):
        world.quickbooks.vendors.append(
            QBVendor(
                display_name=v.get("name", ""),
                email=v.get("email"),
            )
        )

    for b in qb.get("bills", []):
        amount = Decimal(str(b.get("amount", 0)))
        status = (b.get("status") or "").lower()
        world.quickbooks.bills.append(
            QBBill(
                doc_number=b.get("number", ""),
                vendor_name=b.get("vendor"),
                total_amt=amount,
                balance=_balance(status, amount),
                line_amount=amount,
                txn_date=b.get("date") or "",
            )
        )

    for p in qb.get("payments", []):
        amount = Decimal(str(p.get("amount", 0)))
        world.quickbooks.payments.append(
            QBPayment(
                customer_name=p.get("customer") or p.get("vendor"),
                total_amt=amount,
                invoice_id=p.get("invoice") or p.get("bill"),
                txn_date=p.get("date") or "",
            )
        )

    from orgworld.systems.quickbooks.schema import QBCreditMemo, QBRefund
    for cm in qb.get("credit_memos", []):
        world.quickbooks.credit_memos.append(QBCreditMemo(
            customer_name=cm.get("customer"), invoice_number=cm.get("invoice"),
            amount=Decimal(str(cm.get("amount", 0))), reason=cm.get("reason"), txn_date=cm.get("date") or ""))
    for rf in qb.get("refunds", []):
        world.quickbooks.refunds.append(QBRefund(
            customer_name=rf.get("customer"), invoice_number=rf.get("invoice"),
            amount=Decimal(str(rf.get("amount", 0))), payment_method=rf.get("payment_method"), txn_date=rf.get("date") or ""))


def smoke(world, env):
    TOOLS["quickbooks_create_customer"](world, name="Smoke Test Customer", email="smoke@example.com")
    TOOLS["quickbooks_create_invoice"](
        world,
        customer_name="Smoke Test Customer",
        line_amount="123.45",
        number="SMOKE-0001",
    )
    TOOLS["quickbooks_create_credit_memo"](
        world,
        invoice_number="SMOKE-0001",
        amount="20.00",
        reason="Smoke test credit",
    )
    return [
        {"type": "qb_customer_exists", "name": "Smoke Test Customer"},
        {"type": "qb_invoice_exists", "customer": "Smoke Test Customer", "amount": "123.45"},
        {"type": "qb_credit_exists", "invoice": "SMOKE-0001", "amount": "20.00"},
    ]
