"""Commercial instruments, internal authority and competing claims, separate from law."""
from __future__ import annotations

from . import kernel
from .economics import _diff, _usd
from .findings import check
from .profile import ASSET, BALANCE, PAY, LIMITS, invoice_claims
from .wire import FUNDED, INSTRUMENTS, get
from ..treasury_capital import CEILINGS


def tri(condition):
    return "open" if condition is None else "supported" if condition else "block"


def _all(facts):
    return tri(False if False in facts else None if None in facts else True)


def _le(a, b):
    return None if a is None or b is None else a <= b


def _yes(value):
    return None if value is None else not value


def _within(a, allowed):
    return None if a is None else a in allowed


def _days(directives, p):
    c = kernel.currency(directives, p["actionDate"], p["asOf"])
    return [{**d, "withdrawnOn": None} for d, state in zip(directives, c, strict=True)
            if d["action"] == p["action"] and state == "current"]


def _priority(r, statuses, c, add):
    # Limit to one specified collateral pool. An open filing is an impediment to this
    # buyer's proposed reliance, not a finding that the filer has a superior claim.
    t, p = r["terms"], r["proposal"]
    action = r["action"]
    asset = t["asset"]
    claims = [claim for claim in t["claims"] if claim["recordedOn"] <= r["asOf"]
              and claim["effective"] <= r["actionDate"] and claim["asset"] == asset]
    active = [z for z in claims if z["state"] in ("active", "filed", "disputed")]
    ambiguous = [z for z in claims if not z["verified"]]
    target = {"inventory": p["lot"], "factor": p["invoice"], "po": p["order"]}.get(action)
    if target and target != asset:
        state, code = "conflict", "other-pool"
    elif active:
        state = "conflict"
        code = ("another-pledge" if any(z["creditor"] != p["roles"]["financier"] for z in active)
                else "duplicate-request")
    elif t["security"] == "disputed":
        state, code = "conflict", "priority-disputed"
    elif t["security"] == "none":
        state, code = "block", "unsecured"
    elif t["security"] == "first" and (t["seniorMinor"] or 0) > 0:
        state, code = "conflict", "unreconciled-senior"
    elif ambiguous:
        state, code = "open", "unverified-release"
    elif t["law"] != "NY":
        state, code = "open", "law-requires-opinion"
    elif t["security"] is None or t["seniorMinor"] is None:
        state, code = "open", "unknown-priority"
    else:
        state, code = "supported", "reviewed-waterfall"
    basis = [claims, p["roles"]["financier"], asset, target, t["security"], t["seniorMinor"], t["law"]]
    add("competing-claims", state, code, "Secured lending",
        "Can the same asset support another advance?", "同一資產是否已支應其他融資？",
        f"{len(active)} existing active, filed or disputed claims in the selected pool. "
        "The register is scoped to the submitted search.",
        "Reconcile the payer, asset and claimant. Obtain payoff, subordination or an independent priority opinion.",
        "terms.asset terms.claims terms.security terms.seniorMinor terms.law proposal.roles.financier",
        source="assignment", refs=[v["id"] for v in claims], basis=basis)
    v, haircut, senior = t["collateralMinor"], t["haircutBps"], t["seniorMinor"]
    # Repayment reduces the underlying asset, including the amount against
    # which the haircut and senior deductions are applied. Preserve any known
    # upper bound even if part of the valuation is missing.
    base = best = v
    unpaid = None
    if action == "factor":
        unpaid = _diff(t["faceMinor"], t["paidMinor"])
        base = None if unpaid is None or v is None else min(v, max(0, unpaid))
        if t["faceMinor"] is not None:
            limit = max(0, t["faceMinor"] - (t["paidMinor"] or 0))
            best = limit if v is None else min(v, limit)
    gross_eligible = None if base is None or haircut is None else (base * (10000 - haircut)) // 10_000
    remaining = None if gross_eligible is None or senior is None else max(0, gross_eligible - senior)
    recognized = remaining if state == "supported" and statuses.get("priority") == "supported" else None
    if action == "reserve" and (t["refund"] != "escrow" or statuses.get("reservation") != "supported"):
        recognized = None
    if action == "inventory" and any(statuses.get(x) != "supported" for x in ("warehouse", "custody", "custody-chain")):
        recognized = None
    if action == "factor" and (any(statuses.get(x) != "supported" for x in ("assignment","invoice"))
                               or t["notice"] != "effective" or t["dispute"] is not False):
        recognized = None
    if action == "po" and (statuses.get("purchase") != "supported" or t["cancellable"] is not False):
        recognized = None
    # The best possible missing haircut and senior amount are zero. Never let a
    # gap in either input conceal that even this optimistic bound is too small.
    optimistic = None if best is None else max(0, best * (10_000 - (haircut or 0)) // 10_000 - (senior or 0))
    if haircut == 10_000:
        optimistic = 0
    at_least_short = optimistic is not None and p["amountMinor"] > optimistic
    sufficient = "block" if at_least_short else tri(_le(p["amountMinor"], recognized))
    proof = {"factor": ["invoice", "assignment"], "inventory": ["warehouse", "custody", "custody-chain"],
             "reserve": ["reservation"], "po": ["purchase"]}[action]
    underlying = " terms.faceMinor terms.paidMinor terms.notice terms.dispute" if action == "factor" else ""
    add("security-limit", sufficient, "coverage-" + sufficient, "Collateral control",
        "How much value is left after prior claims?", "扣除先順位權利後還有多少擔保價值？",
        f"Conditional residual {_usd(remaining)}. Eligible for this calculation {_usd(recognized)}.",
        "Check valuation, liquidation costs, insurance, priority and whether the same asset has been pledged twice.",
        "terms.haircutBps terms.collateralMinor terms.seniorMinor proposal.amountMinor" + underlying,
        refs=["priority", "competing-claims", *proof], source="assignment",
        basis=[basis, v, unpaid, haircut, senior, p["amountMinor"], recognized, optimistic])
    c["waterfall"] = {"asset": asset, "valueMinor": v, "afterHaircutMinor": gross_eligible,
                      "seniorMinor": senior, "residualMinor": remaining, "upperBoundMinor": optimistic,
                      "acceptedInScenarioMinor": recognized,
                      "claimIds": sorted(v["id"] for v in claims), "competingClaimIds": sorted(v["id"] for v in active)}
    return recognized


def _bank(r, c, add):
    t, p = r["terms"], r["proposal"]
    allowed = ("documentary-credit",) if r["action"] == "credit" else ("demand-guarantee", "standby")
    scope = _all([t["independent"], _within(t["bankRole"], ("issuer", "confirmer")),
                  _within(t["instrumentType"], allowed)])
    if scope == "supported" and t["law"] != "NY":
        scope = "open"
    add("bank-role", scope, "instrument-" + scope, "Trade finance counsel",
        "Is this the bank’s own undertaking?", "這是銀行自身的獨立付款承諾嗎？",
        "Issuer or confirming-bank review under the selected instrument terms. The buyer's reimbursement is separate.",
        "Confirm role, incorporated rules and governing law. Advising alone creates no modeled honor obligation.",
        "terms.bankRole terms.independent terms.law terms.instrumentType proposal.instrument",
        source="instrument", refs=["undertaking"])
    # Only an observation received at the cutoff counts. Do not invent a generic bank deadline.
    received = t["presentedOn"] if t["presentedOn"] and t["presentedOn"] <= min(r["actionDate"], r["asOf"]) else None
    timely = _le(received, t["expiry"])
    remaining = _diff(t["faceMinor"], t["paidMinor"])
    deadline_passed = bool(t["bankDeadline"] and r["asOf"] > t["bankDeadline"])
    planned_late = bool(t["bankDeadline"] and r["actionDate"] > t["bankDeadline"])
    clean = _all([timely, _within(t["documents"], ("complying",)) if received else None,
                  _le(p["amountMinor"], t["faceMinor"]), _le(p["amountMinor"], remaining)])
    if (t["bankDeadline"] is None or deadline_passed or planned_late) and clean == "supported":
        clean = "open"
    if received and t["bankDeadline"] and t["bankDeadline"] < received:
        clean = "conflict"
    add("presentation-match", clean, "documents-" + clean, "Document examiner",
        "Did the bank receive complying documents in time?", "是否在期限內向銀行提示相符文件？",
        f"Date received {received or 'unestablished'}. Instrument expiry {t['expiry'] or 'unknown'}. "
        f"Supplied response deadline {t['bankDeadline'] or 'unknown'}. "
        f"Remaining face amount {_usd(remaining)} after earlier drawings."
        + (" Urgent review of a past deadline required." if deadline_passed else
           " Bring the planned action forward for urgent examination." if planned_late else ""),
        "Preserve notice and examination rights immediately. Escalate any discrepancy or missed deadline to the bank.",
        "terms.presentedOn terms.expiry terms.documents terms.bankDeadline terms.faceMinor terms.paidMinor proposal.amountMinor asOf actionDate",
        source="instrument", refs=["presentation"],
        basis=[received, t["expiry"], t["documents"] if received else None, t["bankDeadline"],
               t["faceMinor"], t["paidMinor"], p["amountMinor"], deadline_passed, planned_late])
    exceptions = _all([_yes(t["fraudConcern"]), _yes(t["injunction"])])
    add("bank-exception", exceptions, "specialist-" + exceptions, "Bank counsel",
        "Is urgent specialist intervention required?", "是否應立即請銀行法務介入？",
        "A court direction or fraud concern gets separate treatment. A commercial dispute alone does not cancel the undertaking.",
        "Escalate to the bank now. Check applicable law and protected rights without missing the response deadline.",
        "terms.fraudConcern terms.injunction", source="instrument")
    c["bank"] = {
        "separateUndertaking": t["independent"], "issuerReview": scope, "presentation": clean,
        "saleDisputed": t["dispute"], "remainingMinor": remaining, "responseDeadline": t["bankDeadline"],
        "deadlineReached": None if not t["bankDeadline"] else r["asOf"] >= t["bankDeadline"],
        "advice": "Protect the examination and response deadline even when another control stops payment.",
        "honorDetermination": None, "applicantReimbursement": "separate review",
    }


def assess(r, checks, c):
    a, p, t, f = r["action"], r["proposal"], r["terms"], r["finance"]
    amount = p["amountMinor"]
    results = []
    statuses = {x["id"]: x["state"] for x in checks}
    funds = a in FUNDED
    bank = a in INSTRUMENTS

    def add(key, state, code, owner, question, zh, why, follow, fields, *,
            source="commercial", refs=(), basis=None):
        paths = fields.split()
        if basis is None:
            basis = {path: get(r, path) for path in paths}
        results.append(check(key, state, code, owner, why, follow, rule=key, basis=basis,
                             scope=[p["id"], a, p["contract"]], reads=paths, refs=refs,
                             sources=[source], question=question, zh=zh))

    policy_date = "supported" if "2026-11-14" <= r["actionDate"] <= "2026-12-31" and r["asOf"] >= "2026-11-14" else "open"
    add("policy-date", policy_date, "policy-" + policy_date, "Board secretary",
        "Does this dated instruction cover the proposal?", "這份內部規則在本案日期是否適用？",
        "The fictional mandate covers 14 November through 31 December 2026 inclusive.",
        "Obtain the dated policy and check for intervening changes.",
        "actionDate asOf policyId", source="governance", basis=[r["policyId"], policy_date])
    rules = _days(t["directives"], r)
    req = any(d["mode"] == "require" for d in rules)
    forbid = any(d["mode"] == "forbid" for d in rules)
    direction = kernel.directives(req, forbid)
    add("policy-conflict", direction, "directives-" + direction, "Board secretary",
        "Can all applicable instructions be followed?", "適用指示能否同時遵守？",
        "A mandatory direction to act cannot extinguish a conflicting prohibition.",
        "Identify who can reconcile the instructions and the dates of any valid exception.",
        "terms.directives", source="governance", refs=[d["id"] for d in rules], basis=rules)
    ban = {"barred": "block", "unresolved": "open", "clear": "supported", None: "open"}[t["restriction"]]
    add("legal-direction", ban, "direction-" + ban, "Legal",
        "Is there a separate legal prohibition?", "是否另有法律禁止事項？",
        "This is the submitted legal review for this action. The engine does not search every applicable law.",
        "Obtain current scope and exception advice. A favorable price cannot remove a restriction.",
        "terms.restriction", refs=["screening"], source="party")

    staff = [t["maker"], t["checker"]]
    staff_state = ("block" if staff[0] and staff[0] == staff[1] else
                   "open" if any(who not in CEILINGS for who in staff) else "supported")
    add("review-separation", staff_state, "reviewers-" + staff_state, "Controller",
        "Are different people responsible for making and checking the request?", "提案人和覆核人是否分離？",
        "The two review roles need separate, eligible staff identifiers.",
        "Assign a different reviewer under the current roster. A role name is not an approval.",
        "terms.maker terms.checker", source="governance", refs=["authority"])
    ceilings = [t["limitMinor"]]
    if funds:
        ceilings.extend((CEILINGS.get(t["checker"]), LIMITS["delegationMinor"]))
    status = _all([_le(amount, cap) for cap in ceilings])
    add("commitment-limit", status, "mandate-" + status, "Controller",
        "Is the amount within the mandate?", "金額是否在授權額度內？",
        f"The proposal is {_usd(amount)}. Check the documented ceiling and the reviewer’s role.",
        "Reduce the amount or obtain a separately authorized mandate.",
        "terms.limitMinor proposal.amountMinor terms.checker", source="governance",
        refs=["authority", "mandate"], basis=[amount, ceilings])
    if not bank:
        performance = _all([_within(t["performance"], ("supply", "nonrefundable")), _yes(t["dispute"])])
        add("performance", performance, "sale-" + performance, "Contracts",
            "Can the underlying order proceed?", "原訂單是否仍可履行？",
            "A suspended, cancelled or disputed order cannot support this commitment on its original terms.",
            "Confirm outstanding performance, suspension and termination obligations separately.",
            "terms.performance terms.dispute", refs=["contract"])
    if a in BALANCE:
        risk = {"current": "supported", "watch": "open", "default": "block",
                "insolvent": "block", None: "open"}[f["distress"]]
        add("continuity", risk, "credit-" + risk, "Credit committee",
            "Can the supplier still perform?", "供應商能否持續履約？",
            "The credit condition is a supplied observation. A deterioration signal alone does not prove insolvency.",
            "Refresh accounts and a recovery plan. Refer a default or stay to counsel before enforcing rights.",
            "finance.distress proposal.roles.seller", source="insolvency", refs=["solvency"])
    if a in PAY:
        unpaid = _diff(t["faceMinor"], t["paidMinor"])
        due = ("block" if t["faceMinor"] is not None and amount > t["faceMinor"]
               else tri(_le(amount, unpaid)))
        add("invoice-balance", due, "unpaid-" + due, "Accounts payable",
            "How much of the invoice is still unpaid?", "發票尚未清償的餘額是多少？",
            f"The submitted balance is {_usd(unpaid)}.",
            "Reconcile any credits, offsets, accepted delivery or prior payment before relying.",
            "terms.faceMinor terms.paidMinor proposal.amountMinor", refs=["invoice"])
        direct = t["collectionBasis"] == "direct" and p["roles"]["beneficiary"] == p["roles"]["seller"]
        title = ("block" if t["collectionBasis"] == "denied" else
                 "supported" if direct or t["collectionBasis"] in ("assignment", "mandate") else "open")
        if title == "supported" and statuses["collection"] != "supported":
            title = "open"
        claims = invoice_claims(r)
        active = [c for c in claims if c["state"] in ("active", "filed", "disputed")]
        uncertain = [c for c in claims if not c["verified"]]
        if active:
            title = "conflict"
        elif uncertain and title == "supported":
            title = "open"
        add("beneficiary-right", title, "invoice-claim" if active else "collection-" + title, "Legal",
            "Does the payment reach the entitled recipient?", "收款人是否有權收款？",
            ("An outstanding claim names this invoice. Reconcile assignment and discharge before funding."
             if active else "A release or priority record requires verification." if uncertain else
             "Shared ownership cannot transfer collection rights. Confirm the account independently."),
            "Obtain a valid mandate or assignment and confirmation that payment discharges this debt.",
            "proposal.roles.beneficiary proposal.roles.seller proposal.invoice terms.collectionBasis terms.claims",
            source="assignment", refs=["collection", *["claim/" + c["id"] for c in claims]],
            basis=[p["roles"]["beneficiary"], p["roles"]["seller"], t["collectionBasis"], claims,
                   next(x["basisSha256"] for x in checks if x["id"] == "collection")])
    if a == "factor":
        notice = _all([_within(t["notice"], ("effective",)), _yes(t["dispute"])])
        add("debtor-rights", notice, "debtor-" + notice, "Receivables counsel",
            "Can the financier rely on payment by the debtor?", "資金提供方能否依賴債務人付款？",
            "An effective notice may affect discharge. Defenses and priority require separate review.",
            "Confirm the debtor, notice, proof of assignment, set-off and the governing exceptions.",
            "terms.notice terms.dispute", refs=["assignment"], source="assignment")
    if a == "reserve":
        refund = tri(_within(t["refund"], ("escrow",)))
        add("deposit-security", refund, "deposit-" + refund, "Procurement",
            "Who bears an unrecovered deposit?", "訂金無法回收時，誰承擔損失？",
            "This mandate requires escrow for the reservation. A supply promise alone offers no recovery credit.",
            "Seek segregated escrow and reconcile the borrower's and supplier’s distinct obligations.",
            "terms.refund proposal.roles.seller", source="reservation", refs=["reservation"])
    if a == "po":
        order = tri(_yes(t["cancellable"]))
        add("firm-order", order, "order-" + order, "Trade finance",
            "Can the buyer cancel before delivery?", "交貨前買方是否可以撤單？",
            "The proposed advance depends on a firm order. A purchase order is not an accepted invoice.",
            "Confirm cancellation and inspection rights, then compare staged funding to the original advance.",
            "terms.cancellable proposal.order", refs=["purchase"])
    if a == "acquire":
        control = _all([t["changeConsent"], t["clearances"], t["title"]])
        add("control-transfer", control, "control-" + control, "M&A counsel",
            "Would the site, rights and licenses survive a change of control?", "控制權變動後，廠址、權利及許可是否仍有效？",
            "Title, regulatory clearances and change-of-control consent are distinct conditions.",
            "Make any close conditional on the missing clearances and refresh the liquidity case.",
            "terms.changeConsent terms.clearances terms.title", source="governance", refs=["control"])
    if bank:
        _bank(r, c, add)
    security = _priority(r, statuses, c, add) if a in ASSET + ("reserve",) else None
    return results, security
