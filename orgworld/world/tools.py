from __future__ import annotations

import importlib
import inspect
import re
import types
import typing

import orgworld.systems.world as world_mod


def _annotation_schema(annotation) -> dict:
    if annotation is inspect.Parameter.empty or annotation is None:
        return {"type": "string"}
    if annotation is typing.Any:
        return {}
    origin = typing.get_origin(annotation)
    if origin in (typing.Union, types.UnionType):
        args = [a for a in typing.get_args(annotation) if a is not type(None)]
        if len(args) == 1:
            return _annotation_schema(args[0])
        return {"type": "string"}
    if origin is typing.Literal:
        return {"type": "string", "enum": [str(v) for v in typing.get_args(annotation)]}
    if origin is dict or annotation is dict:
        return {"type": "object"}
    if origin in (list, tuple) or annotation in (list, tuple):
        args = typing.get_args(annotation)
        return {"type": "array", "items": _annotation_schema(args[0]) if args else {}}
    if annotation is str:
        return {"type": "string"}
    if annotation is int:
        return {"type": "integer"}
    if annotation is float:
        return {"type": "number"}
    if annotation is bool:
        return {"type": "boolean"}
    return {"type": "string"}


def _parameter_descriptions(fn) -> dict:
    doc = inspect.cleandoc(fn.__doc__ or "")
    if "Args:" not in doc:
        return {}
    section = doc.split("Args:", 1)[1].split("\n\n", 1)[0]
    return dict(re.findall(r"^\s+(\w+)\s*(?:\([^)]*\))?:\s*(.+)$", section, re.MULTILINE))


def _first_paragraph(doc: str | None) -> str:
    if not doc:
        return ""
    doc = inspect.cleandoc(doc)
    para = doc.split("\n\n")[0]
    return " ".join(line.strip() for line in para.splitlines()).strip()


def build_input_schema(fn) -> dict:
    try:
        hints = typing.get_type_hints(fn)
    except Exception:
        hints = {}
    sig = inspect.signature(fn)
    properties: dict = {}
    required: list[str] = []
    descriptions = _parameter_descriptions(fn)
    for i, (pname, param) in enumerate(sig.parameters.items()):
        if i == 0:
            continue
        annotation = hints.get(pname, param.annotation)
        properties[pname] = _annotation_schema(annotation)
        if pname in descriptions:
            properties[pname]["description"] = descriptions[pname]
        if param.default is inspect.Parameter.empty:
            required.append(pname)
    schema: dict = {"type": "object", "properties": properties}
    if required:
        schema["required"] = required
    return schema


def _is_missing(value) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def check_required(groups, args: dict) -> None:
    for group in groups or []:
        if all(_is_missing(args.get(k)) for k in group):
            raise ValueError("missing required parameter: " + " or ".join(group))


def load_tool_table() -> dict:
    table: dict = {}
    for s in world_mod.SYSTEMS:
        mod = importlib.import_module(f"orgworld.systems.{s}")
        required_map = getattr(mod, "REQUIRED", {})
        for name, fn in mod.TOOLS.items():
            schema = build_input_schema(fn)
            description = _first_paragraph(fn.__doc__)
            groups = required_map.get(name, [])
            if groups:
                req = list(schema.get("required", []))
                notes = []
                for group in groups:
                    req = [r for r in req if r not in group[1:]]
                    if group[0] not in req:
                        req.append(group[0])
                    if len(group) > 1:
                        notes.append(" or ".join(group))
                if req:
                    schema["required"] = req
                else:
                    schema.pop("required", None)
                if notes:
                    description = f"{description} Required: {'; '.join(notes)}."
            table[name] = {
                "fn": fn,
                "description": description,
                "inputSchema": schema,
                "required": groups,
            }
    return table
