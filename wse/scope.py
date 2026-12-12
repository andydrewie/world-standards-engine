"""One reviewed source per Lean alternative. No legal eligibility or publication decision."""

import base64
from copy import deepcopy
from datetime import date
from decimal import Decimal, localcontext
import re

from . import scope_source, scope_xbrl
from .assurance_fit import FACETS, PACKAGE
from .records import ROOT, canonical, decode_json, digest, load
from .service import evaluate

MODEL = "scope-review/1"
POLICY = "scope1-fit/1"
BUNDLE_SHA = "805ec0eba8dbb41e410e2bbabf40b07bbcfe4cc174f56a566cf23216e0808403"
BASE = "240cd51b70cf3981affcafab408d5216684d5550"
ORIGIN = f"https://github.com/andydrewie/world-standards-engine/blob/{BASE}/{PACKAGE.relative_to(ROOT)}/bundle.json"
TARGET = "name scheme identifier metric amount unit start end population level purpose party cutoff preparer"
META = "id title version reference extraction"
KEYS = "issued provider entity population metric amount unit period direct procedure criteria level terms".split()
MAPPED = {"entity", "population", "terms"}
LOC = ("page", "line", "end")
NUM = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?")
LABELS = dict(
    zip(
        FACETS,
        [
            ["Document and dates", "文件與日期"],
            ["Direct verification", "直接查證"],
            ["Legal entity", "法人"],
            ["Metric", "指標"],
            ["Unit", "單位"],
            ["Quantity", "數值"],
            ["Period", "期間"],
            ["Population", "母體"],
            ["Procedure", "程序"],
            ["Inventory criteria", "盤查準則"],
            ["Assurance level", "確信程度"],
        ],
        strict=True,
    )
)
ACTIONS = dict(
    zip(
        FACETS,
        [
            [
                "Preparer · obtain the opinion, provider, issue date and dated availability record.",
                "編製人員應取得意見書、查證機構、出具日與可取得日期的佐證。",
            ],
            [
                "Verifier · identify an opinion covering the underlying emissions.",
                "查證機構應指出直接涵蓋排放量的查證意見。",
            ],
            [
                "Reporting lead · document the registration crosswalk.",
                "報導主管應記錄法人登記識別碼的對應依據。",
            ],
            ["Reporting lead · locate the specific Scope 1 line.", "報導主管應查明範疇一所列項目。"],
            ["Preparer · verify the unit and any exact conversion.", "編製人員應確認單位及精確換算。"],
            ["Preparer · reconcile the reported total and its precision.", "編製人員應核對總量及精度。"],
            ["Verifier · locate coverage for both period endpoints.", "查證機構應核實涵蓋期間的起訖日。"],
            [
                "Operations · reconcile the site and entity list or narrow the claim.",
                "營運團隊應核對場址與法人清單，或縮小聲明範圍。",
            ],
            [
                "Verifier · confirm the named verification procedure and edition.",
                "查證機構應核對查證程序及版本。",
            ],
            [
                "Inventory owner · locate the stated inventory criteria and edition.",
                "盤查負責人應查找所列盤查準則及版本。",
            ],
            ["Verifier · identify the level for this metric alone.", "查證機構應確認該指標的確信程度。"],
        ],
        strict=True,
    )
)


def require(
    ok,
    en="Unexpected or incomplete record. Restore the original packet.",
    zh="紀錄不完整或格式不符。請復原原始檔。",
):
    if not ok:
        raise ValueError(en + " " + zh)


def shape(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()))


def clean(s, *, optional=False, limit=2000):
    require(
        isinstance(s, str) and len(s) <= limit and (optional or s.strip()) and s.isprintable(),
        "Use a short, single-line value for each required field.",
        "請逐項填寫簡短的單行內容。",
    )


def day(s):
    try:
        require(date.fromisoformat(s).isoformat() == s)
    except (ValueError, TypeError):
        raise ValueError("Use a valid YYYY-MM-DD date. 請輸入有效的 YYYY-MM-DD 日期。") from None
    return s


