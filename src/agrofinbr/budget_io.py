"""Local, bounded interchange format for twelve monthly cash budgets.

No file is opened unless the caller explicitly invokes read_budget_csv.
The narrow CSV dialect is intentional: fixed public headings, numeric cells,
no embedded newlines or arbitrary text, and no formula evaluation.
"""
from decimal import Decimal
from pathlib import Path
import re
from collections.abc import Iterable, Mapping

from .cashflow import CashMonth, LiquidityReport, _months

MAX_CSV_BYTES = 32768
MAX_CSV_AMOUNT = Decimal("1000000000000")
BUDGET_COLUMNS = (
    "mes", "recebimentos", "despesas_operacionais", "impostos_retiradas",
    "investimentos", "servico_divida", "financiamentos_aportes",
)
FIELDS = (
    "receipts", "operating_costs", "taxes_withdrawals", "capital_spending",
    "debt_service", "financing_inflows",
)


def _cell(text):
    text = text.strip(" \t")
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        text = text[1:-1].strip(" \t")
    return text


def _split(line, delimiter):
    return tuple(_cell(part) for part in line.split(delimiter))


def _amount(text, decimal_mark):
    pattern = r"[0-9]{1,13}(?:" + re.escape(decimal_mark) + r"[0-9]{1,2})?"
    if not re.fullmatch(pattern, text):
        raise ValueError("Use nonnegative numeric amounts with at most two decimals and no grouping.")
    value = Decimal(text.replace(decimal_mark, "."))
    if value > MAX_CSV_AMOUNT:
        raise ValueError("Budget amount exceeds the supported limit.")
    return value


def parse_budget_csv(text: str) -> tuple[CashMonth, ...]:
    """Parse a twelve-month CSV without opening files or using the network.

    UTF-8, optional BOM, comma/dot or semicolon/comma dialect. A semicolon
    file may also use decimal dots, but not thousands separators. The header
    must match BUDGET_COLUMNS in order. Months must be 1 through 12 in order.
    Validation errors name the row, not the caller's private cell contents.
    """
    if not isinstance(text, str) or len(text) > MAX_CSV_BYTES:
        raise ValueError("Expected a UTF-8 budget CSV of at most 32768 bytes.")
    try:
        if len(text.encode("utf-8")) > MAX_CSV_BYTES:
            raise ValueError("Budget CSV exceeds 32768 bytes.")
    except UnicodeEncodeError:
        raise ValueError("Budget CSV must be valid UTF-8.") from None
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in text or "\x00" in text:
        raise ValueError("Invalid budget CSV line endings or control characters.")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 13:
        raise ValueError("Expected a header and exactly twelve monthly rows.")
    delimiter = next((d for d in (";", ",") if _split(lines[0], d) == BUDGET_COLUMNS), None)
    if delimiter is None:
        raise ValueError("Unexpected CSV header. Download the budget template.")
    out = []
    for month, line in enumerate(lines[1:], 1):
        cells = _split(line, delimiter)
        if len(cells) != len(BUDGET_COLUMNS) or cells[0] != str(month):
            raise ValueError(f"Invalid row for month {month}: check column count and month order.")
        try:
            amounts = [
                _amount(cell, "," if delimiter == ";" and "," in cell else ".")
                for cell in cells[1:]
            ]
        except ValueError:
            raise ValueError(f"Invalid numeric amount in month {month}; use nonnegative amounts, at most two decimals and no grouping.") from None
        out.append(CashMonth(*amounts))
    return tuple(out)


def read_budget_csv(path) -> tuple[CashMonth, ...]:
    """Read only the explicitly supplied local file, with a bounded read."""
    try:
        selected = Path(path)
        if not selected.is_file():
            raise ValueError("Expected a regular file.")
        with selected.open("rb") as file:
            data = file.read(MAX_CSV_BYTES + 1)
    except (OSError, TypeError, ValueError):
        raise ValueError("Unable to read the selected local budget CSV.") from None
    if len(data) > MAX_CSV_BYTES:
        raise ValueError("Budget CSV exceeds 32768 bytes.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("Budget CSV must be valid UTF-8.") from None
    return parse_budget_csv(text)


def _format_amount(value, delimiter):
    if value == 0:
        value = Decimal(0)
    text = format(value, ".2f")
    if value > MAX_CSV_AMOUNT or value != Decimal(text):
        raise ValueError("CSV inputs must be at most 1e12 and exact to two decimal places.")
    return text.replace(".", ",") if delimiter == ";" else text


def budget_csv(months: Iterable[CashMonth], *, delimiter=";") -> str:
    """Serialize the validated input budget; never silently round inputs."""
    if delimiter not in (";", ","):
        raise ValueError("Delimiter must be semicolon or comma.")
    lines = [delimiter.join(BUDGET_COLUMNS)]
    for i, month in enumerate(_months(months), 1):
        lines.append(delimiter.join([str(i), *[
            _format_amount(getattr(month, field), delimiter) for field in FIELDS
        ]]))
    return "\ufeff" + "\r\n".join(lines) + "\r\n"


def budget_template_csv() -> str:
    """A fictional seasonal example suitable for editing in a spreadsheet."""
    return budget_csv(CashMonth(24000 if i == 6 else 0, 1000, debt_service=500)
                      for i in range(1, 13))


def liquidity_csv(reports: Mapping[str, LiquidityReport]) -> str:
    """Export the two named scenario reports; all user-derived cells are numeric.

    Reports use dot decimals and comma delimiter. Full Decimal precision is
    retained, unlike a spreadsheet-oriented rounded display.
    """
    if set(reports) != {"base", "stress"} or not all(
            isinstance(x, LiquidityReport) for x in reports.values()):
        raise ValueError("Expected base and stress liquidity reports.")
    fields = ("opening_cash", *FIELDS, "cash_before_debt", "net_cash_flow",
              "closing_cash", "reserve_shortfall")
    header = ("scenario", "month", *fields)
    lines = [",".join(header)]
    for name in ("base", "stress"):
        for row in reports[name].rows:
            lines.append(",".join([name, str(row.month), *[
                format(getattr(row, field), "f") for field in fields
            ]]))
    return "\n".join(lines) + "\n"
