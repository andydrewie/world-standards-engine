"""Publish only the prepared, fictional Q-318 records and their local check results."""

from copy import deepcopy

from . import receipt
from .records import ROOT, canonical, digest, load

PACKET_SHA256 = "8926f66ac61bbac911957b14ee7ed97fb976345c15e2227e16f34a6e7edfa90c"
VIEWS_SHA256 = "a3e4a8a6579e58924b9459eff4bd099c7ffb17c48b85175ea90fc95b4ab5235c"


def _examples():
    packet = load(receipt.EXAMPLE)
    if digest(canonical(packet)) != PACKET_SHA256:
        raise ValueError("Unexpected public receipt example")
    # Alternate log extracts for the same quote. Only the last exercise has
    # two competing claims about the first delivery to the same inbox.
    late = packet["records"][-1]
    early = "2027-02-03T09:57:00+08:00"
    cutoff = packet["meeting"]["cutoff"]
    examples = {}
    for case, changes in {
        "late": {},
        "early": dict(receivedAt=early, recordedAt=early),
        "at": dict(receivedAt=cutoff, recordedAt=cutoff),
        "unknown": dict(receivedAt=None),
        "delayed": dict(receivedAt=early),
        "conflict": dict(receivedAt=early, recordedAt=early),
    }.items():
        sample = deepcopy(packet)
        sample["records"][-1].update(changes)
        if case == "conflict":
            sample["records"].append(dict(late, ref="LOG-17"))
        examples[case] = dict(packet=sample, result=receipt.check(sample))
    return examples


def page() -> str:
    data = canonical(_examples())
    # Review the bilingual explanations if any prepared input or finding changes.
    if digest(data) != VIEWS_SHA256:
        raise ValueError("Review the receipt comparison before publication")
    template = (ROOT / "apps/receipt/index.html").read_text(encoding="utf-8")
    if template.count("@@DATA@@") != 1:
        raise ValueError("Incomplete receipt reader")
    return template.replace("@@DATA@@", data.decode().replace("<", r"\u003c"))
