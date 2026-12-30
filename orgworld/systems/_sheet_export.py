import json
import re

from orgworld.systems._utils import loose_equal, rows_where


def matches_sheet_export(world, text, spec):
    text = text.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*\n(.*?)\n```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1)
    try:
        submitted = json.loads(text, object_pairs_hook=_unique_keys)
    except (ValueError, RecursionError):
        return False
    expected = spec.get("rows")
    if expected is None:
        expected = rows_where(world, spec["sheet"], spec.get("where") or {})
    if not expected or not isinstance(submitted, list) or len(submitted) != len(expected):
        return False
    remaining = list(expected)
    for row in submitted:
        if not isinstance(row, dict):
            return False
        match = next((i for i, candidate in enumerate(remaining) if _same_row(row, candidate)), None)
        if match is None:
            return False
        remaining.pop(match)
    return True


def matches_json_object(text, expected):
    try:
        return json.loads(text.strip(), object_pairs_hook=_unique_keys) == expected
    except (ValueError, RecursionError):
        return False


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _same_row(left, right):
    def nonempty(row):
        return {key.strip().lower(): value for key, value in row.items() if value not in (None, "")}
    if len({key.strip().lower() for key in left}) != len(left):
        return False
    left, right = nonempty(left), nonempty(right)
    def equal(value, expected):
        if isinstance(expected, list):
            from orgworld.systems.google_sheets.assertions import _field_set
            return _field_set(value) == set(expected)
        return loose_equal(value, expected)
    return left.keys() == right.keys() and all(equal(value, right[key]) for key, value in left.items())
