"""Build a read-only treasury walkthrough from the reviewed, fictional history."""

from . import atlas, atlas_advance, route
from .records import ROOT, canonical, digest, load

EXAMPLES = ROOT / "research/atlas"
APP = ROOT / "apps/advance"
# The complete packet includes the initial terms, both revisions, every
# assertion and the catalog pin. Never publish a substituted local packet.
PACKET_SHA256 = "762fe73747f13ec85bffc0e603f48ab80db05a97159b5eb39da736e8d26038f1"


def _views(packet):
    expected = load(EXAMPLES / "advance-example.json")
    if digest(canonical(packet)) != PACKET_SHA256:
        raise ValueError("Unexpected public advance example")
    views = []
    previous = None
    for snapshot in packet["context"]["advances"]:
        cutoff = snapshot["recordedOn"]
        request = dict(version="decision-request/1", packet=packet, cutoff=cutoff, expectedWorkflow="advance",
                       expectedPacketSha256=PACKET_SHA256)
        if previous:
            request["previous"] = previous
        result = route.evaluate(request)
        native = result["native"]
        # The bilingual explanations describe only these reviewed decisions.
        # Refuse to reuse them if a cutoff, outcome or handoff changes.
        later = len(packet["context"]["advances"]) - len(views) - 1
        summary = dict(day=native["cutoff"], counts=native["counts"],
                       packetSha256=native["visiblePacketSha256"], **native["advanceReview"])
        if (summary != expected[len(views)] or result["version"] != "decision-route/1"
                or result["workflow"] != "advance" or result["status"] != summary["status"]
                or result["historicalOnly"] != bool(later)
                or result["handoff"] != ("reassess" if later else "hold-proposal")
                or native["excludedLaterSnapshots"] != later or native["excludedLater"] != 0
                or result["permissions"] != dict(approve=False, execute=False, publish=False)
                or native["executionAuthorized"] or summary["executionAuthorized"]):
            raise ValueError("Review the advance walkthrough before publishing")
        views.append(dict(request=request, result=result))
        previous = cutoff
    return views


def page() -> str:
    catalog = atlas.catalog()
    packet = load(EXAMPLES / "advance-reviewed.json")
    for name in ("advance-affiliate.json", "advance-increase.json"):
        packet = atlas_advance.revise(packet, catalog, load(EXAMPLES / name))
    needs = {c["id"]: c["need"] for c in catalog[atlas_advance.POLICY]["checks"]}
    data = canonical(dict(views=_views(packet), needs=needs)).decode("utf-8")
    return ((APP / "index.html").read_text(encoding="utf-8")
            .replace("@@STYLE@@", (APP / "advance.css").read_text(encoding="utf-8"))
            .replace("@@SCRIPT@@", (APP / "advance.js").read_text(encoding="utf-8"))
            .replace("@@DATA@@", data.replace("<", r"\u003c")))
