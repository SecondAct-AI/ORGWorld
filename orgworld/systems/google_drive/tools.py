from __future__ import annotations

import json
from typing import Optional

from .schema import DriveFile, DriveFolder
from ._helpers import next_id, resolve_folder, file_full_path, resolve_file


def _folder_to_dict(state, f: DriveFolder) -> dict:
    from ._helpers import folder_path

    return {"id": f.id, "name": f.name, "parent_id": f.parent_id, "path": folder_path(state, f.id)}


def _file_to_dict(state, fl: DriveFile, include_content: bool = False) -> dict:
    d = {
        "id": fl.id,
        "name": fl.name,
        "folder_id": fl.folder_id,
        "path": file_full_path(state, fl),
        "mime_type": fl.mime_type,
        "modified_at": fl.modified_at,
    }
    if include_content:
        d["content"] = fl.content
    return d


def drive_list_folder(world, folder_id: Optional[str] = None, path: Optional[str] = None) -> str:
    """List the direct subfolders and files of a folder. Give folder_id or path; neither lists the root."""
    state = world.google_drive
    target = folder_id if folder_id is not None else path
    folder_obj = resolve_folder(state, target) if target is not None else None
    fid = folder_obj.id if folder_obj is not None else None
    if target is not None and folder_obj is None:
        return json.dumps({"error": f"folder not found: {target}"})
    subfolders = [_folder_to_dict(state, f) for f in state.folders if f.parent_id == fid]
    files = [_file_to_dict(state, fl) for fl in state.files if fl.folder_id == fid]
    return json.dumps({"folders": subfolders, "files": files})


def drive_find_files(world, name_contains: Optional[str] = None, folder=None) -> str:
    """Find files whose name contains the given text (case-insensitive); folder optionally limits the search to one folder (by name or path)."""
    state = world.google_drive
    folder_obj = resolve_folder(state, folder) if folder is not None else None
    if folder is not None and folder_obj is None:
        return json.dumps({"error": f"folder not found: {folder}"})
    needle = (name_contains or "").lower()
    results = []
    for fl in state.files:
        if folder_obj is not None and fl.folder_id != folder_obj.id:
            continue
        if needle and needle not in fl.name.lower():
            continue
        results.append(_file_to_dict(state, fl))
    return json.dumps({"files": results})


def drive_get_file(world, file_id: str) -> str:
    """Get one file with its full content by id or name/path. Use this to read the handbooks."""
    state = world.google_drive
    fl = next((f for f in state.files if f.id == file_id), None)
    if fl is None:
        fl = resolve_file(state, file_id)
    if fl is None:
        return json.dumps({"error": f"file not found: {file_id}"})
    return json.dumps(_file_to_dict(state, fl, include_content=True))


def drive_create_file(world, name: str, folder=None, content: str = "") -> str:
    """Create a file. folder may be a folder id, path or folder name; omitted means the root."""
    state = world.google_drive
    folder_obj = resolve_folder(state, folder) if folder is not None else None
    if folder is not None and folder_obj is None:
        return json.dumps({"error": f"folder not found: {folder}"})
    fid = next_id([f.id for f in state.files], "file")
    fl = DriveFile(
        id=fid,
        name=name,
        folder_id=folder_obj.id if folder_obj is not None else None,
        content=content,
        modified_at=world.meta.current_time,
    )
    state.files.append(fl)
    return json.dumps(_file_to_dict(state, fl, include_content=True))


def drive_update_file(world, file_id: str, content: str) -> str:
    """Replace the content of an existing file. file_id may be an id or name/path."""
    state = world.google_drive
    fl = next((f for f in state.files if f.id == file_id), None)
    if fl is None:
        fl = resolve_file(state, file_id)
    if fl is None:
        return json.dumps({"error": f"file not found: {file_id}"})
    fl.content = content
    fl.modified_at = world.meta.current_time
    return json.dumps(_file_to_dict(state, fl, include_content=True))


TOOLS = {
    "drive_list_folder": drive_list_folder,
    "drive_find_files": drive_find_files,
    "drive_get_file": drive_get_file,
    "drive_create_file": drive_create_file,
    "drive_update_file": drive_update_file,
}
