"""Read the actual dated graph, verify selected SEC receipts offline and challenge role joins."""
from __future__ import annotations

import argparse
import datetime as dt
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
LAST = "2026-12-17"


def require(ok, key):
    if not ok:
        raise ValueError(key)


def digest(data):
    return sha256(data).hexdigest()


class Read(HTMLParser):
    """Offsets include both old and new text in the amendment. See redlines()."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = []
        self.txt = []

    def handle_starttag(self, name, attrs):
        if name in {"script", "style", "noscript", "template", "ix:header", "ix:hidden"}:
            self.skip.append(name)

    def handle_endtag(self, name):
        if self.skip and self.skip[-1] == name:
            self.skip.pop()

    def handle_data(self, data):
        if not self.skip:
            self.txt.append(data)


def redlines(raw, passages):
    # Two specific cross-reference edits only. No general legal-document parser.
    require(passages["original1"].count("Section 4.02(m)") == 2, "unexpected original references")
    for key in ("amend1", "amend2"):
        require("Section 4.02( m l )" in passages[key], key + " flat-text control")
    positions = [m.end() for m in re.finditer("invoices from the Parent", raw)]
    require(len(positions) == 2, "invoice reference count")
    for start in positions:
        fragment = raw[start:start + 560]
        require(re.search(r"4\.02\(.{0,120}?<STRIKE>m</STRIKE>.{0,115}?"
                          r"<U [^>]*double[^>]*>l</U>", fragment, re.I | re.S),
                "amendment lost a deletion or insertion")
    # Deliberately flatten the tags. The apparent text must fail this same test.
    require("<STRIKE>" not in passages["amend1"], "redline stress")
    return 2


def check_raw(raw_dir, finance, receipts):
    extracts = {}
    amendment = None
    for k, source in receipts.items():
        name = source["file"]
        require(Path(name).name == name and name.endswith((".html", ".body")), "receipt filename")
        data = ((finance if k == 'F40' else raw_dir) / name).read_bytes()
        require(digest(data) == source["sha256"], k + " body mismatch")
        markup = data.decode("utf-8-sig")
        if k == "CWFA":
            amendment = markup
        view = Read()
        view.feed(markup)
        view.close()
        text = " ".join(unicodedata.normalize("NFKC", " ".join(view.txt)).split())
        for segment in source["passages"]:
            start, stop, key = segment["start"], segment["stop"], segment["key"]
            require(0 <= start < stop <= len(text) and key not in extracts, key)
            extracts[key] = text[start:stop]
            require(digest(extracts[key].encode("utf-8")) == segment["sha256"], k + "/" + key)
    count = redlines(amendment, extracts)
    # Fail if ordinary stripping would pass the revision-specific test.
    try:
        redlines(re.sub(r"</?STRIKE>", "", amendment), extracts)
    except ValueError as error:
        require("lost a deletion" in str(error), "unexpected redline failure")
    else:
        raise ValueError("stripped deletion accepted")
    # Short controls on the scope-sensitive items. Read full passages independently.
    tokens = {
        "borrowing": ["indirect subsidiary", "a customer contract"],
        "recourse": ["limited recourse"], "signature": ["as a Lender"],
        "window1": ["June 30, 2024"], "window1a": ["June 30, 2024"],
        "full1": ["fully drawn", "December 31, 2024", "U.S. Bank Trust Company"],
        "shortAgent": ["U.S. Bank, N.A."], "serial1": ["fourteen (14)", "serial numbers"],
        "serial1a": ["serial numbers"], "schedule1": ["bi-weekly", "actually received", "invoiced"],
        "schedule1a": ["bi-weekly", "actually received", "invoiced"],
        "processor": ["Payment Processor", "released by CoreWeave"],
        "title": ["CoreWeave Systems"], "priority": ["order of precedence"],
        "balance1": ["1,553", "2,012"], "balance": ["4,583", "1,139"],
        "license": ["primary obligor", "CW SPV"], "obligor": ["primary obligor"],
        "invoice": ["invoice from the Parent", "Top-Up DDTL Draw", "DC Funding Conditions"],
        "condition": ["first priority", "deemed satisfied", "accepted GPU Clusters"],
        "payer": ["transferred to Parent", "used by the Borrower"],
        "agents": ["confirm receipt", "written notice"], "follow": ["Coordinating Lead Arrangers"],
        "request": ["six (6) Business Days"], "request55": ["three (3) Business Days"],
        "certificate45": ["three (3) Business Days", "Withdrawal Certificate"],
        "release45": ["without any further consent", "Final Withdrawal"],
        "follow45": ["Administrative Agent may reasonably agree"],
    }
    for k, words in tokens.items():
        for word in words:
            require(word in extracts[k], k + " / " + word)
    return dict(bodies=len(receipts), ranges=len(extracts), checks=len(tokens),
                correctedReferences=count, strippedRedlineRejected=True)


def day_minus(day, older):
    return (dt.date.fromisoformat(day) - dt.date.fromisoformat(older)).days


def visibility(index, receipts, date):
    actual = index(date)
    require(not any(actual["permissions"].values()), "unexpected permission")
    rows = {r["id"]: r for r in actual["links"]}
    keys = set()
    for source in receipts.values():
        key = source["member"]
        require((key in rows) == (date >= source["known"]), "timing " + key)
        if key in rows:
            r = rows[key]
            require(r["status"] == "documented" and r["maySatisfyTransaction"] is False
                    and r["access"] == "public-reference-only", "graph scope " + key)
            for field in ["known", "sha256", "source", "url"]:
                require(source[field] == r[field], key + " " + field)
            keys.update(p["key"] for p in source["passages"])
    return keys, rows


# Each entry asks for one of the eight roles on the very same purchase, device,
# service and interval. The public predicates qualify where an inquiry could start.
ROLES = {
    "contractualBuyer": ("order who", "order, configuration, buyer and acceptance in force"),
    "billingEntity": ("processor priority", "invoice, current billing instructions and discharge"),
    "beneficialOwnership": ("parties shares kyc", "dated ownership and control for the tested party and rule"),
    "physicalRecipient": ("schedule1", "serial, named designee and handoff time"),
    "equipmentOwner": ("title", "asset title or lease, encumbrances and effective transfer"),
    "dataCenterOperator": ("host", "actual operator, facility, asset and operating interval"),
    "authorizedComputeUser": ("access", "resource assignment, delegated rights and dates"),
    "ultimateEconomicBeneficiary": ("access processor", "purpose, principal, benefit and independent review"),
}


def probe(links, keys):
    """Counterexample to inferring custody by composing corporate endpoints."""
    ids = ["DN-099", "FN-036", "DN-103", "FN-030"]
    observed = {}
    for role, (anchors, missing) in ROLES.items():
        refs = set(anchors.split())
        observed[role] = {"context": sorted(refs) if refs <= keys else [],
                          "stillRequired": missing}
    result = {"roleTests": observed, "sameAssetPath": "unestablished"}
    if not all(k in links for k in ids):
        return result
    chain = [links[k] for k in ids]
    require([r["relationship"] for r in chain] ==
            ["GPU supply", "limited recourse", "device evidence terms", "lender"], "role changed")
    require(all(x["to"] == y["from"] for x, y in zip(chain, chain[1:])), "path changed")
    require(all(r["maySatisfyTransaction"] is False for r in chain), "public evidence scope")
    require(chain[2]["sha256"] == chain[3]["sha256"], "same-form control")
    groups = len({r["overlap"] for r in chain})
    require(groups == 2, "origin grouping changed")
    result["matchedLabels"] = {"ids": ids, "nodes": [chain[0]["from"]] + [r["to"] for r in chain],
                               "sourceBodies": len({r["sha256"] for r in chain}), "groups": groups,
                               "use": "discovery only"}
    return result


def project(visible, receipts):
    """Declarations below are scoped questions. Only select a question on its own premises."""
    keys, rows = visible
    paths = {
        "earlierShippingSchedules": "serial1 schedule1 serial1a schedule1a",
        "earlierParentInvoiceCorrection": "cap1 original1 amend1 amend2 change cap1a",
        "creditWindowAlreadyClosed": "end1 window1 draw1 window1a draw1a full1",
        "nvidiaSupplierAndCapacityBuyer": "order",
        "processorPaymentReleaseSubjectToPriority": "order who processor priority",
        "equipmentVersusServiceRights": "who title access",
        "parentInvoicesAndVendorPaymentRoutes": "parties parent capex invoice payer",
        "separateServiceBilling": "service assignment msa billing",
        "conditionalFundingEvidence": "condition insurance invoice collateral additions follow",
        "borrowerControlVersusEndUser": "credit shares cert kyc service",
        "agentReceiptVersusVerification": "agents inspect disclosure exceptions delivery",
        "operatorAndUnnamedLicensee": "host license",
        "notAnIdentifiedProjectSite": "license site msa",
        "separateFacility": "request55 different date55 serial55",
        "reportedBalanceAndPledge": "amount balance security dates",
        "laterEscrowCertificate": "credit45 withdraw escrow certificate45 release45 serial45",
    }
    paths = {name: refs.split() for name, refs in paths.items() if set(refs.split()) <= keys}
    ages = {}
    if "creditWindowAlreadyClosed" in paths:
        filed = receipts["CWS"]["known"]
        ages = {k: day_minus(filed, d) for k, d in [
            ("daysAfterOuterDate", "2024-06-30"), ("daysAfterFullDrawReportDateAsOf", "2024-12-31")]}
        require(list(ages.values()) == [246, 62], "outer dates")
    # Same selected disclosures, differing possible private records. These contrasts are
    # local to a clause and make no claim of complete legal or commercial feasibility.
    tests = []
    if "processorPaymentReleaseSubjectToPriority" in paths:
        tests.append(("service", "provider settlement unconfirmed",
                      "customer paid the processor", "customer payment unverified"))
    if "parentInvoicesAndVendorPaymentRoutes" in paths:
        tests.append(("equipment", "qualifying future GPU expenditure",
                      "borrower pays vendor", "parent pays vendor after transfer"))
    if "conditionalFundingEvidence" in paths:
        tests.append(("receipt", "ordinary physical delivery route",
                      "credit party receives", "parent receives"))
    return {"roles": probe(rows, keys), "questions": paths, "calendar": ages, "unresolvedContrasts": tests,
            "authority": "public-context", "canAuthorize": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root")
    parser.add_argument("--date", default=LAST)
    parser.add_argument("--raw", type=Path, help="existing downstream HTML receipts, optional")
    parser.add_argument("--finance", type=Path, help="existing finance receipts")
    args = parser.parse_args()
    if bool(args.raw) != bool(args.finance):
        parser.error("supply both --raw and --finance or neither")
    sys.path.insert(0, str(args.root.resolve()))
    from wse.commerce.ecosystem import index
    receipts = json.loads((HERE / "receipts.json").read_text(encoding="utf-8"))
    days = {dt.date.fromisoformat(v["known"]) for v in receipts.values()}
    cuts = sorted({str(day - dt.timedelta(days=n)) for day in days for n in (0, 1)})
    for day in cuts:
        project(visibility(index, receipts, day), receipts)
    result = project(visibility(index, receipts, args.date), receipts)
    # Whole-corpus controls are historical replay tests, separate from the requested view.
    controls = {"dateChecks": len(cuts), "fullCorpus": check_raw(args.raw, args.finance, receipts)
                if args.raw else "catalogue and graph only"}
    print(json.dumps({"asOf": args.date, "view": result, "replayControls": controls}, indent=2))


if __name__ == "__main__":
    main()
