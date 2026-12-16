"""Safe preview parser for CSV and Excel bank/ledger exports."""
from __future__ import annotations

import csv
import io
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import PurePosixPath

from openpyxl import load_workbook

MAX_BYTES = 20 * 1024 * 1024
MAX_ROWS = 100_000
ALIASES = {
    "date": {"date", "transaction date", "posting date", "value date"},
    "amount": {"amount", "transaction amount", "net amount"},
    "reference": {"reference", "reference number", "transaction reference", "ref", "cheque no"},
    "description": {"description", "details", "narration", "memo", "particulars"},
    "currency": {"currency", "ccy"},
    "id": {"id", "transaction id", "entry id", "row id"},
}


def _normalise_header(value: object) -> str:
    return " ".join(str(value or "").strip().lower().replace("_", " ").split())


def _date_value(value: object) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value or "").strip()
    if not text:
        raise ValueError("date is required")
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError as exc:
        for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
            try:
                return datetime.strptime(text, fmt).date().isoformat()
            except ValueError:
                pass
        raise ValueError("date must be a valid date") from exc


def _rows_from_file(filename: str, content: bytes) -> list[list[object]]:
    suffix = PurePosixPath(filename).suffix.lower()
    if suffix == ".csv":
        text = content.decode("utf-8-sig")
        return list(csv.reader(io.StringIO(text)))
    if suffix in {".xlsx", ".xlsm"}:
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        workbook.close()
        return [list(row) for row in rows]
    if suffix == ".xls":
        raise ValueError("Legacy .xls is not supported yet. Save the workbook as .xlsx or CSV.")
    raise ValueError("Only CSV and XLSX files are supported by the preview parser.")


def parse_import(filename: str, content: bytes) -> dict:
    if len(content) > MAX_BYTES:
        raise ValueError("File exceeds the 20 MB upload limit.")
    rows = _rows_from_file(filename, content)
    if not rows:
        raise ValueError("The file is empty.")
    headers = [_normalise_header(value) for value in rows[0]]
    columns: dict[str, int] = {}
    for field, aliases in ALIASES.items():
        for index, header in enumerate(headers):
            if header in aliases:
                columns[field] = index
                break
    missing = [field for field in ("date", "amount") if field not in columns]
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(missing))
    output: list[dict] = []
    errors: list[dict] = []
    data_rows = rows[1:]
    if len(data_rows) > MAX_ROWS:
        raise ValueError("File exceeds the 100,000-row preview limit.")
    for row_number, row in enumerate(data_rows, start=2):
        if not any(value is not None and str(value).strip() for value in row):
            continue
        try:
            def get(field: str, default: object = "") -> object:
                index = columns.get(field)
                return row[index] if index is not None and index < len(row) else default
            amount = Decimal(str(get("amount")).replace(",", "").strip())
            if not amount.is_finite():
                raise ValueError("amount must be finite")
            if amount != amount.quantize(Decimal("0.0001")):
                raise ValueError("amount supports up to 4 decimal places")
            output.append({
                "id": str(get("id") or f"row-{row_number}").strip(),
                "date": _date_value(get("date")),
                "description": str(get("description") or "").strip(),
                "amount": str(amount),
                "currency": str(get("currency") or "NGN").strip().upper(),
                "reference": str(get("reference") or "").strip() or None,
                "source_row_number": row_number,
            })
        except (ValueError, InvalidOperation, IndexError) as exc:
            errors.append({"row": row_number, "error": str(exc)})
    return {"filename": PurePosixPath(filename).name, "total_rows": len(data_rows),
            "valid_rows": len(output), "error_count": len(errors),
            "rows": output[:500], "errors": errors[:500],
            "truncated": len(output) > 500 or len(errors) > 500}
