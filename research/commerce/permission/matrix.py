"""Closed synthetic exercise. No intake, sending, adjudication or legal rights.

The matrix is a voluntary review policy. The local examiner's dated conclusions
are hypotheses, including every affirmative in the complete counterfactual.
Only the existing receiver exercise demonstrates an actual offline presentation.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
import itertools
import json
from math import gcd
from pathlib import Path
import sys

from wse.commerce import notice, receiver, wire
from .references import catalog, require

HERE = Path(__file__).resolve().parent
DUE = "2026-12-15"
# In a real file each premise needs a separate dated record with provenance.
# These are named judgments, not an automatic reading of the cited instruments.
COMMON = ("inspect", "release", "scope", "minimum", "security", "history", "redress", "retention", "trade")
QUESTIONS = {
    "receipt": ("nonpersonal", "confidentiality"),
    "sg": ("purpose", "legitimateInterest", "notice", "accuracy", "contractComparable", "countries"),
    "tw": ("purpose", "personBasis", "notice", "use", "orders", "accuracy", "secretAuthority", "designation"),
    "us-content": ("coveredException", "serviceTerms"),
    "us-metadata": ("privateRecipient", "serviceTerms"),
    "bank-underlying": ("underlyingAuthority", "noReportInference"),
}
REFERENCES = {
    "receipt": ["ear-bis", "ear-person", "ear-ret", "ear-exempt",
                "ear-original", "ear-disposal", "ear-keep", "ear-744", "ear-743"],
    "sg": ["spdp", "sg4", "sg5", "sg6", "sg-ex", "spdr", "sg-r3", "sg-r4", "ear-744"],
    "tw": ["tw-act", "tw-history", "tw-prior", "tw-secret", "tw-secret-history", "tw-security",
           "tw-security-history", "tw-start", "tw-strategic", "tw-strategic-history", "tw-trade",
           "tw-trade-history", "ear-release", "ear-access", "ear-excl", "ear-reexport"],
    "us-content": ["us-uc24", "us-def", "us-usr", "us-pres", "us-cross", "us-notice"],
    "us-metadata": ["us-uc24", "us-def", "us-usr"],
    "bank-underlying": ["us-sar", "us-share", "us-date", "us-move"],
    "bank-report": ["us-sar", "us-share", "us-date", "us-move"],
}
# Independent scenario assumptions. A purpose or role change needs a new file.
# False = refused or unsatisfied. None = unanswered. Both withhold.
# No hypothetical remedy can turn a restricted SAR query into a bank request.
CASES = (
    ("standard-no-grants", "receipt", "pending", "delivered", dict(inspect=None, release=None)),
    ("dispatch-only", "receipt", "withhold", "sent", {}),
    ("delivery-recorded", "receipt", "candidate", "delivered", {}),
    ("refused-disclosure", "receipt", "withhold", "delivered", dict(release=False)),
    ("no-grant-on-file", "receipt", "withhold", "no-grant", {}),
    ("withdrawn-access", "receipt", "withhold", "revoked", {}),
    ("expired-access", "receipt", "withhold", "expired", {}),
    ("new-audience", "receipt", "withhold", "delivered", dict(scope=False)),
    ("resolved-correction", "receipt", "candidate", "corrected", {}),
    ("opinion-withdrawn", "receipt", "candidate", "withdrawn", {}),
    ("identifiable-operator", "receipt", "pending", "delivered", dict(nonpersonal=None)),
    ("unreviewed-history", "receipt", "pending", "delivered", dict(history=None)),
    ("SG-local-basis-only", "sg", "pending", None, dict(contractComparable=None, countries=None)),
    ("SG-wrong-onward-country", "sg", "withhold", None, dict(countries=False)),
    ("SG-unsettled-user", "sg", "withhold", None, dict(accuracy=False)),
    ("SG-comparable-only", "sg", "pending", None, dict(legitimateInterest=None)),
    ("SG-limited-summary", "sg", "candidate", None, {}),
    ("TW-method-and-logs", "tw", "withhold", None, dict(secretAuthority=False, designation=None, orders=None)),
    ("TW-remote-screen", "tw", "pending", None, dict(trade=None)),
    ("TW-correction", "tw", "withhold", None, dict(accuracy=False)),
    ("TW-checked-summary", "tw", "candidate", None, {}),
    ("US-covered-content", "us-content", "withhold", None, dict(coveredException=False)),
    ("US-noncontent", "us-metadata", "pending", None, dict(serviceTerms=None)),
    ("bank-report-query", "bank-report", "reject-template", None, {}),
    ("bank-original-invoice", "bank-underlying", "pending", None, dict(underlyingAuthority=None)),
    ("retention-conflict", "tw", "pending", None, dict(retention=None)),
)
PAYLOAD = {"request", "issuer", "recipient", "purpose", "action", "notice", "corrects", "received"}


def screen(route, premises):
    """Conservative policy conjunction for a fixed, separately scoped route."""
    if route == "bank-report":
        # Fixed non-exempt private request. Never ask a bank or inspect any
        # putative facts in order to refuse this category of question.
        return "reject-template", ["private-report-question"], []
    keys = set(COMMON + QUESTIONS[route])
    require(set(premises) <= keys, "unknown permission premise")
    require(all(v is None or type(v) is bool for v in premises.values()), "invalid reviewer judgment")
    failed = sorted(k for k in keys if premises.get(k) is False)
    unknown = sorted(k for k in keys if premises.get(k) is None)
    return ("withhold" if failed else "pending" if unknown else "candidate"), failed, unknown


@lru_cache(maxsize=None)
def received(scene):
    # Explicit counterfactual grants in receiver.demo are used only for these
    # fixed examples, after the policy gates. No external grant is generated.
    row = receiver.demo(scene, DUE)
    require(row["status"] in ("withheld", "admitted-once"), "receiver unavailable")
    require(not any(row["permissions"].values()), "unexpected permission")
    if row["status"] == "withheld":
        return None
    r = row["receipt"]
    require(set(r) == PAYLOAD and r["recipient"] == notice.RECIPIENT and
            r["issuer"] == notice.SENDER and r["purpose"] == notice.PURPOSE
            and r["action"] == "export" and r["received"] <= DUE, "receipt outside fixture")
    require(row["admission"]["admittedOnce"] and not row["replay"]["admittedOnce"]
            and not row["revoked"]["admittedOnce"], "receiver guards")
    # Acknowledgement, human closure and merchant evidence remain separate.
    return {"fields": len(r), "payloadBytes": len(wire.canonical(r)),
            "agreementHandoff": row["agreementHandoff"]}


def exercise():
    refs = catalog()
    require(set(refs) == set(itertools.chain.from_iterable(REFERENCES.values())), "source coverage")
    rows = []
    for name, route, expected, scene, edits in CASES:
        assumed = (dict.fromkeys(COMMON + QUESTIONS[route], True) | edits) if route in QUESTIONS else {}
        state, failed, unknown = screen(route, assumed)
        summary = None
        if state == "candidate" and route == "receipt":
            summary = received(scene)
            if summary is None:
                state, failed = "withhold", ["current-delivery-or-access"]
        require(state == expected, "decision changed for " + name)
        rows.append(dict(name=name, route=route, scene=scene, state=state, failed=failed,
                         unknown=unknown, localExercise=summary))
    return rows


def challenges():
    # Omitted, unknown and explicitly negative must all fail closed.
    require(screen("bank-report", None) == screen("bank-report", dict(release=True))
            and screen("bank-report", None)[0] == "reject-template", "report question reached the file")
    count = 0
    for route, extra in QUESTIONS.items():
        full = dict.fromkeys(COMMON + extra, True)
        for field in full:
            for v in ("omit", False, None):
                p = full.copy()
                if v == "omit":
                    del p[field]
                else:
                    p[field] = v
                state, _, _ = screen(route, p)
                require(state == ("withhold" if v is False else "pending"), "incomplete gate escaped")
                count += 1
        try:
            screen(route, dict(full, inspect=1))
        except ValueError:
            pass
        else:
            raise ValueError("truthy non-boolean accepted")
    grant = receiver.Grant("example", 1, notice.SENDER, notice.RECIPIENT, notice.PURPOSE,
                           notice.FIRST, DUE, True, True, True, True)
    require(grant.covers(DUE), "complete fixture grant")
    for k in ("inspect", "release", "transfer_reviewed", "history_reviewed"):
        require(not replace(grant, **{k: False}).covers(DUE), "grant shortcut")
    require(not replace(grant, audience="bank").covers(DUE)
            and not replace(grant, purpose="finance").covers(DUE)
            and not replace(grant, through="2026-12-14").covers(DUE), "scope or expiry escaped")
    return count


def costs():
    # Hypothetical annual incremental USD. Same competent information set.
    # Both approaches already pay for the same evidence collection.
    inputs = dict(fixed=12000, hourly=120, docketMinutes=40, receiptMinutes=24,
                  receiptOverhead=8, deniedAttempt=5)
    saving = (inputs["docketMinutes"] - inputs["receiptMinutes"]) * inputs["hourly"] // 60
    rows = []
    for minutes in (16, 4, 0):
        net = minutes * inputs["hourly"] // 60 - inputs["receiptOverhead"]
        for accepted in (1000, 600, 250):
            unit = accepted * net - (1000 - accepted) * inputs["deniedAttempt"]
            # Preserve the stated mix exactly, including whole denied attempts.
            blocks = gcd(accepted, 1000)
            size, contribution = 1000 // blocks, unit // blocks
            rows.append(dict(minutesSaved=minutes, eligibleOf1000=accepted,
                             annualNetUSD=unit - inputs["fixed"],
                             minimumAnnualAttemptsAtFixedMix=(
                                 size * ((inputs["fixed"] + contribution - 1) // contribution)
                                 if contribution > 0 else None)))
    return dict(assumptionsUSD=inputs, grossTimeValueUSD=saving, scenarios=rows)


def results():
    rows = exercise()
    return dict(version="permission-matrix/1", asOf=DUE, researchDate="2026-12-17",
                review="synthetic-pending-professional-review", externalDisclosure=False,
                operationalAuthority=False, sourceIndex=REFERENCES,
                sourceFileSHA256=sha256((HERE / "sources.json").read_bytes()).hexdigest(),
                counts=dict(Counter(r["state"] for r in rows)), rows=rows,
                missingOrNegativeProbes=challenges(), costSensitivity=costs())


if __name__ == "__main__":
    report = results()
    if sys.argv[1:] == ["--check"]:
        require(report == json.loads((HERE / "results.json").read_text()), "stored exercise changed")
        print(report["counts"], report["missingOrNegativeProbes"], "probes, no disclosure or authority")
    elif len(sys.argv) == 1:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        raise SystemExit("usage: python -B -m research.commerce.permission.matrix [--check]")
