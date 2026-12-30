# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from orgworld.systems._utils import loose_equal
from orgworld.systems.registry import AssertionRegistry

_FIELD_ALIASES = {"manager": "manager_id"}


def _get_field(emp, field):
    attr = _FIELD_ALIASES.get(field, field)
    return getattr(emp, attr, None)


def _find_by_email(world, email):
    if not email:
        return None
    email_l = str(email).strip().lower()
    for emp in world.bamboohr.employees.values():
        if (emp.email or "").strip().lower() == email_l:
            return emp
    return None


@AssertionRegistry.register("bh_field_equals")
def bh_field_equals(world, assertion) -> bool:
    emp = _find_by_email(world, assertion.get("email"))
    if emp is None:
        return False
    field = assertion.get("field")
    if not field:
        return False
    return loose_equal(_get_field(emp, field), assertion.get("value"))


@AssertionRegistry.register("bh_employee_exists")
def bh_employee_exists(world, assertion) -> bool:
    emp = _find_by_email(world, assertion.get("email"))
    if emp is None:
        return False
    fields = assertion.get("fields") or {}
    for field, value in fields.items():
        if not loose_equal(_get_field(emp, field), value):
            return False
    return True


@AssertionRegistry.register("bh_employee_absent")
def bh_employee_absent(world, assertion) -> bool:
    return _find_by_email(world, assertion.get("email")) is None
