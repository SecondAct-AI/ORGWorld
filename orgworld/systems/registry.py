# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import hashlib
import json
from typing import Any, Callable

AssertionHandler = Callable[[Any, dict], bool]

_SCORING_ONLY_KEYS = ("before", "after", "transient", "penalty", "until")


def assertion_key(assertion: dict) -> str:
    body = {k: v for k, v in assertion.items() if k not in _SCORING_ONLY_KEYS}
    raw = json.dumps(body, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]

def assertion_nodes(assertions):
    for assertion in assertions:
        yield assertion
        if assertion.get("type") == "all_of":
            yield from assertion_nodes(assertion.get("assertions") or [])


UNRESOLVED = "\u0000unresolved\u0000"


def resolve_cell_refs(world, obj):
    if isinstance(obj, dict):
        if "$qb_invoice" in obj and len(obj) == 1:
            from orgworld.systems._utils import loose_equal
            cands = [i for i in world.quickbooks.invoices if loose_equal(i.customer_name or i.customer_id, obj["$qb_invoice"])]
            return cands[-1].doc_number if cands else UNRESOLVED
        if "$qb_bill" in obj and len(obj) == 1:
            from orgworld.systems._utils import loose_equal
            cands = [b for b in world.quickbooks.bills if loose_equal(b.vendor_name, obj["$qb_bill"])]
            return cands[-1].doc_number if cands else UNRESOLVED
        if "$cell" in obj and len(obj) == 1:
            from orgworld.systems._utils import rows_where
            spec = obj["$cell"]
            rows = rows_where(world, spec.get("sheet"), spec.get("where") or {})
            col = spec.get("column")
            for row in rows:
                for k, v in row.items():
                    if str(k).strip().lower() == str(col).strip().lower() and v not in (None, ""):
                        return v
            return UNRESOLVED
        return {k: resolve_cell_refs(world, v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_cell_refs(world, v) for v in obj]
    return obj


class AssertionRegistry:
    _handlers: dict[str, AssertionHandler] = {}

    @classmethod
    def register(cls, assertion_type: str):
        def decorator(fn: AssertionHandler) -> AssertionHandler:
            cls._handlers[assertion_type] = fn
            return fn

        return decorator

    @classmethod
    def check(cls, world, assertion: dict) -> bool:
        handler = cls._handlers.get(assertion["type"])
        if handler is None:
            raise ValueError(f"Unknown assertion type: {assertion['type']}")
        return handler(world, resolve_cell_refs(world, assertion))


@AssertionRegistry.register("any_of")
def any_of(world, assertion: dict) -> bool:
    members = assertion.get("assertions") or []
    if not members:
        raise ValueError("any_of requires at least one assertion")
    return any(AssertionRegistry.check(world, m) for m in members)


@AssertionRegistry.register("all_of")
def all_of(world, assertion: dict) -> bool:
    members = assertion.get("assertions") or []
    if not members:
        raise ValueError("all_of requires at least one assertion")
    return all(AssertionRegistry.check(world, m) for m in members)
