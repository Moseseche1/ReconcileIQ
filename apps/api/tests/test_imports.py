from io import BytesIO
from openpyxl import Workbook
from app.imports import parse_import


def test_csv_import_normalises_rows():
    content = b"Transaction Date,Amount,Reference,Narration,Currency\n2026-12-01,1,250.50,REF-1,Payment,NGN\n"
    result = parse_import("bank.csv", content)
    assert result["valid_rows"] == 1
    assert result["rows"][0]["amount"] == "1250.50"
    assert result["rows"][0]["reference"] == "REF-1"


def test_csv_import_reports_bad_rows():
    content = b"Date,Amount\nnot-a-date,abc\n2026-12-01,100\n"
    result = parse_import("ledger.csv", content)
    assert result["valid_rows"] == 1
    assert result["error_count"] == 1


def test_xlsx_import():
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["Date", "Amount", "Reference"])
    sheet.append(["2026-12-01", 500, "R-500"])
    output = BytesIO()
    workbook.save(output)
    result = parse_import("ledger.xlsx", output.getvalue())
    assert result["valid_rows"] == 1
    assert result["rows"][0]["amount"] == "500"


def test_missing_required_column_rejected():
    try:
        parse_import("bad.csv", b"Reference,Description\nR1,Test\n")
    except ValueError as exc:
        assert "Missing required" in str(exc)
    else:
        raise AssertionError("Expected missing-column validation")
