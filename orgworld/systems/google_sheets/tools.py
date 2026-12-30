# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
from typing import Any, Optional

from orgworld.systems.google_sheets.schema import Row, generate_google_sheets_id



def _resolve_spreadsheet(world, spreadsheet: Optional[str]) -> tuple[str, Optional[str]]:
    spreadsheet = (spreadsheet or "").strip()
    if spreadsheet:
        return world.google_sheets._resolve_spreadsheet_id(spreadsheet), None
    spreadsheets = world.google_sheets.spreadsheets
    if len(spreadsheets) == 1:
        return spreadsheets[0].id, None
    if not spreadsheets:
        return "", "No spreadsheet exists in this world."
    return "", (
        f"spreadsheet is required: {len(spreadsheets)} spreadsheets exist "
        f"({', '.join(s.title for s in spreadsheets)})."
    )


def google_sheets_get_spreadsheet_by_id(
    world,
    spreadsheet: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    id: Optional[str] = None,
    includeGridData: bool = True,
) -> str:
    """
    Get a spreadsheet by ID. The company keeps all sheets in one spreadsheet;
    spreadsheet may be omitted -- the world's only spreadsheet is used.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        spreadsheet_id: Alias for spreadsheet.
        id: Alias for spreadsheet.
        includeGridData: Whether to include grid data in response.

    Returns:
        JSON string with spreadsheet details.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id or id)
    if error:
        return json.dumps({"error": error})
    spreadsheet_obj = world.google_sheets.get_spreadsheet_by_id(spreadsheet)
    if spreadsheet_obj:
        result = spreadsheet_obj.to_display_dict()
        worksheets = world.google_sheets.get_worksheets_for_spreadsheet(spreadsheet)
        result["worksheets"] = [
            {"id": ws.id, "title": ws.title, "headers": ws.headers} for ws in worksheets
        ]
        if not includeGridData:
            result.pop("cells", None)
        return json.dumps({"success": True, "spreadsheet": result})
    return json.dumps({"error": f"Spreadsheet with id '{spreadsheet}' not found"})




def google_sheets_find_worksheet(
    world,
    spreadsheet: Optional[str] = None,
    title: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    drive: Optional[str] = None,
) -> str:
    """
    Find a worksheet by title (case-insensitive). The company keeps all
    sheets in one spreadsheet; spreadsheet may be omitted -- the world's
    only spreadsheet is used.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        title: Worksheet title to search for (required).
        spreadsheet_id: Alias for spreadsheet.
        drive: Google Drive location.

    Returns:
        JSON string with matching worksheet.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    title = title or ""
    resolved_ws_id = world.google_sheets._resolve_worksheet_id(spreadsheet, title)
    worksheet = world.google_sheets.get_worksheet_by_id(spreadsheet, resolved_ws_id)
    if worksheet:
        return json.dumps({"success": True, "worksheet": worksheet.to_display_dict()})

    return json.dumps({"error": f"Worksheet '{title}' not found in spreadsheet '{spreadsheet}'"})


def google_sheets_list_worksheets(world) -> str:
    """
    List every worksheet in the company's spreadsheet, with each worksheet's
    columns and row count. The company keeps all sheets in one spreadsheet;
    use this first to see which worksheets exist (e.g. "PTO", "Do Not
    Contact") and what columns each has, then pass worksheet=<title> to the
    other google_sheets_* tools (spreadsheet may be omitted -- there is only
    one).

    Returns:
        JSON string: {"spreadsheet_id", "title", "worksheets": [
            {"id", "title", "columns", "row_count"}, ...
        ]}.
    """
    spreadsheets = world.google_sheets.spreadsheets
    if not spreadsheets:
        return json.dumps({"error": "No spreadsheet exists in this world."})
    spreadsheet = spreadsheets[0]
    worksheets = []
    for ws in world.google_sheets.get_worksheets_for_spreadsheet(spreadsheet.id):
        row_count = len(world.google_sheets.get_rows_for_worksheet(spreadsheet.id, ws.id))
        worksheets.append(
            {"id": ws.id, "title": ws.title, "columns": ws.headers, "row_count": row_count}
        )
    return json.dumps(
        {
            "spreadsheet_id": spreadsheet.id,
            "title": spreadsheet.title,
            "worksheets": worksheets,
        }
    )




