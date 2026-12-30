from __future__ import annotations

from orgworld.systems.registry import AssertionRegistry
from orgworld.systems._utils import has_all

from ._helpers import resolve_folder, resolve_file


@AssertionRegistry.register("drive_file_exists")
def drive_file_exists(world, assertion) -> bool:
    state = world.google_drive
    name = assertion.get("name") or assertion.get("path")
    if not name:
        return False
    folder = assertion.get("folder")
    if folder is not None and resolve_folder(state, folder) is None:
        return False
    fl = resolve_file(state, name, folder)
    if fl is None:
        return False
    content_contains = assertion.get("content_contains")
    if content_contains and not has_all(fl.content, content_contains):
        return False
    return True
