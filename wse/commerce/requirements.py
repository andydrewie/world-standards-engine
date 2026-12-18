"""Why a check exists. Binding force comes from the named rule, never a reading-list citation.

Member IDs are permanent only within this reviewed research edition. The evidence
and business tests are the fictional institution's requirements. The fourteen
jurisdictional tests are separately scoped in the interpretations register.
"""
from __future__ import annotations

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json

from .profile import ASSET, BALANCE, PAY, PHYSICAL, required
from .wire import ACTIONS, FUNDED, INSTRUMENTS, POLICY, need, sha

VERSION = "merchant-register/1"
RESEARCH = Path(__file__).resolve().parents[2] / "research" / "commerce"
REGULATION = "regimes/interpretations.json"
VOLUMES = {"legal": ("regimes/sources.json", "sources"), "finance": ("finance/sources.json", "sources"),
           "trace": ("trace/receipts.json", "sources"), "party": ("counterparty/sources.json", "fresh"),
           "plant": ("operations/sources.json", "records")}
# Reading material that narrowly addresses the question. No automatic incorporation.
CONTEXT = {
    "party": "legal.fatf24 legal.fatfTrade party.gleif-roc party.sg-registrable-controllers",
    "governance": "party.delcorp party.twact finance.WBG-19",
    "commercial": "finance.GSC-16 finance.WBG-19 party.fbi",
    "capital": "finance.OCC-ABL finance.BCBS-ECL trace.iso-22301 trace.iso-31000",
    "trade": "legal.ear732 legal.ear7485 legal.ear74423 legal.ear7581",
    "instrument": "finance.NY-5-103 finance.NY-5-108 finance.NY-5-109 finance.NY-5-116 "
                  "finance.ICC-UCP finance.ICC-ISBP finance.ICC-URDG finance.ICC-ISP",
    "assignment": "finance.NY-9-203 finance.NY-9-301 finance.NY-9-322 finance.NY-9-404 finance.NY-9-406",
    "trace": "trace.epcis-2.0.1 trace.cbv-2.0.0 trace.ipc-1782 trace.nist-34",
    "insolvency": "finance.US-362 finance.US-365 finance.US-502",
    "reservation": "finance.W-CRD finance.W-PLAN finance.R-23",
    "operations": "plant.G2 plant.G3 plant.G4 plant.C1 plant.I3 plant.I5 plant.M2",
    "acquisition": "finance.US-MERGER5 party.delcorp party.twact",
    "warehouse": "finance.NY-7-106 finance.NY-7-209 finance.NY-7-403 finance.NY-9-312",
    "account": "party.fbi finance.WBG-19 party.twcivil",
}
FORCE = "Fictional internal condition. No reference incorporates a contractual term or decides applicable law."
SIGNOFF = "pending-independent-specialist"
SPECIAL = {
    "control": "acquisition", "account": "account", "warehouse": "warehouse",
}