def passage(extraction, row):
    p, i, j = (row[k] for k in LOC)
    require(all(type(n) is int for n in (p, i, j)) and 1 <= p <= len(extraction["pages"]))
    lines = extraction["pages"][p - 1].split("\n")
    require(1 <= i <= j <= len(lines), "Check cited lines.", "請核對引用行號。")
    text = "\n".join(lines[i - 1 : j])
    require(text.strip(), "Cite a nonblank passage.", "請引用非空白段落。")
    return text


def _reviewed(c, t):
    source = c["extraction"]
    scope_source.validate_source(source)
    require(type(c["fields"]) is dict and c["fields"].keys() <= set(KEYS))
    readings = {k: [] for k in KEYS}
    for key, rows in c["fields"].items():
        require(type(rows) is list and len(rows) <= 8)
        for row in rows:
            shape(row, "status value note page line end" + (" mapping" if key in MAPPED else ""))
            require(row["status"] in ("accepted", "corrected", "unresolved", "rejected"))
            require(all(type(row[k]) is int for k in LOC))
            clean(row["note"], optional=True)
            clean(row["value"], optional=True)
            if key in MAPPED:
                clean(row["mapping"], optional=True, limit=4100)
            if row["status"] in ("unresolved", "rejected"):
                continue
            passage(source, row)
            v = row["value"]
            clean(v)
            require(
                not scope_source.incomplete(key, v),
                "A placeholder or missing edition is not a reading. Leave this field unresolved.",
                "占位文字或缺漏的版本無法作為依據。請將此欄保留未決。",
            )
            if row["status"] == "accepted":
                require(
                    {k: row[k] for k in (*LOC, "value")} == source["proposals"].get(key),
                    "Record edited fields as corrections with a reason.",
                    "修改欄位後請選擇更正並註明原因。",
                )
            if row["status"] == "corrected" or row.get("mapping"):
                require(
                    row["note"].strip(), "Document the mapping or correction basis.", "請記錄對應或更正依據。"
                )
            if row.get("mapping"):
                bound = row["mapping"].removeprefix("!")
                if key == "entity":
                    namespace, sep, identifier = bound.partition("#")
                    require(
                        sep,
                        "Map a registered namespace#identifier or leave open.",
                        "請核對命名空間#識別碼，或保留未決。",
                    )
                    scope_xbrl.validate_fields(dict(t, scheme=namespace, identifier=identifier))
                elif key == "population":
                    scope_xbrl.validate_fields(dict(t, population=bound))
                else:
                    require(row["mapping"].count("|") == 1 and all(row["mapping"].split("|")))
            if key == "issued":
                day(v)
            if key == "amount":
                require(
                    NUM.fullmatch(v) and len(v.replace(".", "")) <= 40,
                    "Check the exact decimal.",
                    "請核對十進位數值。",
                )
            if key == "period":
                dates = v.split("/")
                require(
                    len(dates) == 2 and day(dates[0]) <= day(dates[1]),
                    "Use start/end dates.",
                    "請填起始日/結束日。",
                )
            if key == "direct":
                require(v in ("yes", "no"))
            if key == "terms":
                require(v == "restricted")
            readings[key].append(row)
    return readings


