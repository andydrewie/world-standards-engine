"""Resolve a limited set of past questions using the holder's retained originals.

Never manufacture current support by combining an old declaration with a new
examination. First require the current engine to establish the relevant premise.
An earlier disagreement is preserved in the underlying two-file comparison.
"""
from __future__ import annotations
from collections import defaultdict
from functools import cached_property

from . import continuity, evidence, wire


class Filing:
    def __init__(self, packet, report):
        self.packet = packet
        self.report = report
        self.terms = packet["terms"]
        self.proposal = packet["proposal"]
        self.revision = self.proposal["revision"]
        self.checks = {c["id"]: c for c in report["checks"]}
        self.observations = {o["id"]: o for o in report["observations"]}

    @cached_property
    def active(self):
        candidates = defaultdict(list)
        for v in self.observations.values():
            if v["status"] == "current":
                candidates[v["link"]].append(v)
        return evidence._ancestry(candidates, self.report["observations"])

    def verified_on(self, key):
        """Latest usable examination paired with a live independent claim."""
        if self.checks.get(key,{}).get("state") != "supported":
            return None
        rows = self.active.get(key, ())
        claims = [r for r in rows if r["role"] == "claimant"]
        return max((r["recordedOn"] for r in rows if r["role"] == "verifier"
                    and evidence._paired([*claims, r])[-1]), default=None)

    def scope(self, key):
        return self.checks.get(key,{}).get("scopeSha256")

    def claims(self, key):
        return [c for c in self.terms["claims"] if c["asset"] == key
                and c["recordedOn"] <= self.packet["asOf"]
                and c["effective"] <= self.packet["actionDate"]]


def stale_amount(old, now, key):
    _, link, subject = continuity.BALANCES[key]
    a, b = old.proposal, now.proposal
    if not all(a.get(k) == b.get(k) for k in (*subject,"currency")):
        return False
    fields = ("faceMinor","paidMinor")
    if all(old.terms[k] == now.terms[k] for k in fields):
        return False
    earlier, latest = old.verified_on(link), now.verified_on(link)
    return bool(earlier and latest and latest <= earlier)


def outside_scope(old, now, key):
    before, current = old.checks[key], now.checks.get(key, {})
    # Re-assessing an open trigger as outside can retire an evidence question.
    # A change to an actual restriction or an omitted annex cannot qualify.
    if not (before["state"] == "open" and before.get("conditionalState") == "outside"
            and before.get("unresolvedPremises") and current.get("state") == "outside"
            and current.get("conditionalState") == "outside" and current.get("unresolvedPremises") == []
            and current.get("edition") and before.get("edition")
            and old.report["regulation"]["version"] == now.report["regulation"]["version"]
            and current["inputs"] == before["inputs"] and current["refs"] == before["refs"]
            and all(wire.get(old.packet, k)==wire.get(now.packet, k)
                    for k in before["inputs"] if k.startswith("regulatory."))):
        return False
    return all((now.verified_on(k) or "") > old.packet["asOf"] for k in before["unresolvedPremises"])


def observation_body(r):
    return {k:v for k,v in r.items() if k not in ("status","withdrawnOn","disclose")}