def google_sheets_add_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
    drive: Optional[str] = None,
    timezone: bool = False,
    cells: Optional[Any] = None,
    values: Optional[Any] = None,
    row: Optional[Any] = None,
    row_data: Optional[Any] = None,
    fields: Optional[Any] = None,
) -> str:
    """
    Create a new row in a spreadsheet. The company keeps all sheets in one
    spreadsheet; spreadsheet may be omitted -- the world's only spreadsheet
    is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        spreadsheet_id: Alias for spreadsheet.
        worksheet_id: Alias for worksheet.
        drive: Google Drive location.
        timezone: Use spreadsheet timezone for date formatting.
        cells: JSON object of column name to value pairs, e.g. '{"Name": "John", "Age": "30"}'.
        values: Alias for cells.

    Returns:
        JSON string with created row details.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(
        spreadsheet, worksheet or worksheet_id or ""
    )
    cells = cells or values or row or row_data or fields
    cell_data: dict[str, Any] = {}
    if cells:
        if isinstance(cells, str):
            try:
                cells = json.loads(cells)
            except (json.JSONDecodeError, TypeError):
                return json.dumps({"error": "Invalid cells JSON format"})
        if isinstance(cells, dict):
            cell_data = cells
        elif isinstance(cells, (list, tuple)):
            ws = next((w for w in world.google_sheets.worksheets if w.id == worksheet), None)
            headers = list(getattr(ws, "headers", None) or [])
            if not headers:
                return json.dumps({"error": "values given as a list but the worksheet has no headers; pass cells as {column: value}"})
            if len(cells) > len(headers):
                return json.dumps({"error": f"{len(cells)} values but the worksheet has {len(headers)} columns: {headers}"})
            cell_data = {h: v for h, v in zip(headers, cells)}
        else:
            return json.dumps({"error": "cells must be a JSON object of column name to value"})

    existing_rows = world.google_sheets.get_rows_for_worksheet(spreadsheet, worksheet)
    int_row_ids = [r.row_id for r in existing_rows if isinstance(r.row_id, int)]
    next_row_id = max(int_row_ids, default=1) + 1

    new_row = Row(
        id=generate_google_sheets_id(),
        spreadsheet_id=spreadsheet,
        worksheet_id=worksheet,
        row_id=next_row_id,
        cells=cell_data,
        timezone=timezone,
    )

    world.google_sheets.rows.append(new_row)
    return json.dumps({"success": True, "row": new_row.to_display_dict()})


def google_sheets_append_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
    drive: Optional[str] = None,
    timezone: bool = False,
    cells: Optional[Any] = None,
    row: Optional[Any] = None,
    row_data: Optional[Any] = None,
    values: Optional[Any] = None,
    fields: Optional[Any] = None,
) -> str:
    """Alias for `google_sheets_add_row` (legacy name used by some tasks).
    spreadsheet may be omitted -- the world's only spreadsheet is used."""
    return google_sheets_add_row(
        world=world,
        spreadsheet=spreadsheet or spreadsheet_id or "",
        worksheet=worksheet or worksheet_id or "",
        drive=drive,
        timezone=timezone,
        cells=cells or row or row_data or values or fields,
    )


