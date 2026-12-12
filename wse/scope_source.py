"""Bounded native intake. Extraction suggests fields and has no authority to accept them."""

import hashlib
import io
import json
from datetime import date
from pathlib import Path
import re
import subprocess
import sys


PYPDF = "6.21.4"
METHODS = {"text": "utf8/1", "pdf": f"pypdf/{PYPDF}/plain/1"}
MAX_PDF = 12 * 1024 * 1024
MAX_TEXT = 200_000
MAX_PAGES = 64
ERRORS = {
    "source-type": [
        "Use a UTF-8 text excerpt or text-based PDF. Check the file type.",
        "請使用 UTF-8 純文字摘錄或含文字的 PDF，並確認檔案格式。",
    ],
    "source-size": [
        "Use a shorter excerpt (200 KB) or a smaller PDF (12 MiB, 64 pages, 200,000 characters).",
        "請縮短摘錄（200 KB 內）或選用較小的 PDF（12 MiB、64 頁、20 萬字元內）。",
    ],
    "source-scan": [
        "Some pages lack readable text. Check the original and supply a permitted, located excerpt.",
        "部分頁面無可讀文字。請核對原件並提供獲准使用且標明出處的摘錄。",
    ],
    "source-encrypted": [
        "This PDF is encrypted. Supply an authorized text excerpt with page references.",
        "PDF 已加密。請提供獲准使用且註明頁碼的文字摘錄。",
    ],
    "source-pdf": [
        "PDF extraction failed or exceeded its limits. Check the original or supply a located excerpt.",
        "PDF 擷取失敗或超出限制。請檢查原件或提供標明出處的文字摘錄。",
    ],
    "source-tool": [
        f"Install pypdf {PYPDF} from requirements.txt, or supply a text excerpt.",
        f"請依 requirements.txt 安裝 pypdf {PYPDF}，或提供文字摘錄。",
    ],
    "source-proposal": [
        "The suggested fields changed. Reimport the source and use a documented correction.",
        "建議欄位已變動。請重新匯入來源並註明更正依據。",
    ],
    "source-record": [
        "Source text, version or locator failed validation. Restore the original review or add a new source.",
        "來源文字、版本或定位資料未通過驗證。請復原原始審查紀錄或新增來源。",
    ],
}


def _pdf_worker():
    # Untrusted PDFs stay in a short-lived process. No paths or URLs are accepted.
    if sys.platform.startswith("linux"):
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2,) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (12, 12))
    try:
        import pypdf
    except ImportError:
        return "source-tool"
    if pypdf.__version__ != PYPDF:
        return "source-tool"
    pdf = pypdf.PdfReader(io.BytesIO(sys.stdin.buffer.read(MAX_PDF)), strict=True)
    if pdf.is_encrypted:
        return "source-encrypted"
    if len(pdf.pages) > MAX_PAGES:
        return "source-size"
    pages = []
    for page in pdf.pages:
        pages.append(page.extract_text(extraction_mode="plain"))
        if sum(map(len, pages)) > MAX_TEXT:
            return "source-size"
    return pages


