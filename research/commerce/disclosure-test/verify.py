"""Check the saved observations. Add --live or --signed for fresh exercises."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(1, str(ROOT))
if not __debug__:
    raise SystemExit("Run without Python optimization. The checks use assertions.")


def saved():
    """Consistency of the retained observations only. No producer calls."""
    text = (HERE / "observations.json").read_text(encoding="utf-8")
    expected = "64f4c74b7ead26593c25cd9114f1a8b6a5f220dee1dfcae8577976e37ff5bff3"
    assert sha256(text.encode()).hexdigest() == expected, "Saved observations changed"
    x = json.loads(text)
    rows = x["noticeOutcomes"]
    assert x["observed"] == "2026-12-17" and len(rows) == 10
    assert {(r["lang"], r["name"]) for r in rows} == {
        (lang, name) for lang in ("en", "zh")
        for name in ("sent", "corrected", "hidden", "no-grant", "complete")}
    for row in rows:
        assert row["first"] != row["repeat"] and row["asOf"] in row["repeat"]
        if row["name"] == "sent":
            assert not row["receiptPresent"] and row["stops"] == 0 and row["challenge"] == "delivery"
        if row["name"] in ("hidden", "complete"):
            assert row["receiptPresent"] and row["handoff"] == "human-review"
    assert len(x["internalDownloads"]) == 4
    for row in x["internalDownloads"]:
        assert row["first"] != row["repeat"] and "-distributor-" in row["file"]
    n = x["noticeChecks"]
    assert n["receipt-absent"] + n["receipt-present"] == n["desk-days"] == 30 * len(set(x["notices"]))
    assert n["mismatches-rejected"] == 8 * n["matched-recipient"] and n["briefs"] == 2 * n["desk-days"]
    assert x["reviewControls"]["twins"] == 4 * len(x["shared"]) + 2 * len(x["single"]) - 1
    assert x["permissions"]["signed-withheld"] + x["permissions"]["signed-admitted-once"] == len(x["notices"])
    return x


def denied(gates):
    assert set(gates) == {"approve", "authorize", "execute", "publish"}
    assert all(v is False for v in gates.values())


def desks(record):
    from wse.commerce import interface, notice, terminal
    counts, digests = Counter(), {}
    fields = {"request", "issuer", "recipient", "purpose", "action", "notice", "corrects", "received"}
    for name in record["notices"]:
        last = {}
        for day in range(1, 16):
            date = f"2026-12-{day:02d}"
            views = {}
            for actor in ("exporter", "distributor"):
                r = interface.run("notice", name=name, date=date, actor=actor)
                views[actor] = r["receipt"], r["merchantDigest"]
                digests[name, day, actor] = r["digest"]
                assert (r["actor"], r["asOf"]) == (actor, date)
                denied(r["permissions"])
                denied(r["merchant"]["permissions"])
                assert r["merchant"]["digest"] == r["merchantDigest"]
                assert r["merchant"]["disclosure"]["default"] == "withhold"
                assert r["merchant"]["disclosure"]["audience"] == "internal-review"
                counts["desk-days"] += 1
                for lang in ("en", "zh"):
                    text = "\n".join(terminal.brief("notice", r, lang))
                    assert actor in text and date in text and r["digest"] in text
                    assert ("Internal only" if lang == "en" else "限內部使用") in text
                    assert all(term not in text for term in ("PO-800", "MOVE-18", "AC-8"))
                    counts["briefs"] += 1
                rec = r["receipt"]
                if rec is None:
                    counts["receipt-absent"] += 1
                else:
                    counts["receipt-present"] += 1
                    assert set(rec) == fields and rec["request"] == r["key"] and rec["received"] <= date
                    assert (rec["issuer"], rec["recipient"], rec["purpose"], rec["action"]) == (
                        "maker", "reseller", "distribution-review", "export")
                    assert rec["notice"] in ("routine", "stop", "correction")
                    assert bool(rec["corrects"]) == (rec["notice"] == "correction")
                    if actor == "distributor":
                        last[rec["request"]] = (date, rec)
                if day < 3 or name in ("sent", "no-grant", "impostor", "changed-user"):
                    assert rec is None
                if (name in ("retained", "revoked") and day >= 12) or (name == "expired" and day == 15):
                    assert rec is None
                if actor == "distributor" and (day <= 2 or name in ("sent", "no-grant")):
                    assert not r["stops"]
                    if name == "sent" and day == 2:
                        assert r["challenge"]["id"] == "delivery"
            assert views["exporter"] == views["distributor"]
        for request, (date, receipt) in last.items():
            valid = dict(on=date, request=request, recipient="reseller", purpose="distribution-review", used=set())
            assert notice.check_receipt(name, receipt, **valid) is True
            counts["matched-recipient"] += 1
            errors = [dict(recipient=x) for x in ("maker", "financier", "regulator", "supplier", "observer")]
            errors.extend([dict(purpose="credit-review"), dict(used={request}), dict(request="other-request")])
            for edit in errors:
                try:
                    notice.check_receipt(name, receipt, **{**valid, **edit})
                except ValueError:
                    counts["mismatches-rejected"] += 1
                else:
                    raise AssertionError("accepted a mismatched or spent request")
    for day in range(1, 16):
        for actor in ("exporter", "distributor"):
            assert len({digests[k, day, actor] for k in ("complete", "hidden", "hidden-withdrawal")}) == 1
            counts["identical-unreported-triples"] += 1
    assert counts == record["noticeChecks"], counts
    return counts


def grants(record):
    from wse.commerce import interface, privacy, receiver
    counts = Counter()
    date = "2026-12-15"
    for name in record["notices"]:
        view = interface.run("notice", name=name, date=date, actor="distributor")
        result = receiver.demo(name)
        if result["status"] == "unavailable":
            raise SystemExit("For --signed use a Python environment with cryptography and Ed25519 available.")
        denied(result["permissions"])
        assert result["receipt"] == view["receipt"]
        assert result["admission"]["admittedOnce"] == bool(view["receipt"])
        assert not result["replay"]["admittedOnce"] and not result["revoked"]["admittedOnce"]
        for phase in ("admission", "replay", "revoked"):
            outcome = result[phase]
            denied(outcome["permissions"])
            assert all(outcome[k] is False for k in ("identityEstablished", "factualTruthEstablished",
                       "acknowledgementEstablished", "closureEstablished", "executionAuthorized"))
        counts["signed-" + result["status"]] += 1
    entry = interface.run("notice", name="complete", date=date, actor="distributor")
    g = receiver.Grant(request=entry["key"], revision=entry["merchant"]["proposal"]["revision"],
                       issuer="maker", audience="reseller", purpose="distribution-review", start=date, through=date,
                       release=True, inspect=True, transfer_reviewed=True, history_reviewed=True)
    with TemporaryDirectory() as folder:
        signers = receiver.Signers()
        desk = receiver.Receiver.create(Path(folder) / "exercise.sqlite", signers.pins)
        edits = [dict(audience=k) for k in ("maker", "credit", "supplier", "observer")]
        edits.extend([dict(purpose="credit-review"), dict(request="other-order"), dict(issuer="reseller"),
                      dict(revision=g.revision + 1), dict(inspect=False), dict(release=False),
                      dict(transfer_reviewed=False), dict(history_reviewed=False)])
        for edit in edits:
            assert desk.invite("complete", replace(g, **edit), date) is None
            counts["wrong-grants"] += 1
        ticket = desk.invite("complete", g, date)
        assert set(ticket.public()) == {"request", "revision", "issuer", "audience", "purpose", "issued", "through", "nonce"}
        packet = signers.present(ticket, date)
        assert set(json.loads(packet)["body"]) == {"kind", "profile", "receipt", "ticket"}
        result = desk.admit(ticket, packet, date)
        assert result["admittedOnce"]
        denied(result["permissions"])

    def check(answer, eligible=False):
        assert not any(answer["local"]["permissions"].values())
        if eligible:
            assert set(answer["recipient"]) == {"caseToken", "asOf", "condition"}
            counts["custody-eligible"] += 1
        else:
            assert answer["recipient"] == {"withheld": True}
            counts["custody-withheld"] += 1

    for mode in ("original", "absent", "eligible", "private-event", "private-evidence", "no-release", "changed"):
        p = interface.run("example", name="export")
        custody = [x for x in p["evidence"] if x["link"] == "custody"]
        if mode != "original":
            for row in custody:
                row["disclose"] = "buyer"
        if mode == "private-event":
            p["custody"]["events"][1]["access"] = "private"
        if mode == "private-evidence":
            custody[0]["access"] = "private"
        if mode == "no-release":
            custody[0]["disclose"] = "none"
        grant = None if mode == "absent" else privacy.synthetic_permission(p)
        if mode == "changed":
            p["proposal"]["revision"] += 1
        check(privacy.custody_preview(p, permission=grant), mode == "eligible")
        if mode == "eligible":
            check(privacy.custody_preview(p, permission=grant))
    for who, why in (("buyer", "review"), ("lender", "review"), ("supplier", "review"), ("buyer", "financing")):
        check(privacy.disclose(privacy.case_token(), date, "supported", audience=who, purpose=why),
              (who, why) == ("buyer", "review"))
    assert counts == record["permissions"], counts
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Run dated desk and restricted-file checks.")
    parser.add_argument("--signed", action="store_true", help="Run optional synthetic grants and receiver.")
    args = parser.parse_args()
    record = saved()
    out = {"savedObservations": record["observed"]}
    if args.signed:
        out["currentPermissions"] = grants(record)
    if args.live:
        from boundaries import verify
        out["currentFileChecks"] = verify(record)
        out["currentNotices"] = desks(record)
    print(json.dumps(out, indent=2))
