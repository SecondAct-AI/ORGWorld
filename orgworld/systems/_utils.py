# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import re
from decimal import Decimal
from typing import Any, Optional


def safe_lower(value: Optional[str]) -> str:
    return (value or "").lower()


def safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def safe_contains(haystack: Optional[str], needle: str, case_insensitive: bool = True) -> bool:
    if haystack is None:
        return False
    if case_insensitive:
        return needle.lower() in haystack.lower()
    return needle in haystack


def _number_candidates(value: float) -> set[str]:
    if isinstance(value, int):
        base_forms = {str(value), f"{value:.2f}"}
    else:
        trimmed = ("%.10f" % value).rstrip("0").rstrip(".")
        if trimmed in ("", "-"):
            trimmed = "0"
        base_forms = {trimmed, f"{value:.2f}"}

    candidates: set[str] = set()
    for form in base_forms:
        neg = form.startswith("-")
        body = form[1:] if neg else form
        if "." in body:
            int_part, frac_part = body.split(".", 1)
        else:
            int_part, frac_part = body, None
        grouped = f"{int(int_part):,}" if int_part.isdigit() else int_part
        for ip in {int_part, grouped}:
            num_str = ip if frac_part is None else f"{ip}.{frac_part}"
            if neg:
                candidates.add("-$" + num_str)
                num_str = "-" + num_str
            candidates.add(num_str)
            candidates.add("$" + num_str)
    return candidates


_NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def _contains_number(haystack: str, value: float) -> bool:
    tail = r"(?!\s*%)" if isinstance(value, int) and not isinstance(value, bool) else ""
    haystack = haystack.replace("\u2212", "-")
    if isinstance(value, int) and not isinstance(value, bool) and 2 <= value <= 12:
        if re.search(r"\b" + _NUMBER_WORDS[value] + r"\b(?!-)", haystack, re.IGNORECASE):
            return True
    for cand in _number_candidates(value):
        pattern = re.compile(r"(?<![0-9.])" + re.escape(cand) + r"(?![0-9])(?!\.[0-9])" + tail)
        if pattern.search(haystack):
            return True
    for m in re.finditer(r"(?<![0-9.])-?\d[\d,]*\.\d{3,}(?![0-9])", haystack):
        try:
            if round(float(m.group(0).replace(",", "")), 2) == round(float(value), 2):
                return True
        except ValueError:
            continue
    return False


def text_has(haystack: Any, needle: Any) -> bool:
    if haystack is None:
        return False
    hay = str(haystack)
    if isinstance(needle, (int, float)) and not isinstance(needle, bool):
        return _contains_number(hay, needle)
    if isinstance(needle, str) and needle.startswith("re:"):
        return re.search(needle[3:], hay, re.IGNORECASE) is not None
    low = _expand_date_ranges(hay).lower()
    return any(form.lower() in low for form in _date_spellings(safe_str(needle)) + _name_spellings(safe_str(needle)))


def _name_spellings(needle: str) -> list[str]:
    parts = needle.strip().split()
    if not (2 <= len(parts) <= 3) or not all(p[:1].isupper() and p.replace("-", "").replace("'", "").isalpha() for p in parts):
        return []
    import unicodedata
    ascii_parts = [unicodedata.normalize("NFKD", p).encode("ascii", "ignore").decode().lower() for p in parts]
    return [".".join(ascii_parts)]


_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _expand_date_ranges(text: str) -> str:
    extra = []
    for m in re.finditer(r"\b([A-Z][a-z]+) (\d{1,2})\s*[\u2013\u2014-]\s*(\d{1,2}),? (\d{4})", text):
        name, d1, d2, y = m.groups()
        if name in _MONTHS:
            extra.append(f"{name} {d1}, {y} / {name} {d2}, {y}")
    return text + ("\n" + "\n".join(extra) if extra else "")


def _date_spellings(needle: str) -> list[str]:
    s = needle.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12:
            name = _MONTHS[mo - 1]
            return [s, f"{name} {d}, {y}", f"{d} {name} {y}", f"{name[:3]} {d}, {y}", f"{d} {name[:3]} {y}", f"{name} {d}"]
    m = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m and 1 <= int(m.group(2)) <= 12:
        y, mo = int(m.group(1)), int(m.group(2))
        return [s, f"{_MONTHS[mo - 1]} {y}", f"{_MONTHS[mo - 1][:3]} {y}", f"{mo:02d}/{y}"]
    m = re.fullmatch(r"([A-Za-z]+)\.? (\d{4})", s)
    if m:
        name, y = m.group(1).capitalize(), m.group(2)
        full = next((x for x in _MONTHS if x.startswith(name[:3])), None)
        if full and (name == full or len(name) == 3):
            mo = _MONTHS.index(full) + 1
            return [s, f"{full} {y}", f"{full[:3]} {y}", f"{y}-{mo:02d}", f"{mo:02d}/{y}"]
    return [s]


def has_all(haystack: Any, contains: Any) -> bool:
    if isinstance(contains, (list, tuple)):
        return all(any(text_has(haystack, x) for x in item) if isinstance(item, list) else text_has(haystack, item)
                   for item in contains)
    return text_has(haystack, contains)