def google_sheets_get_row_by_id(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    row_id: int = 0,
    drive: Optional[str] = None,
) -> str:
    """
    Get a row by its row ID (row number). The company keeps all sheets in
    one spreadsheet; spreadsheet may be omitted -- the world's only
    spreadsheet is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        row_id: Row number to retrieve (required). Row 1 is typically headers.
        drive: Google Drive location.

    Returns:
        JSON string with row details.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet)
    row = world.google_sheets.get_row_by_id(spreadsheet, worksheet, row_id)
    if row:
        return json.dumps({"success": True, "row": row.to_display_dict()})
    return json.dumps({"error": f"Row {row_id} not found in worksheet '{worksheet}'"})


def _cell_matches(cell_value: Any, search_value: str) -> bool:
    if cell_value is None:
        return False
    if isinstance(cell_value, str):
        return cell_value.lower() == search_value.lower()
    if isinstance(cell_value, float) and cell_value == int(cell_value):
        cell_value = int(cell_value)
    return str(cell_value) == search_value


def google_sheets_lookup_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    lookup_key: str = "",
    lookup_value: str = "",
    drive: Optional[str] = None,
    lookup_key_support: Optional[str] = None,
    lookup_value_support: Optional[str] = None,
    bottom_up: bool = False,
    row_count: int = 10,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
) -> str:
    """
    Find or create a row by lookup criteria. The company keeps all sheets in
    one spreadsheet; spreadsheet may be omitted -- the world's only
    spreadsheet is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        lookup_key: Column to search in (required).
        lookup_value: Value to search for (required).
        drive: Google Drive location.
        lookup_key_support: Secondary column to search in.
        lookup_value_support: Secondary value to search for.
        bottom_up: Search from bottom of spreadsheet up.
        row_count: Maximum number of rows to return.

    Returns:
        JSON string with matching rows.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet or worksheet_id or "")
    rows = world.google_sheets.get_rows_for_worksheet(spreadsheet, worksheet)

    if bottom_up:
        rows = list(reversed(rows))

    results = []
    for row in rows:
        if not _cell_matches(row.cells.get(lookup_key), lookup_value):
            continue

        if lookup_key_support and lookup_value_support:
            if not _cell_matches(row.cells.get(lookup_key_support), lookup_value_support):
                continue

        results.append(row.to_display_dict())
        if len(results) >= row_count:
            break

    return json.dumps(
        {
            "success": True,
            "rows": results,
            "result_count": len(results),
        }
    )


def google_sheets_update_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    row: Optional[str] = None,
    row_id: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
    drive: Optional[str] = None,
    background_color: Optional[str] = None,
    text_color: Optional[str] = None,
    text_format_bold: bool = False,
    text_format_italic: bool = False,
    text_format_strikethrough: bool = False,
    cells: Optional[Any] = None,
) -> str:
    """
    Update a spreadsheet row. The company keeps all sheets in one
    spreadsheet; spreadsheet may be omitted -- the world's only spreadsheet
    is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        row: Row ID to update (required).
        drive: Google Drive location.
        background_color: Background color for the row.
        text_color: Text color for the row.
        text_format_bold: Bold text formatting.
        text_format_italic: Italic text formatting.
        text_format_strikethrough: Strikethrough text formatting.
        cells: JSON object of column name to value pairs to update, e.g. '{"Name": "Jane"}'.

    Returns:
        JSON string with updated row details.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet or worksheet_id or "")
    row = row or row_id or ""
    cell_data: dict[str, Any] = {}
    if cells:
        if isinstance(cells, dict):
            cell_data = cells
        else:
            try:
                cell_data = json.loads(cells)
            except (json.JSONDecodeError, TypeError):
                return json.dumps({"error": "Invalid cells JSON format"})
    if not isinstance(cell_data, dict):
        return json.dumps({"error": "cells must be a JSON object of column name to value"})

    try:
        row_key: Any = int(row)
    except (ValueError, TypeError):
        row_key = row
    row_obj = world.google_sheets.get_row_by_id(spreadsheet, worksheet, row_key)

    if row_obj is None:
        return json.dumps({"error": f"Row {row_key} not found in worksheet '{worksheet}'"})

    if background_color is not None:
        row_obj.background_color = background_color
    if text_color is not None:
        row_obj.text_color = text_color
    row_obj.text_format_bold = text_format_bold
    row_obj.text_format_italic = text_format_italic
    row_obj.text_format_strikethrough = text_format_strikethrough

    row_obj.cells.update(cell_data)

    return json.dumps({"success": True, "row": row_obj.to_display_dict()})


def google_sheets_delete_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    row: str = "",
    drive: Optional[str] = None,
) -> str:
    """
    Clear spreadsheet row(s). The company keeps all sheets in one
    spreadsheet; spreadsheet may be omitted -- the world's only spreadsheet
    is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        row: Row(s) to clear. Can be single (5), multiple (1,3,5), or range (1-5).
        drive: Google Drive location.

    Returns:
        JSON string with deletion result.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet or "")
    row_ids_to_clear = []
    parts = row.replace(" ", "").split(",")
    for part in parts:
        if "-" in part:
            start, end = part.split("-")
            row_ids_to_clear.extend(range(int(start), int(end) + 1))
        else:
            row_ids_to_clear.append(int(part))

    cleared = []
    for row_id in row_ids_to_clear:
        for i, r in enumerate(world.google_sheets.rows):
            if (
                r.spreadsheet_id == spreadsheet
                and r.worksheet_id == worksheet
                and r.row_id == row_id
            ):
                r.cells = {}
                cleared.append(row_id)
                break

    return json.dumps(
        {
            "success": True,
            "cleared_rows": cleared,
            "count": len(cleared),
        }
    )