# Gate → action profile, research context, institutional reading, boundary of that reading.
RULES = {
    "trace.chain": (PHYSICAL, "trace",
        "Require one traceable series through the staging depot. Reconcile quantities, seals, custody and actual serial range.",
        "A future delivery, unpacking, resealing or a split lot needs a separate profile. A scan is an assertion."),
    "capital-stress": (FUNDED, "capital",
        "Protect the USD 30,000 floor for 30 days after base, stressed, incremental and integration costs.",
        "Receipts do not cure an earlier trough. No extrapolation after day 29. Test the best possible incomplete case."),
    "capital-cap": (FUNDED, "capital",
        "Keep existing plus new gross exposure within USD 100,000 before any claimed security.",
        "Do not offset untested guarantees. A minimum over the cap suffices to stop."),
    "capital-concentration": (FUNDED, "capital",
        "The specified supplier share must be at most 60 percent.",
        "The submitted denominator, period and related groups require separate validation."),
    "capital-recovery": (FUNDED, "capital",
        "A qualified alternate must be distinct and uncovered time cannot exceed two days.",
        "A shared group calls for assessment. Different group names do not establish operational independence."),
    "policy-date": (ACTIONS, "governance",
        "Apply the demonstration mandate only within its effective interval.",
        "Outside that window obtain the current mandate."),
    "policy-conflict": (ACTIONS, "governance",
        "A current prohibition stops the proposal even if a positive directive conflicts.",
        "No modeled override. Counsel must establish applicability and priority."),
    "legal-direction": (ACTIONS, "trade",
        "A submitted prohibition stops the action. An unresolved or absent direction remains open.",
        "Applies to this action only. Counsel supplies the determination. No complete legal search."),
    "review-separation": (ACTIONS, "governance",
        "A registered preparer and checker must be distinct.",
        "This is a roster check. It cannot authenticate an individual or record a vote."),
    "commitment-limit": (ACTIONS, "governance",
        "Respect the documented ceiling and, for funded actions, the lower checker limit.",
        "No waiver by splitting the transaction is modeled. Verify aggregation outside this request."),
    "performance": (BALANCE, "commercial",
        "Investigate a missing contract status. Hold the original proposal during a dispute, suspension or cancellation.",
        "A nonrefundable obligation can survive. Determine the bank undertaking separately."),
    "continuity": (BALANCE, "insolvency",
        "Hold on stated default or insolvency. Reopen deteriorating or missing credit information.",
        "This is a new commitment screen. Stays, court orders, set-off and enforcement require counsel."),
    "invoice-balance": (PAY, "commercial",
        "Check the request against face less prior payments.",
        "No inference of accepted delivery. Review credits, adjustments and other financing."),
    "beneficiary-right": (PAY, "assignment",
        "Check entitlement, invoice claims and the exact collection mandate. Hold on an active, filed or disputed claim.",
        "Account ownership and discharge are separate. A collection right does not rank competing claims."),
    "competing-claims": (ASSET + ("reserve",), "assignment",
        "Require the correct asset and a reviewed priority position. Stop on another active, filed or disputed claim or no security.",
        "The exercise requires a separate opinion outside the NY selection. Conflicts of laws, perfection and search completeness require counsel even within it."),
    "security-limit": (ASSET + ("reserve",), "capital",
        "Cap receivables at unpaid face, apply the haircut, round down and deduct senior amounts before comparing.",
        "No modeled recovery reliance without independent support. Stop even on incomplete inputs if the best bound is too low."),
    "debtor-rights": (("factor",), "assignment",
        "Require effective notice and no underlying dispute for this form of reliance.",
        "Discharge, defenses, nonassignment, governing law and perfection are separate legal questions."),
    "deposit-security": (("reserve",), "reservation",
        "This institution requires segregated escrow before a capacity deposit can be referred.",
        "Confirm bankruptcy treatment and the actual parties. A corporate announcement is insufficient."),
    "firm-order": (("po",), "commercial",
        "This advance requires a confirmed noncancellable purchase order.",
        "Review force majeure, quality rejection, inspection and repayment separately."),
    "bank-role": (INSTRUMENTS, "instrument",
        "Review the expressed independent instrument, issuer or confirmer role and New York selection.",
        "No documentary examination or legal conclusion. Check incorporation, governing rules and other jurisdictions."),
    "presentation-match": (INSTRUMENTS, "instrument",
        "Check actual receipt by expiry, examination no earlier than receipt, remaining face and response by the deadline.",
        "Terms.paidMinor here means previous drawings under the instrument. Reinstatements need separate review. No universal deadline is calculated."),
    "bank-exception": (INSTRUMENTS, "instrument",
        "Refer injunctions and fraud concerns immediately with a precautionary stop on this proposal.",
        "An underlying sales dispute alone cannot decide honor. Observe the bank's response deadline."),
    "control-transfer": (("acquire",), "acquisition",
        "Check title, reviewed clearances and contract-specific change-of-control consent separately.",
        "Does not value the business or satisfy merger filing, license transfer or national-security reviews."),
    "filing-scope": (("export",), "trade",
        "Require a matching movement, target and coherent headquarters. Escalate blocked participants separately. Retain submitted adverse facts across uncertain editions.",
        "A match is a prerequisite, never proof of classification, permission, transit or filing."),
    "resource-consistency": (ACTIONS, "operations",
        "When submitted, conflicting observations or shared measurement streams require reconciliation.",
        "Other operating results remain diagnostic. Do not infer location, identity or wrongdoing."),
    "component-balance": (ACTIONS, "trace",
        "When submitted, test the fictional AC-8 bill, net counts, independently sourced lot allocations and production-site qualifications.",
        "This is an optional module. No actual semiconductor bill, yield or item authenticity is established."),
}


def _policy(rule, owner, scope, context, interpretation, limits, evidence, fields):
    return {"id": rule, "authority": "internal-policy", "edition": POLICY,
            "owner": owner, "applies": list(scope), "effective": ["2026-11-14", "2026-12-31"],
            "interpretation": interpretation, "exceptionsAndLimits": limits,
            "evidence": evidence, "inputs": list(fields), "force": FORCE, "review": SIGNOFF,
            "referenceIds": CONTEXT[context].split()}