def person(world: Any, ref: Any) -> Optional[dict]:
    if not ref:
        return None
    needle = str(ref).strip().lower()
    for user in getattr(world.slack, "users", []):
        candidates = [user.username, user.id, user.email, user.name]
        if any(c is not None and str(c).strip().lower() == needle for c in candidates):
            return {
                "id": user.username,
                "slack_id": user.id,
                "name": user.name,
                "email": user.email,
                "title": getattr(user, "title", None),
            }
    return None


def channel_id(world: Any, ref: Any) -> Optional[str]:
    if not ref:
        return None
    ref_str = str(ref).strip()
    if ref_str.lower() == "any":
        return None
    name_needle = ref_str.lstrip("#").lower()
    for chan in getattr(world.slack, "channels", []):
        if chan.id and chan.id.lower() == ref_str.lower():
            return chan.id
        if chan.name and chan.name.lower() == name_needle:
            return chan.id
    return None


def _as_float(value: Any) -> Optional[float]:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip().replace("$", "").replace(",", "")
        if cleaned in ("", "-"):
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _is_emptyish(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})$")
_STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2})[T ]\d{2}:\d{2}")


def _same_day(a: str, b: str) -> bool:
    for date_side, stamp_side in ((a, b), (b, a)):
        d, t = _DATE.match(date_side), _STAMP.match(stamp_side)
        if d and t:
            return d.group(1) == t.group(1)
    return False


def loose_equal(a: Any, b: Any) -> bool:
    def _empty(v):
        return v is None or v == "" or (isinstance(v, (list, tuple)) and len(v) == 0)
    if _empty(a) and _empty(b):
        return True
    a_is_list, b_is_list = isinstance(a, list), isinstance(b, list)
    if a_is_list or b_is_list:
        a_list = a if a_is_list else [a]
        b_list = b if b_is_list else [b]
        if len(a_list) != len(b_list):
            return False
        remaining = list(b_list)
        for item in a_list:
            for i, candidate in enumerate(remaining):
                if loose_equal(item, candidate):
                    del remaining[i]
                    break
            else:
                return False
        return True

    if _is_emptyish(a) and _is_emptyish(b):
        return True
    if _is_emptyish(a) or _is_emptyish(b):
        return False

    a_num, b_num = _as_float(a), _as_float(b)
    if a_num is not None and b_num is not None:
        return round(a_num, 2) == round(b_num, 2)

    for x, y in ((a, b), (b, a)):
        if isinstance(x, str) and x.strip().endswith("%") and isinstance(y, float):
            pct = _as_float(x.strip()[:-1])
            if pct is not None:
                return round(pct, 2) == round(y, 2)

    a_str, b_str = safe_str(a).strip(), safe_str(b).strip()
    if _same_day(a_str, b_str):
        return True
    return a_str.lower().translate(_QUOTES) == b_str.lower().translate(_QUOTES)


_QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})


def sheet_rows(world: Any, sheet_name: Any) -> list[dict]:
    if not sheet_name:
        return []
    needle = str(sheet_name).strip().lower()
    gs = world.google_sheets
    for ws in getattr(gs, "worksheets", []):
        if (ws.title or "").strip().lower() == needle or (ws.id or "").strip().lower() == needle:
            return [
                dict(row.cells)
                for row in gs.rows
                if row.worksheet_id == ws.id and row.spreadsheet_id == ws.spreadsheet_id
            ]
    return []


def rows_where(world: Any, sheet_name: Any, where: dict) -> list[dict]:
    rows = sheet_rows(world, sheet_name)
    if not where:
        return rows

    def cell_value(row: dict, column: str):
        if column in row:
            return row[column]
        column_l = column.strip().lower()
        for key, value in row.items():
            if key.strip().lower() == column_l:
                return value
        return None

    matched = []
    for row in rows:
        if all(loose_equal(cell_value(row, col), val) for col, val in where.items()):
            matched.append(row)
    return matched


if __name__ == "__main__":
    assert text_has("Total: 3662.7 due", 3662.7)
    assert text_has("Total: $3,662.70 due", 3662.7)
    assert text_has("Total: 3,662.70 due", 3662.7)
    assert text_has("Total: $3662.70 due", 3662.7)
    assert not text_has("Total: 13662.7 due", 3662.7)
    assert not text_has("Total: 3662.75 due", 3662.7)
    assert text_has("Invoice INV-0001 processed", "inv-0001")
    assert not text_has("Invoice INV-0001 processed", "inv-0002")
    assert text_has("Balance is 922", 922)
    assert text_has("Balance is 922.00", 922)
    assert not text_has("Balance is 9220", 922)
    assert not text_has("Balance is 1922", 922)
    assert text_has("Paid $50 today", 50)
    assert not text_has(None, "anything")
    assert has_all("Invoices INV-0001 and INV-0002", ["INV-0001", "INV-0002"])
    assert not has_all("Invoices INV-0001 only", ["INV-0001", "INV-0002"])
    print("text_has / has_all self-tests passed")


def has_exact_facts(text, facts):
    def one(fact):
        if isinstance(fact, (list, tuple)):
            return any(one(x) for x in fact)
        if isinstance(fact, (int, float)) and not isinstance(fact, bool):
            return text_has(text, fact)
        return any(re.search(r"(?<![\w@.-])" + re.escape(form) + r"(?![\w@-]|\.\w)", _expand_date_ranges(text or ""), re.I)
                   for form in _date_spellings(str(fact)))
    return all(one(fact) for fact in facts)