def corrected(old, middle, now, key):
    """Identify the actual intermediate examination that retired each objection."""
    negatives = [r for r in old.active.get(key, ()) if r["value"] is False]
    if not negatives or old.scope(key) != now.scope(key):
        return None
    fresh = now.verified_on(key)
    if not fresh:
        return None
    answers = []
    for objection in negatives:
        previous = old.observations[objection["id"]]
        if previous["validThrough"] < now.packet["actionDate"]:
            # Scope includes the actual proposed terms. Expiry ends relevance
            # only for this kind of observation, never for a legal prohibition.
            answers.append(dict(record=objection["id"], revision=now.revision, event="expired"))
            continue
        amendment = None
        for i, item in enumerate(middle):
            if item.scope(key) != old.scope(key) or item.checks[key]["state"] != "supported":
                continue
            prior = item.observations.get(objection["id"],{})
            if prior.get("status") != "superseded" or observation_body(prior) != observation_body(previous):
                continue
            # Independent, usable correction. A sibling positive in the file
            # cannot vouch for the one that purports to displace this object.
            for r in item.active.get(key, ()):
                if not (r["role"] == "verifier" and r["value"] and
                        previous["id"] in r["supersedes"] and
                        previous["recordedOn"] < r["recordedOn"] < fresh and
                        r["validFrom"] <= now.packet["actionDate"] <= r["validThrough"]):
                    continue
                claims = [v for v in item.active[key] if v["role"] == "claimant"]
                if not evidence._paired([*claims,r])[-1]:
                    continue
                later = [x.observations[r["id"]] for x in (*middle[i+1:],now)
                         if r["id"] in x.observations]
                if any(v["status"] != "current" or observation_body(v) != observation_body(item.observations[r["id"]])
                       for v in later):
                    continue
                amendment = dict(record=previous["id"],revision=item.revision,event="correction",by=r["id"])
                break
            if amendment:
                break
        if not amendment:
            return None
        answers.append(amendment)
    return answers


def discharged(old, middle, now, key):
    """An independently supplied discharge plus later review of today's rights.

    The verified flag on a filing is an external assumption about that filing.
    It cannot replace the independent current opinion on the applicable pool.
    """
    if key not in ("competing-claims","beneficiary-right"):
        return None
    if old.checks[key]["state"] not in ("block","conflict") or now.checks.get(key,{}).get("state")!="supported":
        return None
    if key=="competing-claims":
        if old.checks[key]["reason"] not in ("another-pledge","duplicate-request"):
            return None
        right = old.terms["asset"]
        if (right != now.terms["asset"] or
                any(old.terms[k] != now.terms[k] for k in ("law","security","seniorMinor"))):
            return None
        opinion = now.verified_on("priority")
    else:
        right = old.proposal["invoice"]
        if now.proposal["invoice"] != right or old.terms["collectionBasis"] != now.terms["collectionBasis"]:
            return None
        opinion = now.verified_on("collection")
    if not opinion or now.claims(right):
        return None
    issues = [c for c in old.claims(right) if c["state"] in ("active","filed","disputed")]
    if not issues:
        return None
    outcomes = []
    for objection in issues:
        release = None
        for item in middle:
            for row in item.claims(right):
                if row["id"] != objection["id"]:
                    continue
                # A reassertion or a changed filing supersedes any candidate release.
                release = None
                if not (row["state"]=="released" and row["verified"]
                        and all(row[k]==objection[k] for k in ("creditor","facility","amountMinor","source"))
                        and item.proposal["currency"]==old.proposal["currency"]==now.proposal["currency"]
                        and item.terms["law"]==old.terms["law"]==now.terms["law"]
                        and objection["effective"]<=row["effective"]<=now.packet["actionDate"]
                        and max(old.packet["asOf"],objection["recordedOn"]) < row["recordedOn"] < opinion):
                    continue
                release = dict(record=row["id"], revision=item.revision, event="release")
        if not release:
            return None
        outcomes.append(release)
    return outcomes


def reconcile(earlier, intervening, candidate, pair):
    pending = set(pair["unresolvedHistory"])
    retired, questions = {}, set()
    for key in sorted(pending):
        if outside_scope(earlier,candidate,key):
            retired[key] = [dict(event="documented-nonapplicability",revision=candidate.revision)]
            continue
        reasons = corrected(earlier,intervening,candidate,key) or discharged(earlier,intervening,candidate,key)
        if reasons:
            retired[key] = reasons
    for key in ("invoice-balance","presentation-match"):
        if key in earlier.checks and key in candidate.checks and stale_amount(earlier,candidate,key):
            questions.add(key)
    remaining = sorted((pending - retired.keys()) | questions)
    stops = continuity.stop_keys(earlier.report,candidate.report,remaining)
    return dict(remaining=remaining, binding=stops, reconciled=retired, discrepancies=sorted(questions))
