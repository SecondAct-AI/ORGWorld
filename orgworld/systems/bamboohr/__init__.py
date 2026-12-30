# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

from .state import Employee, State
from .tools import TOOLS
from . import assertions

__all__ = ["State", "Employee", "TOOLS", "load", "smoke"]


def load(world, env):
    people_by_email = {p["email"]: p["id"] for p in env.get("people", [])}
    emps = env.get("world", {}).get("bamboohr", {}).get("employees", [])
    for e in emps:
        email = e["email"]
        employee_id = people_by_email.get(email) or email.split("@")[0]
        world.bamboohr.employees[employee_id] = Employee(
            id=employee_id,
            name=e["name"],
            email=email,
            title=e["title"],
            department=e["department"],
            manager_id=e.get("manager"),
            status=e.get("status", "Active"),
            employment_type=e.get("employment_type", "Employee"),
            hire_date=e["hire_date"],
            termination_date=e.get("termination_date"),
            salary=e.get("salary"),
            benefits_tier=e.get("benefits_tier"),
            phone=e.get("phone"),
        )


def smoke(world, env):
    from .tools import bamboohr_create_employee, bamboohr_set_status

    if not world.bamboohr.employees:
        bamboohr_create_employee(
            world,
            name="Smoke Employee",
            email="smoke-employee@example.com",
            title="Smoke Tester",
            department="Ops",
            hire_date="2026-01-01",
            employee_id="smoke-emp",
        )

    candidates = sorted(
        eid for eid, e in world.bamboohr.employees.items() if e.status != "On Leave"
    )
    employee_id = candidates[0] if candidates else sorted(world.bamboohr.employees.keys())[0]
    email = world.bamboohr.employees[employee_id].email
    bamboohr_set_status(world, employee_id, "On Leave")
    return [
        {
            "type": "bh_field_equals",
            "email": email,
            "field": "status",
            "value": "On Leave",
        },
        {
            "type": "bh_employee_exists",
            "email": email,
            "fields": {"status": "On Leave"},
        },
    ]
