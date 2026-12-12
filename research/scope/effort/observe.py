"""Replay one adjudicated comparison against locally held publisher originals."""
import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from pypdf import PdfReader

from research.commitment.pilot.score import digest, require
from wse.scope_source import extract

HERE = Path(__file__).parent
LOCK = "42b03cb495a817aff6d0c41c2e285f741f7e5aee48263c65c0cbb88506034e03"
CIK = "https://www.sec.gov/CIK#0001046179"
MAPPING = "Adjudicator assigned issuer via cases/taiwan/companies/tsmc/company.json, issuerIdentity."
ADDITION = " plus a hypothetical additional site outside the listed population"


def reference():
    data = (HERE / "reference.json").read_bytes()
    require(sha256(data).hexdigest() == LOCK, "adjudication changed")
    return json.loads(data)


def documents(ref, opinion, report):
    inputs = [opinion.read_bytes(), report.read_bytes()]
    for raw, record in zip(inputs, ref["opinions"].values(), strict=True):
        require(sha256(raw).hexdigest() == record["sha256"], "different source version")
    # The 21 MB report is outside the upload profile. Select the predeclared page locally.
    excerpt = PdfReader(BytesIO(inputs[1]), strict=True).pages[235].extract_text().encode()
    a = extract(inputs[0], "pdf")
    b = extract(excerpt, "text")
    # Compare against exactly the 8 pages given to the fresh-context reviewer.
    pages = [sha256(s.encode()).hexdigest() for s in a["pages"] + b["pages"]]
    require(pages == (HERE / "pages.sha256").read_text().splitlines(), "different source text")
    require([digest(v["proposals"]) for v in (a, b)] == [
        "e96887fc279b337feaeae099efb2869e45f640c33d8238b7371658a001cdc452",
        "2b7613a08c4c33511651262ae178681ce9b256f87476c2940da5ea8fcf0198ec"
    ], "proposal or locator changed. Review again.")
    return a, b


def entries(extraction, accepted, changes):
    """Replay only the proposals reviewed for these exact documents, never auto-accept a new one."""
    proposals = extraction["proposals"]
    require(set(proposals) <= (accepted.keys() | changes.keys()), "unreviewed proposal")
    fields = {}
    for key, note in accepted.items():
        fields[key] = [dict(proposals[key], status="accepted", note=note)]
    for key, (value, page, line, end, note) in changes.items():
        fields[key] = [dict(status="corrected" if value else "unresolved", value=value, page=page,
                            line=line, end=end, note=note)]
    fields["entity"][0]["mapping"] = CIK
    fields["terms"][0]["mapping"] = ""
    return fields


def inputs(ref, a, b):
    t = ref["target"]
    request = dict(
        name=t["identity"], scheme=CIK.split("#")[0], identifier=CIK.split("#")[1],
        metric="Scope1", amount=t["amount"], unit=t["unit"], start=t["start"], end=t["end"],
        population=t["population"], level=t["level"], cutoff=ref["cutoff"],
        party="Hypothetical external reporting team", purpose="External reliance review",
        preparer="Public engineering comparison"
    )
    # Individual acceptances were assessed against the native PDF, not inferred from equality.
    first = entries(a, {
        "issued": "", "provider": "", "entity": MAPPING,
        "direct": "Underlying inventory engagement, including reliance on other opinions. See p. 1.",
        "population": "Rev.1 Annex A itself. PDF p. 2, lines 30-37 identify 39 sites and 22 subsidiaries.",
        "criteria": "Read with p. 1, line 38. The value-chain reference concerns Scope 3.",
        "procedure": "", "period": "Checked the split year against the PDF.",
        "metric": "", "unit": "", "level": "Reasonable only for Scopes 1 and 2.",
        "amount": "Total column equals 1890129 + 306387."
    }, {
        "terms": ("", 1, 6, 8, "Liability disclaimer. No affirmative grant or explicit ban established.")
    })
    first["population"][0]["mapping"] = t["population"]
    second = entries(b, {"direct": "The statement refers to separate opinions.", "level": ""}, {
        "issued": ("2026-07-21", 1, 319, 322, "Date in the signature block."),
        "provider": ("DNV", 1, 315, 315, "Issuer in the signature block."),
        "entity": (t["identity"], 1, 18, 20, MAPPING),
        "metric": ("Sustainability report", 1, 18, 20, "The subject is the report."),
        "procedure": ("ISAE 3000 (Revised) / Verisustain", 1, 33, 37,
                      "Record both the edition and methodology."),
        "period": ("", 1, 18, 20, "Year end given. No explicit beginning in this passage."),
        "terms": ("", 1, 230, 244, "No identified right of external reliance.")
    })
    candidates = []
    for i, (doc, fields, source) in enumerate(zip((a, b), (first, second), ref["opinions"].values(),
                                                 strict=True), 1):
        loc = " pp. 1-7" if i == 1 else " PDF p. 236, pypdf 6.21.4 plain excerpt"
        candidates.append(dict(
            id=f"c{i}", title=source["id"], version=source["sha256"],
            reference=source["url"] + loc, acquired=ref["knownBy"], known=ref["knownBy"],
            extraction=doc, fields=fields, withdrawn="", conversion=False
        ))
    return dict(policy="scope1-fit/1", target=request, xbrl=None, candidates=candidates,
                reason="Check the opinion's own assertion and the separate report engagement.")


def work(candidate):
    by_key = candidate["fields"]
    proposals = candidate["extraction"]["proposals"]

    def keys(status):
        return sorted(k for k in by_key if by_key[k][0]["status"] == status)

    return dict(proposed=sorted(proposals), accepted=keys("accepted"),
                corrected=sorted(set(keys("corrected")) & proposals.keys()),
                supplied=sorted(set(keys("corrected")) - proposals.keys()),
                unresolved=keys("unresolved"),
                mappings=sorted(k for k in by_key if by_key[k][0].get("mapping")))


def observe(opinion, report):
    from wse.scope import assess, reopen

    ref = reference()
    draft = inputs(ref, *documents(ref, opinion, report))
    initial = assess(draft)
    revision = deepcopy(draft)
    revision["target"]["population"] += ADDITION
    revision["reason"] = "Synthetic expansion of the requested population at the same cutoff."
    packet = assess(revision, initial)
    require(reopen(packet) == packet, "revision replay drift")
    require(packet["versions"][0] == initial["versions"][0], "history changed")
    stages = {}
    for name, v in zip(("initial", "change"), packet["versions"], strict=True):
        stages[name] = {
            c["id"]: {"technical": c["technical"], "reliance": c["reliance"],
                      "facets": {x["id"]: x["state"] for x in c["facets"]}}
            for c in v["result"]["candidates"]
        }
    deltas = packet["versions"][-1]["result"]["changes"]
    return dict(model=packet["model"], policy=draft["policy"],
                inputs=[v["result"]["build"]["inputSha256"] for v in packet["versions"]],
                deltas=[{k: d[k] for k in ("id", "facet", "before", "after")} for d in deltas],
                proposals={c["id"]: digest(c["extraction"]["proposals"]) for c in draft["candidates"]},
                review={c["id"]: work(c) for c in draft["candidates"]}, stages=stages)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("opinion", type=Path)
    cli.add_argument("report", type=Path)
    args = cli.parse_args()
    print(json.dumps(observe(args.opinion, args.report), indent=2, ensure_ascii=False, sort_keys=True))
