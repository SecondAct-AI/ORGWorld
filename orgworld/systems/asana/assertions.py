# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems._utils import has_all, loose_equal, person
from orgworld.systems.registry import AssertionRegistry


def _task_text(task) -> str:
    return f"{task.name or ''} {task.notes or ''}"


def _person_id(world, ref):
    p = person(world, ref)
    return p["id"] if p else None


def _assignee_matches(world, task, assignee_ref) -> bool:
    if not assignee_ref:
        return True
    wanted = _person_id(world, assignee_ref)
    if wanted is None:
        return False
    return _person_id(world, task.assignee) == wanted


def _project_matches(world, task, project_ref) -> bool:
    if not project_ref:
        return True
    needle = str(project_ref).strip().lower()
    task_project = next((p for p in world.asana.projects if p.id == task.project_id), None)
    if task_project is None:
        return False
    return (task_project.name or "").strip().lower() == needle


def _due_matches(task, due_ref) -> bool:
    if not due_ref:
        return True
    if not task.due_date:
        return False
    return str(task.due_date)[:10] == str(due_ref)[:10]


def _priority_matches(task, priority_ref) -> bool:
    if priority_ref is None:
        return True
    return loose_equal(task.priority, priority_ref)


def _task_matches(world, task, assertion) -> bool:
    if not (_assignee_matches(world, task, assertion.get("assignee"))
            and _project_matches(world, task, assertion.get("project"))
            and _due_matches(task, assertion.get("due"))
            and _priority_matches(task, assertion.get("priority"))):
        return False
    if assertion.get("status") is not None and not loose_equal(task.status, assertion["status"]):
        return False
    if assertion.get("unassigned") is True and task.assignee:
        return False
    if assertion.get("contains") is not None and not has_all(_task_text(task), assertion["contains"]):
        return False
    template_name = assertion.get("template")
    if template_name is not None:
        from collections import Counter

        template = next((t for t in world.asana.templates if loose_equal(t.name, template_name)), None)
        if template is None or not template.checklist:
            return False
        normalize = lambda text: " ".join(str(text).lower().split())
        required = Counter(normalize(item) for item in template.checklist)
        actual = Counter(normalize(child.name) for child in world.asana.tasks if child.parent_id == task.id)
        if any(actual[name] < count for name, count in required.items()):
            return False
    return True


@AssertionRegistry.register("asana_task_exists")
def asana_task_exists(world, assertion) -> bool:
    return any(_task_matches(world, task, assertion) for task in world.asana.tasks)


@AssertionRegistry.register("asana_task_absent")
def asana_task_absent(world, assertion) -> bool:
    contains = assertion.get("contains")
    for task in world.asana.tasks:
        if has_all(_task_text(task), contains):
            return False
    return True


@AssertionRegistry.register("asana_task_count")
def asana_task_count(world, assertion) -> bool:
    return sum(_task_matches(world, task, assertion) for task in world.asana.tasks) == assertion["count"]


@AssertionRegistry.register("asana_task_has_comment")
def asana_task_has_comment(world, assertion) -> bool:
    contains = assertion.get("contains")
    comment_contains = assertion.get("comment_contains")
    for task in world.asana.tasks:
        if contains is not None and not has_all(_task_text(task), contains):
            continue
        for comment in task.comments:
            if comment_contains is None or has_all(comment.text, comment_contains):
                return True
    return False


@AssertionRegistry.register("asana_task_unassigned")
def asana_task_unassigned(world, assertion) -> bool:
    contains = assertion.get("contains") or []
    for task in world.asana.tasks:
        if contains and not has_all(_task_text(task), contains):
            continue
        if not getattr(task, "assignee_id", None) and not getattr(task, "assignee", None):
            return True
    return False