def google_sheets_delete_spreadsheet_row(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    rows: str = "",
    drive: Optional[str] = None,
) -> str:
    """
    Delete spreadsheet row(s) entirely. The company keeps all sheets in one
    spreadsheet; spreadsheet may be omitted -- the world's only spreadsheet
    is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        rows: Row(s) to delete. Can be single (5), multiple (1,3,5), or range (1-5).
        drive: Google Drive location.

    Returns:
        JSON string with deletion result.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet or "")
    row_ids_to_delete = []
    parts = rows.replace(" ", "").split(",")
    for part in parts:
        if "-" in part:
            start, end = part.split("-")
            row_ids_to_delete.extend(range(int(start), int(end) + 1))
        else:
            row_ids_to_delete.append(int(part))

    deleted = []
    for row_id in sorted(row_ids_to_delete, reverse=True):
        for i, r in enumerate(world.google_sheets.rows):
            if (
                r.spreadsheet_id == spreadsheet
                and r.worksheet_id == worksheet
                and r.row_id == row_id
            ):
                world.google_sheets.rows.pop(i)
                deleted.append(row_id)
                break

    return json.dumps(
        {
            "success": True,
            "deleted_rows": deleted,
            "count": len(deleted),
        }
    )


def google_sheets_find_many_rows(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    lookup_key: Optional[str] = None,
    lookup_value: Optional[str] = None,
    drive: Optional[str] = None,
    lookup_key_support: Optional[str] = None,
    lookup_value_support: Optional[str] = None,
    bottom_up: bool = False,
    row_count: int = 10,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
    col_name: Optional[str] = None,
    filters: Optional[Any] = None,
) -> str:
    """
    Find multiple rows matching lookup criteria. The company keeps all
    sheets in one spreadsheet; spreadsheet may be omitted -- the world's
    only spreadsheet is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        lookup_key: Column to search in (required).
        lookup_value: Value to search for (required).
        drive: Google Drive location.
        lookup_key_support: Secondary column to search in.
        lookup_value_support: Secondary value to search for.
        bottom_up: Search from bottom of spreadsheet up.
        row_count: Maximum number of rows to return.

    Returns:
        JSON string with matching rows.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(spreadsheet, worksheet or worksheet_id or "")
    rows = world.google_sheets.get_rows_for_worksheet(spreadsheet, worksheet)

    if bottom_up:
        rows = list(reversed(rows))

    for key, value in ((lookup_key, lookup_value), (lookup_key_support, lookup_value_support)):
        if key and value:
            rows = [row for row in rows if _cell_matches(row.cells.get(key), value)]

    results = [row.to_display_dict() for row in rows[:row_count]]

    return json.dumps(
        {
            "success": True,
            "rows": results,
            "result_count": len(results),
            "total_rows": len(rows),
            "has_more": len(rows) > len(results),
        }
    )


