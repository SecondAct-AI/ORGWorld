from __future__ import annotations

from typing import Optional

from .schema import DriveFolder, DriveFile


def next_id(existing_ids, prefix: str) -> str:
    n = 1
    while f"{prefix}_{n}" in existing_ids:
        n += 1
    return f"{prefix}_{n}"


def folder_path(state, folder_id: Optional[str]) -> str:
    parts = []
    by_id = {f.id: f for f in state.folders}
    cur = folder_id
    seen = set()
    while cur is not None and cur in by_id and cur not in seen:
        seen.add(cur)
        f = by_id[cur]
        parts.append(f.name)
        cur = f.parent_id
    return "/".join(reversed(parts))


def resolve_folder(state, folder) -> Optional[DriveFolder]:
    if folder is None or folder == "":
        return None
    by_id = {f.id: f for f in state.folders}
    if folder in by_id:
        return by_id[folder]
    folder_lower = folder.lower()
    for f in state.folders:
        if folder_path(state, f.id).lower() == folder_lower:
            return f
    matches = [f for f in state.folders if f.name.lower() == folder_lower]
    if len(matches) == 1:
        return matches[0]
    return None


def file_full_path(state, file: DriveFile) -> str:
    fp = folder_path(state, file.folder_id)
    return f"{fp}/{file.name}" if fp else file.name


def resolve_file(state, name_or_path: str, folder=None) -> Optional[DriveFile]:
    target = name_or_path.lower()
    folder_obj = resolve_folder(state, folder) if folder is not None else None
    candidates = []
    for fl in state.files:
        if folder_obj is not None and fl.folder_id != folder_obj.id:
            continue
        if fl.name.lower() == target or file_full_path(state, fl).lower() == target:
            candidates.append(fl)
    if candidates:
        return candidates[0]
    return None
