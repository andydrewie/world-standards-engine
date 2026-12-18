"""Optional audit workbook for the frozen conventional procedure.

Created after scoring. Does not load the history candidate, the answer key or result files.
Use openpyxl for generation or audit. --build recalculates with a local LibreOffice installation.
"""
from argparse import ArgumentParser
from datetime import date
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from histories import HERE, suite
import worksheet as desk

NAVY, TEAL, INK = "112D46", "046C6B", "143452"
CENTS = '#,##0;[Red](#,##0);"-"'
USD = '#,##0.00;[Red](#,##0.00);0.00'


def inputs():
    index = json.loads((HERE / "register.json").read_bytes())
    for name, req, _ in suite():
        yield name, req, index[name]


def fill(color):
    return PatternFill("solid", fgColor=color)


def title(tab, headline, subtitle, headers, widths):
    tab.sheet_view.showGridLines = False
    tab.sheet_properties.pageSetUpPr.fitToPage = True
    tab.sheet_properties.tabColor = TEAL
    tab.page_setup.orientation = "landscape"
    tab.page_setup.paperSize = tab.PAPERSIZE_A3
    tab.page_setup.fitToWidth, tab.page_setup.fitToHeight = 1, 0
    tab.print_title_rows = "1:4"
    tab.freeze_panes = "D5"
    for n, w in enumerate(widths, 1):
        tab.column_dimensions[get_column_letter(n)].width = w
    for n, text in enumerate([headline, subtitle], 1):
        tab.merge_cells(start_row=n, start_column=1, end_row=n, end_column=min(8, len(headers)))
        cell = tab.cell(n, 1, text)
        cell.fill = fill(NAVY if n == 1 else "E0F2F0")
        cell.font = Font(name="Arial", size=15 if n == 1 else 11, bold=True, color="FFFFFF" if n == 1 else TEAL)
        cell.alignment = Alignment(vertical="center", indent=1, wrap_text=True)
        tab.row_dimensions[n].height = 35 if n == 1 else 41
    tab.row_dimensions[3].height = 5
    tab.row_dimensions[4].height = 42
    for n, text in enumerate(headers, 1):
        c = tab.cell(4, n, text)
        c.fill = fill(TEAL)
        c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def row(tab, values, height=30):
    tab.append(values)
    n = tab.max_row
    tab.row_dimensions[n].height = height
    for c in tab[n]:
        c.fill = fill("F1F5F9" if n % 2 else "FFFFFF")
        c.font = Font(name="Arial", size=10, color=TEAL if c.data_type == "f" else INK,
                      bold=c.column in (1, 3) and tab.title == "Review")
        c.alignment = Alignment(vertical="center", wrap_text=True,
                                horizontal="right" if c.column > 2 and c.data_type in ("f", "n") else "left")
        if isinstance(c.value, date):
            c.number_format = "yyyy-mm-dd"
    return n


def position(packet):
    return packet["proposal"]["instrument" if packet["action"] == "credit" else "invoice"]


def registers(log, code, valid):
    """List actual chronological receipt dates, including older copies. Use exact cents in formulas."""
    first = log.max_row + 1
    for pkt in valid:
        p, t = pkt["proposal"], pkt["terms"]
        exposure = pkt["action"] != "export"
        books = desk.evidence_reconciliation([pkt], set(), set())
        established = books[position(valid[-1])]
        day = date.fromisoformat(max(established)[0]) if established else None
        n = log.max_row + 1
        line = "undertaking" if pkt["action"] == "credit" else "invoice"
        ref = next((e["id"] for e in pkt["evidence"] if e["link"] == line and e["role"] == "verifier"), "")
        row(log, [code, p["revision"], date.fromisoformat(pkt["asOf"]), date.fromisoformat(pkt["actionDate"]),
                  position(pkt) if exposure else p["lot"], day, p["amountMinor"] if exposure else None,
                  t["faceMinor"] if exposure else None, t["paidMinor"] if exposure else None,
                  f'=IF(ISNUMBER(H{n}),H{n}-I{n},"")', ref, p["order"]])
        for col in "GHIJ":
            log[f"{col}{n}"].number_format = CENTS
    return first, log.max_row


