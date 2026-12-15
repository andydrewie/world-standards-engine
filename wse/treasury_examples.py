"""Fictional purchase order 42. Follow-up records are authored only in named examples."""

from copy import deepcopy

from . import atlas, atlas_advance, route, treasury_capital, treasury_party
from .records import load
from .treasury import DATA, SAMPLES, attach, dossier, require, sha, with_example_controls

DATES = tuple(f"2026-12-{i}" for i in range(14, 19))
PARTIES = ("vendor-17", "affiliate-39")
# Explicitly modeled reviewer conclusions for the second payment instruction.
RENEWALS = ("restrictions", "conduct", "recourse", "provider", "account", "discharge", "authority")


def _request(packet, day):
    return dict(version=route.REQUEST, packet=packet, cutoff=day, expectedWorkflow="advance",
                expectedPacketSha256=sha(packet))


def example(name):
    require(name in SAMPLES)
    initial = load(DATA / "advance-reviewed.json")
    if name == "initial":
        return with_example_controls(_request(initial, DATES[0]))
    catalog = atlas.catalog()
    second = load(DATA / "advance-affiliate.json")
    packet = atlas_advance.revise(initial, catalog, second)
    if name == "change":
        return with_example_controls(_request(packet, DATES[1]))
    if name == "limit":
        packet = atlas_advance.revise(packet, catalog, load(DATA / "advance-increase.json"))
        return with_example_controls(_request(packet, DATES[2]))
    for key in RENEWALS:
        for lane in ("scope", "evidence"):
            packet = atlas.record(
                packet, catalog, key="wse-advance." + key, lane=lane, state="yes",
                ref=f"review-16-{key}-{lane}", reviewer="reviewer-3", recorded=DATES[2],
                valid_through="2026-12-31" if lane == "evidence" else None)
    if name == "conflict":
        # A competing adverse assertion is retained alongside the favorable one.
        packet = atlas.record(packet, catalog, key="wse-advance.discharge", lane="evidence",
                              state="no", ref="competing-notice-16", reviewer="counsel-2", recorded=DATES[2])
    if name == "withdrawn":
        packet = atlas.record(packet, catalog, key="wse-advance.account", lane="evidence",
                              state="withdrawn", ref="withdrawal-17", reviewer="operator-2", recorded=DATES[3])
    request = _request(packet, DATES[3] if name == "withdrawn" else DATES[2])
    original = with_example_controls(request)["dossiers"][0]
    current = treasury_party.example(second, reviewed_on=DATES[2])
    for group, records in original["party"].items():
        if group != "policy":
            current[group].extend(row for row in records if row not in current[group])
    updated = dossier(request, DATES[2], current,
                      deepcopy(original["capital"]), ref="file-16", reviewer="reviewer-3",
                      reason="affiliate-verification", previous=original)
    return attach(request, [original, updated])
