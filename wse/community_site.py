"""Publish only the reviewed fictional records and their dated Lean results."""

from . import community
from .records import ROOT, canonical, digest


# Check the facts behind the bilingual captions before embedding any results.
REPLIES = (
    ("unresolved", "unknown", None),
    ("condition-unmet", "no", "MARKET-05"),
    ("satisfied", "yes", "MARKET-06"),
)


def _check(project, result, day, venue):
    packet = project["packet"]
    visible = [r for r in packet["records"] if r["recorded"] <= day]
    free = ("satisfied", "yes", packet["context"]["proposal"] + "-LETTER")
    if (result["cutoff"] != day or result["context"] != packet["context"]
            or result["executionAuthorized"] is not False or result["coverageGaps"]
            or result["decisionBrief"]["authority"]["executionAuthorized"] is not False
            or result["visiblePacketSha256"] != digest(canonical(dict(packet, records=visible)))
            or result["excludedLater"] != len(packet["records"]) - len(visible)):
        raise ValueError("Review the community grant context before publication")
    for row, key, (evaluation, state, ref) in zip(
            result["findings"], ("free", "venue"), (free, venue), strict=True):
        evidence = row["evidenceReview"]
        expected = [r for r in visible if r["ref"] == ref]
        if (row["ruleId"] != "reading-grant." + key or row["applicability"] != "applicable"
                or row["evaluation"] != evaluation or evidence["state"] != state
                or row["evidence"] != ("sufficient" if ref else "missing")
                or evidence["fit"] != ("matched" if ref else "missing")
                or evidence["latest"] != expected):
            raise ValueError("Review the community grant findings before publication")


def page() -> str:
    case = community.example()
    views = []
    for day, reply in zip(community.DATES, REPLIES, strict=True):
        results = community.review(case, day)
        venues = (("satisfied", "yes", "HALL-04"), reply)
        for project, result, venue in zip(case["projects"], results, venues, strict=True):
            _check(project, result, day, venue)
        views.append(dict(date=day, results=results))
    html = (ROOT / "apps/community/index.html").read_text(encoding="utf-8")
    if html.count("@@DATA@@") != 1:
        raise ValueError("Incomplete community reader")
    return html.replace("@@DATA@@", canonical(dict(case=case, views=views)).decode().replace("<", r"\u003c"))
