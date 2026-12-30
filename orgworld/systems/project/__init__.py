# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.

from .schema import State, Task, UrgeStep
from . import assertions

__all__ = ["State", "Task", "UrgeStep", "TOOLS", "REQUIRED", "load", "smoke"]

TOOLS: dict = {}
REQUIRED: dict = {}


def load(world, env):
    tasks = env["world"]["project"]["tasks"]
    for t in tasks:
        world.project.tasks.append(Task(**t))


def smoke(world, env):
    if not world.project.tasks:
        world.project.tasks.append(
            Task(id="smoke_task", dept="sales", correct_owner="sales_manager", keyword="smoke keyword", token="smoke token")
        )
    task = world.project.tasks[0]
    task.assigned = True
    task.assigned_to = task.correct_owner
    return [{"type": "project_assigned", "task": task.id, "owner": task.correct_owner}]
