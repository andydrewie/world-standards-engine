"""Reviewed public summaries. The targets are frozen independently of extraction."""

from wse.scope import PACKAGE, ROOT, POLICY, assess, load
from wse.scope_source import extract

ANNEX = "DNV Annex A · 39 parent operating sites and 22 consolidated subsidiaries"
NAME = "Taiwan Semiconductor Manufacturing Company Limited"


def _candidate(record, key, i, src):
    doc = record[key]
    direct = doc["direct"]
    # WSE paraphrases selected facts, never distribute the opinion.
    rows = {
        "Issued": doc["issuedOn"],
        "Provider": doc["provider"],
        "Entity": NAME,
        "Period": "/".join(doc["period"]),
        "Direct": "yes" if direct else "no",
        "Procedure": doc["procedure"],
        "Level": doc["level"],
    }
    if direct:
        rows.update(
            Population=record["claim"]["boundary"]["en"],
            Metric="Scope1",
            Amount=doc["amount"],
            Unit=doc["unit"],
            Criteria=doc["criteria"],
        )
    else:
        rows["Metric"] = "Sustainability report · GHG verification excluded"
    text = "WSE public summary · 公開資料摘要\n" + "\n".join(f"{k}: {v}" for k, v in rows.items())
    x = extract(text.encode(), "text")
    fields = {}
    for line, (label, value) in enumerate(rows.items(), 2):
        k = label.lower()
        row = dict(status="accepted", value=value, page=1, line=line, end=line, note="")
        if k == "entity":
            row.update(
                mapping="https://www.sec.gov/CIK#0001046179",
                note="WSE issuer record · SEC CIK 0001046179 · 法人登記對應",
            )
        if k == "population":
            row.update(mapping=ANNEX, note="Opinion’s own Annex A only · 僅限意見書附錄 A")
        fields[k] = [row]
    return dict(
        id=f"c{i}",
        title=doc["reportId"],
        version=src["version"],
        known=src["knownBy"],
        reference=src["url"] + " · " + doc["locator"] + " · PDF SHA-256 " + src["content"]["sha256"],
        acquired="2026-12-11",
        fields=fields,
        extraction=x,
        withdrawn="",
        conversion=False,
    )


def example():
    company = load(ROOT / "cases/taiwan/companies/tsmc/company.json")
    sources = {r["id"]: r for r in company["sources"] + load(PACKAGE / "bundle.json")["sources"]}
    record = load(PACKAGE / "evidence.json")["companies"][0]
    target = dict(
        name=NAME,
        scheme="https://www.sec.gov/CIK",
        identifier="0001046179",
        metric="Scope1",
        amount="2196516",
        unit="tCO2e",
        start="2025-01-01",
        end="2025-12-31",
        population=ANNEX + " + 1 hypothetical site / 假設增列一處場址",
        level="reasonable",
        purpose="External reuse review / 評估對外引用",
        party="Example reader / 模擬使用者",
        cutoff="2026-12-12",
        preparer="WSE research / 研究示範",
    )
    cs = [
        _candidate(record, k, i, sources[record[k]["sourceId"]])
        for i, k in enumerate(("underlying", "umbrella"), 1)
    ]
    draft = dict(
        policy=POLICY,
        target=target,
        xbrl=None,
        candidates=cs,
        reason="Expanded request · hypothetical / 模擬擴大範圍",
    )
    first = assess(draft)
    target["population"] = ANNEX
    draft["reason"] = "Correct request to the opinion’s own population / 修正為原意見書範圍"
    second = assess(draft, first)
    cs[0]["withdrawn"] = target["cutoff"]
    draft["reason"] = "Synthetic withdrawal only / 模擬撤回，並非查證機構實際撤回"
    return assess(draft, second)
