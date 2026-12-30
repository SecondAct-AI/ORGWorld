from __future__ import annotations

import json
import pathlib

from .schema import State, DriveFolder, DriveFile
from .tools import TOOLS
from . import assertions
from ._helpers import next_id

__all__ = ["State", "TOOLS", "load", "smoke"]

_RECIPE_DIR = pathlib.Path(__file__).resolve().parents[2]
_HANDBOOK_DIR = _RECIPE_DIR.parent / "handbook"


def _domain_placeholder() -> str:
    settings = json.loads((_RECIPE_DIR / "settings.json").read_text())
    return settings["domain_placeholder"]


def load(world, env) -> None:
    state = world.google_drive
    domain_placeholder = _domain_placeholder()
    real_domain = env.get("company", {}).get("domain", domain_placeholder)
    now = world.meta.current_time

    root_id = next_id([f.id for f in state.folders], "folder")
    state.folders.append(DriveFolder(id=root_id, name="Company Handbook", parent_id=None))

    if not _HANDBOOK_DIR.is_dir():
        raise FileNotFoundError(f"company handbook not found: {_HANDBOOK_DIR}")

    for sub_dir in sorted(p for p in _HANDBOOK_DIR.iterdir() if p.is_dir()):
        sub_id = next_id([f.id for f in state.folders], "folder")
        state.folders.append(DriveFolder(id=sub_id, name=sub_dir.name, parent_id=root_id))
        for md_file in sorted(sub_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8").replace(domain_placeholder, real_domain)
            file_id = next_id([f.id for f in state.files], "file")
            state.files.append(
                DriveFile(
                    id=file_id,
                    name=md_file.stem,
                    folder_id=sub_id,
                    content=content,
                    modified_at=now,
                )
            )


def smoke(world, env) -> list:
    TOOLS["drive_create_file"](
        world,
        name="Smoke Test Note",
        folder="General",
        content="This is a smoke test note.",
    )
    return [
        {
            "type": "drive_file_exists",
            "name": "Smoke Test Note",
            "folder": "General",
            "content_contains": "smoke test note",
        },
    ]
