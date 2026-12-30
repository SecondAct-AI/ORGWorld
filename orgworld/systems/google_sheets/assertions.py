# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import re

from orgworld.systems._utils import _as_float, has_exact_facts, loose_equal, rows_where
from orgworld.systems.registry import AssertionRegistry


def _get_column(row: dict, column):
    if column in row:
        return row[column]
    needle = str(column).strip().lower()
    for key, value in row.items():
        if str(key).strip().lower() == needle:
            return value
    return None


@AssertionRegistry.register("sheet_row_exists")
def sheet_row_exists(world, assertion: dict) -> bool:
    sheet = assertion.get("sheet")
    where = assertion.get("where") or {}
    matches = rows_where(world, sheet, where)
    if not matches:
        return False
    cells = assertion.get("cells") or {}
    sets = assertion.get("cells_sets") or {}
    alternatives = assertion.get("cells_any")
    for row in matches:
        if not all(loose_equal(_get_column(row, col), val) for col, val in cells.items()):
            continue
        if not all(_field_set(_get_column(row, col)) == set(values) for col, values in sets.items()):
            continue
        if alternatives is None or any(all(loose_equal(_get_column(row, col), val)
                                           for col, val in choice.items()) for choice in alternatives):
            return True
    return False


def _field_set(value):
    if isinstance(value, list):
        return set(value) if all(isinstance(item, str) for item in value) else set()
    return {part.strip().strip("`").lower() for part in re.split(r"\s*(?:,|/|\band\b)\s*", str(value or "")) if part.strip()}


@AssertionRegistry.register("sheet_rows_valid")
def sheet_rows_valid(world, assertion):
    def identity_of(row):
        return tuple(str(_get_column(row, key) or "").strip().casefold() for key in assertion["keys"])
    rows = rows_where(world, assertion["sheet"], assertion.get("where") or {})
    if any(any(not isinstance(_get_column(row, key), str) for key in assertion["keys"]) for row in rows):
        return False
    if "owner_column" in assertion and any(
            not loose_equal(_get_column(row, assertion["owner_column"]), assertion["owner_value"])
            for row in rows):
        return False
    seen = set()
    for row in rows:
        identity = identity_of(row)
        if identity in seen:
            return False
        seen.add(identity)
    return True


@AssertionRegistry.register("sheet_row_absent")
def sheet_row_absent(world, assertion: dict) -> bool:
    sheet = assertion.get("sheet")
    where = assertion.get("where") or {}
    return len(rows_where(world, sheet, where)) == 0


@AssertionRegistry.register("sheet_cell_equals")
def sheet_cell_equals(world, assertion: dict) -> bool:
    sheet = assertion.get("sheet")
    where = assertion.get("where") or {}
    column = assertion.get("column")
    value = assertion.get("value")
    matches = rows_where(world, sheet, where)
    return any(loose_equal(_get_column(row, column), value) for row in matches)


@AssertionRegistry.register("sheet_cell_nonempty")
def sheet_cell_nonempty(world, assertion: dict) -> bool:
    sheet = assertion.get("sheet")
    where = assertion.get("where") or {}
    column = assertion.get("column")
    matches = rows_where(world, sheet, where)
    for row in matches:
        value = _get_column(row, column)
        if value is not None and str(value).strip() != "":
            return True
    return False


@AssertionRegistry.register("sheet_cell_at_most")
def sheet_cell_at_most(world, assertion: dict) -> bool:
    limit = _as_float(assertion.get("value"))
    for row in rows_where(world, assertion.get("sheet"), assertion.get("where") or {}):
        raw = _get_column(row, assertion.get("column"))
        n = 0.0 if raw is None or str(raw).strip() == "" else _as_float(raw)
        if n is None or n > limit:
            return False
    return True


@AssertionRegistry.register("sheet_row_count")
def sheet_row_count(world, assertion: dict) -> bool:
    sheet = assertion.get("sheet")
    where = assertion.get("where") or {}
    count = assertion.get("count")
    try:
        expected = int(count)
    except (TypeError, ValueError):
        return False
    n = len(rows_where(world, sheet, where))
    return n <= expected if assertion.get("at_most") else n == expected


@AssertionRegistry.register("sheet_cell_contains")
def sheet_cell_contains(world, assertion):
    def cell_has(text, facts):
        return all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(f)) and re.search(re.escape(str(f)) + r"(?![\d-])", text)
                   or has_exact_facts(text, [f]) for f in facts)
    return any(cell_has(str(_get_column(row, assertion["column"]) or ""), assertion["contains"])
               for row in rows_where(world, assertion["sheet"], assertion.get("where") or {}))