def _pdf_pages(data):
    if not data.startswith(b"%PDF-"):
        raise ValueError("source-pdf")
    try:
        run = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).resolve())],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=16,
            check=True,
        )
        pages = json.loads(run.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError("source-pdf") from exc
    if isinstance(pages, str):
        raise ValueError(pages)
    return pages


def _check_pages(pages, kind):
    if type(pages) is not list or any(type(page) is not str for page in pages):
        raise ValueError("source-record")
    if len(pages) > MAX_PAGES or sum(map(len, pages)) > MAX_TEXT:
        raise ValueError("source-size")
    if kind == "text" and (len(pages) != 1 or pages[0].startswith("%PDF-")):
        raise ValueError("source-type")
    if not pages or any(not page.strip() or not any(c.isalnum() for c in page) for page in pages):
        raise ValueError("source-scan")
    if kind == "pdf" and any(
        re.fullmatch(r"(?:page\s*)?\d+(?:\s*(?:/|of)\s*\d+)?", page.strip(), re.I) for page in pages
    ):
        raise ValueError("source-scan")
    if any(re.search(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\ud800-\udfff]", page) for page in pages):
        raise ValueError("source-type")
    if kind == "text" and len(pages[0].encode()) > MAX_TEXT:
        raise ValueError("source-size")


# A field value is only a proposal. Names and populations are source descriptions,
# never implicit legal-identity or reporting-boundary crosswalks.
_LABELS = {
    "issued": ("issued date", "issue date", "date of issue", "出具日期", "簽發日期"),
    "provider": ("verifier", "verification provider", "verification body", "查證機構"),
    "entity": ("reporting entity", "organization", "報導個體", "報告主體"),
    "population": ("reporting population", "boundary", "報導母體", "盤查邊界"),
    "metric": ("subject", "指標"),
    "amount": ("quantity", "數量"),
    "unit": ("單位",),
    "period": ("reporting period", "報導期間", "盤查期間"),
    "direct": ("direct verification", "直接查證"),
    "procedure": ("verification procedure", "查證程序"),
    "criteria": ("inventory criteria", "盤查準則"),
    "level": ("assurance level", "level of assurance", "確信程度"),
    "terms": ("terms of use", "使用條款"),
}
_ALIASES = {name: key for key, names in _LABELS.items() for name in (key, *names)}
_MONTHS = "january february march april may june july august september october november december".split()
_DATE = r"(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}\s+[A-Za-z]{3,9},?\s+[0-9]{3} ?[0-9])"
_PERIOD = re.compile(rf"({_DATE})\s*(?:to|through|/|至|[–—-])\s*({_DATE})(?![0-9])", re.I)
_QUANTITY = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?"
_UNIT = r"\b(?:kg|t|tonnes?\s+of |metric tons? )\s*CO2e\b|(?:公斤|公噸)二氧化碳當量"
_ISO = r"\bISO\s*14064\s*-\s*([13])\s*:\s*([0-9]{4})\b"


def _day(s):
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
            return date.fromisoformat(s).isoformat()
        match = re.fullmatch(r"([0-9]{1,2})\s+([A-Za-z]{3,9}),?\s+([0-9]{3} ?[0-9])", s)
        if match:
            day, month, year = match.groups()
            return date(int(year.replace(" ", "")), _MONTHS.index(month.lower()) + 1, int(day)).isoformat()
    except ValueError:
        pass
    return None


# Only obvious whole-field omissions. A substantive reading still requires review.
_EMPTY = re.compile(
    r"(?:[-–—?…./]+|n[./ ]?a|tbd|tbc|null|nil|none|unknown|unavailable|"
    r"unspecified|pending|unresolved|missing|to be (?:confirmed|determined)|"
    r"not (?:known|provided|available|applicable|stated|specified|disclosed|reported)|"
    r"未知|不詳|不明|未(?:提供|知悉|確認|載明|列明|揭露|說明|定|知|填)|"
    r"不適用|無|待(?:確認|補|查|釐清|定)|無資料|無法確認)[.。]?", re.I
)


def incomplete(key, raw):
    s = " ".join(raw.split())
    if not s or _EMPTY.fullmatch(s):
        return True
    if key in ("criteria", "procedure"):
        # Naming the requested part without an edition cannot establish a different edition.
        part = "1" if key == "criteria" else "3"
        if re.search(rf"\bISO\s*14064\s*-\s*{part}\b", s, re.I) and not re.search(
            rf"\bISO\s*14064\s*-\s*{part}\s*:\s*[0-9]{{4}}\b", s, re.I
        ):
            return True
    return False


def _value(key, raw):
    s = raw.strip()
    if len(s) > 500 or not s.isprintable() or incomplete(key, s):
        return None
    if key == "issued":
        return _day(s)
    if key == "period":
        match = _PERIOD.fullmatch(s)
        if match:
            first, last = map(_day, match.groups())
            if first and last and first <= last:
                return f"{first}/{last}"
        return None
    if key == "amount":
        amount = s.replace(",", "")
        if (
            re.fullmatch(_QUANTITY, s)
            and re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", amount)
            and len(amount.replace(".", "")) <= 40
        ):
            return amount
        return None
    if key == "unit":
        if re.fullmatch(_UNIT, s, re.I):
            return "kgCO2e" if s.lower().startswith(("kg", "公斤")) else "tCO2e"
        return None
    if key == "metric" and re.fullmatch(r"(?:Scope\s*1|範疇一)(?: emissions|排放量)?", s, re.I):
        return "Scope1"
    if key in ("criteria", "procedure") and (match := re.fullmatch(_ISO, s, re.I)):
        return f"ISO 14064-{match[1]}:{match[2]}"
    if key in ("level", "direct", "terms"):
        choices = {
            "direct": {"yes": "yes", "no": "no", "是": "yes", "否": "no"},
            "level": {
                "reasonable": "reasonable",
                "limited": "limited",
                "合理": "reasonable",
                "有限": "limited",
                "合理確信": "reasonable",
                "有限確信": "limited",
            },
            "terms": {"restricted": "restricted", "受限": "restricted"},
        }
        return choices[key].get(s.lower().removesuffix(" assurance") if key == "level" else s.lower())
    return s


def _suggestions(lines):
    """Yield (key, text, first line, last line), leaving the actual passage intact."""
    for i, line in enumerate(lines, 1):
        name, sep, raw = line.partition(":")
        key = _ALIASES.get(name.lower().strip()) if sep else None
        if key and raw.strip():
            yield key, raw, i, i
            continue
        if key == "issued" or line.lower().startswith("issued place and date:"):
            if i < len(lines) and (m := re.search(_DATE, lines[i])):
                yield "issued", m.group(), i, i + 1

        if re.search(r"\bGHG verification is excluded\b", line, re.I):
            yield "direct", "no", i, i
        # A mention on a negative or hypothetical line is an unsafe suggestion.
        # This is a conservative filter, never a substitute for reviewing the passage.
        if re.search(
            r"\b(?:not|no|never|without|exclud\w*|except|hypothetical|forecast\w*|target\w*|"
            r"would|could|planned|proposed|example|projection\w*)\b|不適用|未查證|排除|預估|預測|目標|假設",
            line,
            re.I,
        ):
            continue
        if m := _PERIOD.search(line):
            yield "period", m.group(), i, i
        for m in re.finditer(_ISO, line, re.I):
            yield "criteria" if m[1] == "1" else "procedure", m.group(), i, i
        if re.search(r"(?:basis of|criteria (?:are|is)) (?:the )?GHG Protocol\b", line, re.I):
            yield "criteria", "GHG Protocol", i, i
        if re.search(r"\bISAE\)?\s*3000\b", line, re.I):
            yield "procedure", "ISAE 3000", i, i
        if m := re.fullmatch(r"(.{1,160}?) has been commissioned by (.+)", line, re.I):
            yield "provider", m[1], i, i
            if m[2].endswith(",") and i < len(lines) and lines[i].startswith(("Ltd.", "Inc.")):
                yield "entity", m[2] + " " + lines[i].split()[0], i, i + 1
            else:
                yield "entity", m[2].split(" (hereafter")[0], i, i
        if m := re.search(r"\bsites listed in (?:Annex|Appendix) [A-Z]\b", line, re.I):
            yield "population", m.group(), i, i
        if re.search(r"\bverification of the greenhouse gas statements\b", line, re.I):
            first = max(1, i - 2)
            text = " ".join(lines[first - 1 : i])
            if re.search(
                r"\bto perform (?:a )?verification of the greenhouse gas statements\b", text, re.I
            ) and not re.search(r"\b(?:not|no|without|except|exclud\w*)\b", text, re.I):
                yield "direct", "yes", first, i
        if m := re.search(r"\b(reasonable|limited) assurance on scope 1\b", line, re.I):
            yield "level", m[1], i, i
        if re.search(r"\bDirect \(Scope 1\) GHG emissions\b", line, re.I):
            for n in range(i, min(len(lines), i + 3)):
                if m := re.match(r"(reasonable|limited) level of assurance", lines[n], re.I):
                    yield "level", m[1], i, n + 1
        if re.match(r"Independent Limited Assurance Statement\b", line, re.I):
            yield "level", "limited", i, i

        # Only suggest a final column from multi-value rows with a total header.
        # Direct emissions mean Scope 1. The verification relationship is separate.
        m = re.match(
            r"(?:scope\s*1\b(?![\s]*(?:and\b|or\b|,|/|&))|1(?=: direct GHG emissions\b)|範疇一)", line, re.I
        )
        if not m:
            continue
        label, _, rest = line[m.end() :].partition(":")
        rest = (label + " " + rest).strip()
        unit = re.search(rf"(?:{_UNIT})$", rest, re.I)
        if unit:
            rest = rest[: unit.start()].strip()
        first = re.search("[0-9]", rest)
        if not first or not re.fullmatch(r"[a-zA-Z\s:=排放量]*", rest[: first.start()]):
            continue
        values = rest[first.start() :].split()
        if not all(re.fullmatch(_QUANTITY, x) for x in values):
            continue
        header = " ".join(lines[max(i - 5, 0) : i - 1])
        in_header = re.search(_UNIT, header, re.I)
        if len(values) > 1 and not (in_header and re.search(r"\btotal\b", header, re.I)):
            continue
        if (
            not (unit or in_header)
            and first.start()
            and not re.search(r"emissions?|排放量", rest[: first.start()], re.I)
        ):
            continue
        yield "metric", "Scope1", i, i
        yield "amount", values[-1], max(1, i - 4) if len(values) > 1 else i, i
        if unit:
            yield "unit", unit.group(), i, i
        elif in_header:
            yield "unit", in_header.group(), max(1, i - 4), i


def _propose(pages):
    found = {}
    for number, page in enumerate(pages, 1):
        # Match labels in a normalized copy. Page and line numbers refer to the original.
        # Do not normalize superscripts or fractions into different quantities.
        lines = [
            " ".join(s.lstrip("\ufeff").replace("：", ":").replace("CO₂", "CO2").split())
            if len(s) <= 2048
            else ""
            for s in page.split("\n")
        ]
        for key, raw, start, end in _suggestions(lines):
            value = _value(key, raw)
            row = {"page": number, "line": start, "end": end, "value": value}
            found.setdefault(key, {}).setdefault(value, row)
    return {k: next(iter(v.values())) for k, v in found.items() if len(v) == 1 and None not in v}


def _text_digest(pages):
    return hashlib.sha256(json.dumps(pages, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def extract(content: bytes, kind: str):
    """Return the original-byte hash, extracted text pages and unreviewed proposals."""
    if type(content) is not bytes or type(kind) is not str or kind not in METHODS:
        raise ValueError("source-type")
    if len(content) > (MAX_TEXT if kind == "text" else MAX_PDF):
        raise ValueError("source-size")
    if kind == "text":
        try:
            pages = [content.decode("utf-8")]
        except UnicodeDecodeError as exc:
            raise ValueError("source-type") from exc
    else:
        pages = _pdf_pages(content)
    _check_pages(pages, kind)
    return {
        "kind": kind,
        "sha256": hashlib.sha256(content).hexdigest(),
        "textSha256": _text_digest(pages),
        "method": METHODS[kind],
        "pages": pages,
        "proposals": _propose(pages),
    }


def validate_source(extraction):
    """Verify the retained record without opening native files or regenerating proposals."""
    if type(extraction) is not dict or set(extraction) != {
        "kind",
        "sha256",
        "textSha256",
        "method",
        "pages",
        "proposals",
    }:
        raise ValueError("source-record")
    kind, pages = extraction["kind"], extraction["pages"]
    if type(kind) is not str or kind not in METHODS or extraction["method"] != METHODS[kind]:
        raise ValueError("source-record")
    _check_pages(pages, kind)
    if not (
        type(extraction["sha256"]) is str
        and re.fullmatch(r"[a-f0-9]{64}", extraction["sha256"])
        and _text_digest(pages) == extraction["textSha256"]
    ):
        raise ValueError("source-record")
    if kind == "text" and hashlib.sha256(pages[0].encode()).hexdigest() != extraction["sha256"]:
        raise ValueError("source-record")
    proposals = extraction["proposals"]
    if type(proposals) is not dict or not proposals.keys() <= _LABELS.keys():
        raise ValueError("source-record")
    lengths = [p.count("\n") + 1 for p in pages]
    for key, row in proposals.items():
        if type(row) is not dict or set(row) != {"value", "page", "line", "end"}:
            raise ValueError("source-record")
        if not (
            all(type(row[s]) is int for s in ("page", "line", "end"))
            and 1 <= row["page"] <= len(pages)
            and 1 <= row["line"] <= row["end"] <= lengths[row["page"] - 1]
            and type(row["value"]) is str
            and _value(key, row["value"]) == row["value"]
        ):
            raise ValueError("source-record")


def verify_proposals(extraction):
    """For new candidates only. Reject substituted suggestions without overwriting anything."""
    validate_source(extraction)
    if _propose(extraction["pages"]) != extraction["proposals"]:
        raise ValueError("source-proposal")


if __name__ == "__main__":
    sys.stdout.buffer.write(json.dumps(_pdf_worker()).encode())