def google_sheets_get_many_rows(
    world,
    spreadsheet: Optional[str] = None,
    worksheet: Optional[str] = None,
    spreadsheet_id: Optional[str] = None,
    worksheet_id: Optional[str] = None,
    range: str = "A:Z",
    row_count: int = 10,
    drive: Optional[str] = None,
    output_format: str = "all",
    first_row: int = 1,
    worksheet_title: Optional[str] = None,
) -> str:
    """
    Get multiple rows from a worksheet. The company keeps all sheets in one
    spreadsheet; spreadsheet may be omitted -- the world's only spreadsheet
    is used. worksheet matches by title, case-insensitively.

    Args:
        spreadsheet: Spreadsheet ID (optional; defaults to the only spreadsheet).
        worksheet: Worksheet title or ID (required).
        spreadsheet_id: Alias for spreadsheet.
        worksheet_id: Alias for worksheet.
        range: Columns to include (e.g., "A:Z") (required).
        row_count: Maximum number of rows to return (required).
        drive: Google Drive location.
        output_format: Output format (all/rows/raw_rows/formatted_rows).
        first_row: First row to retrieve.

    Returns:
        JSON string with rows.
    """
    spreadsheet, error = _resolve_spreadsheet(world, spreadsheet or spreadsheet_id)
    if error:
        return json.dumps({"error": error})
    worksheet = world.google_sheets._resolve_worksheet_id(
        spreadsheet, worksheet or worksheet_id or worksheet_title or ""
    )
    rows = world.google_sheets.get_rows_for_worksheet(spreadsheet, worksheet)
    filtered_rows = [r for r in rows if not isinstance(r.row_id, int) or r.row_id >= first_row]
    results = [r.to_display_dict() for r in filtered_rows[:row_count]]

    return json.dumps(
        {
            "success": True,
            "rows": results,
            "result_count": len(results),
            "total_rows": len(filtered_rows),
            "has_more": len(filtered_rows) > len(results),
            "range": range,
            "output_format": output_format,
        }
    )


REQUIRED = {
    "google_sheets_append_row": [("worksheet", "worksheet_id"), ("cells", "values", "row_data", "row", "fields")],
    "google_sheets_get_row_by_id": [("worksheet",), ("row_id",)],
    "google_sheets_lookup_row": [("worksheet", "worksheet_id"), ("lookup_key",), ("lookup_value",)],
    "google_sheets_find_many_rows": [("worksheet", "worksheet_id")],
    "google_sheets_get_many_rows": [("worksheet", "worksheet_id", "worksheet_title")],
    "google_sheets_add_row": [("worksheet", "worksheet_id"), ("cells", "values", "row_data", "row", "fields")],
    "google_sheets_update_row": [("worksheet", "worksheet_id"), ("row", "row_id"), ("cells",)],
    "google_sheets_delete_row": [("worksheet",), ("row",)],
    "google_sheets_delete_spreadsheet_row": [("worksheet",), ("rows",)],
}

TOOLS = {
    "google_sheets_get_spreadsheet_by_id": google_sheets_get_spreadsheet_by_id,
    "google_sheets_find_worksheet": google_sheets_find_worksheet,
    "google_sheets_list_worksheets": google_sheets_list_worksheets,
    "google_sheets_add_row": google_sheets_add_row,
    "google_sheets_append_row": google_sheets_append_row,
    "google_sheets_get_row_by_id": google_sheets_get_row_by_id,
    "google_sheets_lookup_row": google_sheets_lookup_row,
    "google_sheets_update_row": google_sheets_update_row,
    "google_sheets_delete_row": google_sheets_delete_row,
    "google_sheets_delete_spreadsheet_row": google_sheets_delete_spreadsheet_row,
    "google_sheets_find_many_rows": google_sheets_find_many_rows,
    "google_sheets_get_many_rows": google_sheets_get_many_rows,
}
