"""Build the read-only comparison from the three reviewed, fictional histories."""

from . import route, scope_match
from .records import ROOT, canonical, digest, load

APP = ROOT / "apps/match"
FIXTURES = {
    "lot": "9d30510b0f66bff8b326871d52189b8bb90271ca4186302023a8fd0f8891256e",
    "purpose": "c7e5d8503919fbecaae066a598a7ecea5d86c2aceda023b4fbaf3c59741b76fc",
    "pool": "b81dba90e261fd3286d5973628bb406c64d1279009ab339aa6df01e7f8ea5335",
}
DATES = ("2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18")
STATUSES = ("investigate", "hold", "human-review", "investigate", "human-review")

# The captions describe these exact histories. Pin the featured check and
# every departure from full support, including the second gap on day one.
STEPS = {
    "lot": (
        ("coa", {"coa": "wrong-scope", "buyer": "missing"}),
        ("buyer", {"buyer": "rejected"}),
        ("buyer", {}),
        ("buyer", {"buyer": "withdrawn"}),
        ("buyer", {}),
    ),
    "purpose": (
        ("controller", {"controller": "wrong-scope"}),
        ("controller", {"controller": "rejected"}),
        ("controller", {}),
        ("destination", {"destination": "withdrawn"}),
        ("destination", {}),
    ),
    "pool": (
        ("balance", {"balance": "wrong-scope", "availability": "missing"}),
        ("balance", {"balance": "shortfall", "availability": "late"}),
        ("balance", {}),
        ("availability", {"availability": "withdrawn"}),
        ("availability", {}),
    ),
}


def _views(case, sha):
    packet = load(scope_match.EXAMPLES / (case + ".json"))
    if packet["case"] != case or digest(canonical(packet)) != sha:
        raise ValueError("Unexpected public match example")
    base = dict(version=route.REQUEST, expectedWorkflow="match", expectedPacketSha256=sha, packet=packet)
    views = []
    for day, status, (focus, issues) in zip(DATES, STATUSES, STEPS[case], strict=True):
        request = dict(base, cutoff=day)
        result = route.evaluate(request)
        native = result["native"]
        rows = {row["id"]: row for row in native["findings"]}
        later = sum(record["recorded"] > day for record in packet["records"])
        if (result["workflow"] != "match" or native["case"] != case or result["cutoff"] != day
                or result["requestSha256"] != digest(canonical(request))
                or result["status"] != status or native["status"] != status
                or result["historicalOnly"] != bool(later) or result["excludedLater"] != later
                or result["handoff"] != ("reassess" if later else "human-review")
                or result["permissions"] != dict(approve=False, execute=False, publish=False)
                or native["executionAuthorized"] is not False
                or set(rows) != {record["key"] for record in packet["records"]}
                or {key: row["reason"] for key, row in rows.items() if row["evaluation"] != "satisfied"} != issues
                or set(result["blocking"]) != (set(issues) if status == "hold" else set())
                or set(result["open"]) != (set(issues) if status == "investigate" else set())
                or sum(r["disposition"] == "current" for r in rows[focus]["records"]) != 1):
            raise ValueError(f"Review the match explanation for {case} on {day}")
        views.append(dict(focus=focus, result=result))
    return dict(base=base, views=views)


def page() -> str:
    examples = {key: _views(key, sha) for key, sha in FIXTURES.items()}
    html = (APP / "index.html").read_text(encoding="utf-8")
    return (html.replace("@@STYLE@@", (APP / "match.css").read_text(encoding="utf-8"))
            .replace("@@SCRIPT@@", (APP / "match.js").read_text(encoding="utf-8"))
            .replace("@@DATA@@", canonical(examples).decode().replace("<", r"\u003c")))
