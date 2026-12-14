"""Publish a fixed, fictional board case. The browser displays engine output only."""

from .records import ROOT, canonical, digest, load
from . import route

FIXTURE = "1dedcc0007ea06285363588f4b1c277a52ff460e5c883d4149ebafface552f69"
DATES = ("2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17")


def _supports_exit_comparison(row):
    """Require the stated cash commitments before showing the cancellation questions."""
    reserve, pilot, wait = row["alternatives"]
    return (row["policy"]["fullReservationDepositRefundable"] is False
            and reserve["outlay"] == row["terms"]["deposit"]
            and row["evidence"]["pilot-cap"]["state"] == "yes"
            and pilot["outlay"] == row["policy"]["pilotCap"]
            and wait["outlay"] == wait["estimatedProtectedDays"] == 0)


def page():
    packet = load(ROOT / "cases/capacity/reconsidered.json")
    if digest(canonical(packet)) != FIXTURE:
        raise ValueError("Review the capacity example before publication")
    base = dict(version=route.REQUEST, expectedWorkflow="capacity", expectedPacketSha256=FIXTURE, packet=packet)
    decisions = [route.evaluate(dict(base, cutoff=day)) for day in DATES]
    expected = [
        ("hold", ["cash-reserve"], ["minimum-order"], ["pilot"]),
        ("hold", ["cash-reserve"], [], ["pilot"]),
        ("investigate", [], ["mandate", "restrictions"], ["pilot"]),
        ("human-review", [], [], ["reserve", "pilot"]),
    ]
    for n, (result, want) in enumerate(zip(decisions, expected, strict=True)):
        row = result["native"]
        if ((result["status"], result["blocking"], result["open"], row["highestPreference"]) != want
                or result["historicalOnly"] != (n < 3) or any(result["permissions"].values())
                or [a["id"] for a in row["alternatives"]] != ["reserve", "pilot", "wait"]
                or row["policy"]["reserveFloor"] != 20 or row["policy"]["pilotCap"] != 2
                or not _supports_exit_comparison(row)):
            raise ValueError("Review the capacity explanation against current results")
    html = (ROOT / "apps/capacity/index.html").read_text(encoding="utf-8")
    if html.count("@@DATA@@") != 1:
        raise ValueError("Incomplete capacity reader")
    return html.replace("@@DATA@@", canonical(dict(base=base, decisions=decisions)).decode().replace("<", r"\u003c"))