def _validate(d, old):
    shape(d, "policy target xbrl candidates reason")
    require(d["policy"] == POLICY)
    clean(d["reason"], optional=old is None)
    t = d["target"]
    shape(t, TARGET)
    for v in t.values():
        clean(v)
    require(
        not any(scope_source.incomplete(k, t[k]) for k in ("name", "population", "party", "purpose", "preparer")),
        "Supply the actual claim, intended use and reviewer labels before comparing.",
        "請填妥實際聲明、預定用途與審閱人資料後再比對。",
    )
    scope_xbrl.validate_fields(t)
    require(t["level"] in ("reasonable", "limited") and "|" not in t["purpose"] + t["party"])
    require(
        day(t["cutoff"]) >= t["end"],
        "Choose a cutoff after the reporting period.",
        "截止日不得早於報導期末。",
    )
    receipt = None
    if d["xbrl"] is not None:
        require(isinstance(d["xbrl"], str) and len(d["xbrl"]) <= 200000)
        imported = scope_xbrl.import_claim(base64.b64decode(d["xbrl"], validate=True))
        require(
            all(t[k] == v for k, v in imported["fields"].items()),
            "Re-import the changed XBRL or detach it first.",
            "請重新匯入變更後的 XBRL，或先解除連結。",
        )
        receipt = imported["receipt"]
    cs = d["candidates"]
    require(type(cs) is list and 1 <= len(cs) <= 12, "Add 1–12 candidates.", "請加入 1 至 12 份候選文件。")
    previous = {}
    if old:
        require(
            t["cutoff"] >= old["target"]["cutoff"],
            "Reopen the earlier revision to see its cutoff.",
            "欲檢視較早截止日，請開啟歷史版本。",
        )
        previous = {c["id"]: c for c in old["candidates"]}
    ids = set()
    for c in cs:
        shape(c, META + " acquired known fields withdrawn conversion")
        for k in "id title version reference acquired".split():
            clean(c[k])
        require(re.fullmatch(r"[A-Za-z0-9._-]{1,80}", c["id"]) and c["id"] not in ids)
        ids.add(c["id"])
        require(type(c["conversion"]) is bool)
        day(c["acquired"])
        if c["known"] != "":
            day(c["known"])
        if c["withdrawn"] != "":
            require(
                day(c["withdrawn"]) <= t["cutoff"], "Withdrawal is after the cutoff.", "撤回日晚於截止日。"
            )
        prior = previous.get(c["id"])
        if prior:
            require(
                all(c[k] == prior[k] for k in META.split()),
                "Retain the original. Add a replacement with a new ID.",
                "保留原件並以不同識別碼新增替代文件。",
            )
            require(
                not prior["withdrawn"] or c == prior,
                "A withdrawn source stays withdrawn.",
                "已撤回文件不得恢復。",
            )
    require(
        previous.keys() <= ids,
        "Withdraw a source instead of deleting its record.",
        "請撤回文件並保留歷史紀錄。",
    )
    return receipt


