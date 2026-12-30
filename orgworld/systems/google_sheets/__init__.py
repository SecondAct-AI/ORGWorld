# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems.google_sheets import assertions as _assertions
from orgworld.systems.google_sheets.schema import GoogleSheetsState, Row, Spreadsheet, State, Worksheet
from orgworld.systems.google_sheets.tools import TOOLS, REQUIRED, google_sheets_add_row, google_sheets_update_row

SPREADSHEET_ID = "company_sheets"


def load(world, env):
    sheets = env.get("world", {}).get("sheets", {})
    if not sheets:
        return

    company_name = env.get("company", {}).get("name")
    title = f"{company_name} Sheets" if company_name else "Company Sheets"
    world.google_sheets.spreadsheets.append(Spreadsheet(id=SPREADSHEET_ID, title=title))

    for sheet_name, sheet in sheets.items():
        columns = sheet.get("columns", [])
        world.google_sheets.worksheets.append(
            Worksheet(
                id=sheet_name,
                spreadsheet_id=SPREADSHEET_ID,
                title=sheet_name,
                headers=list(columns),
            )
        )
        for i, row_cells in enumerate(sheet.get("rows", [])):
            world.google_sheets.rows.append(
                Row(
                    spreadsheet_id=SPREADSHEET_ID,
                    worksheet_id=sheet_name,
                    row_id=i + 2,
                    cells=dict(row_cells),
                )
            )


def smoke(world, env):
    if not world.google_sheets.worksheets:
        return []

    ws = world.google_sheets.worksheets[0]
    ss_id, ws_id = ws.spreadsheet_id, ws.id

    google_sheets_add_row(world, spreadsheet=ss_id, worksheet=ws_id, cells={"__smoke__": "yes"})
    assertions = [
        {
            "type": "sheet_row_exists",
            "sheet": ws_id,
            "where": {"__smoke__": "yes"},
        },
    ]

    existing = [
        r
        for r in world.google_sheets.rows
        if r.spreadsheet_id == ss_id and r.worksheet_id == ws_id and r.cells.get("__smoke__") != "yes"
    ]
    if existing:
        row = existing[0]
        google_sheets_update_row(
            world, spreadsheet=ss_id, worksheet=ws_id, row=row.row_id, cells={"__smoke_updated__": "1"}
        )
        assertions.append(
            {
                "type": "sheet_cell_equals",
                "sheet": ws_id,
                "where": {"__smoke_updated__": "1"},
                "column": "__smoke_updated__",
                "value": "1",
            }
        )

    return assertions


__all__ = ["State", "GoogleSheetsState", "Spreadsheet", "Worksheet", "Row", "TOOLS", "load", "smoke"]
