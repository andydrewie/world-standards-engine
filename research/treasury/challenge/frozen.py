"""Independent machine challenge for edition 1. No evaluator or product imports."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "cases/route/advance.json"
BASIS = (
    BASE, "catalog/atlas/advance.json", "docs/standards/advance-policy.md",
    "docs/standards/advance.md", "docs/standards/usage.md", "docs/ROUTE.md",
    "docs/decision-route-v1.json", "research/atlas/advance-example.json",
    "research/atlas/advance-replay.md", "research/treasury/acceptance.md",
)
QUESTIONS = (
    "identity ownership restrictions conduct capacity operations exposure "
    "recourse provider account discharge authority"
).split()
AFFILIATE = "restrictions conduct recourse provider account discharge authority"
RAISED = AFFILIATE + " capacity exposure"
REFERRAL, ASK, STOP, HISTORY, REJECT = (
    "human-review", "seek-evidence", "hold-proposal", "reassess", "reject"
)


def fingerprint(value):
    return sha256(json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def day(number):
    return f"2026-12-{number:02d}"


def record(key, state, date=15, lane="evidence", through=31, **changes):
    """Append a dated assertion for the ORIGINAL terms, never rebind evidence."""
    def edit(data):
        stream = data["packet"]["records"]
        row = next(x for x in stream if x["key"] == "wse-advance." + key and x["lane"] == lane)
        if state == "absent":
            stream.remove(row)
            return
        item = dict(row, state=state, recorded=day(date), reviewer="Synthetic second reader",
                    ref=f"Synthetic review {key} {lane} {date} {state}")
        item.pop("validThrough", None)
        if lane == "evidence" and state == "yes" and through is not None:
            item["validThrough"] = day(through)
        stream.append(dict(item, **changes))
    return edit


def revision(date=15, original=False, **changes):
    def edit(data):
        history = data["packet"]["context"]["advances"]
        item = deepcopy(history[0 if original else -1])
        item.update(recordedOn=day(date))
        for key, value in changes.items():
            target = item["exposure"] if key in item["exposure"] else item
            target[key] = value
        history.append(item)
    return edit


def cases():
    """The expected columns are independent judgments. All sums are USD cents."""
    initial = json.loads((ROOT / BASE).read_text())
    assert fingerprint(initial["packet"]) == initial["expectedPacketSha256"]
    rows = []

    def add(name, route, why, *edits, cutoff=15, snapshots=1, previous=None, historical=None,
            later=(0, 0), blocked="", unmet="", missing="", excluded="", retain=None,
            gross=(8_500_000, 8_500_000, "within", 0), envelope=None):
        request = deepcopy(initial)
        request["cutoff"] = day(cutoff)
        request["packet"]["context"]["advances"] = request["packet"]["context"]["advances"][:snapshots]
        if previous is None:
            del request["previous"]
        else:
            request["previous"] = day(previous)
        for edit in edits:
            edit(request)
        request["expectedPacketSha256"] = fingerprint(request["packet"])
        request.update(envelope or {})
        expected = {"handoff": route}
        if route != REJECT:
            if retain is None:  # Exhaustive when the policy defines every affected question.
                others = set((unmet + " " + missing + " " + excluded).split())
                retain = " ".join(k for k in QUESTIONS if k not in others)
            expected.update(
                status=historical or {REFERRAL: "human-review", ASK: "investigate", STOP: "hold"}[route],
                laterAssertions=later[0], laterSnapshots=later[1],
                blocking=sorted(blocked.split()),
                findings={"satisfied": sorted(retain.split()), "unresolved": sorted(missing.split()),
                          "condition-unmet": sorted(unmet.split()), "not-applicable": sorted(excluded.split())},
                exposure=dict(grossMinor=gross[0], lowerBoundMinor=gross[1], limitStatus=gross[2],
                              minimumExcessMinor=gross[3], guaranteeCreditedMinor=0)
            )
        rows.append({"id": name, "why": why, "expected": expected, "request": request})

    # Same evidence, several distinct histories. No later transaction can alter an earlier finding.
    add("original", REFERRAL, "All twelve judgments cover the original instruction.", cutoff=14)
    add("payment-day", REFERRAL, "Review on the payment date remains timely.", cutoff=18)
    add("past-action", HISTORY, "The date has passed even without newer records.",
        cutoff=19, historical="human-review")
    add("early-view", HISTORY, "Both newer snapshots are outside the cutoff. Keep all twelve original findings.",
        snapshots=3, cutoff=14, historical="human-review", later=(0, 2))
    add("middle-view", HISTORY, "The affiliate was visible, the increased amount was not.",
        snapshots=3, previous=14, historical="investigate", later=(0, 1), missing=AFFILIATE)
    add("affiliate", ASK, "The example lists exactly seven questions to reopen. Five remain supported.",
        snapshots=2, previous=14, missing=AFFILIATE)
    add("higher", STOP, "The material change adds A05 and A07 to the seven gaps. No guarantee offset.",
        snapshots=3, cutoff=16, previous=15, blocked="gross-limit", missing=RAISED,
        gross=(11_000_000, 11_000_000, "exceeded", 1_000_000))
    add("past-excess", HISTORY, "Reassess after payment day but preserve the known excess.",
        snapshots=3, cutoff=19, historical="hold", blocked="gross-limit", missing=RAISED,
        gross=(11_000_000, 11_000_000, "exceeded", 1_000_000))
    add("both-late", HISTORY, "Exclude both the next assertion and the affiliate snapshot.",
        record("identity", "no", 16), snapshots=2, cutoff=14, historical="human-review", later=(1, 1))
    add("independent-failure", STOP, "A01 still applies after the affiliate revision. Its denial survives the other gaps.",
        record("identity", "no", 16), snapshots=2, cutoff=16, missing=AFFILIATE, blocked="identity", unmet="identity")

    # For standalone term changes require only the indicated dependencies and clear survivors.
    for field, value, needs, preserved, basis in [
        ("accountToken", "vault-51", "account authority", "identity ownership operations",
         "A10 and A12 must cover the exact destination."),
        ("instructionRef", "payment-v8", "account authority", "identity ownership operations",
         "An independent callback and the internal review concern this instruction."),
        ("providerId", "provider-29", "provider authority", "identity ownership operations",
         "A09 must cover the provider and A12 must cover the proposed payment."),
        ("ownershipRef", "owners-v4", "ownership restrictions", "operations",
         "The control chain and restrictions analysis both depend on who owns the supplier."),
        ("marketsRef", "trade-route-9", "restrictions provider", "ownership",
         "Restrictions and the provider permission concern this route."),
        ("contractRef", "contract-42-v8", "identity discharge recourse", "ownership",
         "The executed agreement determines the signatory, settlement right and remedies."),
        ("operationsRef", "sites-v4", "operations", "identity ownership",
         "The exit test must cover the new operational perimeter."),
    ]:
        add("change-" + field, ASK, basis, revision(**{field: value}), missing=needs, retain=preserved)
    add("return-payee", ASK, "A return to old values after an intervening change still requires rechecking the affected records.",
        revision(16, original=True), snapshots=2, cutoff=16, missing=AFFILIATE)
    add("return-amount", ASK, "The increase was cancelled, so the excess ends. Prior amount and authority reviews need renewal.",
        revision(advanceMinor=5_000_000), revision(16, original=True), cutoff=16,
        missing="authority capacity exposure", retain="identity ownership operations")

    # A dated change to an amount reopens prior reviews even inside the cap.
    for name, amount, outcome, arithmetic, reason in [
        ("below-cent", 3_999_999, ASK, (9_999_999, 9_999_999, "within", 0), "One cent remains."),
        ("at-limit", 4_000_000, ASK, (10_000_000, 10_000_000, "within", 0), "Equality is permitted."),
        ("above-cent", 4_000_001, STOP, (10_000_001, 10_000_001, "exceeded", 1), "Even one cent over requires a hold."),
    ]:
        add(name, outcome, reason + " A05, A07 and A12 must cover the new amount.",
            revision(advanceMinor=amount), missing="capacity exposure authority",
            blocked="gross-limit" if outcome == STOP else "", retain="identity ownership operations", gross=arithmetic)
    add("no-offset", STOP, "An undertaking larger than the proposal cannot erase even one cent of excess.",
        revision(advanceMinor=4_000_001, claimedGuaranteeMinor=11_000_000, guaranteeRef="undertaking-g9"),
        missing="capacity exposure recourse authority", retain="identity ownership operations", blocked="gross-limit",
        gross=(10_000_001, 10_000_001, "exceeded", 1))
    add("no-guarantee", ASK, "The withdrawal of security reopens A08. The gross amount stays unchanged.",
        revision(claimedGuaranteeMinor=0, guaranteeRef=None), missing="recourse", retain="identity ownership operations")
    add("empty-ledger", ASK, "A declared zero balance is known. The new ledger still requires review.",
        revision(existingMinor=0), missing="exposure", retain="identity ownership operations",
        gross=(2_500_000, 2_500_000, "within", 0))
    add("zero-limit", STOP, "A zero limit bars any positive exposure.",
        revision(limitMinor=0), blocked="gross-limit", missing="exposure", retain="identity ownership operations",
        gross=(8_500_000, 8_500_000, "exceeded", 8_500_000))
    add("no-balance", ASK, "An unknown ledger cannot be assigned zero. The known advance alone fits.",
        revision(existingMinor=None), missing="exposure", retain="identity ownership operations",
        gross=(None, 2_500_000, "unknown", None))
    add("no-limit", ASK, "The sum is known, but a comparison needs the missing ceiling.",
        revision(limitMinor=None), missing="exposure", retain="identity ownership operations",
        gross=(8_500_000, 8_500_000, "unknown", None))
    add("neither", ASK, "Both the ceiling and existing exposure are unknown. Only a floor is known.",
        revision(existingMinor=None, limitMinor=None), missing="exposure", retain="identity ownership operations",
        gross=(None, 2_500_000, "unknown", None))
    add("floor-equal", ASK, "At equality an unknown nonnegative balance can still be zero or positive.",
        revision(existingMinor=None, limitMinor=2_500_000), missing="exposure", retain="identity ownership operations",
        gross=(None, 2_500_000, "unknown", None))
    add("floor-exceeds", STOP, "The proposal alone exceeds the ceiling by one cent for any nonnegative existing balance.",
        revision(existingMinor=None, limitMinor=2_499_999), blocked="gross-limit", missing="exposure",
        retain="identity ownership operations", gross=(None, 2_500_000, "exceeded", 1))

    # Each policy question independently carries a veto. Do not count abstention as a hold.
    for number, key in enumerate(QUESTIONS, 1):
        add("failed-" + key, STOP, f"An applicable, current A{number:02} failure requires a hold despite eleven positives.",
            record(key, "no"), blocked=key, unmet=key)
    add("two-failures", STOP, "Each independently failed restriction must remain visible despite the missing ledger assessment.",
        record("restrictions", "no"), record("authority", "no"), record("exposure", "unknown"),
        blocked="restrictions authority", unmet="restrictions authority", missing="exposure")
    add("no-support", ASK, "A11 lacks evidence of settlement.", record("discharge", "absent"), missing="discharge")
    add("no-scope", ASK, "A10 evidence cannot stand in for its missing applicability review.",
        record("account", "absent", lane="scope"), missing="account")
    add("scope-disputed", ASK, "A mandatory A09 scope exclusion leaves a policy gap without declaring failure.",
        record("provider", "no", lane="scope"), excluded="provider")
    add("uncertain", ASK, "An unknown A03 disposition displaces the prior positive.",
        record("restrictions", "unknown"), missing="restrictions")
    add("conflict", ASK, "A conflict label alone reports no definite adverse assessment.",
        record("conduct", "conflict"), missing="conduct")
    add("opposites", STOP, "A10 remains unresolved, but a current explicit failure warrants a precautionary policy hold.",
        record("account", "no", 14), blocked="account", missing="account")
    add("wrong-site", ASK, "A later record for another office cannot confirm this buyer site.",
        record("account", "yes", site="Another fictional office"), missing="account")
    add("wrong-period", ASK, "A ledger for another period cannot support A07.",
        record("exposure", "yes", period="November 2026"), missing="exposure")
    add("wrong-entity", ASK, "A different entity's restrictions finding cannot answer A03.",
        record("restrictions", "yes", entity="Another fictional buyer"), missing="restrictions")
    add("expired", ASK, "A10 coverage ends one day before the proposed payment.",
        record("account", "yes", through=17), missing="account")
    add("last-day", REFERRAL, "Expiry on the payment date still covers payment.", record("account", "yes", through=18))
    add("expired-at-review", HISTORY, "A review after payment also needs evidence through the review date.",
        record("account", "yes", through=18), cutoff=19, historical="investigate", missing="account")
    add("withdrawn", ASK, "Withdrawal removes affirmative support without proving failure.",
        record("authority", "withdrawn"), missing="authority")
    add("withdrawal-wins", ASK, "A same-day withdrawal displaces a positive regardless of insertion order.",
        record("authority", "withdrawn"), record("authority", "yes"), missing="authority")
    add("reinstated", REFERRAL, "A newer valid independent review may restore the withdrawn authority assessment.",
        record("authority", "withdrawn"), record("authority", "yes", 16), cutoff=16, previous=15)
    correction = (record("provider", "no"), record("provider", "yes", 16))
    add("before-correction", HISTORY, "Retain the positive as of 14 December, never forward it after either later event.",
        *correction, cutoff=14, historical="human-review", later=(2, 0))
    add("during-correction", HISTORY, "A09 was adverse on 15 December. The later resolution is outside that view.",
        *correction, previous=14, historical="hold", later=(1, 0), blocked="provider", unmet="provider")
    add("after-correction", REFERRAL, "Only the new matching assessment resolves the prior denial at the current cutoff.",
        *correction, cutoff=16, previous=15)

    # Malformed proposals are separate from correct holds, historical results and abstentions.
    for name, changes, reason in [
        ("negative", {"existingMinor": -1}, "Outstanding advances cannot be negative."),
        ("fraction", {"advanceMinor": 0.5}, "A fraction of a minor unit is unsupported."),
        ("boolean", {"limitMinor": True}, "A truth value is not an integer amount."),
        ("missing-amount", {"advanceMinor": None}, "The requested sum is essential."),
        ("text-amount", {"advanceMinor": "DO-NOT-ECHO-ADVANCE"}, "A text amount cannot be coerced or echoed."),
        ("guarantee-without-ref", {"guaranteeRef": None}, "A positive claim needs its reference."),
        ("ref-without-guarantee", {"claimedGuaranteeMinor": 0}, "No claim requires a null reference."),
        ("bad-unit", {"currency": "US$"}, "The currency must be a currency code."),
        ("bad-field", {"override": "DO-NOT-ECHO-ADVANCE"}, "A caller cannot inject a transaction override."),
    ]:
        add(name, REJECT, reason, revision(**changes))
    add("same-day", REJECT, "Same-day changes require a separate review.", revision(14, accountToken="vault-51"))
    add("reordered", REJECT, "A later revision cannot predate the preceding snapshot.",
        revision(14, instructionRef="payment-v9"), snapshots=2)
    add("late-revision", REJECT, "Revisions must be recorded by the proposed payment date.",
        revision(19, accountToken="vault-51"), cutoff=19)
    add("undated-expiry", REJECT, "A new positive advance assessment must specify expiry.",
        record("account", "yes", through=None))
    add("wrong-packet", REJECT, "A trusted digest mismatch must stop evaluation.",
        envelope={"expectedPacketSha256": "0" * 64})
    add("wrong-workflow", REJECT, "A workflow mismatch cannot silently reroute.", envelope={"expectedWorkflow": "sources"})
    add("bad-comparison", REJECT, "A comparison requires an earlier cutoff.", previous=15)
    add("caller-grant", REJECT, "An instruction cannot grant itself authority.", envelope={"permissions": {"execute": True}})
    return rows


def manifest():
    rows = cases()
    files = (*BASIS, "research/treasury/challenge/frozen.py", "research/treasury/challenge/basis.md")
    return {
        "version": "advance-challenge/1",
        "policyBaseline": "98be79b59c8b01b26c2035f36bee7b513a4f538c",
        "severity": "critical for every case",
        "files": {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in files},
        "cases": [{"id": row["id"], "requestSha256": fingerprint(row["request"]),
                   "judgmentSha256": fingerprint([row["why"], row["expected"]])} for row in rows],
    }


if __name__ == "__main__":
    print(json.dumps(manifest(), indent=2))