def describe(check, action):
    """Stable link to the specific policy or legal interpretation, including its status."""
    key = check["rule"]
    if key.startswith("evidence."):
        spec = required(action)[key.split(".", 1)[1]]
        src = SPECIAL.get(spec["id"], spec["reference"])
        return _policy(key, spec["owner"], spec["actions"], src,
                       "Require a scope-matched assertion and a separate, current reviewed check. " + spec["question"],
                       spec["limitation"], spec["method"], check["inputs"])
    if key in RULES:
        actions, context, interpretation, limits = RULES[key]
        need(action in actions, "incorrect condition profile")
        return _policy(key, check["owner"], actions, context, interpretation, limits,
                       check["question"] + " " + check["next"], check["inputs"])
    need(action == "export" and "authorityType" in check, "unregistered requirement")
    return {"id": key, "authority": check["authorityType"], "edition": check["edition"],
            "interpretation": REGULATION + "#/requirements/" + key, "review": SIGNOFF,
            "referenceIds": ["legal." + k for k in check["sources"]]}


def attach(checks, action):
    for row in checks:
        detail = describe(row, action)
        row["requirement"] = {k: detail[k] for k in ("authority", "edition", "review", "referenceIds")}
        row["requirement"]["reading"] = (REGULATION if "authorityType" in row else
                                         "wse/commerce/requirements.py")
        row["requirement"]["contextOnly"] = detail["authority"] == "internal-policy"
        row["requirement"]["registerVersion"] = VERSION
        # With a new reading or scope, a repeated answer is still a new review.
        row["basisSha256"] = sha([row["basisSha256"], detail])


def _read(relative):
    raw = (RESEARCH / relative).read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def _sources():
    sources, files = {}, {}
    for name, (path, channel) in VOLUMES.items():
        document, files[path] = _read(path)
        rows = document[channel]
        for ref in (rows.values() if isinstance(rows, dict) else rows):
            key = name + "." + ref["id"]
            need(key not in sources, "duplicate research key")
            sources[key] = {"record": path, "id": ref["id"], "edition": ref.get("edition", ref.get("version")),
                            "url": ref.get("url", ref.get("original")), "locator": ref["locator"],
                            "kind": ref.get("kind") or ref.get("type") or ref.get("sourceType") or "standard"}
    return sources, files


@lru_cache(maxsize=1)
def registry():
    """Build the complete crosswalk separately. The interpreter does not need the source bodies."""
    from .engine import evaluate
    from .library import case

    sources, files = _sources()
    legal, files[REGULATION] = _read(REGULATION)
    legal_by = {x["id"]: x for x in legal["requirements"]}
    table, ids = {}, set()
    for action in (*ACTIONS, "meter", "materials"):
        packet = case(action)
        for row in evaluate(packet)["checks"]:
            rule = row["rule"]
            ids.add(row["id"])
            entry = describe(row, packet["action"])
            if rule in legal_by:
                detail = legal_by[rule]
                need(set(row["sources"]) <= set(detail["sourceIds"]), "legal citation mismatch")
                entry = {**detail, "edition": legal["profileCheckpoints"], "appliesToActions": ["export"],
                         "referenceIds": ["legal." + k for k in detail["sourceIds"]],
                         "force": "Conditional legal reading and selected policy. Follow the cited text and review status."}
            elif rule in table:
                previous = table[rule]
                entry["inputs"] = sorted(set(previous["inputs"]) | set(entry["inputs"]))
                if rule == "component-balance":
                    entry["evidence"] = "Both input lots. Check component scope, independent count, availability and certificate."
            table[rule] = entry
    all_rules = set(RULES) | set(legal_by) | {"evidence." + k for a in ACTIONS for k in required(a)}
    need(set(table) == all_rules, "an unexercised requirement remains")
    used = {k for d in table.values() for k in d["referenceIds"]}
    need(used <= sources.keys(), "missing research authority")
    return {"version": VERSION, "review": SIGNOFF, "sources": {k: sources[k] for k in sorted(used)},
            "files": files, "requirements": [table[k] for k in sorted(table)],
            "distinctProfiles": len(table), "observedIds": sorted(ids),
            "scope": "Conditional commerce checks only. No change to the legacy registered rules. "
                     "References for internal policy provide context, not binding terms or a certification."}
