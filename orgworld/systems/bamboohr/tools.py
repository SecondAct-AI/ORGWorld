# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from __future__ import annotations

import json
from typing import Any, Optional

from .state import Employee

_UNSET = object()


def _emp_dict(emp: Employee) -> dict:
    return emp.model_dump()


def bamboohr_get_employee(world, employee_id: str) -> str:
    emp = world.bamboohr.employees.get(employee_id)
    if emp is None:
        return json.dumps({"success": False, "error": f"employee not found: {employee_id}"})
    return json.dumps({"success": True, "employee": _emp_dict(emp)})


def bamboohr_find_employee(world, email: Optional[str] = None, name: Optional[str] = None) -> str:
    email, name = email or None, name or None
    results = []
    for emp in world.bamboohr.employees.values():
        if email is not None and emp.email.lower() != email.lower():
            continue
        if name is not None and emp.name.lower() != name.lower():
            continue
        results.append(_emp_dict(emp))
    return json.dumps({"success": True, "employees": results})


def bamboohr_list_employees(world, status: Optional[str] = None, department: Optional[str] = None) -> str:
    status, department = status or None, department or None
    results = []
    for emp in world.bamboohr.employees.values():
        if status is not None and emp.status != status:
            continue
        if department is not None and emp.department.lower() != department.lower():
            continue
        results.append(_emp_dict(emp))
    return json.dumps({"success": True, "employees": results})


def _gen_employee_id(world, name: str) -> str:
    base = "".join(ch.lower() if ch.isalnum() else "_" for ch in name).strip("_") or "employee"
    if base not in world.bamboohr.employees:
        return base
    i = 2
    while f"{base}_{i}" in world.bamboohr.employees:
        i += 1
    return f"{base}_{i}"


def bamboohr_create_employee(
    world,
    name: str,
    email: str,
    title: str,
    department: str,
    hire_date: str,
    employee_id: Optional[str] = None,
    manager_id: Optional[str] = None,
    status: str = "Active",
    employment_type: str = "Employee",
    termination_date: Optional[str] = None,
    salary: Optional[float] = None,
    phone: Optional[str] = None,
    address: Optional[str] = None,
    bank_account: Optional[str] = None,
    benefits_tier: Optional[str] = None,
) -> str:
    eid = employee_id or _gen_employee_id(world, name)
    if eid in world.bamboohr.employees:
        return json.dumps({"success": False, "error": f"employee already exists: {eid}"})
    emp = Employee(
        id=eid,
        name=name,
        email=email,
        title=title,
        department=department,
        manager_id=manager_id,
        status=status,
        employment_type=employment_type,
        hire_date=hire_date,
        termination_date=termination_date,
        salary=salary,
        phone=phone,
        address=address,
        bank_account=bank_account,
        benefits_tier=benefits_tier,
    )
    world.bamboohr.employees[eid] = emp
    return json.dumps({"success": True, "employee": _emp_dict(emp)})


def bamboohr_update_employee(
    world,
    employee_id: str,
    name: Any = _UNSET,
    email: Any = _UNSET,
    title: Any = _UNSET,
    department: Any = _UNSET,
    manager_id: Any = _UNSET,
    status: Any = _UNSET,
    employment_type: Any = _UNSET,
    hire_date: Any = _UNSET,
    termination_date: Any = _UNSET,
    salary: Any = _UNSET,
    phone: Any = _UNSET,
    address: Any = _UNSET,
    bank_account: Any = _UNSET,
    benefits_tier: Any = _UNSET,
) -> str:
    emp = world.bamboohr.employees.get(employee_id)
    if emp is None:
        return json.dumps({"success": False, "error": f"employee not found: {employee_id}"})
    updates = {
        "name": name,
        "email": email,
        "title": title,
        "department": department,
        "manager_id": manager_id,
        "status": status,
        "employment_type": employment_type,
        "hire_date": hire_date,
        "termination_date": termination_date,
        "salary": salary,
        "phone": phone,
        "address": address,
        "bank_account": bank_account,
        "benefits_tier": benefits_tier,
    }
    data = emp.model_dump()
    for field, value in updates.items():
        if value is not _UNSET:
            data[field] = value
    updated = Employee(**data)
    world.bamboohr.employees[employee_id] = updated
    return json.dumps({"success": True, "employee": _emp_dict(updated)})


def bamboohr_set_status(world, employee_id: str, status: str) -> str:
    emp = world.bamboohr.employees.get(employee_id)
    if emp is None:
        return json.dumps({"success": False, "error": f"employee not found: {employee_id}"})
    emp.status = status
    return json.dumps({"success": True, "employee": _emp_dict(emp)})


def bamboohr_set_termination_date(world, employee_id: str, date: str) -> str:
    emp = world.bamboohr.employees.get(employee_id)
    if emp is None:
        return json.dumps({"success": False, "error": f"employee not found: {employee_id}"})
    emp.termination_date = date
    return json.dumps({"success": True, "employee": _emp_dict(emp)})


TOOLS = {
    "bamboohr_get_employee": bamboohr_get_employee,
    "bamboohr_find_employee": bamboohr_find_employee,
    "bamboohr_list_employees": bamboohr_list_employees,
    "bamboohr_create_employee": bamboohr_create_employee,
    "bamboohr_update_employee": bamboohr_update_employee,
    "bamboohr_set_status": bamboohr_set_status,
    "bamboohr_set_termination_date": bamboohr_set_termination_date,
}