def add_review(tab, log, code, req, register):
    try:
        valid = desk.intake(req, register)
    except ValueError:
        n = tab.max_row + 1
        row(tab, [code, req["packets"][-1]["action"], f'=IF(H{n}="reject","X","?")',
                  None, None, None, "Invalid sequence or register", "reject"])
        return
    first, last = registers(log, code, valid)
    final = valid[-1]
    asks, holds = set(), set()
    books = desk.evidence_reconciliation(valid, asks, holds)
    desk.adverse_files(valid, holds, asks)
    desk.funds(final, books, asks, holds)
    # The workbook recalculates these two tests itself, including the one-cent boundary.
    holds.discard("balance")
    asks.discard("conflicting balance")
    n = tab.max_row + 1
    funded = final["action"] != "export"

    def at_witness(column):
        dates = f"Ledger!$F${first}:$F${last}"
        return f"=INDEX(Ledger!${column}${first}:${column}${last},MATCH(MAX({dates}),{dates},0))"

    route = (f'=IF(H{n}<>"OK","X",IF(OR(F{n}<>"",AND(ISNUMBER(J{n}),J{n}>K{n})),"H",'
             f'IF(OR(G{n}<>"",L{n}<>M{n},N{n}<>O{n}),"Q","R")))')
    cashier = [f"=Ledger!G{last}", f"=M{n}-O{n}", f"=Ledger!H{last}", at_witness("H"),
               f"=Ledger!I{last}", at_witness("I")] if funded else [None] * 6
    row(tab, [code, final["action"], route, f"=J{n}/100" if funded else None,
              f"=K{n}/100" if funded else None, ", ".join(sorted(holds)), ", ".join(sorted(asks)),
              "OK", f"{first}–{last}", *cashier], height=65 if len(asks) > 3 else 37)
    for col in "DE":
        tab[f"{col}{n}"].number_format = USD
    for col in "JKLMNO":
        tab[f"{col}{n}"].number_format = CENTS


def source():
    book = Workbook()
    tab, log, guide = book.active, book.create_sheet("Ledger"), book.create_sheet("Guide")
    tab.title = "Review"
    title(tab, "Revision review   /   歷次修訂審查",
          "Synthetic · Advisory only   /   合成資料，僅供參考      R  Human review 送審     Q  Seek evidence 補件     H  Hold 暫停     X  Reject 拒收",
          ["File\n編號", "Action\n行動", "Route\n分流", "Request USD\n申請美元", "Balance USD\n核實餘額",
           "Other holds\n其他暫停原因", "Other inquiries\n其他待查事項", "Intake\n檔案核對", "Ledger rows\n帳冊列號",
           "Ask ¢\n申請", "Balance ¢\n餘額", "Filed face ¢\n申報面額", "Verified ¢\n核實面額",
           "Filed paid ¢\n申報已付", "Verified ¢\n核實已付"],
          [9, 14, 11, 16, 17, 26, 36, 13, 13, 14, 14, 16, 16, 16, 16])
    title(log, "Book entries   /   帳冊紀錄",
          "Column F gives the review date for the closing asset only. Amounts are USD cents.   /   F 欄只列最後所涉資產的覆核日，金額均為美分。",
          ["File\n編號", "Revision\n版次", "Cutoff\n截止日", "Action day\n行動日", "Reference\n標的",
           "Examined\n覆核日", "Ask ¢\n申請", "Face ¢\n面額", "Paid ¢\n已付", "Net ¢\n未付", "Book review ID\n覆核編號", "Order\n訂單"],
          [9, 12, 16, 16, 17, 16, 15, 15, 15, 15, 34, 16])
    for case, req, register in inputs():
        add_review(tab, log, case, req, register)
    for tag, color in zip("RHQX", ["DAF0E6", "FADBD2", "FBE9C1", "D8DFE8"], strict=True):
        tab.conditional_formatting.add("C5:C" + str(tab.max_row), CellIsRule(operator="equal", formula=['"' + tag + '"'], fill=fill(color)))
    title(guide, "How to read the worksheet   /   工作表說明", "Private machine exercise   /   內部機器測試",
          ["Step", "English", "繁體中文"], [13, 72, 68])
    guide.freeze_panes = "A5"
    for i, (en, zh) in enumerate((
        ("Read Review first. One row represents a history. F09 and F10 repeat the same submitted file. Count them once.",
         "先看 Review，每列代表一組歷史。F09 與 F10 的提交資料相同，統計只計一次。"),
        ("The frozen worksheet imports the intake result and the non-balance issues from the documents. The application and answer key are never read.",
         "由已鎖定的工作表程式讀取檔案，匯入收件核對結果和餘額以外的問題。製表過程不讀取待測程式或答案。"),
        ("For each financial file, inspect the listed Ledger rows. Only records for the final invoice or undertaking carry an eligible review date.",
         "依列號查閱 Ledger。財務案件中，只有對應最後一筆發票或信用狀的有效覆核才列出日期。"),
        ("Review compares integer cents. It looks up the latest eligible examination, subtracts the paid amount and compares the request with the result. The closing packet may contain an older statement.",
         "Review 以整數美分計算。取最近一次有效查核，從面額中扣除已付額後與申請額比較。最後的檔案仍可能包含舊帳。"),
        ("A discrepancy between filed and supported figures calls for reconciliation even below the limit. Other holds outrank evidence requests. Export files have no draw test.",
         "即使未超額，申報值與核實值不符仍須對帳。其他暫停條件優先於補件。出口案件不做動用餘額測試。"),
        ("This inspection copy was prepared after grading. It is not an intake or authorization tool. For changed files, recompute with the underlying register program.",
         "本查閱副本在評分後製作，不能用於收件或授權。若檔案變更，須以原始程式和外部名冊重新計算。"),
    ), 1):
        row(guide, [i, en, zh], height=62)
    encoded = BytesIO()
    book.save(encoded)
    return encoded.getvalue()