def _states(t, c):
    rows = _reviewed(c, t)

    def values(k):
        return list(dict.fromkeys(r["value"] for r in rows[k]))

    def one(k):
        return next(iter(values(k)), "")

    def observed(k):
        return " / ".join(values(k))

    def ambiguous(k):
        if k == "amount":
            return len(set(map(Decimal, values(k)))) > 1
        return len(values(k)) > 1

    period = t["start"] + "/" + t["end"]
    issue = one("issued")
    cut = t["cutoff"]
    withdrawn = bool(c["withdrawn"])
    require(
        not withdrawn or not issue or min(values("issued")) <= c["withdrawn"],
        "A withdrawal cannot predate the opinion.",
        "撤回日期不得早於意見書出具日期。",
    )
    hidden = withdrawn or not c["known"] or c["known"] > cut or (issue and min(values("issued")) > cut)
    if withdrawn:
        message = [
            "This document was withdrawn. Its earlier result remains in history.",
            "文件已撤回，原判定保留在歷史版本。",
        ]
    elif not c["known"]:
        message = [
            "Availability is undocumented. Retrieval alone cannot backdate evidence.",
            "可取得日期缺乏佐證，取得日無法回推。",
        ]
    else:
        message = ["This version was unavailable by the cutoff.", "此版本在截止日尚無法取得。"]
    facets = []

    def add(fid, state, expected, actual, why=None):
        if hidden:
            state, actual, why = "unknown", "", message
        if not why:
            why = {
                "yes": ["The reviewed value matches this request.", "已審閱的數值或內容符合本次要求。"],
                "no": [
                    f"Requested {expected}. The reviewed source gives {actual}.",
                    f"要求為 {expected}，文件所載為 {actual}。",
                ],
                "unknown": ["No reviewed value establishes this comparison.", "缺乏可供比對的已審閱資料。"],
                "conflict": [
                    "Competing readings remain. Neither takes precedence.",
                    "解讀仍有衝突，未採優先順序。",
                ],
            }[state]
        facets.append(
            dict(
                id=fid,
                state=state,
                expected=expected,
                observed=actual,
                why=why,
                next=ACTIONS[fid] if state != "yes" else ["Keep the cited passage.", "保留引用段落。"],
            )
        )

    impossible = any(
        c["acquired"] < issued or c["known"] < issued
        or any(issued < interval.split("/")[1] for interval in values("period"))
        for issued in values("issued")
    )
    date_state = (
        "conflict"
        if impossible or ambiguous("issued") or ambiguous("provider")
        else "yes"
        if issue and one("provider")
        else "unknown"
    )
    add(
        "document-available",
        date_state,
        cut,
        f"{observed('provider')} · {observed('issued')} / {c['known']}",
        [
            "The issue date conflicts with the document period, acquisition or availability. Check the original dates.",
            "出具日與文件期間、取得日或可取得日矛盾，請核對原始日期。",
        ]
        if impossible
        else None,
    )

    def simple(fid, key, expected):
        status = (
            "conflict"
            if ambiguous(key)
            else "unknown"
            if not one(key)
            else "yes"
            if one(key) == expected
            else "no"
        )
        add(fid, status, expected, observed(key))

    def crosswalk(fid, key, expected):
        links = {r["mapping"] for r in rows[key] if r["mapping"]}
        link = " / ".join(sorted(links))
        state = (
            "conflict"
            if len(links) > 1 or ambiguous(key)
            else "unknown"
            if not link or (link.startswith("!") and link != "!" + expected)
            else "yes"
            if link == expected
            else "no"
        )
        why = (
            [
                "A label alone cannot establish correspondence. Review the crosswalk.",
                "僅憑名稱無法建立對應，請核對識別碼或涵蓋清單。",
            ]
            if state == "unknown"
            else None
        )
        add(
            fid,
            state,
            expected,
            observed(key) + " → " + link if link and observed(key) != link else observed(key),
            why,
        )

    simple("direct-verification", "direct", "yes")
    crosswalk("issuer", "entity", t["scheme"] + "#" + t["identifier"])
    simple("metric", "metric", t["metric"])
    unit = one("unit")
    convertible = (
        unit in ("kgCO2e", "tCO2e") and unit != t["unit"] and c["conversion"] and not ambiguous("unit")
    )
    if convertible:
        add(
            "unit",
            "yes",
            t["unit"],
            unit,
            ["Reviewed conversion at 1 tCO2e = 1000 kgCO2e.", "已審閱換算，1 tCO2e = 1000 kgCO2e。"],
        )
    else:
        simple("unit", "unit", t["unit"])
    amount = one("amount")
    quantity = observed("amount")
    if ambiguous("amount"):
        match = "conflict"
    elif not amount or ambiguous("unit") or (unit != t["unit"] and not convertible):
        match = "unknown"
    else:
        with localcontext() as ctx:
            ctx.prec = 48
            v = Decimal(amount)
            if convertible:
                v = v.scaleb(-3 if unit == "kgCO2e" else 3)
                quantity += f" {unit} → {v:f} {t['unit']}"
            match = "yes" if v == Decimal(t["amount"]) else "no"
    add("amount", match, t["amount"], quantity)
    simple("period", "period", period)
    crosswalk("boundary", "population", t["population"])
    simple("procedure", "procedure", "ISO 14064-3:2019")
    simple("inventory-criteria", "criteria", "ISO 14064-1:2018")
    simple("level", "level", t["level"])
    restricted = not hidden and any(r["mapping"] == t["party"] + "|" + t["purpose"] for r in rows["terms"])
    return facets, "restricted" if restricted else "unresolved"


def _changes(old, results, t):
    if not old:
        return []
    prior = {c["id"]: c for c in old["result"]["candidates"]}
    changes = []
    for c in results:
        previous = prior.get(c["id"])

        def delta(f, b, a, why):
            changes.append(dict(id=c["id"], facet=f, before=b, after=a, why=why))

        if not previous:
            delta(
                "candidate", "—", c["technical"], ["New document, reviewed separately.", "新文件另行審閱。"]
            )
            continue
        for b, a in zip(previous["facets"], c["facets"], strict=True):
            if b != a:
                if a["state"] == b["state"] == "unknown" and not (a["observed"] or b["observed"]):
                    continue
                # A cutoff advance alone does not change the evidence that established a date.
                if a["id"] == "document-available" and {**b, "expected": a["expected"]} == a:
                    continue
                why = a["why"]
                if a["expected"] != b["expected"] and a["id"] != "document-available":
                    why = [
                        f"Request changed from {b['expected']} to {a['expected']}. " + why[0],
                        f"要求從 {b['expected']} 改為 {a['expected']}。" + why[1],
                    ]
                delta(a["id"], b["state"], a["state"], why)
        if previous["reliance"] != c["reliance"] or any(
            t[k] != old["draft"]["target"][k] for k in ("purpose", "party")
        ):
            delta(
                "reliance",
                previous["reliance"],
                c["reliance"],
                ["Review the intended party and use.", "複核預定使用者及用途。"],
            )
    return changes


