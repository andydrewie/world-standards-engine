"""Selected AC-8 transaction questions. Never an authorization or a list search.

Inputs are scoped *reviewed assertions* from the caller's dated evidence layer.
See research/commerce/regimes/README.md for each meaning, authority and omission.
This module has no network, document ingestion or transaction capability.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Mapping
from datetime import date
from typing import Any

_START = "2026-11-18"
_REMOTE = "2026-11-19"
_END = "2026-12-15"
_ACCESS_FAQ = "2026-12-01"
_EDITIONS = (_START, _REMOTE, "2026-11-20", _ACCESS_FAQ, "2026-12-10", _END)
_PROFILE = "wse-commerce-regimes/3"
_ROUTES = frozenset({"JP", "SG", "TW"})
_NAMED_HQ = _ROUTES | {"US", "CN", "MO"}
_CONCERN = frozenset({"CN", "MO"})
_ITEM_FIELDS = ("origin", "destination", "leg", "subjectEAR", "eccn")
_PARTY_FIELDS = ("consigneeVerified", "endUserVerified", "endUseVerified", "partiesScreened")
_LICENSE_FIELDS = ("licenseMatches", "licenseFrom", "licenseThrough", "licenseConditions", "licenseDenied")
_RELIEF_FIELDS = ("exceptionClaimed", "savingsClaimed")
_CLOUD_FIELDS = ("dataCenter", "groupAccess", "aggregateTPP", "kycVerified", "recommenderClaimed")
_GROUP_FIELDS = ("userHQ", "parentHQ", "consigneeHQ", "consigneeParentHQ")
_FLAGS = frozenset({
    "subjectEAR", *_PARTY_FIELDS, "flagsResolved", "knownViolation", "listedRestriction",
    "licenseMatches", "licenseConditions", "licenseDenied", *_RELIEF_FIELDS,
    "dataCenter", "groupAccess", "recommenderClaimed", "kycVerified", "noticeGiven",
    "reportPlan", "ofacNexus", "ofacScreened", "ofacDirect", "ofacControl", "ofacAuthorization",
})
_FIELDS = _FLAGS | {*_ITEM_FIELDS, *_LICENSE_FIELDS, *_GROUP_FIELDS, "aggregateTPP", "ownership"}
_RESIDUAL = [
    "Confirm the actual item, revision, parties, sites, action and provenance. No live list or license search.",
    "Recheck all applicable EAR controls, exceptions, conditions, later notices, local permits, customs and filing duties.",
    "For a physical U.S. export requiring a license application check EEI filing under 15 CFR §758.1(b)(2) regardless of value.",
    "Check program-specific sanctions, actor restrictions, intermediaries, previously blocked property and other jurisdictions separately.",
    "Human legal and operational review remains necessary. No finding authorizes shipment, access, payment or release.",
]


def example(variant: str = "aligned") -> dict:
    """Fresh synthetic premises. Never production defaults for an incomplete case."""
    facts = {
        "origin": "US", "destination": "SG", "leg": "export", "subjectEAR": True, "eccn": "3A090.a",
        "userHQ": "SG", "parentHQ": "SG", "consigneeHQ": "SG", "consigneeParentHQ": "SG",
        "consigneeVerified": True, "endUserVerified": True, "endUseVerified": True,
        "partiesScreened": True, "flagsResolved": True, "listedRestriction": False,
        "knownViolation": False, "licenseMatches": True, "licenseConditions": True,
        "licenseFrom": "2026-11-01", "licenseThrough": "2026-12-31", "licenseDenied": False,
        "exceptionClaimed": False, "savingsClaimed": False, "reportPlan": False,
        "dataCenter": False, "groupAccess": False, "aggregateTPP": 0,
        "kycVerified": True, "noticeGiven": True, "recommenderClaimed": False,
        "ofacNexus": True, "ofacScreened": True, "ofacDirect": False, "ofacControl": False,
        "ofacAuthorization": False,
        "ownership": {"target": "customer", "complete": True, "blocked": [],
                      "stakes": [{"owner": "owner", "entity": "customer", "bps": 10000}]},
    }
    variations = {
        "aligned": {},
        "reexport": {"leg": "reexport", "origin": "TW"},
        "in-country": {"leg": "in-country", "origin": "SG"},
        "missing": {"consigneeVerified": None},
        "cloud": {"dataCenter": True, "aggregateTPP": 12000001, "groupAccess": True, "licenseMatches": False},
        "refused": {"licenseDenied": True, "licenseMatches": False},
        "affiliate": {"ownership": {"target": "customer", "complete": True, "blocked": ["owner"],
                                    "stakes": [{"owner": "owner", "entity": "customer", "bps": 10000}]}},
    }
    if variant not in variations:
        raise ValueError("unknown regulation example")
    return facts | variations[variant]


def _date(value: str) -> str:
    if type(value) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected ISO date")
    date.fromisoformat(value)
    return value


def _identifier(value: Any) -> str:
    if type(value) is not str or not re.fullmatch(r"[a-z][a-z0-9_-]{0,62}", value):
        raise ValueError("expected a local ownership alias")
    return value


def _ownership(graph: Any) -> dict:
    """FAQ 399/401 closure on distinct immediate equity interests, in exact bps."""
    if graph is None:
        return {"threshold": None, "basisPoints": None, "complete": False, "tiers": []}
    if type(graph) is not dict or set(graph) != {"target", "complete", "blocked", "stakes"}:
        raise ValueError("invalid ownership record")
    target = _identifier(graph["target"])
    blocked, stakes = graph["blocked"], graph["stakes"]
    if (type(graph["complete"]) is not bool or type(stakes) is not list or len(stakes) > 512
            or type(blocked) is not list or len(blocked) > 512):
        raise ValueError("invalid ownership dimensions")
    seeds = {_identifier(name) for name in blocked}
    if target in seeds or len(seeds) != len(blocked):
        raise ValueError("blocked owners must be distinct from each other and from the target")
    equity: dict[str, dict[str, int]] = defaultdict(dict)
    for row in stakes:
        if type(row) is not dict or set(row) != {"owner", "entity", "bps"}:
            raise ValueError("invalid stake record")
        owner, entity, bps = _identifier(row["owner"]), _identifier(row["entity"]), row["bps"]
        if type(bps) is not int or not 0 < bps <= 10000 or owner == entity or owner in equity[entity]:
            raise ValueError("invalid or duplicate equity interest")
        equity[entity][owner] = bps
        if sum(equity[entity].values()) > 10000:
            raise ValueError("ownership exceeds 100 percent")
    if target != "customer":
        return {"threshold": None, "basisPoints": None, "complete": False, "tiers": [], "wrongTarget": True}

    # Restrict the graph to ancestors of the reviewed party. A declared complete
    # graph must reconcile every represented tier. An unclassified cycle cannot
    # prove a negative. Positive lower bounds need no assumptions on the rest.
    seen, visiting = set(), set()

    def acyclic(node: str) -> bool:
        if node in visiting:
            return False
        if node in seen:
            return True
        visiting.add(node)
        ok = True
        for owner in equity.get(node, {}):
            if not acyclic(owner):
                ok = False
        visiting.remove(node)
        seen.add(node)
        return ok

    clean = acyclic(target)
    if (set(equity) | seeds) - seen:
        raise ValueError("unconnected ownership record")
    complete = (graph["complete"] and clean and target in equity
                and all(sum(row.values()) == 10000 for row in equity.values()))
    covered = set(seeds)

    def subtotal(node: str) -> int:
        return sum(bps for owner, bps in equity.get(node, {}).items() if owner in covered)

    tiers = []
    while True:
        next_tier = {node for node in equity if node not in covered and subtotal(node) >= 5000}
        if not next_tier:
            break
        tiers.append(sorted(next_tier))
        covered.update(next_tier)
    return {"threshold": True if target in covered else False if complete else None,
            "basisPoints": subtotal(target), "complete": complete, "tiers": tiers}


def _validated(facts: Mapping) -> tuple[dict, dict]:
    if not isinstance(facts, Mapping) or set(facts) - _FIELDS:
        raise ValueError("unexpected regulation facts")
    f = {name: facts.get(name) for name in _FIELDS}
    for field in _FLAGS:
        if f[field] is not None and type(f[field]) is not bool:
            raise ValueError("regulation judgments must be booleans or null")
    for field in ("origin", "destination", *_GROUP_FIELDS):
        code = f[field]
        if code is not None and (type(code) is not str or not re.fullmatch("[A-Z]{2}", code)):
            raise ValueError("country code must be two upper-case letters")
    for field in ("licenseFrom", "licenseThrough"):
        if f[field] is not None:
            _date(f[field])
    if f["licenseFrom"] and f["licenseThrough"] and f["licenseFrom"] > f["licenseThrough"]:
        raise ValueError("reversed authorization window")
    if f["leg"] not in ("export", "reexport", "in-country", None):
        raise ValueError("unsupported movement type")
    eccn = f["eccn"]
    if eccn is not None and (type(eccn) is not str or not re.fullmatch(r"[A-Za-z0-9.]{1,32}", eccn)):
        raise ValueError("expected ECCN paragraph")
    tpp = f["aggregateTPP"]
    if tpp is not None and (type(tpp) is not int or not 0 <= tpp <= 9007199254740991):
        raise ValueError("aggregate TPP must be an exact nonnegative integer")
    return f, _ownership(f["ownership"])


def _any_hq(codes: tuple, countries: set | frozenset) -> bool | None:
    if any(code in countries for code in codes):
        return True
    if all(code in _NAMED_HQ for code in codes):
        return False
    return None


def _permit(f: dict, action: str, *, exceptions: bool = True, legacy: bool = False) -> tuple[str, str]:
    """Resolve *one triggered* license question using the common reviewed scope."""
    if f["licenseDenied"] is True:
        return "block", "The proposed authorization has been refused."
    if f["licenseMatches"] is True:
        if f["licenseConditions"] is False:
            return "block", "The proposal conflicts with a condition of its license."
        if not f["licenseFrom"] or not f["licenseThrough"] or not f["licenseFrom"] <= action <= f["licenseThrough"]:
            return "open", "The supplied license record does not establish coverage on this date."
        if f["licenseConditions"] is not True or f["licenseDenied"] is None:
            return "open", "The conditions or current status of the license remain unverified."
        return "supported", "A reviewed license covers this basis, leg, parties, use and date."
    if legacy:
        return "open", "The worldwide text and BIS non-enforcement instruction require a dated legal interpretation."
    if f["licenseMatches"] is None:
        return "open", "Whether an authorization covers this exact action remains unknown."
    if (exceptions and f["exceptionClaimed"] is not False) or f["savingsClaimed"] is not False:
        return "open", "The asserted or unresolved exception or transitional basis needs separate review."
    return "block", "The reviewed facts establish no applicable authorization for this requirement."


def screen(action: str, knowledge: str, facts: Mapping) -> dict:
    """Assess a single leg on its effective date using the supplied as-known facts."""
    action, knowledge = _date(action), _date(knowledge)
    f, ownership = _validated(facts)
    findings = []
    # Public availability is a scenario assumption, distinct from the later
    # research retrieval. Each dated source edition is in the source register.
    profile = max((d for d in _EDITIONS if d <= min(action, knowledge)), default=None)
    dated = (_START <= action <= _END and profile is not None
             and (action < _REMOTE or profile >= _REMOTE))
    post = dated and action >= _REMOTE
    legacy = dated and not post

    def add(key, status, sources, fields, reason, follow, kind="rule", owner="Trade compliance",
            *, relies_on_file=False):
        findings.append({
            "id": key, "status": status, "kind": kind, "sources": sources.split(),
            "dependencies": list(dict.fromkeys(("action", "knowledge", *fields))),
            "reason": reason, "owner": owner, "next": follow,
            **({"reliesOnLicenseFile": True} if relies_on_file else {}),
        })

    add("scope.date", "supported" if dated else "open",
        "frRemote" if post else "frAID bisNotice" if legacy else "", (),
        "Selected public editions cover the comparison." if dated else
        "No supported edition is available for this action and information cutoff.",
        "Recheck intervening amendments and current notices for the proposed date.", "coverage")
    origin, dest, leg = f["origin"], f["destination"], f["leg"]
    movement = dest in _ROUTES and (
        (leg == "export" and origin == "US") or
        (leg == "reexport" and origin in _ROUTES and origin != dest) or
        (leg == "in-country" and origin == dest))
    subject = f["subjectEAR"]
    scoped = dated and movement and subject is True and f["eccn"] == "3A090.a"
    add("scope.item", "supported" if scoped else "open",
        "ear7343 ear73413 ear73414 ear73416", _ITEM_FIELDS,
        "Reviewed EAR item and 3A090.a hardware leg fit this profile." if scoped else
        "This profile needs an in-scope date, matching leg, EAR item and reviewed 3A090.a classification.",
        "Reconcile the exact revision, jurisdiction analysis, classification and physical movement.", "coverage")
    parties = all(f[k] is True for k in _PARTY_FIELDS)
    add("scope.parties", "supported" if parties else "open", "ear7485 ear732", _PARTY_FIELDS,
        "Roles, end user, use and screening are documented." if parties else
        "The record lacks a verified consignee, end user, use or screening result.",
        "Identify each actual purchaser, consignee and end user and verify use and site.", "policy")
    flags = "supported" if f["flagsResolved"] is True else "open"
    flag_reason = ("No unresolved general red flags were reported." if flags == "supported" else
                   "Resolve the reported or unverified red flags before relying on the file.")
    center_review = scoped and post and f["dataCenter"] is True
    if center_review and f["kycVerified"] is not True:
        # The special presumption and our firm's documentation rule are distinct
        # from the separate question whether the underlying use has a license.
        flags = "block" if f["kycVerified"] is False else "open"
        flag_reason = ("The buyer stops on unresolved foreign data-center refusal or insufficient diligence."
                       if flags == "block" else "Obtain the foreign data center's diligence record.")
    add("ear.flags", flags, "ear732 ear772" + (" ear74424" if center_review else ""),
        (*_ITEM_FIELDS, "flagsResolved", "dataCenter", "kycVerified"), flag_reason,
        "Check discrepancies, document the inquiry and seek BIS guidance when unresolved.", "guided-policy")

    # The GP10, denial and directly listed party questions can be established
    # independently of the supported ECCN or an unrelated missing consignee fact.
    inactive = "outside" if subject is False else "open" if not dated or subject is None else None
    known = f["knownViolation"]
    gp10 = inactive or ("block" if known is True else "open" if known is None else "outside")
    add("ear.gp10", gp10, "ear7362 ear772", ("subjectEAR", "knownViolation"),
        {"block": "Reviewed knowledge of a related violation bars the covered transaction under GP10.",
         "open": "The item, timing or GP10 knowledge assessment remains unresolved.",
         "outside": "The reviewed item or knowledge predicate for GP10 is absent."}[gp10],
        "Escalate known or intended violations. No part 740 license exception cures GP10.")
    denied = f["licenseDenied"] is True
    contrary = f["licenseMatches"] is True and f["licenseConditions"] is False
    permission = inactive or ("block" if denied or contrary else "outside")
    add("ear.permission", permission, "ear7362 ear7507 ear7508", ("subjectEAR", *_LICENSE_FIELDS),
        "The relied-on authorization was refused or conflicts with an applicable condition."
        if permission == "block" else "This check isolates express refusals and contrary license conditions.",
        "Verify the latest issuing authority decision and conditions for this plan.", "rule-and-policy")

    def duty(key, trigger, sources, fields, explanation, *, exceptions=True, old=False, policy=False,
             relies_on_file=False):
        if trigger is None:
            status, text = "open", "The material facts or governing edition remain unresolved."
        elif not trigger:
            status, text = "outside", "This particular trigger is absent."
        else:
            status, text = _permit(f, action, exceptions=exceptions, legacy=old)
        if trigger:
            sources += " ear7507 ear7508"
            if exceptions:
                sources += " ear7402"
        add(key, status, sources, (*fields, *_LICENSE_FIELDS, *_RELIEF_FIELDS),
            explanation + " " + text,
            "Check this basis separately against the exact action, any exception and license conditions.",
            "rule-and-policy" if policy or old else "rule", relies_on_file=relies_on_file)
        return status

    listed = False if inactive == "outside" else None if inactive else f["listedRestriction"]
    duty("ear.list", listed, "ear74411 ear7485 frAff frPause frStay", ("subjectEAR", "listedRestriction"),
         "The direct Entity List party or address test is separate from the stayed affiliate extension.")
    unknown = False if subject is False else None
    rs = hq = cloud = unknown
    us_user = _any_hq((f["userHQ"], f["parentHQ"]), {"US"})
    us_consignee = _any_hq((f["consigneeHQ"], f["consigneeParentHQ"]), {"US"})
    concern = _any_hq((f["userHQ"], f["parentHQ"]), _CONCERN)
    if scoped and legacy:
        # The earlier §744.23(a)(3)(i)(A) omitted .a, but the worldwide
        # §742.6 text and BIS's June guidance still require a headquarters
        # assessment. Do not infer a negative from the old subparagraph.
        rs, hq, cloud = True, concern, False
    elif scoped and post:
        hq = concern
        if dest != "SG" or f["reportPlan"] is False or (us_user is False and us_consignee is False):
            rs = dest == "SG"
        elif us_user is True and us_consignee is True and f["reportPlan"] is True and parties:
            rs = False
        # A mixed consignee/end-user case stays open for review of Note 1.
        if f["dataCenter"] is False:
            if not (f["groupAccess"] or f["aggregateTPP"] or f["recommenderClaimed"]):
                cloud = False
        elif f["dataCenter"] is True:
            access, tpp = f["groupAccess"], f["aggregateTPP"]
            if f["kycVerified"] is False or (access is True and tpp is not None and tpp > 12000000):
                cloud = True
            elif f["kycVerified"] is True and (access is False or (tpp is not None and tpp <= 12000000)):
                cloud = False

    rs_sources = "ear7426 ear740s1" + (" frRemote ear74310" if post else " frAID bisNotice bisMayFAQ" if legacy else "")
    rs_reason = ("The worldwide provision, BIS non-enforcement statement and later headquarters guidance require separate review."
                 if legacy else "Review the Singapore destination and the U.S. headquarters reporting exclusion."
                 if dest == "SG" else "Check the selected regional stability destination provision.")
    reporting = post and scoped and rs is False and dest == "SG"
    if reporting:
        rs_reason = "The reviewed U.S. links and monthly reporting route fit Note 1. Reports fall due on the first business day of the following month."
    duty("ear.rs", rs, rs_sources, (*_ITEM_FIELDS, *_GROUP_FIELDS, "reportPlan", *_PARTY_FIELDS),
         rs_reason, old=legacy, relies_on_file=reporting)
    hq_sources = "ear74423 ear740s1" + (" frRemote" if post else " ear7426 bisMayFAQ" if legacy else "")
    duty("ear.hq", hq, hq_sources, (*_ITEM_FIELDS, "userHQ", "parentHQ"),
         "Review the end-user and ultimate-parent headquarters independently of the installation site."
         if not legacy else "The earlier §744.23 paragraph omitted 3A090.a. Check §742.6 and the June BIS enforcement FAQ.",
         old=legacy)
    cloud_sources = "ear74424 ear772 frRemote" if post else "ear7426" if legacy else ""
    if post and profile >= _ACCESS_FAQ:
        cloud_sources += " bisRemoteFAQ"
    cloud_reason = ("Apply the reviewed access total across one or linked data centers under §744.24."
                    if post else "No later data-center rule is applied to this earlier or unsupported view.")
    if post and f["dataCenter"] is True and f["kycVerified"] is False:
        cloud_reason = "The unresolved foreign data-center diligence failure invokes the Note 3 knowledge presumption."
    claimed = cloud is True and f["recommenderClaimed"] is not False and f["licenseMatches"] is not True
    if claimed:
        cloud_reason = "The commercial recommender exclusion requires separate exclusivity and submission review."
    duty("ear.cloud", None if claimed else cloud, cloud_sources, (*_ITEM_FIELDS, *_CLOUD_FIELDS),
         cloud_reason, exceptions=False, policy=claimed)

    # §744.24(e) turns on the basis for proceeding without authorization.
    # Note 1 can remove the destination trigger but is not a BIS license.
    # Distinguish old or incomplete evidence from a reviewed absence of coverage.
    notice, relies = "outside", False
    notice_sources = cloud_sources
    reason = "The later recipient notice is not applied in this view."
    if not dated or (post and subject is not False and not scoped):
        notice, reason = "open", "Resolve the applicable edition, item and movement before assessing notice."
    elif post and scoped:
        bases = (rs, hq, None if claimed else cloud, listed)
        notice_sources += " ear7426 ear74423 ear74411" + (" ear74310" if reporting else "")
        if True in bases:
            reason = "A separate modeled license requirement applies. Resolve that requirement before proceeding."
        elif f["licenseMatches"] is True:
            # Reuse the same coverage test as each positive license trigger.
            standing, detail = _permit(f, action)
            notice_sources += " ear7362 ear7507 ear7508"
            if standing == "supported":
                relies = True
                reason = "The reviewed action proceeds under a current matching license. Check its own notice terms."
            else:
                notice = "open"
                reason = detail + " Reassess the authorization route and recipient notice independently."
        elif (None in bases or f["licenseMatches"] is None or f["savingsClaimed"] is not False
              or f["exceptionClaimed"] is not False):
            notice, reason = "open", "Confirm the reason for proceeding without authorization and the notice duty."
        else:
            notice = {True: "supported", False: "block", None: "open"}[f["noticeGiven"]]
            notice_sources += " ear7622"
            reason = "Check the recipient's change-of-use notice, including authorization and diligence duties."
    add("ear.notice", notice, notice_sources,
        (*_ITEM_FIELDS, *_CLOUD_FIELDS, *_GROUP_FIELDS, *_PARTY_FIELDS, "listedRestriction",
         *_LICENSE_FIELDS, *_RELIEF_FIELDS, "reportPlan", "noticeGiven"), reason,
        "Retain the authorization or recipient notice and reassess any later transfer or change of use.",
        "rule-and-policy", relies_on_file=relies)

    def sanctions(trigger):
        if not dated:
            return "open"
        if f["ofacNexus"] is False:
            return "outside"
        if f["ofacNexus"] is None or trigger is None:
            return "open"
        if trigger is False:
            return "outside"
        return {True: "supported", False: "block", None: "open"}[f["ofacAuthorization"]]

    identity = sanctions(f["ofacDirect"])
    if f["ofacNexus"] is not False and f["ofacScreened"] is not True and identity != "block":
        identity = "open"
    add("ofac.identity", identity, "ofac5 ofac594", ("ofacNexus", "ofacDirect", "ofacScreened", "ofacAuthorization"),
        "Identity and program coverage require a reviewed determination, including any specific authorization.",
        "Validate the exact person, applicable program, property interest, nexus and license.", "rule-and-policy",
        "Sanctions counsel")
    own_status = sanctions(ownership["threshold"])
    add("ofac.ownership", own_status, "ofacRG ofac399 ofac401 ofac594",
        ("ofacNexus", "ownership", "ofacAuthorization"),
        {True: "The blocked-owner threshold is established by the supplied interests.",
         False: "The reconciled interests fall below this ownership threshold.",
         None: "The ownership evidence cannot resolve the threshold."}[ownership["threshold"]],
        "Confirm all programs, beneficial interests, intermediate entities and applicable authorizations.",
        "rule-and-guidance", "Sanctions counsel")
    control = "outside" if f["ofacNexus"] is False or f["ofacControl"] is False else "open"
    add("ofac.control", control, "ofac398 ofac400", ("ofacNexus", "ofacControl"),
        "Control and dealings with a blocked representative require separate inquiry.",
        "Check who negotiates, signs or benefits and apply the actual program.", "guided-policy", "Sanctions counsel")

    states = {row["status"] for row in findings}
    return {
        "version": _PROFILE, "action": action, "knowledge": knowledge, "edition": profile if dated else None,
        "status": "block" if "block" in states else "open" if "open" in states else "supported",
        "findings": findings, "ownership": ownership, "residual": list(_RESIDUAL),
        "authorized": False, "executed": False,
    }
