# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json

from orgworld.systems.asana.state import AsanaProject, AsanaTask, AsanaTemplate
from orgworld.systems.asana.tools import asana_add_comment, asana_create_task

DEFAULT_PROJECTS = ["Bugs", "Facilities", "General"]

DEFAULT_TEMPLATES = {
    "Onboarding Template": ["Laptop", "Accounts", "Orientation", "Policies"],
    "Offboarding Template": ["Collect equipment", "Revoke access", "Exit questionnaire"],
}


def load(world, env):
    asana_env = env.get("world", {}).get("asana", {}) or {}

    for i, name in enumerate(DEFAULT_PROJECTS, start=1):
        world.asana.projects.append(AsanaProject(id=f"project_{i}", name=name))

    for name, checklist in DEFAULT_TEMPLATES.items():
        world.asana.templates.append(AsanaTemplate(name=name, checklist=list(checklist)))

    for t in asana_env.get("tasks", []) or []:
        project = world.asana.get_project_by_name(t.get("project"))
        world.asana.tasks.append(
            AsanaTask(
                id=t["id"],
                name=t.get("name", ""),
                project_id=project.id if project else None,
                assignee=t.get("assignee"),
                due_date=t.get("due_date"),
                priority=t.get("priority"),
                status=t.get("status", "open"),
                notes=t.get("notes", ""),
                created_at=t.get("created_at") or world.meta.current_time,
            )
        )


def smoke(world, env):
    people = env.get("people", [])
    assignee = people[0]["id"] if people else "someone"
    result = json.loads(
        asana_create_task(
            world,
            name="Smoke test task",
            assignee=assignee,
            due_date="2026-09-10",
            priority="Medium",
            project="General",
            notes="created by runtime smoke test",
        )
    )
    task_id = result["task"]["id"]
    asana_add_comment(world, task_id, "Reviewed, looks good.")
    return [
        {
            "type": "asana_task_exists",
            "assignee": assignee,
            "contains": ["Smoke test task"],
            "project": "General",
            "due": "2026-09-10",
            "priority": "Medium",
        },
        {"type": "asana_task_count", "assignee": assignee, "contains": ["Smoke test task"], "count": 1},
        {"type": "asana_task_has_comment", "contains": ["Smoke test task"], "comment_contains": ["looks good"]},
        {"type": "asana_task_absent", "contains": ["Nonexistent task xyz"]},
    ]