def _evaluate(d, old):
    receipt = _validate(d, old["draft"] if old else None)
    bundle = (PACKAGE / "bundle.json").read_bytes()
    require(
        digest(bundle) == BUNDLE_SHA,
        "Policy source changed. Restore the pinned edition.",
        "政策來源已變更，請復原指定版本。",
    )
    # Project only WSE's research expressions into a non-jurisdictional profile.
    rules = [dict(r, profiles=["scope1"]) for r in decode_json(bundle)["rules"]]
    t = d["target"]
    options, results = [], []
    for c in d["candidates"]:
        facets, reliance = _states(t, c)
        facts = {"tw.assurance.fit." + r["id"]: r["state"] for r in facets}
        facts["tw.assurance.requested"] = "yes"
        options.append(dict(id=c["id"], label=c["id"], facts=facts, costs=[]))
        results.append(
            dict(id=c["id"], sourceSha256=c["extraction"]["sha256"], facets=facets, reliance=reliance)
        )
    query = dict(
        schemaVersion="1.0.0",
        decisionId="scope-review",
        profile="scope1",
        actionDate=t["cutoff"],
        knowledgeDate=t["cutoff"],
        coverageGaps=[],
        rules=rules,
        alternatives=options,
    )
    # A second file representation is never a basis to restore withdrawn support.
    # Compare complete normalized text only for exclusion, never for a positive fit.
    def aliases(c):
        x = c["extraction"]
        return {
            ("bytes", x["sha256"]),
            ("text", digest(" ".join(" ".join(x["pages"]).split()).encode())),
            ("reference", c["reference"].strip(), c["version"].strip()),
        }

    retired = {key for c in d["candidates"] if c["withdrawn"] for key in aliases(c)}
    require(
        all(c["withdrawn"] or retired.isdisjoint(aliases(c)) for c in d["candidates"]),
        "An active document duplicates withdrawn content or a source version. Withdraw all aliases.",
        "使用中的文件與撤回內容或來源版本重複。請撤回所有複本。",
    )
    evaluated, build = evaluate(query)
    byid = {a["id"]: a for a in evaluated["alternatives"]}
    for row, c in zip(results, d["candidates"], strict=True):
        outcome = byid[c["id"]]
        row["findings"] = outcome["findings"]
        status = row["leanStatus"] = outcome["status"]
        require(len(row["findings"]) == 7)
        if c["withdrawn"]:
            technical = "withdrawn"
        elif status == "ready-within-assessed-scope":
            technical = "match"
        elif status == "blocked-under-assessed-rules":
            technical = "mismatch"
        elif any(f["evidence"] == "conflicting" for f in row["findings"]):
            technical = "conflict"
        else:
            require(status in ("conditional", "review-required"))
            technical = "unknown"
        row["technical"] = technical
    return dict(
        policy=POLICY,
        interpretation=ORIGIN,
        bundleSha256=BUNDLE_SHA,
        build=build,
        cutoff=t["cutoff"],
        inputXbrl=receipt,
        query=query,
        candidates=results,
        changes=_changes(old, results, t),
        permissionGranted=False,
    )


def _hash(item):
    return digest(canonical({k: v for k, v in item.items() if k != "hash"}))


def reopen(packet):
    """Replay every accepted version. Preserve the originating binary receipt across platforms."""
    shape(packet, "model versions")
    versions = packet["versions"]
    require(packet["model"] == MODEL and type(versions) is list and 1 <= len(versions) <= 50)
    prior = None
    for n, item in enumerate(versions, 1):
        shape(item, "n draft result previous hash")
        require(
            type(item["n"]) is int
            and item["n"] == n
            and item["previous"] == (prior["hash"] if prior else None)
            and item["hash"] == _hash(item),
            "The history changed. Restore a trusted copy.",
            "歷史已變更，請還原可信的備份。",
        )
        actual = _evaluate(item["draft"], prior)
        recorded = item["result"]["build"]["binarySha256"]
        require(isinstance(recorded, str) and re.fullmatch(r"[0-9a-f]{64}", recorded))
        actual["build"]["binarySha256"] = recorded
        require(
            canonical(actual) == canonical(item["result"]),
            "Replay differs. Check model and inputs.",
            "重播不符，請核對模型及輸入。",
        )
        prior = item
    return packet


