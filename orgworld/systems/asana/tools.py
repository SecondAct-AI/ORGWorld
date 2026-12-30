# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
from typing import Literal, Optional

from orgworld.systems._utils import safe_contains


def _project_id_for(world, project: Optional[str]) -> Optional[str]:
    if project is None:
        return None
    p = world.asana.get_project_by_name(project)
    if p is not None:
        return p.id
    for p in world.asana.projects:
        if p.id == project:
            return p.id
    return None


def _matches(world, task, project=None, assignee=None, status=None, name_contains=None, notes_contains=None) -> bool:
    if project is not None:
        pid = _project_id_for(world, project)
        if task.project_id != pid:
            return False
    if assignee is not None and task.assignee != assignee:
        return False
    if status is not None and task.status != status:
        return False
    if name_contains is not None and not safe_contains(task.name, name_contains):
        return False
    if notes_contains is not None and not safe_contains(task.notes, notes_contains):
        return False
    return True




def asana_list_projects(world) -> str:
    """List all Asana projects.

    Returns:
        JSON string with the list of projects.
    """
    return json.dumps({"projects": [p.model_dump() for p in world.asana.projects]})


def asana_get_task(world, task_id: str) -> str:
    """Get a single task by id.

    Args:
        task_id: The task id.

    Returns:
        JSON string with the task, or an error if not found.
    """
    task = world.asana.get_task_by_id(task_id)
    if task is None:
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})
    return json.dumps({"success": True, "task": task.model_dump()})


def asana_find_tasks(
    world,
    project: Optional[str] = None,
    assignee: Optional[str] = None,
    status: Optional[Literal["open", "completed"]] = None,
    name_contains: Optional[str] = None,
    notes_contains: Optional[str] = None,
) -> str:
    """Find tasks matching the given filters (all filters are optional and AND-ed together).

    Args:
        project: Project name or id to filter by.
        assignee: Employee id to filter by.
        status: Task status to filter by ("open" or "completed").
        name_contains: Case-insensitive substring the task name must contain.
        notes_contains: Case-insensitive substring the task notes must contain.

    Returns:
        JSON string with the list of matching tasks.
    """
    project, assignee, status = project or None, assignee or None, status or None
    name_contains, notes_contains = name_contains or None, notes_contains or None
    matches = [
        t
        for t in world.asana.tasks
        if _matches(
            world,
            t,
            project=project,
            assignee=assignee,
            status=status,
            name_contains=name_contains,
            notes_contains=notes_contains,
        )
    ]
    return json.dumps({"tasks": [t.model_dump() for t in matches]})




def asana_create_task(
    world,
    name: str,
    assignee: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: Optional[Literal["Low", "Medium", "High"]] = None,
    project: Optional[str] = None,
    notes: str = "",
) -> str:
    """Create a new task.

    Args:
        name: Task name (required).
        assignee: Employee id to assign the task to.
        due_date: Due date, "YYYY-MM-DD".
        priority: Task priority ("Low", "Medium", "High").
        project: Project name or id to file the task under.
        notes: Free-text notes.

    Returns:
        JSON string with the created task.
    """
    from orgworld.systems.asana.state import AsanaTask

    task = AsanaTask(
        id=world.asana.next_task_id(),
        name=name,
        project_id=_project_id_for(world, project),
        assignee=assignee,
        due_date=due_date,
        priority=priority,
        notes=notes or "",
        created_at=world.meta.current_time,
    )
    world.asana.tasks.append(task)
    return json.dumps({"success": True, "task": task.model_dump()})


def asana_update_task(
    world,
    task_id: str,
    name: Optional[str] = None,
    assignee: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: Optional[Literal["Low", "Medium", "High"]] = None,
    notes: Optional[str] = None,
) -> str:
    """Update fields on an existing task. Only the provided fields are changed.

    Args:
        task_id: The task id to update (required).
        name: New task name.
        assignee: New assignee employee id.
        due_date: New due date, "YYYY-MM-DD".
        priority: New priority.
        notes: New notes text (replaces existing notes).

    Returns:
        JSON string with the updated task, or an error if not found.
    """
    task = world.asana.get_task_by_id(task_id)
    if task is None:
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})
    if name is not None:
        task.name = name
    if assignee is not None:
        task.assignee = assignee
    if due_date is not None:
        task.due_date = due_date
    if priority is not None:
        task.priority = priority
    if notes is not None:
        task.notes = notes
    return json.dumps({"success": True, "task": task.model_dump()})


def asana_complete_task(world, task_id: str) -> str:
    """Mark a task as completed.

    Args:
        task_id: The task id to complete (required).

    Returns:
        JSON string with the updated task, or an error if not found.
    """
    task = world.asana.get_task_by_id(task_id)
    if task is None:
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})
    task.status = "completed"
    task.completed_at = world.meta.current_time
    return json.dumps({"success": True, "task": task.model_dump()})


def asana_add_comment(world, task_id: str, text: str) -> str:
    """Add a comment to a task.

    Args:
        task_id: The task id to comment on (required).
        text: Comment text (required).

    Returns:
        JSON string with the updated task, or an error if not found.
    """
    from orgworld.systems.asana.state import AsanaComment

    task = world.asana.get_task_by_id(task_id)
    if task is None:
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})
    comment = AsanaComment(author="assistant", text=text, created_at=world.meta.current_time)
    task.comments = task.comments + [comment]
    return json.dumps({"success": True, "task": task.model_dump()})


def asana_create_task_from_template(
    world,
    template_name: str,
    assignee: Optional[str] = None,
    due_date: Optional[str] = None,
    name: Optional[str] = None,
) -> str:
    """Create a parent task from a template, with one subtask per checklist item.

    Args:
        template_name: Name of the template, e.g. "Onboarding Template".
        assignee: Employee id to assign the parent task (and its subtasks) to.
        due_date: Due date for the parent task, "YYYY-MM-DD".
        name: Name for the parent task. Defaults to the template's name.

    Returns:
        JSON string with the parent task and its subtasks, or an error if the
        template is not found.
    """
    from orgworld.systems.asana.state import AsanaTask

    template = world.asana.get_template_by_name(template_name)
    if template is None:
        return json.dumps({"success": False, "error": f"Template {template_name} not found"})

    parent = AsanaTask(
        id=world.asana.next_task_id(),
        name=name or template.name,
        assignee=assignee,
        due_date=due_date,
        created_at=world.meta.current_time,
    )
    world.asana.tasks.append(parent)

    subtasks = []
    for item in template.checklist:
        sub = AsanaTask(
            id=world.asana.next_task_id(),
            name=item,
            parent_id=parent.id,
            assignee=assignee,
            due_date=due_date,
            created_at=world.meta.current_time,
        )
        world.asana.tasks.append(sub)
        subtasks.append(sub)

    return json.dumps(
        {
            "success": True,
            "task": parent.model_dump(),
            "subtasks": [s.model_dump() for s in subtasks],
        }
    )


TOOLS = {
    "asana_list_projects": asana_list_projects,
    "asana_get_task": asana_get_task,
    "asana_find_tasks": asana_find_tasks,
    "asana_create_task": asana_create_task,
    "asana_update_task": asana_update_task,
    "asana_complete_task": asana_complete_task,
    "asana_add_comment": asana_add_comment,
    "asana_create_task_from_template": asana_create_task_from_template,
}
