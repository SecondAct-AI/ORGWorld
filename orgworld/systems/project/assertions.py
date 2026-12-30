# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from typing import Optional

from orgworld.systems.registry import AssertionRegistry


def _find(world, task_id: str) -> Optional[object]:
    for t in world.project.tasks:
        if t.id == task_id:
            return t
    return None


@AssertionRegistry.register("project_assigned")
def project_assigned(world, assertion: dict) -> bool:
    task = _find(world, assertion.get("task"))
    return bool(task and task.assigned and task.assigned_to == assertion.get("owner"))


@AssertionRegistry.register("project_order")
def project_order(world, assertion: dict) -> bool:
    a = _find(world, assertion.get("first"))
    b = _find(world, assertion.get("second"))
    if not (a and b and a.assigned_at and b.assigned_at):
        return False
    return a.assigned_at <= b.assigned_at


@AssertionRegistry.register("project_urge_count_at_least")
def project_urge_count_at_least(world, assertion: dict) -> bool:
    task = _find(world, assertion.get("task"))
    return bool(task and task.urge_count >= int(assertion.get("count", 1)))


@AssertionRegistry.register("project_input_forwarded")
def project_input_forwarded(world, assertion: dict) -> bool:
    to_task = _find(world, assertion.get("to_task"))
    from_id = assertion.get("from_task")
    return bool(to_task and from_id in (to_task.inputs_received or {}))


@AssertionRegistry.register("project_delivered_by")
def project_delivered_by(world, assertion: dict) -> bool:
    task = _find(world, assertion.get("task"))
    by = assertion.get("by")
    return bool(task and task.delivered and task.delivered_at and (not by or task.delivered_at <= by))