def assess(draft, packet=None):
    versions = [] if packet is None else list(reopen(packet)["versions"])
    require(len(versions) < 50, "Archive this review and start another.", "請封存本次審閱並另建新案。")
    before = versions[-1] if versions else None
    version = dict(
        n=len(versions) + 1,
        previous=before["hash"] if before else None,
        draft=deepcopy(draft),
        result=_evaluate(draft, before),
    )
    existing = {c["id"] for c in before["draft"]["candidates"]} if before else set()
    for c in draft["candidates"]:
        if c["id"] not in existing:
            scope_source.verify_proposals(c["extraction"])
    version["hash"] = _hash(version)
    return dict(model=MODEL, versions=[*versions, version])


def brief(packet, n, lang="en"):
    from .scope_brief import write

    return write(packet["versions"][n - 1], lang)


def export(packet, n, fmt):
    reopen(packet)
    require(type(n) is int and 1 <= n <= len(packet["versions"]))
    item = packet["versions"][n - 1]
    if fmt == "json":
        return canonical(dict(model=MODEL, versions=packet["versions"][:n]))
    if fmt == "zip":
        return scope_xbrl.review_zip(item["draft"]["target"], item["result"], version=item["hash"])
    require(fmt in ("en", "zh-Hant"))
    return brief(packet, n, fmt).encode()


def main():
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Local Scope 1 evidence review · 本機範疇一證據審閱")
    sub = parser.add_subparsers(dest="action", required=True)
    for cmd in ("assess", "export", "reopen", "extract", "assertion", "example", "verify-source"):
        p = sub.add_parser(cmd)
        if cmd != "example":
            p.add_argument("file", type=Path)
        if cmd == "assess":
            p.add_argument("--previous", type=Path)
        if cmd == "export":
            p.add_argument("--format", choices=["en", "zh-Hant", "json", "zip"], required=True)
            p.add_argument("--version", type=int)
        if cmd == "verify-source":
            p.add_argument("candidate")
            p.add_argument("original", type=Path)
            p.add_argument("--version", type=int)
        if cmd == "extract":
            p.add_argument("--kind", choices=["pdf", "text"], required=True)
    args = parser.parse_args()
    try:
        if args.action == "example":
            from apps.scope.example import example

            result = example()
        elif args.action == "extract":
            result = scope_source.extract(args.file.read_bytes(), args.kind)
        elif args.action == "assertion":
            result = scope_xbrl.import_claim(args.file.read_bytes())
        elif args.action == "assess":
            result = assess(load(args.file), load(args.previous) if args.previous else None)
        elif args.action == "verify-source":
            versions = reopen(load(args.file))["versions"]
            n = args.version if args.version is not None else len(versions)
            require(1 <= n <= len(versions))
            source = {c["id"]: c for c in versions[n - 1]["draft"]["candidates"]}[args.candidate][
                "extraction"
            ]
            data = args.original.read_bytes()
            require(digest(data) == source["sha256"], "Wrong document version.", "文件版本不符。")
            fresh = scope_source.extract(data, source["kind"])
            require(
                fresh["textSha256"] == source["textSha256"], "Extracted text changed.", "擷取文字已變更。"
            )
            result = dict(bytesAndTextMatch=True, sha256=source["sha256"], method=source["method"])
        elif args.action == "reopen":
            result = reopen(load(args.file))
        else:
            doc = load(args.file)
            n = args.version if args.version is not None else len(doc["versions"])
            sys.stdout.buffer.write(export(doc, n, args.format))
            return
        sys.stdout.buffer.write(canonical(result) + b"\n")
    except (KeyError, ValueError, OSError, TypeError, RuntimeError, RecursionError) as e:
        parser.error(
            " / ".join(
                scope_source.ERRORS.get(
                    str(e),
                    ["Check the file or restore a trusted copy.", "請核對檔案或還原可信版本。", str(e)[:300]],
                )
            )
        )


if __name__ == "__main__":
    main()
