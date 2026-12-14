"""Prepare the fictional TW-41 handoff. The browser never evaluates an order."""

from . import chain, route
from .records import ROOT, canonical, digest, load

PACKET_SHA256 = "730ae69239e20cf4f0f8e56a01b10bbf2dc76a2c009203ba5344e78fd8579eb7"
BRIEF_SHA256 = "19c1fd8b911e9e0d921e862796e08ae97492b64e3648370387912f332570b8af"


def page() -> str:
    packet = load(ROOT / "runs/chain/change.json")
    # Never substitute local records in this public, self-contained exercise.
    if digest(canonical(packet)) != PACKET_SHA256 or chain.POLICY_HASH != packet["policy"]:
        raise ValueError("Unexpected public trial example")
    request = dict(version=route.REQUEST, packet=packet, cutoff="2027-01-13",
                   expectedWorkflow="supply", expectedPacketSha256=PACKET_SHA256)
    result = route.evaluate(request)
    native = result["native"]
    # The timeline and translations describe this particular refusal and the
    # preserved checks. Revisit them if the native brief or outer handoff changes.
    if (digest(canonical(native)) != BRIEF_SHA256 or result["version"] != "decision-route/1"
            or result["requestSha256"] != digest(canonical(request)) or result["workflow"] != "supply"
            or result["packetSha256"] != PACKET_SHA256 or result["actionDate"] != native["date"]
            or result["cutoff"] != request["cutoff"] or result["historicalOnly"] or result["excludedLater"]
            or result["blocking"] != ["consent"] or result["open"] or result["manualSources"]
            or result["status"] != "hold" or result["handoff"] != "hold-proposal"
            or result["owner"] != native["owner"] or result["nextStep"] != native["nextStep"]
            or result["permissions"] != dict(approve=False, execute=False, publish=False)):
        raise ValueError("Review the trial handoff before publication")
    owners = {key: chain.CHECKS[key]["owner"] for key in ("test", "pack")}
    data = canonical(dict(request=request, result=result, owners=owners)).decode("utf-8")
    template = (ROOT / "apps/trial/index.html").read_text(encoding="utf-8")
    if template.count("@@DATA@@") != 1:
        raise ValueError("Incomplete trial reader")
    return template.replace("@@DATA@@", data.replace("<", r"\u003c"))
