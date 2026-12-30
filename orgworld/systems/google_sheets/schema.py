# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems import _rng
from typing import Any, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.json_schema import SkipJsonSchema


def generate_google_sheets_id() -> str:
    return _rng.hex_id(32)


class GoogleSheetsRecord(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(default_factory=generate_google_sheets_id)

    def to_display_dict(self) -> dict:
        return {k: v for k, v in self.model_dump().items() if v is not None}


class Spreadsheet(GoogleSheetsRecord):

    title: str = Field(...)
    drive: Optional[str] = Field(default=None)

    spreadsheet_to_copy: Optional[str] = Field(default=None)

    headers: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def handle_spreadsheet_id_alias(cls, data: dict) -> dict:
        if isinstance(data, dict) and "spreadsheet_id" in data and "id" not in data:
            data["id"] = data.pop("spreadsheet_id")
        return data


class Worksheet(GoogleSheetsRecord):

    spreadsheet_id: str = Field(...)
    title: str = Field(...)

    headers: list[str] = Field(default_factory=list)

    overwrite: bool = Field(default=False)

    copy_to: Optional[str] = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def handle_worksheet_id_alias(cls, data: dict) -> dict:
        if isinstance(data, dict) and "worksheet_id" in data and "id" not in data:
            data["id"] = data.pop("worksheet_id")
        return data


class Row(GoogleSheetsRecord):

    spreadsheet_id: str = Field(...)
    worksheet_id: str = Field(...)
    row_id: Union[int, str] = Field(...)

    cells: SkipJsonSchema[dict[str, Any]] = Field(default_factory=dict)

    background_color: Optional[str] = Field(default=None)
    text_color: Optional[str] = Field(default=None)
    text_format_bold: bool = Field(default=False)
    text_format_italic: bool = Field(default=False)
    text_format_strikethrough: bool = Field(default=False)

    timezone: bool = Field(default=False)


class GoogleSheetsState(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    spreadsheets: list["Spreadsheet"] = Field(default_factory=list)
    worksheets: list["Worksheet"] = Field(default_factory=list)
    rows: list["Row"] = Field(default_factory=list)

    def get_spreadsheet_by_id(self, spreadsheet_id: str) -> Optional["Spreadsheet"]:
        for spreadsheet in self.spreadsheets:
            if spreadsheet.id == spreadsheet_id:
                return spreadsheet
        return None

    def get_worksheet_by_id(self, spreadsheet_id: str, worksheet_id: str) -> Optional["Worksheet"]:
        for worksheet in self.worksheets:
            if worksheet.spreadsheet_id == spreadsheet_id and worksheet.id == worksheet_id:
                return worksheet
        return None

    def get_worksheets_for_spreadsheet(self, spreadsheet_id: str) -> list["Worksheet"]:
        return [w for w in self.worksheets if w.spreadsheet_id == spreadsheet_id]

    @staticmethod
    def _normalize(s: str) -> str:
        return s.lower().replace("_", " ").replace("-", " ").strip()

    def _resolve_spreadsheet_id(self, spreadsheet_id: str) -> str:
        for ss in self.spreadsheets:
            if ss.id == spreadsheet_id:
                return spreadsheet_id
        for ss in self.spreadsheets:
            if ss.title.lower() == spreadsheet_id.lower():
                return ss.id
        needle = self._normalize(spreadsheet_id)
        for ss in self.spreadsheets:
            if self._normalize(ss.title) == needle:
                return ss.id
        return spreadsheet_id

    def _resolve_worksheet_id(self, spreadsheet_id: str, worksheet_id: str) -> str:
        for ws in self.worksheets:
            if ws.spreadsheet_id == spreadsheet_id and ws.id == worksheet_id:
                return worksheet_id
        for ws in self.worksheets:
            if ws.spreadsheet_id == spreadsheet_id and ws.title.lower() == worksheet_id.lower():
                return ws.id
        needle = self._normalize(worksheet_id)
        for ws in self.worksheets:
            if ws.spreadsheet_id == spreadsheet_id and self._normalize(ws.title) == needle:
                return ws.id
        return worksheet_id

    def get_rows_for_worksheet(self, spreadsheet_id: str, worksheet_id: str) -> list["Row"]:
        rows = [
            r
            for r in self.rows
            if r.spreadsheet_id == spreadsheet_id and r.worksheet_id == worksheet_id
        ]
        if rows:
            return rows
        resolved_ss = self._resolve_spreadsheet_id(spreadsheet_id)
        resolved_ws = self._resolve_worksheet_id(resolved_ss, worksheet_id)
        if resolved_ss != spreadsheet_id or resolved_ws != worksheet_id:
            rows = [
                r
                for r in self.rows
                if r.spreadsheet_id == resolved_ss and r.worksheet_id == resolved_ws
            ]
            if rows:
                return rows
        ss_worksheets = [ws for ws in self.worksheets if ws.spreadsheet_id == resolved_ss]
        if len(ss_worksheets) == 1:
            return [
                r
                for r in self.rows
                if r.spreadsheet_id == resolved_ss and r.worksheet_id == ss_worksheets[0].id
            ]
        return []

    def get_row_by_id(
        self, spreadsheet_id: str, worksheet_id: str, row_id: Union[int, str]
    ) -> Optional["Row"]:
        for row in self.rows:
            if (
                row.spreadsheet_id == spreadsheet_id
                and row.worksheet_id == worksheet_id
                and row.row_id == row_id
            ):
                return row
        if isinstance(row_id, str):
            for row in self.rows:
                if (
                    row.spreadsheet_id == spreadsheet_id
                    and row.worksheet_id == worksheet_id
                    and row.id == row_id
                ):
                    return row
        return None


GoogleSheetsState.model_rebuild()
Spreadsheet.model_rebuild()
Worksheet.model_rebuild()

State = GoogleSheetsState