def build(path):
    if path.exists():
        raise SystemExit("Use a new output file")
    with TemporaryDirectory(prefix="sheet-replay-") as scratch:
        folder = Path(scratch)
        raw = folder / "review.xlsx"
        raw.write_bytes(source())
        converted = folder / "converted"
        converted.mkdir()
        subprocess.run(["soffice", "--headless", "-env:UserInstallation=" + (folder / "profile").as_uri(),
                        "--convert-to", "xlsx", "--outdir", str(converted), str(raw)],
                       env={**os.environ, "HOME": scratch, "TMPDIR": scratch}, check=True)
        output = converted / raw.name
        verify(output)
        with path.open("xb") as dest:
            dest.write(output.read_bytes())


def verify(path):
    values = load_workbook(path, data_only=True)
    formulas = load_workbook(path)
    original = load_workbook(BytesIO(source()))
    if original.sheetnames != formulas.sheetnames:
        raise SystemExit("Unexpected worksheet list")
    for tab in original:
        reviewed = formulas[tab.title]
        if reviewed.dimensions != tab.dimensions:
            raise SystemExit(f"Unexpected dimensions in {tab.title}")
        for cells in tab:
            for c in cells:
                if c.value != reviewed[c.coordinate].value:
                    raise SystemExit(f"Changed input or formula at {tab.title} {c.coordinate}")
    for n, (name, req, reg) in enumerate(inputs(), 5):
        try:
            expected = "RQH"[desk.HANDOFF.index(desk.assess(req, reg)["handoff"])]
        except ValueError:
            expected = "X"
        if (values["Review"][f"A{n}"].value, values["Review"][f"C{n}"].value) != (name, expected):
            raise SystemExit(f"Recalculation differs at {name} ({values['Review'][f'C{n}'].value})")
        if formulas["Review"][f"C{n}"].data_type != "f":
            raise SystemExit("Missing route formula")
    for tab in values:
        for cells in tab:
            if any(c.data_type == "e" for c in cells):
                raise SystemExit(f"Formula error in {tab.title}")
    print(values["Review"].max_row - 4, "recalculated routes match the frozen conventional method")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--build", type=Path, help="create and recalculate using LibreOffice")
    options.add_argument("--verify", type=Path)
    args = parser.parse_args()
    build(args.build) if args.build else verify(args.verify)
